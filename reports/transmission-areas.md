# Children in moderate- and high-transmission areas

2 January 2027. An estimate, for all 45 countries, of the share of under-5s living where Gavi
supports malaria vaccination. It is not used on the site.

Results: `sources/transmission-area-shares.csv`. To reproduce: `scripts/estimate-transmission-share.py`.

## Finding

The figures are usable for 20 high-transmission countries, where the share is 90% or more. For
countries with lower or patchy transmission the maps are unreliable: the answer depends heavily
on the source and the threshold, and can contradict what Gavi actually supports. National sources
give a population-based or whole-country figure for five more, and partial figures for another five.

## Two sources

**WHO, 2022** (`who_2019`). WHO's
[vaccine allocation framework](https://cdn.who.int/media/docs/default-source/immunization/mvip/framework-for-allocation-of-limited-malaria-vaccine-supply.pdf),
Table 2, gives births in moderate- and high-transmission districts for 32 countries. It uses 2019
malaria maps and calls its figures indicative. It leaves out 13 of our countries, including Sudan,
Senegal and The Gambia.

**Our estimate** (`ours_2025`). It applies the same 10% threshold to newer data:

- malaria prevalence in children aged 2–10: Malaria Atlas Project, August 2026 release, for 2025;
- where children aged 0–4 live: WorldPop R2025A, for 2025;
- districts: Malaria Atlas Project boundaries.

A district counts if its average prevalence, weighted by where under-5s live, is at least 10%.

## How far to trust it

- **Against WHO, both for 2019:** within 15 percentage points for 23 of 32 countries. The other
  nine are Angola, Burundi, Chad, Gabon, Guinea-Bissau, Mauritania, Niger, Somalia and Uganda.
  The Atlas has revised its 2019 maps since WHO used them, and the population and district data
  differ too. We haven't separated these causes.
- **90% or more, even with a 12% threshold (20 countries):** Angola, Benin, Burkina Faso, Burundi,
  Cameroon, Central African Republic, Congo-Brazzaville, Côte d'Ivoire, DRC, Equatorial Guinea,
  Gabon, Guinea, Malawi, Mozambique, Niger, Nigeria, Sierra Leone, South Sudan, Togo, Uganda.
- **Depends on the threshold (8 countries):** Chad, Ghana, Guinea-Bissau, Liberia, Madagascar,
  Mali, Tanzania and Zambia move by more than 15 points between 8% and 12%. Tanzania goes from 68%
  to 24%.
- **Too low to use:** Sudan (4%), Ethiopia (3%), Guinea-Bissau (2%), Senegal (0%) and The Gambia
  (0%) come out near zero, yet all are on Gavi's list for support up to 85% of their moderate- and
  high-transmission areas (December 2026 Board, Doc 07). Sudan planned to reach
  [129 localities](https://pmc.ncbi.nlm.nih.gov/articles/PMC13064141/); there are 189 in the
  boundary file. Countries can define these areas with their own data and with case rates as
  well as prevalence. WHO's alternative threshold, 250 cases per 1,000 a year, didn't change
  these results when applied to the Atlas's case rates.

Other limits: the DRC's "districts" are its 26 provinces, so its 100% hides variation (92% of
under-5s live in map squares at or above 10%). Blank map areas count as zero. The range from
changing the threshold is not a full margin of error: the maps' own uncertainty isn't included.

## What the countries themselves say

For the 13 uncertain countries we looked for the areas each one targets. The table is
`sources/transmission-areas-national.csv`, with a source for each. These come from national plans,
Gavi appraisals, research papers and press releases: we found no Gavi decision letter that sets out the
agreed areas, so none is confirmed as Gavi's final scope.

| Country | Country's own figure | Share of | Our map estimate |
|---|---|---|---|
| Ghana | 100% (by 2030) | all districts | 89% |
| Liberia | 100% | all districts | 77% |
| Mali | 84% | population | 98% |
| Guinea-Bissau | 72% | under-5s | 2% |
| Tanzania | about 50% | population | 40% |
| Sudan | about 78% | births | 4% |
| Zambia | about 58% | under-5s | 91% |
| Ethiopia | about 6% | births | 3% |
| Kenya | up to 19% | under-5s | 11% |
| Senegal | about 2% | under-5s | 0% |
| Chad, Madagascar, The Gambia | none found | | 96%, 38%, 0% |

- **Best supported:** Ghana, Liberia, Mali, Guinea-Bissau and Tanzania. Tanzania's figure is its
  moderate- and high-risk areas; it hasn't adopted the vaccine, and would use it only in
  high-risk areas.
- **Zambia:** no list of the 88 vaccine districts is published. But the malaria programme's 2022
  district map is, and matching its colours to district boundaries (99% of the map area agrees) gives
  86 districts with 200 or more cases per 1,000, holding 58% of under-5s. The launch target of
  over 500,000 children implies nearer 70% of births, which the map reaches only if Lusaka, a
  low-transmission district, is counted. Districts are in `sources/zambia-district-strata-2022.csv`.
- **Sudan:** no list found, but WHO gives a target of 1.3 million children, 78% of yearly births.
  Phase one's target (148,000) fits one year of births in its area, so we read 1.3 million the
  same way. The second phase covers 13 more states, 15 in all. A 2021 national plan put only 23
  of 189 localities above 10% prevalence, so Sudan is targeting well beyond that threshold.
- **Ethiopia:** rough. It assumes the 101 districts awaiting Gavi's decision are the same average
  size as the first 58.
- **Weakest:** Senegal, from a press report we couldn't open, and Kenya, which leaves out the coast.
- **Why the maps miss Sudan and Guinea-Bissau:** Guinea-Bissau qualifies on case rates (284 per
  1,000 in 2022) although only 1.6% of under-5s tested positive in its 2023 survey. Sudan may
  be similar, but we haven't confirmed it.
- **What countries plan is not always what WHO's threshold gives.** Ghana plans to cover every
  district, including any below the threshold.

## What would settle it

The official district lists for Sudan, Zambia and Ethiopia (searched for and not found published),
and any figure at all for Chad, Madagascar and The Gambia. The national immunisation or malaria
programmes would have them, as would Gavi.

Data credits: Malaria Atlas Project; WorldPop, University of Southampton (doi:10.5258/SOTON/WP00842).
