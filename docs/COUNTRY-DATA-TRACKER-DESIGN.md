# Country-reported tracker: design

**Status:** draft, 18 December 2026. Steps 3–5 of the build plan (§5) were
built on synthetic data on 20 December 2026; the display isn't built yet. The rules for
incomplete data (§2) are a starting point, to be revised once the first
workbooks are back and we can see what people actually send.

The country-reported tracker is a second view of the same model. The existing
shipment-based tracker stays as it is. For each surveyed country, observed
figures replace the assumptions the shipment model has to make. Only what
countries report is used: a figure left blank stays unknown and is never
estimated, so totals and impact from incomplete returns are minimums. What can be shown publicly depends on each country's answer to "How may
we publish this data?", so the build has a public output and a private one.

## 1. What changes in the model

The shipment model works from doses shipped. It assumes a rollout over 6 or 12
months, a completion scenario (Optimistic, Average or Pessimistic, the same
for every country), reuse of doses freed up by drop-outs, and zero wastage.
Country data replaces each of these:

| Quantity | Shipment model | Country-reported |
|---|---|---|
| Doses arriving | UNICEF reports; planned shipments count in their planned month | Doses received at the national store, by month |
| When doses are given | Spread evenly over the rollout period | Doses given each month, by dose number |
| Completion (dose 2, 3, 4) | One of three scenarios, all countries alike | The country's own monthly dose 1–4 counts |
| Reuse of drop-outs' doses | The cascade model | Not needed: doses given are counted directly |
| Wastage | Assumed zero | Doses discarded, by reason |
| Unused stock | Not modelled | Stock reported (Context question 6) |
| Coverage | Doses compared with all children in malaria areas | Dose 1 compared with eligible children in vaccinating areas (Context question 5) |

**The impact calculation gets simpler.** In the current model, a child is
protected from dose 3, with the efficacy curves depending on whether they also
get dose 4. With monthly dose counts, children reaching dose 3 in month *m* form
a cohort, and their protection follows the existing efficacy curves from *m*
onwards. To split each dose-3 cohort into 3-dose and 4-dose children, use dose-4
counts about 12 months later (the dose 3 to dose 4 gap in `config.json`), with
the ratio taken over several months to smooth out timing noise. Cases and
deaths averted then use the same national burden rates (WMR 2026) and
efficacy curves (`getEfficacy`) as now. The engine gets a new function taking a
monthly series rather than a shipment; everything downstream is unchanged.

## 2. Incomplete data

