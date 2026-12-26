# What the shipment labels mean

Written 26 December 2026, from the seven UNICEF reports in `sources/`. The counts
below are as of that date and the August 2026 report.

## In short

- `Delivered`, `Purchased` and `Forecast` in `data/shipments.json` are **our labels**.
  UNICEF's reports never say "Delivered" or "Purchased".
- The site shows a shipment as "Delivered" once its date has passed, whether or not
  a report has confirmed that it arrived.
- So a quarter of the doses the site counts as delivered (21.7 of 87.3 million)
  are planned shipments with no confirmed arrival.
- **On 1 January 2027 another 9.1 million doses will turn "Delivered"**, though
  UNICEF gives no month for them. See "Open decision".

## From UNICEF's report to our label

Each line of a report has a "PO / Forecast" column (`On PO` means a purchase order
has been placed) and either an actual delivery date or a planned month.
`scripts/shipments/parse_reports.py` turns these into our labels:

| UNICEF: PO / Forecast | UNICEF: date | Our `status` | Our `date` |
|---|---|---|---|
| On PO | Actual delivery date | `Delivered` | That day |
| On PO | Planned month | `Purchased` | 1st of the month |
| Forecast | Planned month | `Forecast` | 1st of the month |
| Either | A year only, e.g. "2027" | `Purchased` or `Forecast` | **1 January of that year** |

"Delivered" means arrived in the country, not given to children. All 229 records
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

The table doesn't show which kind of "Delivered" a shipment is. The CSV export does:
its "Label in our data" column gives the stored `status`.

## Where the 229 shipments stand

| Group | Shipments | Doses | Shown as |
|---|--:|--:|---|
| Arrival confirmed by a report | 161 | 65,608,528 | Delivered |
| Planned for Oct–Dec 2025, never confirmed | 17 | 7,349,250 | Delivered |
| Planned for Sep–Dec 2026, no report yet | 29 | 14,345,828 | Delivered |
| Planned for "2027", no month given | 20 | 9,123,398 | Scheduled |
| Planned for January or March 2027 | 2 | 1,345,920 | Scheduled |

**The 17 from late 2025.** We have no report between August 2025 and April 2026, and
the 2026 reports cover only the 2026 plan. So nothing we hold says whether these arrived.
Most probably did:

- If they had slipped into 2026, the 2026 reports should list them, as they do for 10
  other lines from the same August 2025 report.
- UNICEF said on 22 October 2026 that more than 74 million doses had been delivered.
  Confirmed arrivals come to 65.6 million, or 73.0 million with these 17. Shipments
  planned for September and October 2026 would add up to 3.7 million. Without the 17,
  the most we could reach is 69.3 million. This isn't proof: UNICEF may count
  doses we don't, such as those for the pilots.

The largest are in the DRC (2,409,300, 2,000,000 and 453,400 doses). The 2025 plan
report as of end December 2025, if it exists, would settle it.

**The 29 from late 2026** are simply newer than our last report. The next one will
confirm or re-date them.

## How much the results rest on unconfirmed shipments

Average scenario, all Africa, 26 December 2026:

| Shipments counted | Doses | Coverage, 5–36 months | Lives saved | Cases averted |
|---|--:|--:|--:|--:|
| All past their date (the site) | 87.3m | 12.3% | 4,981 | 2.32m |
| Without the 17 from 2025 | 80.0m | 11.3% | 4,480 | 2.14m |
| Confirmed arrivals only | 65.6m | 9.2% | 4,478 | 2.14m |

Coverage depends on both groups. Impact depends almost entirely on the 17 from 2025,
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

## Open decision: shipments with only a year

20 lines (9,123,398 doses, all `Forecast`) are planned for "2027" with no month. We
store them as 1 January 2027. The planned-month rule doesn't settle this, because
there is no planned month. If nothing changes, on 1 January 2027:

- doses delivered jump from 87.3 to 96.5 million (including 112,000 for Zambia that
  really are planned for January);
- coverage goes from 12.3% to 13.4%;
- the table shows these shipments as "Delivered" and dated 1 January 2027.

Lives saved barely move at first, but would then build up from a date that is probably
too early.

Options:

1. **Count them from the end of the year (recommended).** Store them as 31 December
   2027 and show the date as "2027". They stay scheduled until a report gives a month.
2. **Count them from mid-year.** Better if they arrive evenly through the year, but the
   site would still call them delivered on an arbitrary day.
3. **Leave them at 1 January.**
