# What the shipment labels mean

Written 26 December 2026, from the seven UNICEF reports in `sources/`. The counts
below are as of that date and the August 2026 report, and were updated on 29 December
when four duplicate lines were removed.

## In short

- `Delivered`, `Purchased` and `Forecast` in `data/shipments.json` are **our labels**.
  UNICEF's reports never say "Delivered" or "Purchased".
- The site shows a shipment as "Delivered" once its date has passed, whether or not
  a report has confirmed that it arrived.
- So over a fifth of the doses the site counts as delivered (18.8 of 84.4 million)
  are planned shipments with no confirmed arrival.
- Another 9.1 million doses are planned for "2027" with no month. They stay scheduled
  until the end of 2027, or until a report gives a month.

## From UNICEF's report to our label

Each line of a report has a "PO / Forecast" column (`On PO` means a purchase order
has been placed) and either an actual delivery date or a planned month.
`scripts/shipments/parse_reports.py` turns these into our labels:

| UNICEF: PO / Forecast | UNICEF: date | Our `status` | Our `date` |
|---|---|---|---|
| On PO | Actual delivery date | `Delivered` | That day |
| On PO | Planned month | `Purchased` | 1st of the month |
| Forecast | Planned month | `Forecast` | 1st of the month |
| Either | A year only, e.g. "2027" | `Purchased` or `Forecast` | 31 December of that year, marked `yearOnly` |

"Delivered" means arrived in the country, not given to children. All 225 records
match this rule.

A label describes a shipment when the report was written. It changes only when we
load a newer report that covers it.

## From our label to the site

`isDelivered()` in `engine.js` is true if the status is `Delivered` or the date has
passed. That is the intended method: a planned shipment counts as arriving in its
planned month. The table, the filter, doses delivered, coverage and impact all use it.

| Shown on the site | Meaning |
|---|---|
| Delivered | A report gives an arrival date, **or** the planned date has passed |
| Scheduled (purchased) | Ordered; planned date still to come |
| Scheduled (forecast) | Not yet ordered; planned date still to come |

The date shows which kind of "Delivered" a shipment is: confirmed arrivals have an
exact day ("14 Jan 2026"), and planned ones only a month ("Oct 2025"). The CSV export
does the same, and its "Label in our data" column gives the stored `status`.

## Where the 225 shipments stand

| Group | Shipments | Doses | Shown as |
|---|--:|--:|---|
| Arrival confirmed by a report | 161 | 65,608,528 | Delivered |
| Planned for Oct–Dec 2025, never confirmed | 13 | 4,473,850 | Delivered |
| Planned for Sep–Dec 2026, no report yet | 29 | 14,345,828 | Delivered |
| Planned for "2027", no month given | 20 | 9,123,398 | Scheduled |
| Planned for January or March 2027 | 2 | 1,345,920 | Scheduled |

**The 13 from late 2025.** We have no report between August 2025 and April 2026, and
the 2026 reports cover only the 2026 plan. Searches on 26 December 2026 found no UNICEF
report from September to December 2025. But WHO's World Malaria Report 2026 says UNICEF
shipped 31.4 million doses in 2025 and 10.5 million in 2024:

| | WHO | Ours, confirmed | Ours, with unconfirmed |
|---|--:|--:|--:|
| 2024 | 10.5m | 10.54m | 10.54m |
| 2025 | 31.4m | 26.89m | 31.36m |

So the 2025 total fits WHO's. It didn't until 29 December 2026: it was 34.24 million, because
four lines were probably counted twice, once in late 2025 and again in the 2026 reports. Two
DRC lines made up nearly all of the difference. The rule that removed them, and the evidence
for it, are in `reports/shipment-duplicates-proposal.md`.

One figure pulls slightly the other way. UNICEF said on 22 October 2026 that more than 74
million doses had been delivered. Our total for that date is at most 73.7 million. The gap is
small, and UNICEF may count doses we don't, such as those for the pilots.

**The 29 from late 2026** are simply newer than our last report. The next one will
confirm or re-date them.

## How much the results rest on unconfirmed shipments

Average scenario, all Africa, 26 December 2026:

| Shipments counted | Doses | Coverage, 5–36 months | Lives saved | Cases averted |
|---|--:|--:|--:|--:|
| All past their date (the site) | 84.4m | 11.9% | 4,770 | 2.25m |
| Without the 13 from 2025 | 80.0m | 11.3% | 4,480 | 2.14m |
| Confirmed arrivals only | 65.6m | 9.2% | 4,478 | 2.14m |

Coverage depends on both groups. Impact depends almost entirely on the 13 from 2025,
because the late-2026 shipments are too recent to have had much effect.

## Do planned shipments arrive in their planned month?

To test this, planned lines in the January 2025 and April 2026 reports were compared
with the August report of the same year, counting only lines due by that August. Lines
were matched on country, vaccine, funding, approval year and size (within 1%). Two
purchase orders that had been re-cut were matched by hand.

| Label when planned | Lines due | In the month or earlier | Later | Still not arrived | Not traced |
|---|--:|--:|--:|--:|--:|
| `Purchased` | 39 | 22 | 15 | 2 | 0 |
| `Forecast` | 30 | 7 | 8 | 10 | 5 |

- **`Purchased` is fairly reliable.** Of the 15 late lines, 14 arrived the following
  month.
- **`Forecast` is not.** About a quarter were on time, and at least a third hadn't
  arrived by that August.

So the site runs somewhat ahead of real arrivals until a new report corrects it.

## Shipments with only a year

20 lines (9,123,398 doses, all `Forecast`) are planned for "2027" with no month, so
the planned-month rule doesn't settle when to count them. **Decided 26 December 2026:**
they are stored as 31 December 2027 with `"yearOnly": true`, and the site shows the date
as "2027". They stay scheduled until a newer report gives a month.

They were stored as 1 January 2027 before. On that day the site would have called all
9.1 million doses delivered, and coverage would have risen from 12.3% to 13.4%.
