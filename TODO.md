# To do

## Country data collection (Zach's proposal)

Done: Ghana workbook shared (Google Sheet, 15 Dec 2026); payment agreed at
$600 per complete workbook; every country's shipments checked against all
seven UNICEF reports (`reports/shipments-reconciliation-all-reports.md`);
import-and-check script written (`country-data/import_returned.py`).

Before the other 11 workbooks go out:

- [ ] **Decide the four shipment judgement calls** in
  `reports/shipments-reconciliation-all-reports.md`. Two affect target
  countries' pre-filled figures: Uganda (about 980,000 doses possibly missing,
  Jan 2026) and Mozambique (200,000, late 2025).
- [ ] **Angola.** No malaria vaccine shipments in any UNICEF report, so its
  workbook has no monthly rows. Find out whether Angola has introduced the
  vaccine; drop it or build a workbook from its introduction date.
- [ ] **Payment wording.** Ghana's workbook doesn't mention the $600 or what
  "complete" means. Decide whether the workbook or the covering email says it,
  and define complete (e.g. all About and Context answers, and doses given for
  every month up to the latest available).
- [ ] **French and Portuguese versions** for Burkina Faso, Côte d'Ivoire, DRC,
  Mali (French) and Mozambique (Portuguese). Claude can draft them; a fluent
  speaker should check them before sending.
- [ ] **Create the Google Sheets** for each country (Claude can upload them to
  Drive). To lock headings in Google Sheets, turn on the Google Sheets
  connector so Claude can add protected ranges, or set them by hand.

Running the collection:

- [ ] **Payment route and compliance.** Ghana's contact doesn't know who will
  fill the form in, so the payee may be someone else. Decide how payment works
  (personal honorarium approved by a supervisor, or payment to the programme)
  and check it with the funder's or university's compliance contact.
- [ ] **Timeline.** Collection is due to end by February 2027. Set a return date
  (e.g. 31 January) and a reminder schedule.
- [ ] **Each returned workbook:** save it unchanged in `country-data/returned/`,
  run `import_returned.py`, send the follow-up questions, then pay.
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
