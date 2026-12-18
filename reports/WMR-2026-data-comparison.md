# World Malaria Report 2025 vs 2026 data comparison

**Prepared:** 18 December 2026. **Applied** to `data/countries.json`, `data/sources.json`, `index.html` and `allocator.html`.
**Source:** WMR 2026 **Annex 3G** (`sources/wmr2026_annex_3g.xlsx`), "Population denominator for case incidence and mortality rate, and estimated malaria cases and deaths, 2000–2025". The tracker now uses the 2025 point estimates. (Annex 3G replaces WMR 2025's Annex 4H; same layout, with a `Long_Format` sheet.)

## Totals (45 countries)

The middle column is WHO's *restated* 2024 figure from the new annex, so the gap between the first two columns is back-revision rather than real change.

| | Tracker before (2024, WMR 2025) | 2024 as restated in WMR 2026 | 2025 (WMR 2026, now used) | Change vs before |
|---|--:|--:|--:|--:|
| Cases per year | 270,787,621 | 267,549,197 | **276,785,327** | +2.2% |
| Deaths per year | 594,117 | 612,807 | **619,462** | +4.3% |
| Population at risk | 1,181,698,605 | 1,181,698,603 | **1,211,552,282** | +2.5% |

## Biggest movers

Changes of more than 25% in cases or deaths. "Restated" means most of the change is WHO revising 2024, not a change between 2024 and 2025.

| Country | Cases before → now | Deaths before → now | Mainly |
|---|--:|--:|---|
| DRC | 35,175,261 → 34,074,197 (-3.1%) | 67,676 → 109,123 (+61.2%) | restated |
| Ethiopia | 12,436,942 → 21,507,098 (+72.9%) | 22,360 → 39,080 (+74.8%) | real change |
| Côte d'Ivoire | 8,556,747 → 8,784,582 (+2.7%) | 10,817 → 7,913 (-26.8%) | restated |
| Niger | 8,248,768 → 8,518,948 (+3.3%) | 35,478 → 26,305 (-25.9%) | restated |
| Burkina Faso | 8,324,231 → 8,510,095 (+2.2%) | 16,184 → 11,678 (-27.8%) | restated |
| Madagascar | 8,165,311 → 3,838,500 (-53.0%) | 20,903 → 9,826 (-53.0%) | real change |
| Rwanda | 1,099,728 → 1,509,453 (+37.3%) | 3,410 → 3,862 (+13.3%) | real change |
| Liberia | 967,319 → 996,421 (+3.0%) | 3,563 → 4,561 (+28.0%) | restated |
| Gabon | 474,789 → 505,910 (+6.6%) | 439 → 127 (-71.1%) | restated |
| Zimbabwe | 148,833 → 481,873 (+223.8%) | 381 → 1,233 (+223.6%) | real change |
| Equatorial Guinea | 430,983 → 445,686 (+3.4%) | 769 → 206 (-73.2%) | restated |
| Senegal | 680,515 → 293,979 (-56.8%) | 1,742 → 752 (-56.8%) | real change |
| Mauritania | 359,550 → 234,338 (-34.8%) | 920 → 599 (-34.9%) | real change |
| Eritrea | 362,132 → 188,048 (-48.1%) | 786 → 407 (-48.2%) | restated |
| Namibia | 17,315 → 132,419 (+664.8%) | 32 → 92 (+187.5%) | real change |
| The Gambia | 208,225 → 111,929 (-46.2%) | 643 → 286 (-55.5%) | real change |
| Djibouti | 39,523 → 16,423 (-58.4%) | 72 → 30 (-58.3%) | real change |
| São Tomé and Príncipe | 7,087 → 4,656 (-34.3%) | 1 → 0 (-100.0%) | real change |
| Botswana | 335 → 3,326 (+892.8%) | 1 → 13 (+1200.0%) | real change |
| Eswatini | 193 → 244 (+26.4%) | 0 → 2 (n/a) | real change |

Large real changes in small-burden countries (Botswana, Namibia, Zimbabwe up; Madagascar, Senegal, The Gambia, Djibouti down) barely move the tracker's totals. The ones that matter most for the model:

- **DRC deaths, 67,676 → 109,123 (+61%), almost all restatement** (WHO's 2024 figure is now 108,352). This is the largest single effect on lives saved.
- **Ethiopia, cases +73% and deaths +75%**, a real 2024→2025 rise (13.4M → 21.5M cases).
- **Burkina Faso, Côte d'Ivoire and Niger deaths down 25–30%**, all restatements.

## Zero-deaths edge case

The country with no estimated deaths has moved again: **São Tomé and Príncipe** now has 0 (its cost to save a life is undefined) and **Eswatini** has 2. The two notes in `data/sources.json` (AR35, AR17) are swapped to match.

## Effect on model outputs (regression snapshot)

| Average scenario | Before | After |
|---|--:|--:|
| All Africa, cases averted | 1,283,505 | 1,256,426 |
| All Africa, lives saved | 2,624 | 2,708 |
| DRC, lives saved | 472 | 738 |
| Nigeria, lives saved | 242 | 231 |
| Mozambique, lives saved | 166 | 146 |

DRC's restated deaths add 266 lives saved; falls elsewhere (Nigeria −11, Mozambique −20 and others) bring the net rise to 84. Cases averted fall about 2%; DRC alone accounts for about 15,000 of the 27,000 fall.
