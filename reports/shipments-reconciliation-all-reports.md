# Shipments check against all seven UNICEF reports (17 December 2026)

Every record in `data/shipments.json` was checked against the malaria-vaccine
lines of all seven UNICEF/Gavi shipment reports in `sources/` (2023, 2024,
January 2025, August 2025, April 2026, May 2026, August 2026).

> **Superseded in part, 29 December 2026.** One rule now covers shipments that reappear in a
> later year (`shipment-duplicates-proposal.md`). It removed four more lines: two for the DRC,
> which this check missed, and the December 2025 lines for Guinea and Guinea-Bissau, which were
> kept below. The tracker now has 225 records, and `REPLACED` is gone from `reconcile.py`.

## Method

The tracker's rule: each shipment is recorded as the **latest report** lists
it. A planned shipment counts as arriving in its planned month. So the
expected data is the lines of the last report for each plan year (2023, 2024,
August 2025, August 2026). There is one exception: a planned line that
reappears in a later plan year (same country, vaccine, funding and approval
year, doses within 1%) is recorded only once, at its later date. Eight lines
were carried over like this (for example Ghana's 167,200 R21 co-financing
doses, due December 2025 and delivered 16 March 2026).

## Result

All 229 records now match the reports, with the four resized orders below
handled as decided. Before this check, 8 discrepancies were fixed:

| Country | Change | Why |
|---|---|---|
| South Sudan | Removed 1,076,900 R21 Gavi, forecast Jul 2025 | January 2025 forecast. The August 2025 report replaced it with 676,900 delivered 5 Aug 2025 plus 478,100 due Dec 2025, both already recorded, so it was counted twice. |
| South Sudan | Removed 78,100 R21 co-financing, forecast Dec 2025 | In the January 2025 report only. Not in the August 2025 report or any 2026 report. |
| Benin | Removed 13,100 RTS,S co-financing, forecast Oct 2025 | January 2025 forecast. Delivered 9 Jun 2025 per August 2025, which was already recorded, so it was counted twice. |
| Liberia | Removed 2,550 RTS,S co-financing, forecast Oct 2025 | January 2025 forecast, replaced in August 2025 by 5,700 due Oct 2025 (already recorded). |
| Liberia | Added 2,500 RTS,S co-financing, delivered 10 Sep 2024 | In the 2024 report, missing from the tracker. |
| Cameroon | 408,300 RTS,S Gavi: forecast 23 Jul 2025 → delivered 23 Jun 2025 | August 2025 report gives the arrival date. |
| Ethiopia | 9,500 R21 co-financing: 26 Jul → 26 Jun 2025 | Typo; August 2025 report says 26.06.2025. |
| Sudan | 186,600 → 186,000 R21 Gavi, 2 Oct 2024 | Typo; 2024 report says 186,000. |

Three one-day date fixes and one label fix: Burundi 11,650 (28 not 29 Jan
2025), Côte d'Ivoire 655,600 (27 not 26 Jun 2024), Burundi 19,300 (Purchased,
not Forecast).

Net change: about 1.17M fewer doses, almost all from South Sudan's
double-counted forecast. Model outputs fall slightly (Average scenario, all
Africa: lives saved 2,660 → 2,624); the regression snapshot is updated.

## Resized orders (decided 17 December 2026)

Four orders appear in the August 2025 report and then reappear in the 2026
reports with a different amount. The match is by country, vaccine, financing
and approval year: the same order, delivered or rescheduled later. None of
them simply vanished, and none was cut within the same month.

1. **Uganda, 3,921,100 R21 Gavi, approval 2025, due "2026"** (year only;
   recorded as 1 Jan 2026, our convention for a bare year). The 2026 reports
   cover the whole of 2026 and show this order as four deliveries: 580,270
   (3 Apr), 980,270 (29 Apr), 400,000 (8 May) and 980,290 (17 Jul), totalling
   2,940,830. That's about three quarters of the original order (perhaps three
   of four tranches of about 980,000, with one split into 580,270 + 400,000).
   No approval-2025 line in any 2026 report accounts for the rest.
   **The 2026 deliveries replace the original order.**
2. **Mozambique, 1,649,300 R21 Gavi, approval 2025, On PO for Dec 2025.** No
   later report covers December 2025. The 2026 reports show four approval-2025
   Gavi deliveries on 4–13 Feb 2026, totalling 1,449,300 (200,000 fewer).
   **The February 2026 deliveries replace the original order.**
3. **Guinea, 10,700 RTS,S co-financing, approval 2025, forecast Dec 2025.** In
   the 2026 reports, a 5,000 approval-2025 co-financing line, delivered 30 Apr
   2026. **Both recorded: 10,700 in Dec 2025 and 5,000 in Apr 2026.**
4. **Guinea-Bissau, 2,000 RTS,S co-financing, approval 2025, forecast Dec
   2025.** Rescheduled in the April 2026 report to 3,000 in Nov 2026, then in
   May and August 2026 to 3,000 in 2027 (larger, not smaller). **Both
   recorded: 2,000 in Dec 2025 and 3,000 in 2027.**

Uganda's and Mozambique's later lines replace the original orders. It seems
implausible that Gavi would send a second shipment of that size without
reporting it properly, so counting both would double-count. Guinea's and
Guinea-Bissau's are small co-financing orders, so the later lines are
counted in addition to the December 2025 ones (12,700 doses added back;
Average scenario, all Africa: cases averted 1,283,473 → 1,283,505). The
country workbooks should give better figures for Uganda and Mozambique.
`scripts/shipments/reconcile.py` encodes this in `REPLACED`.

To re-run after a new report: `pdftotext -layout` each PDF, then
`scripts/shipments/parse_reports.py` (writes all malaria lines to JSON) and
`scripts/shipments/reconcile.py` (rebuilds the expected data and lists
differences from `data/shipments.json`). Add the new report to `LATEST` in
`reconcile.py` if it is the latest for its plan year.
