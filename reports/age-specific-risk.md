# Should the tracker use children's own malaria risk?

**Prepared:** 23 December 2026; updated 1 January 2027. **Status:** on this branch,
under-5 risk is the model's only method. To be merged once Zach (1Day Africa) has been told.
Below, "now" and "all-ages" mean using the average risk for all ages, as the site did before this
change. Every figure uses the corrected efficacy curve (`efficacy-curve.md`), so "now" is about 5%
below what the site showed.
Totals here predate a rounding fix made the same day, which raises them by less than 0.1%.

## Summary

- The tracker has given each vaccinated child the average malaria risk of a
  person of any age. Under-5s are about 15% of the population but 75% of malaria deaths
  in the WHO African Region, so this understates lives saved.
- Using under-5s' own risk raises **lives saved to date from about 4,600 to about
  21,000** (Average scenario). Assuming the vaccine protects less well against death
  than against illness gives about 15,800.
- **Cases averted** go from about 2.2 million to about 4.8 million, less certainly (3.5
  to 6.3 million).
- **Recommendation:** make under-5 risk the only method, once the people who quote the
  current figures have been told.

## The correction

Impact = children protected × efficacy × the country's malaria rate × time. The rate
is now all cases or deaths divided by everyone at risk. For each country it would
become:

> under-5 rate = all-ages rate × (under-5s' share of deaths ÷ under-5s' share of the population)

If under-5s have 75% of deaths and are 15% of the population, their rate is five times
the average. The population share is known for each country (UN figures, 2023).

## Lives saved

To 30 December 2026, all shipments:

| Under-5 share of deaths | Optimistic | Average | Pessimistic | Average, vs now |
|---|--:|--:|--:|--:|
| **Now (all-ages rate)** | 6,008 | 4,580 | 4,041 | |
| **By country (the new method)** | 27,529 | 21,020 | 18,486 | ×4.6 |
| By country, with cautious efficacy (×0.75) | 20,646 | 15,765 | 13,864 | ×3.4 |
| Same, and no 3-dose protection after 18 months | 20,503 | 15,576 | 13,423 | ×3.4 |
| Flat 75% (WMR 2026, regional figure) | 28,424 | 21,674 | 19,097 | ×4.7 |

**Where the shares come from** (`sources/under5-risk-shares.csv`):

- **26 countries: WHO.** Under-5 malaria deaths (Global Health Observatory) divided by
  all-age deaths (World Malaria Report annex). Both are for 2024 where WHO builds the
  all-age figure from the under-5 one, and 2023 elsewhere (see below).
- **14 countries, including DRC and Ethiopia: derived.** WHO doesn't publish their under-5
  figure, so it is worked out from the method in WMR 2026, Annex 1.
- **Burkina Faso: the remainder** of WHO's global total. WHO adjusts its figures separately,
  so the method can't reproduce them.
- **Namibia, Botswana, Eswatini, and São Tomé and Príncipe: WHO's formula** for countries
  where it estimates deaths from cases: share = 0.2239 + 0.823*m* − 0.2288*m*², where *m* is
  malaria deaths per 1,000 people at risk. It gives 22–25%. WHO doesn't itself use it for
  these four.

**Why 2023 for some countries.** In South Africa and Zimbabwe, WHO's 2024 under-5 deaths are
above its all-age deaths (14 against 10, and 531 against 381). All-age deaths fell sharply
that year, but the under-5 estimates kept 2023's malaria share of child deaths. The same
pattern shows up in nearly all countries whose all-age deaths come from cases or registered deaths.
In 2023 the shares are 22% and 32%, in line with earlier years. That WHO carried the share
forward is an inference from the data.

**Namibia** is different: its under-5 figure (43, range 19 to 67) is a model's estimate, while its
all-age figure (32) is a count of registered deaths. The estimate doesn't follow the count
in any year, so dividing one by the other means nothing.

The derived figures, before Burkina Faso, add up to about 161,000 of the 169,000 deaths
WHO's global total leaves for these countries.

