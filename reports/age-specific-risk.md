# Should the tracker use children's own malaria risk?

**Prepared:** 23 December 2026. **Status:** for decision; nothing on the site has
changed. **Reproduce with:** `scripts/age-risk-estimate.js`.

## Summary

- The tracker gives each vaccinated child the average malaria risk of a person of
  any age. Under-5s are about 15% of the population but about 75% of malaria deaths
  in the WHO African Region, so this understates lives saved.
- Using under-5 risk would raise **lives saved to date from about 4,900 to about
  21,600** (Average scenario). Reasonable versions of the method give 20,400 to
  23,200, or 4 to 5 times today's figure.
- **Cases averted** would rise less, and less certainly: from about 2.3 million to
  about 5.1 million, with a range of 3.7 to 6.6 million.
- **Recommendation:** make the change, for lives and cases together, after getting
  WHO's under-5 deaths by country and checking two assumptions that push the other
  way (below).

## What the model does now

Impact = children protected × efficacy × the country's malaria rate × time. The
rate is all cases or deaths divided by everyone at risk. The site's limitations
list says this is conservative, but not by how much.

## The correction

For each country:

> under-5 rate = all-ages rate × (under-5s' share of deaths ÷ under-5s' share of the population)

If under-5s have 75% of deaths and are 15% of the population, their rate is five
times the average. The population share is known for each country (UN figures for
2023, from 9% to 19%). The share of deaths is the uncertain part. WHO's annex, our
source for burden, doesn't split deaths by age.

## Lives saved

To 23 December 2026, all shipments:

| Under-5 share of deaths | Optimistic | Average | Pessimistic | Average, vs now |
|---|--:|--:|--:|--:|
| **Now (all-ages rate)** | 6,459 | 4,933 | 4,591 | |
| Flat 60% (deliberately low) | 24,325 | 18,598 | 17,276 | ×3.8 |
| WHO formula, by country | 26,742 | 20,447 | 18,993 | ×4.1 |
| **Nigeria 91%, elsewhere 68%** | 28,176 | 21,556 | 20,002 | ×4.4 |
| Flat 75% | 30,406 | 23,247 | 21,595 | ×4.7 |

Where the shares come from, all in the World Malaria Report (WMR) 2025
(`sources/9789240117822-eng.pdf`, 2024 figures):

- **Flat 75%.** "Just over 75%" of deaths in the African Region are in under-5s.
  Simple, but it can't be right for every country.
- **Nigeria split.** Nigeria has 30.3% of the world's malaria deaths but 38.6% of
  those in under-5s. That implies at least 91% of its deaths are in under-5s, and
  about 68% in the rest of the region. This is the central estimate here, because it
  matches every total WHO gives.
- **WHO formula.** WHO estimates the share from a country's overall death rate, but
  only for low-transmission countries. Applied to all 45 countries it gives 65%
  overall, below WHO's own 75%, so it runs low where transmission is high.

The largest contributors, Average scenario:

| Country | Now | WHO formula | Nigeria split | Flat 75% |
|---|--:|--:|--:|--:|
| DRC | 1,496 | 6,617 | 5,554 | 6,158 |
| Nigeria | 376 | 1,833 | 2,318 | 1,917 |
| Niger | 322 | 1,435 | 1,219 | 1,352 |
| Mozambique | 320 | 1,050 | 1,285 | 1,424 |
| Burkina Faso | 264 | 1,032 | 1,226 | 1,359 |
| Uganda | 237 | 726 | 984 | 1,091 |
| Ghana | 215 | 780 | 1,164 | 1,290 |

The total is fairly robust. Individual countries are less so: Ghana's figure varies
by two-thirds between methods.

**Cost per life saved** would fall by the same factors. For R21 in the first year,
using the WHO formula: DRC from about $28,600 to $6,500, Nigeria from $36,400 to
$7,500, Uganda from $74,100 to $24,200. The ranking of countries would change too.

## Cases averted

WHO doesn't publish an under-5 share of *estimated* cases. The nearest is their
share of cases *reported* by health services: 35% in West Africa, 43% in Central
Africa and 33% in East and Southern Africa, or 37% overall. Sick young children may
be more likely to be brought to a clinic, so that could overstate their share.

| Under-5 share of cases | Average scenario | vs now |
|---|--:|--:|
| **Now (all-ages rate)** | 2.3 million | |
| 25% | 3.7 million | ×1.6 |
| **35%** | 5.1 million | ×2.2 |
| 45% | 6.6 million | ×2.9 |

**Lives and cases should change together.** Changing only lives would imply about 1
death per 100 cases averted, against about 1 in 450 across all ages. With both
changed it's about 1 in 240, which is plausible for young children.

## Would the new figures be believable?

Yes for the order of magnitude, but they'd no longer be clearly conservative.

- **To date:** 1.7 lives saved per 1,000 fully vaccinated children, up from 0.4.
- **Over about four years of protection:** a child with four R21 doses, at the
  45-country average rate, goes from about 1.4 lives saved per 1,000 to about 6.
- **Gavi's modelled figure** is about 3.4 per 1,000 over the whole protected period
  (`external-validation.md`). Today's method falls well below it. The corrected one
  goes well above it.
- **Published modelling** seems closer to the corrected figure: about 6 per 1,000 for
  R21 and 5 for RTS,S, for areas with moderate to high transmission. *These two come
  from search summaries. I couldn't open the papers, so check them before quoting.*

Two assumptions may explain why the corrected figure is above Gavi's:

1. **Efficacy against death.** The model applies efficacy against clinical malaria
   to deaths. This matters little while the all-ages rate holds the total down, and a
   lot once it doesn't. Protection against severe malaria may differ.
2. **Delayed immunity.** Children protected early may have somewhat more malaria
   later. The model has no such rebound.

Pulling the other way, countries often start in high-burden areas while the model
uses national averages, and risk is highest at about the ages when protection is
strongest.

**Older children.** The higher rate should stop at age 5. No child in the model is
more than about three years past dose 3 yet, so this barely affects today's
figures. It will matter from about 2028, so it should be built in from the start.

## Recommendation

1. **Get WHO's under-5 malaria deaths by country**, from its child causes-of-death
   estimates. That replaces the approximations above. This session's network settings
   block who.int, so either allow it or download the file by hand. Failing that, use
   the Nigeria split.
2. **Read the evidence on efficacy against severe malaria and death**, and decide
   whether lives saved needs a lower efficacy than cases averted.
3. **Change lives and cases together**, using 35% for cases, with the higher rate
   ending at age 5.
4. **Say so prominently.** The headline would jump more than fourfold with no new
   vaccinations. Explain why on the site, and give the figure under the old method.

In the code, the rates are used in four places in `engine.js`: shipment impact,
country-reported impact, impact over time, and cost-effectiveness. All four should
use one new "rate for vaccinated children" function, so that national burden rates
stay as they are. `data/countries.json` would gain one field per country.

The allocator needs a decision at the same time. It divides all malaria deaths by
one year's births, which gives a rate several times higher than even the corrected
one. A shared under-5 rate would settle that open question as well (Option B in
`allocator-engine-refactor.md`).

## Limits of this analysis

- WMR 2025 shares (2024) are applied to WMR 2026 burden (2025). Search results
  quote WMR 2026 as also giving 75%; I couldn't open it to confirm.
- It assumes under-5s are the same share of people at risk as of the whole
  population.
- It rescales current results and changes nothing else in the model.
