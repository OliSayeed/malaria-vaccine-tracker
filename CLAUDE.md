# Notes for Claude

Read `TODO.md` at the start of any session. It has the project's current
status, open decisions, and the background to the country data collection
with Zach (1Day Africa), including rules that came out of earlier work.
Keep it up to date as work is done or decided.

- This repo, and the GitHub Pages site served from it, are public. Never
  commit personal details (names, email addresses), survey returns, or data a
  country hasn't cleared for publication.
- When the model changes, update the descriptions on the public site
  (`index.html`: the About panel and tooltips) in the same change. Write for
  someone seeing the model for the first time: describe it on its own terms, not
  by comparison with how it used to work. That history belongs on GitHub.
- After changing data or model code, run `python3 scripts/validate-data.py`,
  `node scripts/snapshot-test.js` and `node scripts/cohort-test.js`. After
  changing anything in `country-data/`, run `python3 country-data/test_pipeline.py`. Use `--update` on the snapshot only for
  intended changes, and say why in the commit.
