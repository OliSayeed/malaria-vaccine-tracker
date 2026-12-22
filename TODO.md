# To do

## Country data collection (Zach's proposal)

### Background

Zach (1Day Africa) has given Ollie a contract, starting December 2026, to
collect malaria vaccine data directly from national immunisation (EPI)
programmes, in place of relying only on UNICEF shipment reports. Contacts in
12 countries (Nigeria, DRC, Uganda, Burkina Faso, Ghana, Sierra Leone, Zambia,
Ethiopia, Mozambique, Angola, Côte d'Ivoire, Mali) are each asked to fill in a
fixed workbook:

- doses received at the national store, by month;
- doses given by dose number (1–4), by month;
- doses discarded, by reason;
- short context questions (schedule, areas covered, eligible population,
  current stock);
- how the data may be published.

Each workbook arrives pre-filled with our UNICEF-based estimate of doses
received. Respondents get two weeks once someone has been identified to fill
it in, and a flat $600 for a complete workbook. Collection should finish by
February 2027. Ghana's went out first, as a Google Sheet, on 15 December 2026.

The aim is a second, country-reported view on the same site, alongside the
existing shipment-based tracker, which stays as it is. Its centrepiece is a
country-by-country comparison of shipment-based estimates with reported
figures. Ollie processes returned workbooks by hand. Respondents never touch
the site.

Where things are:

- workbook builder, translations and importer: `country-data/` (see its
  README);
- design for the country-reported view: `docs/COUNTRY-DATA-TRACKER-DESIGN.md`;
- shipment checks against every UNICEF report:
  `reports/shipments-reconciliation-all-reports.md`.

Rules that came out of the work so far:

- **Never estimate a blank.** Use only reported figures, so incomplete returns
  give minimums. Never interpolate, borrow other countries' ratios or carry
  figures forward.
- **Shipments.** Every line in a UNICEF report counts, including planned ones,
  and a planned shipment counts as arriving in its planned month. The latest
  report wins.
- **Privacy.** Returned workbooks and the importer's output never go in this
  public repo. They live in a private Google Drive folder.
- **Shared sheets.** Don't edit the shared Ghana sheet, or any sheet already
  sent to a country.

### Status

Done: Ghana workbook shared (Google Sheet, 15 Dec 2026); payment agreed at
$600 per complete workbook; every country's shipments checked against all
seven UNICEF reports (`reports/shipments-reconciliation-all-reports.md`);
import-and-check script written (`country-data/import_returned.py`); French
and Portuguese drafts built (`country-data/strings.py`). Private Drive folder
"Malaria vaccine survey returns (private)" set up for returns, shared with Zach
(edit access) only; see `docs/COUNTRY-DATA-TRACKER-DESIGN.md` §4.

Decided: a flat $600 for a complete workbook, with no bonus for the optional
By area sheet. Payment is in the covering email, not the workbook. Angola gets the
standard workbook with no shipment rows, and its email explains why. Headings
stay unlocked in Google Sheets: the instructions are clear enough. The
respondent gets two weeks once identified. Clarification questions are asked
informally, alongside payment, not as a condition of it. Resized orders: later
lines replace the originals for Uganda and Mozambique, and add to them for
Guinea and Guinea-Bissau.

Before the other 11 workbooks go out:

- [ ] **Translation check.** A fluent French speaker should check the
  `_FR.xlsx` files (Burkina Faso, Côte d'Ivoire, DRC, Mali); a Portuguese
  speaker, ideally familiar with Mozambique or Angola, the `_PT.xlsx` files.
  Edit `country-data/strings.py` and rebuild; don't edit the workbooks by
  hand. Check the covering emails too.
- [ ] **Covering emails.** One per country, in its language. Include the $600
  for a complete workbook, the two-week turnaround once someone is
  identified, and a definition of complete (e.g. all About and Context
  answers, and doses given for every month up to the latest available).
  Explain the publication options: "totals only" means the country is named
  among those in a multi-country total, but its own figures are never shown.
  Angola's explains why its workbook has no shipment rows.
- [ ] **Create the Google Sheets** for each country (Claude can upload them to
  Drive). Send the `_FR`/`_PT` versions where they exist. Share each with named people,
  not "anyone with the link": the filled-in sheets hold respondents' details.
- [ ] **Ghana sheet access.** It's shared as "anyone with the link can edit".
  Consider switching it to named people (Zach and the Ghana contact) before
  it's filled in, after checking with the contact.

Running the collection:

- [ ] **Payment route and compliance.** Ghana's contact doesn't know who will
  fill the form in, so the payee may be someone else. Decide how payment works
  (personal honorarium approved by a supervisor, or payment to the programme)
  and check it with the funder's or university's compliance contact.
- [ ] **Timeline.** Collection is due to end by February 2027. Each country
  has two weeks from when its respondent is identified; track those dates and
  send reminders.
- [ ] **Each returned workbook:** save it unchanged in the private Drive folder,
  run `import_returned.py`, and pass any clarification questions worth asking
  to Zach to raise informally while payment is set up.
- [ ] **Country-reported view.** Design drafted in
  `docs/COUNTRY-DATA-TRACKER-DESIGN.md`. Incomplete returns: reported figures
  only, blanks never estimated, so figures are minimums. The series builder,
  engine function and publication filter were built and tested on synthetic
  data on 20 Dec 2026 (design doc §5 lists the choices made). The display
  waits for real returns. Choose how to host the
  private page once we know how many countries need it.

## Shipments tracker

- [ ] **Status column.** The model counts any shipment whose date has passed as
  delivered, which is the intended method: a planned shipment counts as
  arriving in its planned month. The labels (`Forecast`, `Purchased`) are
  copied from UNICEF's tables and read oddly once the month has passed. Decide
  how to label or display them.
- [ ] **Demographics refresh** (`docs/DATA-UPDATE-RUNBOOK.md` §B): under-5
  population and births are still UN WPP 2024 figures for 2023, against 2025
  burden. OWID has no estimates past 2023 until WPP's next revision (OWID
  lists July 2027); newer years would mean switching to WPP projections.
  Births became actual WPP births (via OWID) on 19 Dec 2026, replacing
  under-5 ÷ 5: about 10% more births, so annual vaccination needs rise by
  about 10%. Impact figures are unaffected.
- [ ] **Year-specific burden (low priority).** Impact uses one year's
  incidence (2025 cases and deaths per person at risk) for every month of
  protection since 2019. Annex 3G has every year from 2000, so each month could
  use its own year's rate, carrying 2025 forward. Checked 18 Dec 2026: in the
  vaccinating countries (weighted by doses), cases per 1,000 at risk went
  272 → 269 → 268 over 2023–2025, and deaths per 100,000 went 58 → 57 → 56.
  So past impact would rise by roughly 1–4%. Population growth doesn't affect
  impact, since impact is per vaccinated child.
- [ ] **Year-specific demographics for coverage and needs.** These pages use
  2023 under-5 population and births throughout. `getDemographicData` can
  already read a per-year table (`demographics` in `countries.json`), but none
  is loaded. Filling it from UN WPP yearly estimates and projections would let
  the coverage denominator grow (about 3% a year) over the rollout.
- [ ] **PMI funding figures.** `pmiFunding` holds 2023 figures from the April
  2024 PMI annual report. Researched 22 Dec 2026: no newer per-country PMI
  allocations found. ForeignAssistance.gov has actual spending by country
  (`https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv`,
  3.75 GB, dated 2 Sep 2026): US Sector "Malaria", disbursements by fiscal
  year. Exclude "Working Capital Fund" deposits ($211M in FY2024, $283M in
  FY2025), which are USAID paying itself. Without them, worldwide: $757M
  FY2023, $693M FY2024, $455M FY2025, $385M for October 2025 to June 2026
  (FY2026 is incomplete). Decide whether to switch to
  this source and which year to show; it measures spending, not the planned
  budgets now shown, so relabel the field if so.
- [ ] **Gavi eligibility groups.** Checked 22 Dec 2026 against Gavi's 2026
  list (https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy).
  The phases still apply under Gavi 6.0. Three countries need changing, all to
  "Preparatory transition": Angola (now Fully self-financing), Guinea (now
  Initial self-financing) and Kenya (now Accelerated transition). The rest
  match.
- [ ] **Gavi co-financing text** (About panel, `data/sources.json`, and
  `drafts/gavi6-cost-model-draft.js`). For malaria vaccines in preparatory
  transition, the $0.20 per dose rises 30% a year, not 15%, capped at 80%
  (Gavi 6.0 funding guidelines). Accelerated transition doesn't start at a flat
  35%: it rises from the country's existing share to 100% over eight years.
- [ ] **Gavi scope of support.** `gaviTargetPct` is still 0.85; Gavi 6.0
  limits support to up to 70% of moderate- and high-transmission areas. The
  engine's `gavi` mode uses it, but the site doesn't offer that mode.
- [ ] **Revisit later: age-specific risk.** Impact applies the all-ages rate
  (cases or deaths per person at risk) to vaccinated young children. This was
  a deliberate conservative simplification, now stated in the site's
  limitations list. Young children carry far more than their share of malaria
  deaths (check WMR for the under-5 share of deaths in the African Region;
  roughly three quarters from memory, against about a sixth of the
  population), so lives saved may be understated several-fold. A correction
  would use under-5 deaths over under-5 population at risk, as noted in
  `reports/allocator-engine-refactor.md`.

## Allocator

- [ ] **Unify the allocator's cost-effectiveness metric (Option B in
  `reports/allocator-engine-refactor.md`).** The allocator shares the
  engine's data loading, doses per child and efficacy (Option A, done), but
  still computes cost per death or case averted its own way, dividing by
  births where the tracker uses population at risk. Switching changes the
  allocator's numbers and possibly its rankings, so it needs a deliberate
  decision.
