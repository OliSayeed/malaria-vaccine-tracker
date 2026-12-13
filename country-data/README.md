# Country-reported data (draft)

Workbooks for collecting malaria-vaccine programme data directly from national
EPI programmes. This will feed a separate "country-reported data" option in the
tracker. It is kept apart from the shipment-based model, which stays as the
systematic baseline.

- `build_templates.py` builds one request workbook per target country into
  `templates/`, pre-filled with months since first shipment and our
  UNICEF-derived received-dose estimates. Re-run after any `data/shipments.json`
  refresh. `--blank` builds a country-neutral copy.
- The sheet names and column headings are a fixed contract for the importer
  (not yet written). Bump `TEMPLATE_VERSION` if you change them.
- Returned workbooks will go in `returned/` unchanged. The importer will
  convert them into `data/country-reports/*.json`.

Status: draft for discussion, not yet sent to anyone.
