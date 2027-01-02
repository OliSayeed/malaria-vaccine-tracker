# To do

## Where we left off (1 Jan 2027)

The branch `claude/dazzling-mendel-v0i72j` holds two finished model changes, to go live together:
under-5 risk and a corrected efficacy curve. Neither is on main or the live site. Reviewed
1 Jan 2027: source data, calculations and site text checked, and the totals reproduced with separate code.

1. **Waiting on Zach about the workbooks**, the most important step for the project. Until he replies,
   it isn't clear what is happening with any of them. Don't draft more messages to him meanwhile:
   add anything new to the running list below.
2. **Otherwise, without Zach:** the Gavi 6.0 cost model. Its assumptions were checked on
   2 Jan 2027 and several need correcting (see "Drafts not yet on the site"). January's checks were done on 1 Jan 2027
   with nothing to change; only Gavi's 2027 list, not out yet, needs another look.

## To raise with Zach

A running list, last updated 1 Jan 2027. Tick off or delete as they're settled. The workbooks come first;
hold the rest until he has replied about those, so as not to overwhelm him.

**First: the workbooks** (waiting for his reply)

- [ ] **What counts as complete.** Proposed: every question answered (except the
  optional last one); doses received and doses 1–4 given for every month up to the
  latest complete one; discards as far as they're recorded. Explained gaps are
  fine. Payment doesn't depend on what the figures show or on the publication
  choice. Full wording: `country-data/covering-emails.md`.
- [ ] **How payment works.** To an individual or to the programme? Who clears it on
  the compliance side?
- [ ] **Angola's payment.** The full $600, even if there are only questions to
  answer? UNICEF's reports show no shipments there. The draft email says yes.
- [ ] **Who sends the covering emails**, and whether to use our drafts.
- [ ] **French and Portuguese reviewers.** Has anyone been found? They also need the
  lines added since the review files were made (`publish_choose` and
  `readme_extended` in `country-data/strings.py`), and the covering emails.

**Ghana** (Zach to follow up with the contact)

- [ ] **Definition of complete**, once agreed, if they haven't had one.
- [ ] **Publication options.** The dropdown is missing from their sheet, so they need
  the three options to type in:
  - Publish, credited to our national immunisation programme
  - Publish only as part of totals across several countries
  - Do not publish: for the tracker team's internal use only
- [ ] **Sheet access.** Switch from "anyone with the link can edit" to named people?

**Later: the tracker's new malaria risk method** (not urgent, but before it goes live). It
isn't on main: the code, figures and reasoning are on the branch
`claude/dazzling-mendel-v0i72j` (`reports/age-specific-risk.md`).

- [ ] **Explain the change.** The tracker gives vaccinated children the average
  person's malaria risk; the new method uses under-5s' own, which is much higher.
  Lives saved and cases averted would both rise. The number of children
  vaccinated doesn't change.
- [ ] **Mention the main uncertainty.** The DRC is about a third of the new total, and
  its under-5 share is our estimate, because WHO doesn't publish one.
- [ ] **Mention the efficacy correction.** It goes live at the same time. Protection fades
  faster after the first year than the site has assumed, which lowers lives saved by about
  5% to date and about a third by the end of 2030.
- [ ] **Ask:** has 1Day Africa quoted the current figures anywhere? Any concerns
  about the change or its timing?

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
informally, alongside payment, not as a condition of it. Duplicate
shipments: one rule since 29 Dec 2026
(`reports/shipment-duplicates-proposal.md`), with no manual decisions.

Before the other 11 workbooks go out:

