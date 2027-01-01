# How fast does protection fade?

**Prepared:** 30 December 2026; updated 1 January 2027. **Status:** applied on the same branch as
under-5 risk (`age-specific-risk.md`), to go live with it.
Totals here predate a rounding fix made the same day, which raises them by less than 0.1%.

## The mistake

The [RTS,S trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5626001/) reports 44% efficacy
for months 0–32 and 36% from month 0 to the end of the study (about month 48). These are averages
since the first dose. The model used them as the level of protection *at* 32 and 48 months, so it
credited the vaccine with too much protection after the first year.

The figures came through Duncombe, Elabd and Sandefur (2024),
[table 1](https://www.cgdev.org/sites/default/files/avoiding-another-lost-decade-malaria-vaccines.pdf),
which lists them as "32 months" and "48 months" without saying that they are averages.

## The correction

**There are no point measurements.** A trial counts cases over a period, so every figure is an
average. The trial also gives efficacy within separate periods, so the model now uses a curve whose
own averages over those periods match:

| Period | RTS,S trial, four doses | How the model uses it |
|---|--:|---|
| 12 months after dose 3 | 56% | held flat for the year |
| Months 21–32 since dose 1 | 37.4% | curve fitted to this average |
| Month 33 to study end (about month 48) | 12.3% | curve fitted to this average |

Holding the first year flat is safe, because the total for the year comes out right. (Real protection
falls during it: in WHO's 2023 review, R21 at year-round sites went from 79% in months 1–3 to 63% in
months 10–12.)

After year 1 the curve falls in a straight line to a level at 2 years, in another to a level at 3.17
years (the middles of the two later periods), then tails off exponentially.
`scripts/fit-efficacy-curve.js` finds the two levels:

| Years since dose 3 | RTS,S | R21 |
|---|--:|--:|
| 1 | 56% | 75% |
| 2 | 38.2% | 51.2% |
| 3.17 | 9.7% | 13.0% |

R21's 75% is from its own trial. Its later levels are RTS,S's, scaled up by 75 ÷ 56, as before.

How the curve compares with all the trial's figures, including children who got only three doses, whose
rule (a year ahead on the four-dose curve) hasn't changed:

| Months since dose 1 | Four doses: trial | New | Old | Three doses: trial | New | Old |
|---|--:|--:|--:|--:|--:|--:|
| 0–20 | 45% | 49% | 50% | 45% | 43% | 48% |
| 21–32 (fitted, four doses) | 37% | 37% | 49% | 16% | 15% | 42% |
| 33–48 (fitted, four doses) | 12% | 12% | 41% | 3% | 3% | 35% |
| 0–32 | 44% | 45% | 50% | 35% | 33% | 46% |
| 0–48 | 36% | 34% | 47% | 28% | 23% | 42% |

**The 0–48 row can't be matched exactly.** The trial's own separate periods average 32% over the whole
study for four doses and 24% for three, below the 36% and 28% it reports for the study as a whole. The
trial doesn't weight every month equally, which is probably why. So no curve can match both sets, and the
model follows the separate periods.

`scripts/cohort-test.js` checks the curve against the trial, leaving out the 0–48 row.

## Effect

Average scenario, counting only shipments already listed:

| Lives saved | To 30 Dec 2026 | To end of 2030 |
|---|--:|--:|
| Live site: all-ages risk, old curve | 4,815 | 28,184 |
| All-ages risk, new curve | 4,580 | 17,362 |
| Under-5 risk, old curve | 22,098 | 113,312 |
| **Under-5 risk, new curve** | **21,020** | **77,583** |

So the new curve lowers lives saved by about 5% to date, and by 32–38% by the end of 2030. The gap
grows because most children so far are still in their first years of protection. Cost per life
saved doesn't change, because it uses first-year efficacy only.

## Other ways to draw it

The choice was settled on 1 January 2027. The alternatives, in the Average scenario with under-5 risk,
move the results by 4–5%:

| Method | Lives saved to 30 Dec 2026 | To end of 2030 |
|---|--:|--:|
| **Fitted to the trial's averages (used)** | **21,020** | **77,583** |
| Trial averages placed at the middle of their periods | 21,017 | 79,215 |
| Fitted, with bends at the ends of the periods | 21,056 | 78,525 |
| Flat steps: 56%, 37.4%, 12.3% | 20,286 | 75,743 |
| Old curve | 22,098 | 113,312 |

## Limits

- **R21 may last longer than RTS,S.** If so, the model now understates it. Its trial's longer follow-up
  hasn't been published.
- **The fourth dose came later in the trial:** 18 months after the third, where the model assumes 12.
- **Protection may last longer in practice.** In the RTS,S pilot programme, three-dose protection against
  severe malaria outlasted the age when dose 4 was due.
- The trial's figures are uncertain: 12.3% has a 95% confidence interval of 3.6 to 20.1%.
