# Country-reported tracker: design

**Status:** draft, 18 December 2026. Nothing here is built yet. The rules for
incomplete data (§2) are a starting point, to be revised once the first
workbooks are back and we can see what people actually send.

The country-reported tracker is a second view of the same model. The existing
shipment-based tracker stays as it is. For each surveyed country, observed
figures replace the assumptions the shipment model has to make. Where a
country's figures are missing, the gap is filled in fixed steps, falling back
to the shipment model last, and every figure is labelled with where it came
from. What can be shown publicly depends on each country's answer to "How may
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

Fully complete workbooks will be rare. The approach: for each country, each
quantity and each month, use the most direct figure available. Otherwise step
down a fixed list of fallbacks and record which step was used. Each figure
carries one of five tags:

- **reported**: from the workbook;
- **interpolated**: a blank month between two reported months, estimated from them;
- **derived**: from the country's own ratios;
- **projected**: carried forward past the last reported month;
- **modelled**: from the shipment model.

The tags drive both the display (§3) and a completeness score per country.

| What's missing | Proposed rule |
|---|---|
| Doses received in a month | Use our UNICEF estimate (the grey column) for that month. Tag *modelled*. |
| Doses given left blank for a month or two between months that were filled in (e.g. figures for March and May, but April blank) | Estimate the blank month on a straight line between its neighbours: if March has 10,000 dose-1s and May 14,000, April gets 12,000. Done separately for each dose number. Tag *interpolated*. More than 3 blank months in a row: treat as a reporting break and ask rather than estimate. |
| A whole dose column (often dose 2 or dose 4) | Use the country's own ratio from the doses it did report (e.g. dose 2 between dose 1 and dose 3). Failing that, use the average ratio of the other reporting countries, and failing that, the Average scenario. Tag *derived*. |
| Recent months (figures stop before the current month) | Carry forward the average of the last 3 reported months for up to 6 months. Cap it so doses given never exceed doses received minus discarded. Tag *projected*. After 6 months, switch to the shipment model for that country's later shipments. |
| Doses discarded | Assume zero, as now, and tag it. The stock check (received − given − discarded vs stock reported) flags a likely gap, but is not used to impute losses. |
| Only national totals, no monthly figures (the "contact us" case) | Use the totals for that country's completion ratios and wastage. Take timing from the shipment model. |
| Months before our first row (e.g. Ghana's 2019–2023 pilot) | Include if provided in an extended workbook. These doses are not in the shipment model at all, so the country-reported totals will be higher. Say so in the comparison. |
| Contradictions (dose 3 above dose 1 over the whole period; given + discarded above received) | Don't correct silently. Use the figures as reported, show a data-quality note, and raise them in the clarification questions. |
| No workbook returned | The country stays on the shipment model. |

The rules live in one module: a "fill" step between the importer's output and
the engine. Changing a rule after the first returns means editing that module
only. Decisions to revisit once workbooks are in:

- the 3-month and 6-month windows in the projection rule;
- whether to borrow ratios from other countries at all, or go straight to the
  scenario;
- how many reported months a country needs before its figures replace the
  shipment model rather than sitting beside it;
- whether the "By area" sheets are filled in often enough to use.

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
- **Monthly charts** of doses given by dose number, with interpolated and
  projected stretches drawn differently from reported ones.
- **A completeness badge** for each country, e.g. "82% of dose-months reported,
  figures to Oct 2026". It links to that country's list of fallbacks used.
- **A total for the reporting countries.** Each country's figures are reported
  where available and modelled otherwise, and it's labelled as such. There is
  no mixed all-Africa total: that would blend the two methods in a way readers
  can't see.

The methodology section gets a short addition explaining the fill rules and
the tags.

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
  - the fill step's output for every country.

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
| Publish only as part of totals across several countries | Only inside multi-country totals, with no per-country figures | Everything |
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
3. The fill step (§2): a new script producing one complete monthly series per
   country, with tags. It also produces a per-country fill report, which
   doubles as the list of clarification questions.
4. Engine: `calculateCohortImpact(country, series)` alongside
   `calculateShipmentImpact`, with a regression test on a synthetic series.
5. Publication filter producing `data/country-reported.json` (§4), with a test
   for the "totals only" rule.
6. UI: the data-source switch and the comparison view (§3).
7. Private build, once the hosting choice is made.

Steps 3–5 can be built and tested on synthetic workbooks before real ones
arrive. Steps 6–7 are better left until we know what the data looks like.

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
