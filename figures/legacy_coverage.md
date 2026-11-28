# Legacy IPv4 space in the RIR transfer logs

Checked 29 November 2026 against transfer logs to 26 November 2026. The volume and value figures in [*The IPv4 Market Update*](https://medium.com/@terrysweetser_90287/the-ipv4-market-update-0149c6167f4b) count registry market transfers. This note asks whether those logs miss legacy space, meaning addresses assigned before the RIRs existed.

Thanks to Lee Howard, who raised the question in a [comment on the LinkedIn announcement](https://www.linkedin.com/feed/update/urn:li:activity:7532228640185597953/?dashCommentUrn=urn%3Ali%3Afsd_comment%3A%287532440582644834305%2Curn%3Ali%3Aactivity%3A7532228640185597953%29). In the RIPE region, a legacy block can keep its status after it changes hands. The change is then made as an update to the database record, and the RIPE NCC does not count it as a transfer.

## Summary

| Registry | How a change of legacy holder is recorded | Effect on the article |
|---|---|---|
| RIPE NCC | Not published when made by a database update | Volume and value are a floor for RIPE. The gap is not measured. |
| APNIC | Logged as its own type, `HISTORICAL` | Excluded from the figures, but only 4,096 addresses in the article window |
| ARIN | Through a logged transfer (NRPM 8.2, 8.3 or 8.4) | Counted |
| LACNIC | Through a logged transfer; the block is no longer legacy afterwards | Counted |
| AFRINIC | Through a logged transfer, mostly M&A; the block is no longer legacy afterwards | Negligible: 29 market transfers since 2018 |

Prices are not affected. They come from completed auction sales, not from the registry logs.

## Method

The logs are the five RIRs' transfer statistics in the NRO format, one row per transfer. A transfer counts as legacy space when its first address is in a /8 that [IANA's registry](https://www.iana.org/assignments/ipv4-address-space/ipv4-address-space.csv) marks LEGACY. This is an approximation. Some legacy blocks sit in RIR-administered /8s, and some RIR allocations sit in legacy /8s. [`legacy_coverage.py`](legacy_coverage.py) reproduces every number below. It prints counts only.

```bash
uv run python figures/legacy_coverage.py nro-unified.db ipv4-address-space.csv
```

The article window is November 2024 to November 2026. The figures count `RESOURCE_TRANSFER` rows only. They leave out mergers and acquisitions, APNIC's `HISTORICAL` rows, moves within one corporate group and a short list of known non-sales.

## Share of market-transfer addresses in legacy /8s

| Registry | 2023 | 2024 | 2025 | 2026 to date |
|---|---|---|---|---|
| ARIN | 83% | 70% | 65% | 39% |
| LACNIC | 21% | 38% | 25% | 41% |
| APNIC | 31% | 36% | 13% | 14% |
| RIPE NCC | 12% | 19% | 12% | 8% |

Legacy space appears in every log when it goes through a formal transfer. In ARIN it was most of the market until 2026.

## By registry

**RIPE NCC.** The log has two types, `RESOURCE_TRANSFER` and `MERGER_ACQUISITION`, and no legacy flag. Policy proposal [2017-01](https://www.ripe.net/community/policies/proposals/2017-01/), "Publish statistics on Intra-RIR Legacy updates", would have added changes of legacy holder to the statistics. It was withdrawn on 13 September 2017. Section 4.0 of the current [transfer policy (RIPE-807)](https://www.ripe.net/publications/docs/transfer-policies) lists only policy transfers and changes to a business structure. A legacy block sold and recorded as a contact or maintainer update is therefore not in any public log. A change of company name alone is not a sale, so leaving it out is correct.

To measure the gap, compare the organisation and maintainer history of `status: LEGACY` inetnum objects in the RIPE Database with the transfer log. This has not been done.

**APNIC.** APNIC logs changes of holder for historical space as `HISTORICAL`. That covers the AUNIC records it [took over in 2001](https://www.apnic.net/manage-ip/manage-historical-resources/returned-ipv4-address-space/aunic-migration/) (203.0.0.0/10) and the [early-registration transfers](https://www.apnic.net/manage-ip/manage-historical-resources/erx-project/). There were 83 such records in 2022, 201 in 2023 and 106 in 2024, then 1 in 2025 and 8 in 2026. Most are /24s in the AUNIC range where both the old and new holders are in Australia. The peak matches APNIC's historical-resource project, which required historical holders to hold an APNIC account from 1 January 2023. APNIC's [wrap-up report](https://conference.apnic.net/56/assets/files/APJS642/hrm-project-wrap_1694508533.pdf) counted 744 cases and about 3.7 million addresses kept by their holders. The log has far fewer, probably because most cases did not change the holder, but that is not confirmed. Sales of historical space use the ordinary transfer policy and appear as `RESOURCE_TRANSFER`, which the figures count: 18 to 57 records a year in the AUNIC range since 2020.

The figures exclude `HISTORICAL`, but in the article window that is 10 records and 4,096 addresses. In the twelve months before the window (November 2023 to October 2024) it was 128 records and 129,792 addresses.

**ARIN.** A new registrant on any block, legacy or not, needs a [transfer](https://www.arin.net/resources/registry/transfers/) under NRPM 8.2 (mergers, acquisitions and reorganisations), 8.3 (within the region) or 8.4 (between RIRs), and all three are logged. A legal change of name that is not part of a merger goes through a separate Name Change Request, which is not logged and is not a sale.

The figures leave out ARIN M&A, and in the article window that is larger than the market. It was 190.7 million addresses, against 72.4 million in market transfers. Grouped by date, sender and recipient, 169.5 million of it is in 16 groups of /12 or larger. The 15 largest were checked by hand: each is a reorganisation within one corporate group or the purchase of a whole company. The remaining 887 groups hold 21.3 million addresses. Asset sales filed as M&A, if there are any, would be among the smaller groups. They have not been measured.

**LACNIC.** LACNIC's [legacy policy](https://www.lacnic.net/en/web/lacnic/legacy-r) allows a legacy block to be transferred when the transfer follows a legal transaction that can be verified from documents. After the transfer the block is no longer legacy. The NRO-format log has no LACNIC M&A records, although LACNIC [processes M&A transfers](https://www.lacnic.net/682/2/lacnic/2-ipv4-addresses). The figures exclude M&A for every registry, so this does not change them. It does mean LACNIC cannot be compared with the others on all transfer types.

**AFRINIC.** AFRINIC began operating in 2005, so it never assigned legacy space itself. It received older African records through the early-registration transfers, mostly in 196/8 and the old class B /8s. 143 of its 278 log records since 2018 are in legacy /8s, and 128 of those are M&A. Under its [policy manual](https://afrinic.net/policy/manual), a transferred legacy block stops being legacy, and both parties [sign the current Registration Services Agreement](https://afrinic.net/resources/transfers). The market is small, 29 transfers and 0.2 million addresses in all, the last in July 2025. No log, AFRINIC's or another registry's, records a transfer between AFRINIC and another registry. Whether a change of legacy holder in AFRINIC can be made by a database update alone was not checked. At this volume it would not move the totals.

## What to carry into the next update

- RIPE NCC volume and the market-value estimate are a floor, because RIPE legacy sales recorded as database updates are missing.
- ARIN M&A is about 2.6 times ARIN market volume in the window. A sample of the smaller M&A groups would show whether asset sales are being filed there.