Fully complete workbooks will be rare. The rule: **use only what was reported,
and never fill a blank with an estimate.** A blank month can mean no doses were
given (seasonal schedules, stock-outs) or that nothing was recorded. The
workbook tells respondents that blank means unknown, and we don't know which.
Unreported doses add nothing, so every total, completion rate and impact
figure from an incomplete return is a minimum and is labelled as one ("at
least"). That fits the tracker's conservative approach elsewhere. Every blank
also becomes a clarification question, so the best fix is the country's own
answer.

| What's missing | How it's handled |
|---|---|
| Doses given, for some months | Shown as not reported, as gaps in charts and tables. They add nothing to totals or impact, which are labelled as minimums with the number of months missing. |
| A whole dose column | Dose 1 or 2 missing doesn't affect impact (protection starts at dose 3), but completion rates using that dose aren't shown. Dose 3 missing: no country-reported impact figure for that country, only its other reported figures. Dose 4 missing: every child counted at dose 3 is treated as a 3-dose child (the less protective curve), which gives a minimum. |
| Months after the last reported month | Figures are shown up to that month ("figures to Oct 2026"). Children already vaccinated stay protected after it, following the efficacy curves, but doses given later aren't counted until reported. |
| Doses received, for some months | Shown as not reported. The comparison shows our UNICEF estimate beside it, but never substitutes it. |
| Doses discarded | Not reported, which is not the same as zero. Wastage is shown only where reported. |
| Only national totals, no monthly figures (the "contact us" case) | The totals appear in the comparison (doses given, completion, wastage). No country-reported impact figure, because impact depends on when doses were given. |
| Months before our first row (e.g. Ghana's 2019–2023 pilot) | Included if provided in an extended workbook. These doses aren't in the shipment model, so compare our estimate with `receivedWhereEstimated` in the series (receipts in months we have an estimate for), not with all receipts, and say so. |
| Contradictions (dose 3 above dose 1 over the whole period; given + discarded above received) | Used as reported, with a data-quality note, and raised in the clarification questions. Never corrected silently. |
| No workbook returned | Not in the country-reported view. The country stays in the shipment view as now. |

The step that turns the importer's output into the series the engine and
display use does no estimation. It marks each figure reported or not
reported, and lists what's missing. Once workbooks are in, decide whether
the "By area" sheets are filled in often enough to use.

## 3. On the public site

**A data-source switch, not a new site.** `index.html` gets a control at the top:
*Shipment-based estimates (45 countries)* | *Country-reported data (N countries)*.
The shipment view is unchanged and stays the default. The country-reported view
shows the following, for countries that may be published:

- **Per-country comparison**, the centrepiece: for each country, the shipment
  model's figures next to the reported ones for:
  - doses received;
  - doses given (by dose);
  - completion rates;
  - wastage;
  - stock;
  - cases averted and lives saved.

  The differences are the main finding, and they also test the shipment model
  for the 33 countries we don't survey.
- **Monthly charts** of doses given by dose number, with unreported months
  shown as gaps, not zeros.
- **A completeness badge** for each country, e.g. "82% of dose-months reported,
  figures to Oct 2026". It links to the list of months and figures not
  reported.
- **A total for the reporting countries**, summing reported figures only and
  labelled as a minimum where any are missing. There is no mixed all-Africa
  total: it would blend reported figures with shipment-model estimates in a
  way readers can't see.

The methodology section gets a short addition explaining that blanks are
never estimated, and why the figures are minimums.

## 4. Publication levels and privacy

**The repo is public and GitHub Pages serves the site from it, so anything
committed here is public.** Returned workbooks and the importer's full output
must never be committed here: they hold respondents' names and emails, and
figures not cleared for publication. `.gitignore` now excludes
`country-data/returned/` and `data/country-reports/` as a safeguard.

The split (decided 18 December 2026):

- **A private Google Drive folder** holds:
  - the returned workbooks, unchanged;
  - the importer's full JSON;
  - the series built from each country's reported figures.

  The scripts stay in this repo. To process a return, download it into
  `country-data/returned/` and run the scripts locally. Their output lands in
  `data/country-reports/`, and both folders are git-ignored. Then upload the
  output back to the Drive folder. Drive is the record; local copies are
  working files.
- **Public output:** one file, `data/country-reported.json`, generated from the
  private data and committed here. It holds only figures cleared for
  publication, with personal details (the About sheet's name, job title and
  email) removed for every country.

How each publication answer maps:

| Answer in the workbook | Public site | Private page |
|---|---|---|
| Publish, credited to the national programme | Full per-country figures, credited | Everything |
| Publish only as part of totals across several countries | Only inside multi-country totals, with no per-country figures. The country is named among those in the total. | Everything |
| Do not publish | Nothing | Everything |
| Blank or unclear | Nothing until confirmed | Everything |

**One trap with "totals only".** Suppose the public site shows per-country
figures for credited countries and a total that also includes one "totals only"
country. Subtracting the credited countries from the total reveals that
country's figures. Rule: a public total that includes any "totals only"
countries must include at least 2 of them, or it isn't shown. (The shipment
model's own per-country figures for these countries stay public, as now: they
come from UNICEF.)

**The private page.** The site is static, so access control has to come from
the hosting. Options, each to check before choosing:

- **Cloudflare Pages behind Cloudflare Access.** A separate deployment of the
  same code with the full data, where viewers log in with an approved email
  address. Free for small teams under Cloudflare's current terms.
- **A password-encrypted page** (e.g. StatiCrypt) published on the public site.
  The data is encrypted in the page and anyone with the shared password can
  view it. Simplest, but a shared password is weaker protection, and the
  encrypted data is public.
- **No hosted page.** Ollie runs the private build locally and shares exports
  (a PDF or spreadsheet) with Zach and 1Day Africa. The fallback if few
  countries need privacy.

GitHub Pages from a private repo doesn't solve this: the site it serves is
still public unless the account is on GitHub Enterprise.

Recommendation: decide after the first few returns. If most countries choose
"credited", the private page may only need to show a handful of extra figures,
and the no-hosted-page option may be enough.

## 5. Build plan (once data exists)

1. Private Drive folder set up; returned workbooks go there.
2. `import_returned.py` runs on local copies in the git-ignored folders, and its
   output is uploaded back to Drive.
3. A script turning the importer's output into one monthly series per
   country, each figure marked reported or not reported (§2), plus a list of
   what's missing. That list doubles as the clarification questions.
4. Engine: `calculateCohortImpact(country, series)` alongside
   `calculateShipmentImpact`, with a regression test on a synthetic series.
5. Publication filter producing `data/country-reported.json` (§4), with a test
   for the "totals only" rule.
6. UI: the data-source switch and the comparison view (§3).
7. Private build, once the hosting choice is made.

Steps 3–5 can be built and tested on synthetic workbooks before real ones
arrive. Steps 6–7 are better left until we know what the data looks like.

**Built (20 December 2026):** step 3 is `country-data/build_series.py`, step 4
is `calculateCohortImpact` in `engine.js` (tests: `scripts/cohort-test.js`),
and step 5 is `country-data/publish.js`. `country-data/test_pipeline.py` runs
all three on synthetic returns. Choices made while building, to revisit once
real returns are in:

- A dose-3 cohort's protection starts in the middle of its month.
- Each cohort's dose-4 share pools reported pairs over ±2 months (dose 3 in
  month *j*, dose 4 in *j* + 12). A cohort whose dose 4 isn't due yet, or
  wasn't reported, counts as 3-dose children.
- Completion rates compare dose *k* given up to the last reported month with
  dose 1 given up to the scheduled gap before it (2 months for dose 3, 14 for
  dose 4). They're left out wherever a figure they use is blank, since a
  ratio of two minimums could be too high or too low.
- **Decided (20 Dec 2026):** the public total names the countries it
  includes, "totals only" ones among them, but never shows their individual
  figures. The covering emails say so.
- Free text (notes, context answers, data sources) is never published: it
  could hold names, and it hasn't been cleared.
- The multi-country total's impact is computed as of the publish date, so
  it's regenerated whenever the file is.

## Open questions

- Do we want a country-reported view at all for a country that chooses
  "credited" but returns only partial data? Or is there a minimum, e.g. at
  least 6 months of dose 1 and dose 3?
- Should the switch also appear on `allocator.html`? Its cost-effectiveness
  figures would change with observed completion and wastage.
- Context questions 2 and 5 (vaccinating areas and their eligible population)
  would let us use area-level malaria burden rather than the national average.
  The national average probably understates impact where the vaccine is
  targeted at high-burden areas. That needs an area-level burden source
  (e.g. the Malaria Atlas Project), so it's a later step, not part of the
  first version.
