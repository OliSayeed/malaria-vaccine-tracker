# To do

## Country data collection (Zach's proposal)

Done: Ghana workbook shared (Google Sheet, 15 Dec 2026); payment agreed at
$600 per complete workbook; every country's shipments checked against all
seven UNICEF reports (`reports/shipments-reconciliation-all-reports.md`);
import-and-check script written (`country-data/import_returned.py`); French
and Portuguese drafts built (`country-data/strings.py`).

Decided: payment is in the covering email, not the workbook. Angola gets the
standard workbook with no shipment rows, and its email explains why. Headings
stay unlocked in Google Sheets: the instructions are clear enough. The
respondent gets two weeks once identified. Clarification questions are asked
informally, alongside payment, not as a condition of it.

Before the other 11 workbooks go out:

- [ ] **Confirm the four resized orders** (Uganda, Mozambique, Guinea,
  Guinea-Bissau) in `reports/shipments-reconciliation-all-reports.md`. Each
  is recorded at the later report's amount. Uganda and Mozambique are target
  countries, so this affects their pre-filled figures.
- [ ] **Translation check.** A fluent French speaker should check the
  `_FR.xlsx` files (Burkina Faso, Côte d'Ivoire, DRC, Mali); a Portuguese
  speaker, ideally familiar with Mozambique or Angola, the `_PT.xlsx` files.
  Edit `country-data/strings.py` and rebuild; don't edit the workbooks by
  hand. Check the covering emails too.
- [ ] **Covering emails.** One per country, in its language. Include the $600
  for a complete workbook, the two-week turnaround once someone is
  identified, and a definition of complete (e.g. all About and Context
  answers, and doses given for every month up to the latest available).
  Angola's explains why its workbook has no shipment rows.
- [ ] **Create the Google Sheets** for each country (Claude can upload them to
  Drive). Send the `_FR`/`_PT` versions where they exist.

Running the collection:

- [ ] **Payment route and compliance.** Ghana's contact doesn't know who will
  fill the form in, so the payee may be someone else. Decide how payment works
  (personal honorarium approved by a supervisor, or payment to the programme)
  and check it with the funder's or university's compliance contact.
- [ ] **Timeline.** Collection is due to end by February 2027. Each country
  has two weeks from when its respondent is identified; track those dates and
  send reminders.
- [ ] **Each returned workbook:** save it unchanged in `country-data/returned/`,
  run `import_returned.py`, and pass any clarification questions worth asking
  to Zach to raise informally while payment is set up.
- [ ] **Country-reported data view in the tracker.** Design once the first
  workbook is back: coverage by dose, drop-off by country, wastage, and
  comparison with the shipment-based estimates.

## Shipments tracker

- [ ] **Status column.** The model counts any shipment whose date has passed as
  delivered, which is the intended method: a planned shipment counts as
  arriving in its planned month. The labels (`Forecast`, `Purchased`) are
  copied from UNICEF's tables and read oddly once the month has passed. Decide
  how to label or display them.
- [ ] **World Malaria Report 2026.** Update cases, deaths and population at
  risk in `data/countries.json` from the online Excel annex, now **Annex 3G**
  (was 4-H), which covers 2000–2025. Needs the annex file from Ollie. Then
  follow `docs/DATA-UPDATE-RUNBOOK.md` §A and update the runbook's annex name.
  Consider the demographics refresh (§B) at the same time.
- [ ] **Merge branch `claude/blissful-feynman-pw7hle` into `main`** so the site
  shows the August 2026 shipments, the shipment fixes and the RTS,S price.
