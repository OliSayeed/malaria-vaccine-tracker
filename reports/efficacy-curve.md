# How fast does protection fade?

**Prepared:** 30 December 2026. **Status:** applied on the same branch as under-5 risk
(`age-specific-risk.md`), to go live with it. The way the curve is drawn is
still to be settled: see "Open: how to draw the curve".

## The mistake

The [RTS,S trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5626001/) reports 44% efficacy
for months 0–32 and 36% from month 0 to the end of the study (about month 48). These are averages
since the first dose. The model used them as the level of protection *at* 32 and 48 months, so it
credited the vaccine with too much protection after the first year.

The figures came through Duncombe, Elabd and Sandefur (2024),
[table 1](https://www.cgdev.org/sites/default/files/avoiding-another-lost-decade-malaria-vaccines.pdf),
which lists them as "32 months" and "48 months" without saying that they are averages.

## The correction

The trial also gives efficacy within separate periods. Each figure now sits at the middle of its
period, converted from months since dose 1 to years since dose 3:

| Years since dose 3 | RTS,S | Source | R21 |
|---|--:|---|--:|
| 1 | 56% | 12 months after dose 3 | 75% |
| 2 | 37.4% | months 21–32 | 50.1% |
| 3.17 | 12.3% | month 33 to study end | 16.5% |

R21's 75% is from its own trial. Its later figures are RTS,S's, scaled up by 75 ÷ 56, as before.

The curve was built from three of the trial's figures. It also comes close to the ones it wasn't given,
including children who got only three doses, whose rule (a year ahead on the four-dose curve) hasn't changed:

| Months since dose 1 | Four doses: trial | New | Old | Three doses: trial | New | Old |
|---|--:|--:|--:|--:|--:|--:|
| 0–20 | 45% | 49% | 50% | 45% | 43% | 48% |
| 21–32 | 37% | 37% | 49% | 16% | 17% | 42% |
| 33–48 | 12% | 14% | 41% | 3% | 5% | 35% |
| 0–32 | 44% | 45% | 50% | 35% | 33% | 46% |
| 0–48 | 36% | 34% | 47% | 28% | 24% | 42% |

`scripts/cohort-test.js` now checks the curve against the trial.

## Effect

Average scenario, counting only shipments already listed:

| Lives saved | To 30 Dec 2026 | To end of 2030 |
|---|--:|--:|
| Live site: all-ages risk, old curve | 4,815 | 28,184 |
| All-ages risk, new curve | 4,579 | 17,836 |
| Under-5 risk, old curve | 22,098 | 113,312 |
| **Under-5 risk, new curve** | **21,017** | **79,215** |

So the new curve lowers lives saved by about 5% to date, and by 30–37% by the end of 2030. The gap
grows because most children so far are still in their first years of protection. Cost per life
saved doesn't change, because it uses first-year efficacy only.

## Open: how to draw the curve

**There are no point measurements.** A trial counts cases over a period, so every figure is an
average, including the first-year ones. Those are safe to use, because the model holds them flat for
that year and the total comes out right. (Real protection falls during the year: in WHO's 2023
review, R21 at year-round sites went from 79% in months 1–3 to 63% in months 10–12.)

The curve on this branch puts the two later averages at the middle of their periods. That is an
approximation. Other ways of drawing it, Average scenario, under-5 risk:

| Method | Lives saved to 30 Dec 2026 | To end of 2030 |
|---|--:|--:|
| Midpoints (on this branch) | 21,017 | 79,215 |
| **Fitted: averages over months 21–32 and 33–48 match the trial (proposed)** | **21,020** | **77,582** |
| Fitted, with bends at the ends of the periods | 21,056 | 78,525 |
| Flat steps: 56%, 37.4%, 12.3% | 20,286 | 75,743 |
| Old curve | 22,098 | 113,312 |

The proposed curve keeps the same times and changes the RTS,S levels to about 38.2% at 2 years and
9.7% at 3.17 years (R21: × 75 ÷ 56). To finish, if agreed:

- set those values in `data/config.json`;
- in `index.html`, replace the efficacy table with the trial's averages and their periods (56%, 37%, 12%;
  R21 75% for the first year only), say that the model fits a smooth curve to them, and update the
  "Current efficacy" tooltip;
- update `data/sources.json`, the snapshot, the locked result in `cohort-test.js`, and the figures here
  and in `age-specific-risk.md`.

## Limits

- **R21 may last longer than RTS,S.** If so, the model now understates it. Its trial's longer follow-up
  hasn't been published.
- **The fourth dose came later in the trial:** 18 months after the third, where the model assumes 12.
- **Protection may last longer in practice.** In the RTS,S pilot programme, three-dose protection against
  severe malaria outlasted the age when dose 4 was due.
- The trial's figures are uncertain: 12.3% has a 95% confidence interval of 3.6 to 20.1%.
