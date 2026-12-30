# The rule for spotting duplicate shipments

**Adopted 29 December 2026** (first proposed 26 December). `find_carried()` in
`scripts/shipments/reconcile.py` applies it.

## The problem

Each UNICEF report covers one plan year. The 2026 reports don't list what was delivered in
2025, so we keep the last report from each year. But a shipment still undelivered in one
year's last report may appear again in the next year's, and is then counted twice.

Until this rule, the old line was dropped only if a later one had the same country, vaccine,
funding and approval year **and** a size within 1%. Resized shipments were settled by hand.
That missed two DRC lines, 2,862,700 doses, which were probably counted twice.

## How we can tell

UNICEF never marks a shipment as carried over, and gives no order number. What it gives is
the Gavi approval year. A line approved in 2025 that appears in the 2026 report shows that
some of the 2025 approval was still to be delivered in 2026.

An **approval group** here means all the lines with the same country, vaccine, funding
source and approval year. It isn't necessarily one order: 16 of the 61 groups in the August
2025 report have more than one line. Comparing that report with August 2026's:

| Group in August 2025 | Groups | Appear again in 2026 |
|---|--:|--:|
| Everything delivered | 36 | 0 |
| Something undelivered | 25 | 14 |

Groups reappear only if something was outstanding, as expected if the 2026 lines are the
same doses. (Kenya's R21 is also approved in 2025 and in the 2026 report, but isn't in
August 2025's; see "Weak points".)

## The rule

**Within a plan year,** the latest report replaces earlier ones.

**Across years,** take each line still undelivered in a plan year's last report, and look
for its approval group in the next plan year's latest report:

1. **The same quantity reappears** (within 1%): drop the old line automatically.
2. **The group reappears with a different quantity:** drop its undelivered lines one at a
   time until the doses dropped at least equal the doses that reappear, or there are no
   lines left. Drop forecasts before shipments on a purchase order; within each of those,
   the latest planned first. Lines not dropped count as delivered in their planned month.
3. **The group doesn't reappear:** count the line as delivered in its planned month.

Step 1 runs first, and the lines it matches are set aside. Step 2 compares only what is left.

The doses that reappear show how much was still outstanding, so they decide how many lines
to drop. A shipment not yet ordered, or planned for later, is less likely to have arrived by
the end of the year, so it is dropped first.

No manual decisions are needed. Each December, compare our yearly total with the one in WHO's
World Malaria Report, as a check on the rule as a whole.

## Test: 2025 to 2026

The August 2025 report has 27 undelivered lines, in 25 groups. Under the rule, 13 are kept
and 14 dropped.

**Dropped by step 1 (8):** Burkina Faso (Gavi), Central African Republic, Côte d'Ivoire,
Ghana, Mozambique (co-financing), Niger, Nigeria and Togo. All match to within two doses,
and were already dropped before this rule.

**Dropped by step 2 (6):**

| Line | Doses | Reappears as | Before this rule |
|---|--:|---|---|
| Uganda, R21, Gavi, "2026" | 3,921,100 | 2,940,830 in four deliveries, Apr–Jul 2026 | Dropped |
| Mozambique, R21, Gavi, Dec 2025 | 1,649,300 | 1,449,300 in four deliveries, Feb 2026 | Dropped |
| DRC, R21, Gavi, Dec 2025 | 2,409,300 | 1,000,000, arrived 20 Feb 2026 | Counted |
| DRC, R21, co-financing, Dec 2025 | 453,400 | 223,300, arrived 8 Jul 2026 | Counted |
| Guinea, RTS,S, co-financing, Dec 2025 | 10,700 | 5,000, arrived 30 Apr 2026 | Counted |
| Guinea-Bissau, RTS,S, co-financing, Dec 2025 | 2,000 | 3,000, forecast for 2027 | Counted |

Dropping the last two reverses the decision of 17 December 2026 to count both versions
(`shipments-reconciliation-all-reports.md`).

**The DRC's Gavi group is the hardest case.** It has two undelivered lines: 2,000,000 planned
for October 2025 and 2,409,300 for December. December's was only a forecast, while October's
was on a purchase order, so December's goes first. It covers the 1,000,000 that reappear, so
October's is kept. That also fits WHO's total better. But the reports don't say what happened
to the other 1.4 million doses.

Total doses for 2025, against WHO's 31.4 million (World Malaria Report 2026):

| Choice | 2025 total |
|---|--:|
| Before this rule | 34,238,150 |
| **This rule** | **31,362,750** |
| The same, but dropping the DRC's October line, not December's | 31,772,050 |
| Drop every undelivered line of a group that reappears | 28,562,750 |
| Subtract the later amount from the original | 34,188,122 |

## Weak points

- **Tested on one change of year only.** The 2023 and 2024 reports have no undelivered lines.
- **Step 2 is an inference.** A 2025 line could have been delivered on time, and the
  2026 one be further doses from the same approval. The reports can't rule that out.
- **Whole lines are dropped,** even if fewer doses reappear. The difference is treated as not
  delivered. Dropping only the doses that reappear would put 2025 well above WHO's total.
- **The order of dropping is barely tested.** Only the DRC's Gavi group depends on it.
- **A line whose group doesn't reappear may have been cancelled,** not delivered. The reports
  don't say. Comparing with WHO's total would only show this on a large scale.
- **A country may switch vaccine,** making one approval look like two. Kenya may have: 363,000
  RTS,S doses in the January 2025 report, then 363,000 R21 doses with the same approval
  year in 2026.
- **UNICEF's cumulative figure fits less well.** It said on 22 October 2026 that more than 74
  million doses had been delivered; under this rule we reach at most 73.7 million.

## Effect of adopting it

- Four lines (2,875,400 doses) were removed from `data/shipments.json`: two for the DRC, one
  each for Guinea and Guinea-Bissau.
- Average scenario, all Africa, 26 December 2026: lives saved go from 4,981 to 4,770, cases
  averted from 2.32 to 2.25 million, and coverage (5–36 months) from 12.3% to 11.9%.
- The DRC workbook was rebuilt before being sent. Its December 2025 estimate is now 0, not
  2,862,700.
- Still to do: update the figures in the under-5 risk work, which is on its own branch.