- [ ] **Keep or retire the allocator?** If it might be retired, the report
  suggests a cheap guard instead (Option C): a test that fails if the
  allocator's doses per child or efficacy drift from the engine's.

## Drafts not yet on the site

- [ ] **Seasonality.** The seasonal-adjustment work (prototype, per-country
  comparison, sensitivity analyses, fallback profile) was merged into the
  branch `claude/explore-malaria-data-AFeF9`, not into main (PR #98 targeted
  that branch). The site doesn't model seasonality, as its limitations list
  says. Decide whether to bring the work into main, or drop it.
- [ ] **Gavi 6.0 cost model** (`drafts/gavi6-cost-model-draft.js`).
  Bug-fixed but not wired into the site. Decide whether to integrate it.
- [ ] **Narrower target population**
  (`drafts/map-target-population-draft.js`). Counts only children in
  moderate-to-high transmission areas, the Gavi/WHO measure, alongside the
  current national 6–60-month figure. Blocked on district-level data from the
  Malaria Atlas Project.

## Recurring

- **UNICEF shipment reports:** whenever a new one appears
  (`docs/DATA-UPDATE-RUNBOOK.md` §C). Bump `lastUpdated` in
  `data/config.json`, which drives the site's "shipment data current as of"
  date.
- **World Malaria Report:** each December; the next (WMR 2027, with 2026
  figures) is due around December 2027 (runbook §A). Check the annex number,
  which changed from 4-H to 3-G in 2026.
- **UN World Population Prospects via OWID:** OWID lists its next update for
  July 2027. If that brings estimates past 2023, refresh under-5 population
  and births together (runbook §B). Togo comes from the UN's January 2026
  interim revision (OWID has it, the `PPgp/wpp2024` package doesn't).
