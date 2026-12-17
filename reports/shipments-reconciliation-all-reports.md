# Shipments check against all seven UNICEF reports (17 December 2026)

Every record in `data/shipments.json` was checked against the malaria-vaccine
lines of all seven UNICEF/Gavi shipment reports in `sources/` (2023, 2024,
January 2025, August 2025, April 2026, May 2026, August 2026).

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

All 227 records now match the reports, apart from the four judgement calls
below. Before this check, 8 discrepancies were fixed:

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

## Judgement calls (no change made, decision needed)

Each is a line the August 2025 report lists as due in late 2025 (or Jan 2026)
that no later report lists in the same form. The 2026 reports show what look
like the same orders, with different amounts.

1. **Uganda, 3,921,100 R21 Gavi, forecast Jan 2026.** The 2026 reports have
   four approval-2025 lines: 980,270 + 980,290 + 580,270 + 400,000 =
   2,940,830. That looks like three of four tranches of about 980,275
   (3,921,100 ÷ 4), with one tranche split into 580,270 + 400,000. The fourth
   tranche (about 980,000 doses) appears in no later report. The May refresh
   treated the 2026 lines as replacing the whole forecast. **Currently
   recorded as 2,940,830.**
2. **Mozambique, 1,649,300 R21 Gavi, due Dec 2025.** The 2026 reports show
   four approval-2025 deliveries in Feb 2026 totalling 1,449,300, which is
   200,000 fewer. Either the order was cut, or 200,000 doses arrived in late
   2025 and appear in no report. **Currently recorded as 1,449,300.**
3. **Guinea, 10,700 RTS,S co-financing, due Dec 2025.** A 5,000 approval-2025
   co-financing line was delivered 30 Apr 2026. **Currently only the 5,000 is
   recorded.**
4. **Guinea-Bissau, 2,000 RTS,S co-financing, due Dec 2025.** A 3,000
   approval-2025 co-financing line is forecast for 2027. **Currently only the
   3,000 is recorded.**

Under the strict rule (latest report for that plan year wins, unless it
reappears unchanged), items 1–4 would add back the missing amounts: about 980,000
(Uganda, Jan 2026), 1,649,300 (Mozambique), 10,700 and 2,000 doses. Under the reading "the 2026 lines are the same orders,
revised", the current data is right.

To re-run after a new report: `pdftotext -layout` each PDF, then
`scripts/shipments/parse_reports.py` (writes all malaria lines to JSON) and
`scripts/shipments/reconcile.py` (rebuilds the expected data and lists
differences from `data/shipments.json`). Add the new report to `LATEST` in
`reconcile.py` if it is the latest for its plan year.
