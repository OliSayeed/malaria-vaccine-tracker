# Country-reported data

Workbooks for collecting malaria-vaccine programme data directly from national
EPI programmes, for a separate "country-reported data" option in the tracker.
The shipment-based model stays as the systematic baseline.

- `build_templates.py` builds one request workbook per target country into
  `templates/`. Each is pre-filled with a row for every month since the
  country's first shipment (to December 2026), and with our UNICEF-derived
  received-dose estimates, planned shipments included. Re-run after any
  `data/shipments.json` refresh. `--blank` builds a country-neutral copy.
- `import_returned.py` checks a returned workbook and converts it to
  `data/country-reports/<country>.json`. It refuses a workbook whose sheets,
  headings or month rows were changed. Otherwise it lists follow-up questions
  (unanswered items, figures that disagree with our estimates, later doses
  exceeding earlier ones, doses given exceeding doses received, and a stock
  figure that doesn't match received − given − discarded). Use
  `--check-only` to see the questions without writing JSON.
- Keep returned workbooks unchanged in `returned/`. A Google Sheets copy can be
  downloaded as .xlsx (File > Download) and imported the same way.
- The sheet names, headings and question wording are a fixed contract between
  the two scripts. Bump `TEMPLATE_VERSION` if you change them.

Status: Ghana's workbook was shared as a Google Sheet on 15 Dec 2026. Payment
is $600 for a complete workbook (about 20 hours at $30 an hour).
