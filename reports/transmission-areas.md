# Children in moderate- and high-transmission areas

2 January 2027. An estimate, for all 45 countries, of the share of under-5s living where Gavi
supports malaria vaccination. It is not used on the site.

Results: `sources/transmission-area-shares.csv`. To reproduce: `scripts/estimate-transmission-share.py`.

## Finding

The figures are usable for 20 high-transmission countries, where the share is 90% or more. They
aren't yet usable for countries with lower or patchy transmission, where the answer depends
heavily on the source and the threshold, and can contradict what Gavi actually supports.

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

## What would settle it

The areas each country has agreed with Gavi, from its application or national malaria plan. This
matters most for the low and threshold-sensitive countries above, and for Kenya.

Data credits: Malaria Atlas Project; WorldPop, University of Southampton (doi:10.5258/SOTON/WP00842).
