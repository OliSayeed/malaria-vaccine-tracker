# Country-reported data

Workbooks for collecting malaria-vaccine programme data directly from national
EPI programmes, for a separate "country-reported data" option in the tracker.
The shipment-based model stays as the systematic baseline.

- `build_templates.py` builds one request workbook per target country into
  `templates/`. Each is pre-filled with a row for every month since the
  country's first shipment (to December 2026), and with our UNICEF-derived
  received-dose estimates, planned shipments included. Re-run after any
  `data/shipments.json` refresh. `--blank` builds country-neutral copies.
- **Languages.** All visible text is in `strings.py`, in English, French and
  Portuguese. Burkina Faso, Côte d'Ivoire, DRC and Mali get a French workbook
  (`..._FR.xlsx`); Mozambique and Angola get Portuguese (`..._PT.xlsx`). These
  are the ones to send. Their English twins have the same rows, for us to read
  alongside. The French and Portuguese are drafts until a fluent speaker has
  checked them.
- **Angola** has had no malaria vaccine shipments (it isn't Gavi-eligible), so
  its workbook has no monthly rows. The covering email explains this and asks
  for whatever Angola has (for example a pilot or domestically funded doses),
  using the Context sheet and Notes.
- `import_returned.py` checks a returned workbook in any of the three
  languages and converts it to `data/country-reports/<country>.json`. It
  refuses a workbook whose sheets, headings or month rows were changed.
  Otherwise it lists **clarification questions**: unanswered items, figures
  that disagree with our estimates, later doses exceeding earlier ones, doses
  given exceeding doses received, and a stock figure that doesn't match
  received − given − discarded. Use `--check-only` to see the questions
  without writing JSON.
- The clarification questions are **not a condition of payment**. Someone who
  fills in the workbook has done what we asked. Zach raises any questions
  worth asking informally, alongside setting up payment. The questions print
  in English; translate any that go to French- or Portuguese-speaking
  respondents.
- **Returned workbooks never go in this repo**, which is public. They contain
  the respondent's name and email, and figures the country may not have agreed
  to publish. Keep them, unchanged, in Ollie's private Google Drive
  folder "Malaria vaccine survey returns (private)", under "Returned
  workbooks (unchanged)"; the importer's output goes under "Processed data" (see `docs/COUNTRY-DATA-TRACKER-DESIGN.md` §4). `returned/` and the importer's output
  folder, `data/country-reports/`, are git-ignored so they can be used locally
  without being committed. A Google Sheets copy can be downloaded as .xlsx
  (File > Download) and imported the same way.
- The sheet names, headings and question wording are a fixed contract between
  the two scripts. Don't change a language's text once workbooks in it have
  gone out. Bump `TEMPLATE_VERSION` if the layout changes.

Status: Ghana's workbook was shared as a Google Sheet on 15 Dec 2026. Payment
is $600 for a complete workbook (about 20 hours at $30 an hour). The amount
goes in each covering email, not in the workbook. Once the right person has
been identified, they have two weeks to fill it in.
