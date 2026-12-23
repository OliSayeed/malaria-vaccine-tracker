# Should the tracker use children's own malaria risk?

**Prepared:** 23 December 2026. **Status:** for decision; nothing on the site has
changed. **Reproduce with:** `scripts/age-risk-estimate.js`.

## Summary

- The tracker gives each vaccinated child the average malaria risk of a person of
  any age. Under-5s are about 15% of the population but 75% of malaria deaths in the
  WHO African Region, so this understates lives saved.
- Using WHO's own estimates of under-5 deaths would raise **lives saved to date from
  about 4,900 to about 21,600** (Average scenario). Assuming the vaccine protects less
  well against death than against illness gives about 16,000.
- **Cases averted** would go from about 2.3 million to about 5.1 million, less
  certainly (3.7 to 6.6 million).
- **Recommendation:** make the change, for lives and cases together.

## The correction

Impact = children protected × efficacy × the country's malaria rate × time. The rate
is now all cases or deaths divided by everyone at risk. For each country it would
become:

> under-5 rate = all-ages rate × (under-5s' share of deaths ÷ under-5s' share of the population)

If under-5s have 75% of deaths and are 15% of the population, their rate is five times
the average. The population share is known for each country (UN figures, 2023).

## Lives saved

To 23 December 2026, all shipments:

| Under-5 share of deaths | Optimistic | Average | Pessimistic | Average, vs now |
|---|--:|--:|--:|--:|
| **Now (all-ages rate)** | 6,459 | 4,933 | 4,591 | |
| Flat 75% (WMR 2026, regional figure) | 30,406 | 23,247 | 21,595 | ×4.7 |
| **WHO estimates by country** | 28,240 | 21,607 | 20,048 | ×4.4 |
| Same, with cautious efficacy (×0.75) | 21,180 | 16,205 | 15,036 | ×3.3 |
| Same, and no 3-dose protection after 18 months | 20,845 | 15,769 | 14,000 | ×3.2 |

**WHO estimates by country** are under-5 malaria deaths for 2024 from the Global Health
Observatory (`sources/who-under5-malaria-deaths.csv`), divided by all-age deaths for
2024 from the World Malaria Report (WMR) annex. WHO publishes nothing for 17 of our 45
countries, including DRC and Ethiopia. They get the share they must have between them
for WHO's global total to add up: 77%.

| Country | WHO under-5 share | Now | Flat 75% | WHO by country |
|---|--:|--:|--:|--:|
| DRC (not published) | 77% | 1,496 | 6,158 | 6,351 |
| Nigeria | 92% | 376 | 1,917 | 2,342 |
| Niger | 91% | 322 | 1,352 | 1,641 |
| Mozambique | 63% | 320 | 1,424 | 1,200 |
| Burkina Faso (not published) | 77% | 264 | 1,359 | 1,402 |
| Sierra Leone | 93% | 262 | 1,429 | 1,774 |
| South Sudan | 52% | 261 | 1,513 | 1,057 |
| Uganda | 65% | 237 | 1,091 | 942 |
| Ghana | 13% | 215 | 1,290 | 223 |
| Malawi | 40% | 125 | 641 | 344 |

**The total is solid; some countries aren't.** Ghana's share (13%), like Kenya's (17%),
is implausibly low. WHO builds its under-5 and all-age figures in different ways, and
they don't always fit together. Ghana's lives saved would hardly change, while its
neighbours' would rise about fivefold.

## Does the vaccine protect as well against death?

The model applies efficacy against clinical malaria to deaths. The evidence on severe
malaria, the best stand-in, points both ways. It is all for RTS,S; I found nothing on
R21.

- **Trial** ([phase 3, Lancet 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC5626001/),
  ages 5–17 months, about four years). With four doses, efficacy was 36% against
  clinical malaria and 32% against severe malaria (95% CI 14–47%). With three doses it
  was 28% and 1% (−23 to 21%): early protection was cancelled out by more severe
  malaria later.
