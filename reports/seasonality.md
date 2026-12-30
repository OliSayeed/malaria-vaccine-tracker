# Should the tracker model malaria seasons?

**Decided 30 December 2026: no.** Adding seasonality would barely change the headline
figures, and would make them drift with the calendar. The site's limitations list says
that seasons aren't modelled.

## What was tried

In May and June 2026, monthly malaria patterns for 42 countries were built from a
literature dataset of 4,346 study records, with prototype pages, a country comparison and
sensitivity analyses. None of it was wired into the site. It is on the branch
`claude/explore-malaria-data-AFeF9` (commit `9d959dc`): `data/seasonality.json`, and in
`drafts/`, `sensitivity-analyses.html`, `seasonal-adjustment-by-country.html`,
`seasonality-draft.html`, `seasonal-adjustment-draft.html` and `tracker-seasonal-draft.html`.

## What it found

**Over each child's full four years of protection: +0.03%** across 21 countries. Every child
passes through whole years, so high and low seasons cancel out. By comparison, the choice of
completion scenario moves cases averted by about 47% either way.

**For impact to date**, which is what the site shows, part-years don't cancel out. A rough check
on 30 December 2026 took the model's month-by-month cases averted (Average scenario,
225 shipments, up to 1 January 2027) and scaled each month by the country's share of yearly
cases in that month:

| | Effect of adding seasonality |
|---|---|
| Cases averted and lives saved to date | +1.8% |
| The same total at each month-end over the past 18 months | −4.0% to +5.1% |
| Cases averted in a single month, 2026 | −11% (April) to +19% (October) |
| Countries furthest from zero | Mali +16%, Togo +13%, Burkina Faso +9%; Zambia −19%, Malawi −6% |

## Limits of the data

- The patterns are national averages of studies, some based on only a few (Niger's on 5). Averaging
  sites flattens the peaks, and hides regional differences in large countries.
- Sierra Leone, the Central African Republic and Guinea-Bissau have no pattern, and were left flat.
- The 2026 drafts list the DRC as missing too, but the data has it, as "Democratic Republic Of The
  Congo". It is almost flat across the year.

## When to revisit

If the site ever shows impact month by month, or advises on when to deliver doses. An
integration would need a fallback for countries without a pattern, and to use the engine's
roll-out length, not a fixed six months.
