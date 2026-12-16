# Notes for Claude

This project follows https://github.com/wzhang40/workbench/blob/main/PRINCIPLES.md (the `safe-dev-principles` skill). In order of priority: safety, the core function, simplicity, portability. MIT licence. Discuss proposed directions briefly before building, and record decisions in DECISIONS.md and lessons in LESSONS.md.

## This project

- **What it is:** a one-file web page: choose citizenship (US or China) and current place; it shows emergency numbers there and your embassy and consulates, copied word for word from official sources with links and dates. Live at https://wzhang40.github.io/help-abroad/
- **Files:**
  - `index.html`: the whole page; the data is the JSON block at the end
  - `data/data.json`: the data; `data/names.json`: CLDR place names
  - `tools/fetch_sources.py`, `tools/build_data.py`, `tools/cross_check.py`, `tools/make_names.py`: Python standard library only
  - `tests/page.test.mjs` (Node only), `tests/browser.test.mjs` (Playwright), `tests/spot-checks.json` (lines typed by hand from official pages)
  - `tests/page-check.mjs`: copied from workbench/tools/page-check at commit 7483432 (16 December 2026), which includes the fix for `toLowerCase()` changing string length found here (see LESSONS.md)
- **Where to test:** on this project's own test computer and on GitHub's. Don't use the person's own computers or browsers. Locally, `CHROMIUM_PATH=$(which google-chrome) ENGINES=chromium npm run test:browser`.
- **Refreshing data:** needs network access to www.gov.uk, cadataapi.state.gov, www.mfa.gov.cn and cs.mfa.gov.cn. See README "How to update the data". Then update the README's coverage line and dates (`npm test` prints the expected line).
- **Before every commit:** `npm test` passes, and `npm run test:browser` passes in every engine available. After editing the script or style block, run `node tests/page-check.mjs index.html --fix-fingerprints`. After editing the script, update TUTORIAL.md's line numbers and excerpts.
- **Must stay true:**
  - Every line shown comes word for word from an official source, with its link and date. Never type, correct or guess a number or address by hand in the data.
  - Where sources differ, show both; where a source has nothing, say so.
  - Only `https` links are clickable, with `rel="noopener noreferrer"`.
  - The page loads nothing, sends nothing, saves nothing, and never turns text into HTML.
  - The README's coverage, limits and "What has been checked" table match the data and what has actually been run.