| Country | Under-5 share | Basis | Now | By country | Flat 75% |
|---|--:|---|--:|--:|--:|
| DRC | 95% | derived | 1,270 | 6,610 | 5,230 |
| Nigeria | 92% | WHO | 366 | 2,278 | 1,864 |
| Mozambique | 63% | WHO | 318 | 1,193 | 1,416 |
| Niger | 91% | WHO | 298 | 1,520 | 1,253 |
| Burkina Faso | 68% | remainder | 252 | 1,170 | 1,298 |
| Sierra Leone | 93% | WHO | 244 | 1,649 | 1,329 |
| South Sudan | 52% | WHO | 252 | 1,023 | 1,465 |
| Uganda | 65% | WHO | 238 | 946 | 1,095 |
| Ghana | 13% | WHO | 202 | 209 | 1,210 |
| Malawi | 40% | WHO | 117 | 323 | 603 |

### How sure is the DRC's share?

DRC is a third of the total and its 95% is derived, so it was checked on 26 December 2026.

- **WHO's own totals set a floor of 54%.** WHO's global under-5 total leaves 168,669 deaths
  for the 17 countries it doesn't publish. The other 16 have 109,710 malaria deaths at *all*
  ages. Even if every one of those were under 5, the DRC would have 58,959.
- **The method works in most countries, but not all.** In the 17 countries where WHO
  publishes a share and uses this method, 10 come out within 2 percentage points
  (Nigeria 91.5% against 91.6%, Niger 91.5% against 91.0%). It is too high in Mali (90%
  against 57%), Gabon, Guinea, South Sudan, Uganda and Liberia, and far too low in
  Sierra Leone (20% against 93%). WHO adjusts some countries separately, and hasn't said
  whether the DRC is one.
- **Deaths reported by health services point lower.** In 2025, 68.3% of those in Central Africa were
  under 5 (WMR 2026, Annex 2). But reported deaths miss those outside clinics, and run below WHO's estimates
  elsewhere too: 65.3% in West Africa, where WHO's own figure for Nigeria is 92%.
- **Effect on the result** (Average scenario, 30 December 2026):

| DRC under-5 share | Lives saved, DRC | Lives saved, all countries |
|---|--:|--:|
| 95% (used) | 6,610 | 21,020 |
| 75% (regional average) | 5,230 | 19,639 |
| 54% (the floor) | 3,765 | 18,175 |

So 95% may be too high, but the overall finding doesn't depend on it: even at the floor,
lives saved are about four times the all-ages figure of 4,580.

## Why is Ghana's share so low?

WHO estimates that Ghana had 10,557 malaria deaths in 2024, of which 1,367 (13%) were
under 5. In Nigeria it is 92%. The odd part is the 10,557, not the 1,367.

| Ghana, WHO estimates | 2000 | 2006 | 2015 | 2024 |
|---|--:|--:|--:|--:|
| Under-5 deaths | 10,725 | 7,370 | 3,268 | 1,367 |
| Deaths at 5 and over (total less under-5s) | 5,196 | 6,087 | 7,668 | 9,190 |
| Total | 15,921 | 13,457 | 10,936 | 10,557 |
| Under-5 share | 67% | 55% | 30% | 13% |

- **Under-5 deaths** are estimated each year from data on what children die of. They fell 87%.
- **Deaths at older ages** aren't estimated each year. WHO works out a rate from the
  under-5 rate in 2006, then keeps it the same per person at risk in later years. So they grow
  with the population, however much malaria falls.

Holding that rate fixed reproduces WHO's 2024 under-5 figure exactly in Ghana, Zambia and
Malawi, and to within one death in Kenya. WMR 2026 describes the method, though its wording is
unclear and the formula appears to be labelled the wrong way round, so this is my reading
backed by that test.

**What it means for the tracker:**

- The new method in effect uses under-5 deaths per under-5, so the fixed rate at older ages
  drops out. Ghana's new figure is sounder than its old one.
- Ghana's lives saved barely change (202 to 209) because two things cancel out: young
  children's higher risk, and an all-ages total that is probably too high.
- **A flat 75% would be wrong for Ghana.** It implies about 7,900 under-5 deaths a year,
  nearly six times WHO's estimate. The same goes for Kenya, Zambia and Tanzania. This is the main
  reason to use shares by country.
- WHO's under-5 figure is itself uncertain (938 to 1,797).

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
own average for four RTS,S doses over four years (34%). So I'd keep one efficacy figure
for both, and say on the site that lives saved assumes it. The two "cautious" rows show
the effect if the trial is the better guide. The 0.75 is a round, deliberately low
figure, not an estimate.

