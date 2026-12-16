# Help Abroad 海外求助

Choose your citizenship (United States or China) and where you are now; the page starts on China and New Zealand. The page shows the emergency numbers there, and your country's embassy and consulates there, copied from official government sources, each with a link to its source and the date it was copied. One HTML file that works offline.

Live: https://wzhang40.github.io/help-abroad/ (or download `index.html` and open it in a browser).

**This is a copy, not a live service.** Numbers and addresses change. Before you rely on one, check it on the official page linked under it. In danger, call the local emergency number first.

- **Official sources only, shown word for word.** Every line on the page is copied from a government page, with HTML tags removed and spaces tidied, and nothing reworded or merged. The page links each entry to its source and gives the date the source says it was last updated.
- **One file, no dependencies.** Plain HTML, CSS and JavaScript, with the device's own fonts. The data is inside the file.
- **Private and safe by design.** A Content Security Policy lets only the page's own script and styles run, matched by SHA-256 fingerprint. The page loads nothing, sends nothing, saves nothing, and never turns text into HTML.

## Sources

| What | Source | Language |
| --- | --- | --- |
| Emergency numbers | UK Foreign, Commonwealth & Development Office travel advice: the "Emergency services in ..." section of each country's [Getting help](https://www.gov.uk/foreign-travel-advice) page, through the [GOV.UK Content API](https://content-api.publishing.service.gov.uk/) | English |
| Emergency numbers, second source | US Department of State [Country Travel Information open data](https://cadataapi.state.gov/): every sentence in a country's Health or Safety and Security section that says to dial or call a 2- to 4-digit number about an emergency | English |
| US embassies | The same State Department records: the "Embassy and Consulate" block (name, address, phone, emergency phone, fax, email, web) | English |
| US 24-hour line | The same records (the Antarctica record lists the State Department's numbers for calls from the US and from abroad) | English |
| Chinese embassies, consulates and offices | Ministry of Foreign Affairs of China, [国家和组织](https://www.mfa.gov.cn/web/gjhdq_676201/gj_676203/), each country's 外交机构信息 > 我驻该国外交机构信息 page and the consulate pages it links | Chinese |
| China's 24-hour line (12308) | [中国领事服务网, 12308领保热线](https://cs.mfa.gov.cn/zggmcgx/lsbhyxz/12308lbrx/) | Chinese |
| Place names in English and Chinese | [Unicode CLDR](https://cldr.unicode.org/) 49.0.0 (Unicode License v3) | |

Why a UK source for emergency numbers: neither the US nor the Chinese government publishes local emergency numbers for every country in one consistent place. GOV.UK does, and the State Department's own sentences are shown next to it as a check. Where the two differ, both are on the page.

## Coverage

Copied on: emergency numbers 2026-12-16, US 2026-12-16, China 2026-12-16.

233 places; emergency numbers from GOV.UK for 228, from the State Department for 165; US embassy records for 215; 287 Chinese embassies, consulates and offices in 185 places.

## Limits

- **Two citizenships only:** the United States and China. Other countries' foreign ministries each publish in their own way and language; adding one means a new source, parser and checks.
- **US: one post per place.** The State Department's data gives the embassy (or, where there is none, the main consulate or office) and not the other consulates. The embassy's website, linked in the entry, lists them.
- **China: what the ministry's pages list.** A place shows no Chinese mission when the ministry's page for it lists none: where China has no diplomatic relations, where an embassy elsewhere covers it, or where the ministry has no country page (such as Hong Kong, Macao and Taiwan). Three consulates the ministry lists under France or the Netherlands are also shown for the place they are in: Papeete (French Polynesia), Saint-Denis (Réunion) and Willemstad (Curaçao). Consulates marked as temporarily closed are shown with the ministry's own wording.
- **Phone numbers are as published.** The ministry writes numbers in different ways (`国家地区号：0033` beside `电话：149521950`, or `001-212-2449456`); the page does not rewrite them. A note explains that 国家地区号 is the country calling code.
- **Places without emergency numbers:** neither source gives numbers for Antarctica, South Georgia and the South Sandwich Islands, North Korea or Vatican City. The page says so.
- **The State Department's sentences** are found by a pattern ("dial" or "call" followed by a 2- to 4-digit number, in a sentence about an emergency, police, ambulance, fire, medical care or rescue). It can include a sentence that is about something else, such as a hotline, and miss a number written another way.
- **Names of places** come from Unicode CLDR, which uses neutral short names. Source names are kept in the source line of each entry.
- **Links:** only `https` links are clickable. Embassy websites published as `http` are shown as text.
- **Not updated automatically.** The data is a copy made on the dates above. To refresh it, see "How to update the data".
- **Size:** about 0.5 MB, almost all of it data.

## What has been checked, and how

Every check here runs on this project's own test computer (Linux) and on GitHub's, from `tests/` and `.github/workflows/test.yml`. None was run on a personal device.

| Claim | How it is known |
| --- | --- |
| The data on the page is the data built from the sources | `npm test` compares the block inside `index.html` with `data/data.json` |
| The parsing copies the official text correctly | `npm test` checks 20 lines typed by hand from the official pages (`tests/spot-checks.json`) without the project's parsing code, on 16 December 2026: GOV.UK lines for France, Japan, Thailand and Tonga, the US embassy entries for France, China, Germany and Mexico, and the Chinese embassy and consulates in France and the US |
| Every source link goes to the official site it names | `npm test` checks every link's address against the source's address pattern |
| GOV.UK and the State Department agree on emergency numbers | `tools/cross_check.py`, run on 16 December 2026: of the 167 places where the State Department names a short number, GOV.UK lists all of them for 100; for 66 it doesn't list at least one (often 112, which works in addition to local numbers, or a non-emergency line), and the UK has no GOV.UK entry. These are why both are shown |
| Every place and both citizenships show a result without errors | Tested automatically in Chrome for Testing: all 233 places, with US, Chinese and no citizenship chosen |
| Loads nothing and sends nothing, from a file or a web server | Tested automatically |
| Works without what iPhone Lockdown Mode turns off | Simulated automatically (those features removed). Not tried on a device |
| The tests catch real faults | Five faults put in on purpose, and each made the tests fail: text written as HTML, links without `rel="noopener noreferrer"`, one emergency number changed inside the page, the State Department's sentences left out, and `http` links made clickable |
| Firefox and Safari's engine (WebKit) | Run on GitHub after each push; see [Actions](https://github.com/wzhang40/help-abroad/actions) |
| Every number is right today | **Not checked.** The page copies the sources as they were on the dates above. Governments' pages can be wrong or out of date: some ministry pages were last edited years ago |

## Files

| Path | What it is |
| --- | --- |
| `index.html` | The whole page, with the data in a block at the end |
| `data/data.json` | The data, as built from the sources |
| `data/names.json` | Place names in English and Chinese, from Unicode CLDR |
| `tools/fetch_sources.py` | Downloads the official pages into `tools/cache/` (not kept in the repository) |
| `tools/build_data.py` | Turns the downloaded pages into `data/data.json` and puts it into `index.html` |
| `tools/cross_check.py` | Compares the two emergency-number sources |
| `tools/make_names.py` | Makes `data/names.json` from CLDR |
| `TUTORIAL.md` | How it works, step by step |
| `SECURITY.md` | What it protects against, and what it can't |
| `DECISIONS.md`, `LESSONS.md` | Why it is built this way, and what was learned |
| `tests/` | The tests |

## How to update the data

Needs Python 3 (standard library only) and network access to www.gov.uk, cadataapi.state.gov, www.mfa.gov.cn and cs.mfa.gov.cn. Downloading takes about 20 minutes, with a pause between requests.

```
python3 tools/fetch_sources.py          # or one source: us, uk or cn
python3 tools/build_data.py
python3 tools/cross_check.py
node tests/page-check.mjs index.html --fix-fingerprints   # only if the script or style changed
npm test
```

`build_data.py` stops if a source has a place name it can't match to a code; add it to the `*_MAP` table at the top. If a spot check in `npm test` fails, compare the line with the official page before changing anything. Then update the coverage line and dates in this README (the test tells you the exact line).

## How to edit the page

Edit `index.html` in any text editor. After changing the script or the style block, update the fingerprints in the security policy, or the browser will refuse to run them:

```
node tests/page-check.mjs index.html --fix-fingerprints
```

## How to test

```
npm test                      # safety rules, data, spot checks, README and tutorial (Node.js 22, no browser)
npm install
npx playwright install        # once
npm run test:browser          # Chromium, Firefox and WebKit
```

If Playwright's browsers can't be downloaded: `CHROMIUM_PATH=$(which google-chrome) ENGINES=chromium npm run test:browser`.

## Licence

MIT, see `LICENSE`. The data is copied from government pages: GOV.UK content is under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/); US State Department data is a work of the US government; the Chinese Ministry of Foreign Affairs' pages are its own, quoted here for reference with links back. Place names are from Unicode CLDR under the Unicode License v3. This is not legal advice: see each source's terms.
