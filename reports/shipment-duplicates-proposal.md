# Proposal: one rule for spotting duplicate shipments

**Prepared:** 26 December 2026. **Status:** proposed, not adopted. No data or code has
been changed.

## The problem

A shipment still undelivered in one year's last UNICEF report may reappear in the next
year's. If both lines are kept, it is counted twice. `scripts/shipments/reconcile.py`
now drops the old line only if a later one has the same country, vaccine, funding and
approval year **and** a size within 1%. Resized orders are settled by hand (the
`REPLACED` list). That missed two DRC lines, 2,862,700 doses, which are probably counted
twice (`docs/SHIPMENT-LABELS.md`).

## The proposed rule

Track orders, not single shipments. An order is a country, vaccine, funding source and
Gavi approval year. UNICEF gives all four on every line.

1. **Within a plan year,** the latest report replaces earlier ones, as now.
2. **Across years,** take each line still undelivered in a plan year's last report:
   - if its order appears in the next plan year's report, it was carried over: drop the
     old line, whatever the new amount;
   - if not, count it as delivered in its planned month.
3. **If an order has several undelivered lines,** drop only the one planned for latest.
   The others are assumed to have arrived.

The script would list unusual cases for a person to check: orders with several
undelivered lines, later amounts larger than the original, and possible vaccine
switches. Each December, compare our yearly total with the one in WHO's World Malaria
Report.

## Test: 2025 to 2026

The August 2025 report has 27 undelivered lines, in 25 orders. Total doses for 2025,
against WHO's 31.4 million (World Malaria Report 2026):

| Rule | 2025 total |
|---|--:|
| Current data | 34,238,150 |
| **Proposed** | **31,362,750** |
| Drop every undelivered line of a carried-over order | 28,562,750 |
| Subtract the later amount from the original | 34,188,122 |

The proposed rule drops 14 lines: the 10 already dropped, including Uganda and
Mozambique, with no exceptions list, and four more:

| Line dropped | Doses | Reappears as |
|---|--:|---|
| DRC, R21, Gavi, Dec 2025 | 2,409,300 | 1,000,000, arrived 20 Feb 2026 |
| DRC, R21, co-financing, Dec 2025 | 453,400 | 223,300, arrived 8 Jul 2026 |
| Guinea, RTS,S, co-financing, Dec 2025 | 10,700 | 5,000, arrived 30 Apr 2026 |
| Guinea-Bissau, RTS,S, co-financing, Dec 2025 | 2,000 | 3,000, forecast for 2027 |

The last two would reverse the decision of 17 December 2026 to count both versions
(`shipments-reconciliation-all-reports.md`).

## Weak points

- **Tested on one change of year only.** The 2023 and 2024 reports have no undelivered lines.
- **Step 3 rests on little evidence.** It matters for two orders. Burkina Faso's is
  confirmed by an exact size match. For the DRC's Gavi order, dropping the 2,409,300 line
  fits WHO's total; dropping the 2,000,000 line instead would give 31.8 million.
- **A country may switch vaccine,** making one order look like two. Kenya may have: 363,000
  RTS,S doses in the January 2025 report, then 363,000 R21 doses with the same approval
  year in 2026.
- **UNICEF's cumulative figure fits less well.** It said on 22 October 2026 that more than 74
  million doses had been delivered; under this rule we reach at most 73.8 million.

## If adopted

- Average scenario, all Africa, 26 December 2026: lives saved go from 4,974 to about 4,760,
  and coverage from 12.3% to 11.9%.
- Put the rule in `reconcile.py` in place of the 1% match and `REPLACED`; remove the four
  lines from `data/shipments.json`; update the model snapshot.
- Rebuild the DRC workbook, which is pre-filled with the two DRC lines. It hasn't been sent.
- Update the lives saved figures in the under-5 risk work.