## Cases averted

WHO doesn't publish an under-5 share of *estimated* cases. The nearest is their share of
cases *reported* by health services in 2025, by country group (WMR 2026, Annex 2):

| Group | Under-5 share of cases |
|---|--:|
| West Africa | 33.1% |
| Central Africa | 43.4% |
| East and Southern Africa, high transmission; and Sudan | 29.8% |
| Low transmission (Botswana, Comoros, Eritrea, Eswatini, Namibia, South Africa); and Somalia and Djibouti | 10.9% |

WHO puts Sudan, Somalia and Djibouti in its Eastern Mediterranean Region, where the figure (18.5%)
also covers Pakistan and others, and over half of reported infections are *P. vivax*. So each goes
with the African group closest to its incidence: Sudan has 97 cases per 1,000 at risk
(Kenya 75), Somalia 51 (Eritrea 52) and Djibouti 19 (low-transmission average 24).

Sick young children may be more likely to be brought to a clinic, so these shares could be
too high.

| Under-5 share of cases | Average scenario | vs now |
|---|--:|--:|
| **Now (all-ages rate)** | 2.2 million | |
| **By country group (the new method)** | 4.8 million | ×2.2 |
| 25% everywhere | 3.5 million | ×1.6 |
| 45% everywhere | 6.3 million | ×2.9 |

**Why not work it out from deaths?** That needs to know how much deadlier a case is in under-5s,
which varies by country. Assuming one ratio everywhere gives 45% in West Africa and 11% in East
and Southern Africa, against 33% and 30% reported.

**Lives and cases should change together.** Changing only lives would imply about 1
death per 100 cases averted, against 1 in 450 across all ages. With both changed it's
about 1 in 225, which is plausible for young children.

## Would the new figures be believable?

Yes. Lives saved per 1,000 fully vaccinated children, over about four years of
protection at the 45-country average rate:

| | Now | Corrected | Published models |
|---|--:|--:|---|
| RTS,S | 0.7 | 3.2 | 4.8, range 1.9 to 8.6 ([Lancet 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4723722/)) |
| R21 | 0.9 | 4.3 | About 6 (*from a search summary; paper not opened*) |

Gavi's figure, which isn't split by vaccine, is about 3.4 (`external-validation.md`).
The all-ages method falls below all of these. The corrected one is close to Gavi's figure and
somewhat below the published models' central figures. The published
models cover areas with moderate to high transmission over longer periods, so the match
is a check on scale, not proof.

## What the model does

- **Vaccinated children carry under-5s' own risk** in every view: lives, cases, and cost per
  life or case. There is no option to use the all-ages average.
- **The higher rate ends at age 5**, when a lower over-5 rate takes over. Children are
  assumed to get dose 1 at 12 months and dose 3 at 14 months. WHO recommends starting from
  5 months, so this allows for delays and catch-up. It is an assumption, not an estimate; the
  countries' own schedules could replace it. No child in the model has reached 5 yet, so it doesn't
  affect today's figures. By the end of 2031, counting only shipments already listed, lives saved
  would be about 79,000, against 80,000 with dose 1 at 5 months.
- **Not changed:** national burden figures, and the number of children vaccinated. The retired
  allocator (`drafts/allocator.html`) divides all malaria deaths by one year's births, which gives
  a rate 5 to 7 times higher than even the new one. If it is revived, it should use this rate
  (Option B in `allocator-engine-refactor.md`).

The cost of saving a life in the Needs view falls too: from about $54,500 to $12,000 across
Africa (R21, ages 5–36 months).

`scripts/age-risk-estimate.js` reproduces the comparisons above.

## Before merging

**Tell anyone quoting the current figures**, including 1Day Africa: the headline will rise
with no new vaccinations behind it.

## Limits of this analysis

- WHO's under-5 shares for 2024 are applied to burden for 2025.
- The shares of cases are averages for groups of countries. In a country like Ghana, where
  children's deaths have fallen fast, cases averted may be overstated relative to lives saved.
- It assumes under-5s are the same share of people at risk as of the whole population.
- Young children's risk varies by age, and countries often start in high-burden areas.
  Neither is modelled; including them would probably raise lives saved.
- The model has no rebound (more malaria later among children protected early), which
  works the other way.
