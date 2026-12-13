# To do

## Shipments tracker (from week of 14 December 2026)

- [ ] **Older shipment ambiguities.** 8.9M doses in pre-2026 records are still
  `Forecast`/`Purchased` with no confirmed arrival date. Largest: DRC, South
  Sudan, Sudan, Burkina Faso, Cameroon. Check them against the UNICEF Gavi
  shipment report for the 2025 plan as of end December 2025 (or the last 2025
  report available). Details are in
  `reports/shipments-2026-08-reconciliation.md`, item 3.
- [ ] **Status column.** The model treats any shipment whose date has passed as
  delivered, whatever its status. Labels copied from older UNICEF tables then
  read misleadingly, and unconfirmed planned shipments count as arrived. 14.3M
  doses planned for Sep–Dec 2026 are in this state. Decide on clearer labels
  and whether unconfirmed shipments should stop counting as delivered after a
  grace period, or be flagged in the UI.
- [ ] **World Malaria Report 2026.** Update cases, deaths and population at
  risk in `data/countries.json` from the online Excel annex, now **Annex 3G**
  (was 4-H), which covers 2000–2025. Then follow `docs/DATA-UPDATE-RUNBOOK.md`
  §A and update the runbook's annex name. Also consider the demographics
  refresh (§B) at the same time, so burden and demographics share a year.

## Country data collection (Zach's proposal)

- [ ] Agree the ask with Zach. Draft: "Malaria vaccine country data request:
  draft" (Claude doc). Workbooks are in `country-data/templates/`.
- [ ] Settle the payment route before the Ghana meeting.
- [ ] Revise the workbook after Zach's answers and Ghana's feedback.
- [ ] Before sending: get all the UNICEF shipment reports from Ollie and
  re-check the pre-filled "doses received" estimates (and the older
  ambiguities above, which feed them), then rebuild the workbooks.
  All seven UNICEF reports are now in `sources/`: 2023, 2024, January 2025,
  August 2025, April 2026, May 2026, August 2026. Ghana checked against all of
  them on 13 Dec 2026: every line matches. No report covers September–December
  2025, so 2025 lines planned for those months (e.g. Ghana's 300,000 RTS,S for
  November 2025) can only be settled by the countries' own answers.
- [ ] French and Portuguese versions of the workbook.
- [ ] Import script and a country-reported data view in the tracker.

## Not yet live

- [ ] Merge branch `claude/blissful-feynman-pw7hle` into `main`. It holds the
  August 2026 shipment refresh, the RTS,S price change and the draft workbooks.
