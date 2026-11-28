"""How much legacy IPv4 space each RIR's transfer log covers, and what the figures exclude.

Supports `legacy_coverage.md`. Prints counts only: no prefixes beyond /8 level and no organisation names.

Usage: legacy_coverage.py nro-unified.db ipv4-address-space.csv

The second file is IANA's /8 registry:
https://www.iana.org/assignments/ipv4-address-space/ipv4-address-space.csv
A transfer counts as "legacy /8" when its first address is in a /8 that IANA marks LEGACY. That is an
approximation: some legacy blocks sit in RIR-administered /8s, and some RIR allocations sit in legacy /8s.
"""
import csv
import sqlite3
import sys

import pandas as pd

pd.set_option("display.width", 200)

WINDOW_START = "2024-11-01"  # the November 2026 article's two years
AUNIC = (0xCB000000, 0xCB3FFFFF)  # 203.0.0.0-203.63.255.255, the AUNIC range APNIC took over in 2001


def load(db: str, iana_csv: str) -> pd.DataFrame:
    """Read the transfers table and tag each row with year and legacy-/8 status."""
    status = {int(r["Prefix"].split("/")[0]): r["Status [1]"] for r in csv.DictReader(open(iana_csv))}
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    t = pd.read_sql("select log_rir, rir_from, rir_to, transfer_date, transfer_type, start_ip, addresses, "
                    "from_org, to_org from transfers", con)
    t["legacy8"] = (t.start_ip // 2**24).map(status).eq("LEGACY")
    t["yr"] = t.transfer_date.str[:4]
    return t


def summary(df: pd.DataFrame, by: list) -> pd.DataFrame:
    """Records and addresses (millions) per group."""
    return df.groupby(by).agg(records=("addresses", "size"), m_addr=("addresses", lambda s: round(s.sum() / 1e6, 3)))


def main() -> None:
    t = load(sys.argv[1], sys.argv[2])
    print(f"Data to {t.transfer_date.max()[:10]}; article window from {WINDOW_START}\n")

    print("1. Transfer types each registry publishes (all years)")
    print(summary(t, ["log_rir", "transfer_type"]), "\n")

    print("2. Share of market-transfer (RESOURCE_TRANSFER) addresses in legacy /8s, by year")
    rt = t[(t.transfer_type == "RESOURCE_TRANSFER") & (t.yr >= "2023")]
    share = rt.groupby(["log_rir", "yr"]).apply(
        lambda d: pd.Series({"records": len(d), "legacy_records": int(d.legacy8.sum()),
                             "legacy_addr_share": round(d[d.legacy8].addresses.sum() / d.addresses.sum(), 3)}))
    print(share, "\n")

    print("3. APNIC HISTORICAL records (excluded from the figures), by year")
    hist = t[(t.log_rir == "APNIC") & (t.transfer_type == "HISTORICAL")]
    print(summary(hist, ["yr"]))
    print(f"   in article window: {len(hist[hist.transfer_date >= WINDOW_START])} records, "
          f"{hist[hist.transfer_date >= WINDOW_START].addresses.sum():,} addresses\n")

    print("4. APNIC records in the AUNIC range 203.0.0.0/10, by type, 2020 on")
    au = t[(t.log_rir == "APNIC") & t.start_ip.between(*AUNIC) & (t.yr >= "2020")]
    au_sum = summary(au, ["yr", "transfer_type"])
    print("   records:")
    print(au_sum.records.unstack().fillna(0).astype(int))
    print("   addresses (thousands):")
    print((au_sum.m_addr * 1000).unstack().fillna(0).round(1), "\n")

    print("5. ARIN M&A in the article window, grouped by date, sender and recipient, by size of group")
    ma = t[(t.log_rir == "ARIN") & (t.transfer_type == "MERGER_ACQUISITION") & (t.transfer_date >= WINDOW_START)]
    groups = ma.groupby(["transfer_date", "from_org", "to_org"]).addresses.sum()
    bands = pd.cut(groups, [0, 4095, 65535, 1048575, 2**32], labels=["< /20", "/20-/17", "/16-/13", "/12 or larger"])
    print(groups.groupby(bands, observed=True).agg(groups="size", m_addr=lambda s: round(s.sum() / 1e6, 1)))
    rt_window = t[(t.log_rir == "ARIN") & (t.transfer_type == "RESOURCE_TRANSFER") & (t.transfer_date >= WINDOW_START)]
    print(f"   ARIN market transfers in the same window: {rt_window.addresses.sum() / 1e6:.1f}M addresses\n")

    print("6. AFRINIC: records by type and legacy /8, all years")
    af = t[t.log_rir == "AFRINIC"]
    print(summary(af, ["transfer_type", "legacy8"]))
    print(f"   transfers to or from another registry, any log: "
          f"{len(t[(t.rir_from != t.rir_to) & (t.rir_from.str.startswith('AFRI') | t.rir_to.str.startswith('AFRI'))])}")


if __name__ == "__main__":
    main()