- [ ] **Translation check.** A fluent French speaker should check the
  `_FR.xlsx` files (Burkina Faso, Côte d'Ivoire, DRC, Mali); a Portuguese
  speaker, ideally familiar with Mozambique or Angola, the `_PT.xlsx` files.
  Also check the lines added since the review files were made:
  `publish_choose` and `readme_extended`.
  Edit `country-data/strings.py` and rebuild; don't edit the workbooks by
  hand. Check the covering emails too. Side-by-side review files (English
  next to French, and next to Portuguese) went to Zach on 20 Dec 2026, for
  him to find reviewers: 1Day Africa has people in Burkina Faso and the DRC,
  but Portuguese will probably need someone found.
- [ ] **Waiting on Zach.** See "To raise with Zach" at the top of this file.
- [ ] **Covering emails.** Drafted 23 Dec 2026 in
  `country-data/covering-emails.md` (English, French, Portuguese, and a
  separate one for Angola), with a proposed definition of a complete workbook.
  Zach may send his own instead; if so, the definition of complete and the
  publication wording still need to reach respondents. To do: agree the
  definition with Zach, settle the payment route, get the French and
  Portuguese checked, and decide whether Angola gets the full $600 if it only
  has questions to answer. Ghana's contact needs the definition too, if they
  haven't had one.
- [ ] **Create the Google Sheets** for each country (Claude can upload them to
  Drive). Send the `_FR`/`_PT` versions where they exist. Share each with named people,
  not "anyone with the link": the filled-in sheets hold respondents' details.
  Uploaded 23 Dec 2026, private to Ollie and not yet shared: Nigeria, Uganda,
  Sierra Leone, Zambia, Ethiopia. The French and Portuguese ones wait for the
  translation check.
- [ ] **Ghana: publication options.** Ghana's sheet has no dropdown for "How
  may we publish this data?" (lost in the conversion to Google Sheets), and the
  options aren't listed anywhere in it. Zach should send the contact the three
  options, word for word as in `strings.py` (`publish_options`), to type or
  paste in. Fixed for every other country on 23 Dec 2026: the dropdowns now
  survive, and the options are also written beside the question.
- [ ] **Ghana sheet access.** It's shared as "anyone with the link can edit".
  Consider switching it to named people (Zach and the Ghana contact) before
  it's filled in, after checking with the contact.

Running the collection:

- [ ] **Extended workbooks, if asked for.** Support built 23 Dec 2026
  (`build_templates.py --extend`, see `country-data/README.md`). Ghana may ask
  (2019–2023 pilot), and Angola would need one if it has used the vaccine. Ask
  for the vaccine and the first month they have figures for. Send a new sheet;
  don't edit one already shared.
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

- **UNICEF reports: none new.** Checked on UNICEF's page, 1 Jan 2027: August 2026 is
  still the latest, nothing is listed from Sep–Dec 2025, and our seven PDFs are
  identical to the ones there now.
- [ ] **Year-specific burden (low priority).** Impact uses one year's
  incidence (2025 cases and deaths per person at risk) for every month of
  protection since 2019. Annex 3G has every year from 2000, so each month could
  use its own year's rate, carrying 2025 forward. Checked 18 Dec 2026: in the
  vaccinating countries (weighted by doses), cases per 1,000 at risk went
  272 → 269 → 268 over 2023–2025, and deaths per 100,000 went 58 → 57 → 56.
  So past impact would rise by roughly 1–4%. Population growth doesn't affect
  impact, since impact is per vaccinated child.
- [ ] **US malaria spending: move to FY2026.** Since 22 Dec 2026 `pmiFunding`
  shows actual US spending in fiscal 2025 (ForeignAssistance.gov), a heavily
  disrupted year, in place of PMI's 2023 figures. The latest release only runs
  to June 2026. Refresh once all of FY2026 is published (runbook §B2).
- **Efficacy after year 1: settled 1 Jan 2027, waiting to merge.** The live site uses RTS,S's 44%
  and 36% as levels at 32 and 48 months, but they are averages since dose 1. The branch fits a curve
  whose averages match the trial's over months 21–32 (37.4%) and 33–48 (12.3%):
  `scripts/fit-efficacy-curve.js`, `reports/efficacy-curve.md`.
- [ ] **R21's longer-term efficacy.** The model assumes R21 fades as fast as RTS,S after
  year 1. Replace that when the phase 3 trial's longer follow-up is published.
- [ ] **Gavi scope of support: 0.85 is right again; fix the notes.** Gavi's Board restored
  the 85% cap on 9–10 Dec 2026 (see the cost model below), so `gaviTargetPct` should stay at
  0.85. Three texts still say 70%: the `gaviTargetPct` note in `data/sources.json`,
  `docs/DATA-UPDATE-RUNBOOK.md` and `drafts/gavi6-cost-model-draft.js`. That note also says
  countries co-finance the other 15%, but those areas are outside Gavi's support, and it
  dates the 85% cap to Dec 2022, where Gavi's July 2026 Board paper says June 2024.
- [ ] **Age-specific risk: tell Zach, then merge.** Impact applies the all-ages
  rate to vaccinated young children, which understates it. The branch
  `claude/dazzling-mendel-v0i72j` makes under-5 risk the only method, with the
  site text rewritten to match. It is up to date with main (1 Jan 2027), but
  deliberately not merged: Zach should hear first. If shipments
  or the model change on main before then, bring those in and update the snapshot
  and the figures in `reports/age-specific-risk.md` again.

## Drafts not yet on the site

- [ ] **Gavi 6.0 cost model** (`drafts/gavi6-cost-model-draft.js`).
  Bug-fixed but not wired into the site. Decide whether to integrate it.
  Assumptions checked against Gavi's Board papers, funding guidelines and co-financing policy,
  2 Jan 2027. Fix these first:
  - **Support scope is out of date.** The 70% cap, the 13/17 country split and the 2027–28
    taper were all real (Board, Dec 2025), but the Board lifted the cap to 85% for all countries
    on 9–10 Dec 2026 (Decisions 9 and 10). Sierra Leone and the Central African Republic keep
    100% to the end of 2030. 100% for everyone is approved only if more philanthropic money
    is confirmed (Decision 11), so recheck during 2027.
  - **Scope means areas, not children.** It caps the share of moderate- and high-transmission
    areas Gavi supports. The draft applies it to all eligible children.
  - **Preparatory transition:** $0.20 rising 30% a year, capped at 80%, is right, but the
    guidelines count from the year malaria vaccine was introduced, not years in the phase.
  - **Accelerated transition:** the 35% start has no source. Existing programmes rise linearly
    from the country's own share, starting in year 2. New introductions pay 40% in year 2, then
    50, 60, 70, 80, 90 and 90%.
  - **Confirmed:** $0.20 flat for initial self-financing; Nigeria in preparatory transition
    from 1 Jan 2026.
- [ ] **Narrower target population**
  (`drafts/map-target-population-draft.js`). Counts only children in
  moderate-to-high transmission areas, the Gavi/WHO measure, alongside the
  current national 6–60-month figure. Blocked on district-level data from the
  Malaria Atlas Project.
- **Grant Allocator: retired 30 Dec 2026,** kept in `drafts/allocator.html`. Nothing
  to do unless it is revived; `drafts/README.md` says what that would take.
- **Seasonality: dropped 30 Dec 2026.** It would change the totals by about 2%.
  Findings, and where the work is kept: `reports/seasonality.md`.

## Recurring

- **Gavi groups:** each January, check `gaviGroup` against Gavi's list for the
  year (runbook §B2). Checked 1 Jan 2027: Gavi's page still shows the 2026 list (updated
  1 Jul 2026), and all our groups match it. Check again later in January for the 2027 list.
- **UNICEF shipment reports:** whenever a new one appears at
  https://www.unicef.org/supply/documents/gavi-shipment-reports
  (`docs/DATA-UPDATE-RUNBOOK.md` §C). Bump `lastUpdated` in
  `data/config.json`, which drives the site's "shipment data current as of"
  date.
- **World Malaria Report:** each December; the next (WMR 2027, with 2026
  figures) is due around December 2027 (runbook §A). Check the annex number,
  which changed from 4-H to 3-G in 2026.
- **UN World Population Prospects via OWID:** OWID lists its next update for
  July 2027. Refresh under-5 population and births then (runbook §B).
  Coverage and needs use the current year's figure, from yearly projections to
  2030. Togo comes from the UN's January 2026
  interim revision (OWID has it, the `PPgp/wpp2024` package doesn't).