- **Pilot programme** in Ghana, Kenya and Malawi
  ([WHO](https://www.who.int/news-room/questions-and-answers/item/q-a-on-rts-s-malaria-vaccine)).
  Four doses gave 54% protection against severe malaria, and three-dose protection
  lasted beyond the age when dose 4 was due. Deaths from all causes except injury fell
  13% among eligible children, though
  [only 71% had three doses and 40% had four](https://www.gavi.org/vaccineswork/major-study-confirms-impact-malaria-vaccine-saving-lives-and-reducing).

The pilot is more recent and shows real-world use, and 54% is no lower than the model's
own average for four RTS,S doses over four years (48%). So I'd keep one efficacy figure
for both, and say on the site that lives saved assumes it. The two "cautious" rows show
the effect if the trial is the better guide. The 0.75 is a round, deliberately low
figure, not an estimate.

## Cases averted

WHO doesn't publish an under-5 share of *estimated* cases. The nearest is their share of
cases *reported* by health services in 2025 (WMR 2026): 33% in West Africa, 43% in
Central Africa and 30% in East and Southern Africa, or 35% overall. Sick young children
may be more likely to be brought to a clinic, so that could overstate it.

| Under-5 share of cases | Average scenario | vs now |
|---|--:|--:|
| **Now (all-ages rate)** | 2.3 million | |
| 25% | 3.7 million | ×1.6 |
| **35%** | 5.1 million | ×2.2 |
| 45% | 6.6 million | ×2.9 |

**Lives and cases should change together.** Changing only lives would imply about 1
death per 100 cases averted, against 1 in 450 across all ages. With both changed it's
about 1 in 240, which is plausible for young children.

## Would the new figures be believable?

Yes. Lives saved per 1,000 fully vaccinated children, over about four years of
protection at the 45-country average rate:

| | Now | Corrected | Published models |
|---|--:|--:|---|
| RTS,S | 1.0 | 4.5 | 4.8, range 1.9 to 8.6 ([Lancet 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4723722/)) |
| R21 | 1.4 | 6 | About 6 (*from a search summary; paper not opened*) |

Gavi's figure, which isn't split by vaccine, is about 3.4 (`external-validation.md`).
Today's method falls below all of these. The corrected one is in line with the published
models and above Gavi's, so it could no longer be called conservative. The published
models cover areas with moderate to high transmission over longer periods, so the match
is a check on scale, not proof.

## Recommendation

1. **Change lives and cases together.** Use WHO's estimates by country for deaths and
   35% for cases.
2. **Decide what to do about Ghana, Kenya and similar cases.** I'd use WHO's figures as
   they are, for consistency, and add a note. The alternative is a flat 75% everywhere,
   which gives a similar total and steadier country figures, but ignores real
   differences.
3. **End the higher rate at age 5.** No child in the model is more than about three
   years past dose 3, so this barely matters yet. It will from about 2028.
4. **Explain it prominently.** The headline would rise more than fourfold with no new
   vaccinations. Say why on the site, and give the figure under the old method.

In the code, the rates are used in four places in `engine.js`: shipment impact, current
yearly impact, country-reported impact, and cost-effectiveness. All four should use one
new "rate for vaccinated children" function, so that national burden rates stay as they
are. `data/countries.json` would gain one field per country. Cost per life saved would
fall by the same factor as lives saved rises.

The allocator needs a decision at the same time. It divides all malaria deaths by one
year's births, which gives a rate 5 to 7 times higher than even the corrected one. A
shared under-5 rate would settle that open question too (Option B in
`allocator-engine-refactor.md`).

## Limits of this analysis

- WHO's under-5 shares for 2024 are applied to burden for 2025.
- It assumes under-5s are the same share of people at risk as of the whole population.
- Young children's risk varies by age, and countries often start in high-burden areas.
  Neither is modelled; both probably mean lives saved is still somewhat understated.
- The model has no rebound (more malaria later among children protected early), which
  works the other way.
