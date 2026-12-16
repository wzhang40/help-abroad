# Decisions

Major decisions in this project, newest last. Small, obvious choices don't need an entry. Principles: https://github.com/wzhang40/workbench/blob/main/PRINCIPLES.md

## D1. Citizenship limited to the US and China (16 December 2026)

- **Context:** The request was any home country in any current country, about 38,000 pairs. Each foreign ministry publishes its missions in its own format and language.
- **Options:** (a) every pair, guessed or gathered from unofficial lists; (b) a few home countries with official, consistent sources, plus links elsewhere; (c) two home countries.
- **Decision:** (c), the US and China, as Z chose after the coverage was explained. Unofficial lists were ruled out: the request needs official sources.
- **Trade-offs:** Citizens of other countries get emergency numbers only. Adding a country is a new source, parser and spot checks (TUTORIAL section 10).

## D2. Copy official text word for word, with a link and date per entry (16 December 2026)

- **Context:** Wrong numbers could cost lives. Parsing text into fields (number, type, area code) could introduce errors.
- **Options:** (a) parse into structured fields and reformat; (b) copy each line as published, with only tags and spacing changed.
- **Decision:** (b). Each entry links its source and gives that source's "updated" date and the date it was copied.
- **Trade-offs:** Numbers appear in each government's own format (for example `0033` beside `149521950`, or `001-212-...`), and the State Department's text is English while the Chinese ministry's is Chinese. No tap-to-call links. A short note explains 国家地区号.

## D3. Emergency numbers from GOV.UK, with the State Department's sentences beside them (16 December 2026)

- **Context:** Neither the US nor China publishes local emergency numbers for every country in one consistent place. GOV.UK's travel advice does, for 226 countries and territories, in a fixed section.
- **Options:** (a) GOV.UK only; (b) the State Department's free text only; (c) both; (d) each country's own government site.
- **Decision:** (c). GOV.UK first; then every State Department sentence that says to dial or call a short number about an emergency. A comparison (`tools/cross_check.py`) found they agree for 100 of 167 places and differ for 66, mostly because one lists 112 or a non-emergency line the other doesn't. Showing both lets the reader see the difference instead of the page choosing.
- **Trade-offs:** A UK source for a US and Chinese audience, explained on the page. (d) would be the most authoritative but is about 230 sites in many languages.

## D4. US embassies from the State Department's open data, not travel.state.gov pages (16 December 2026)

- **Context:** travel.state.gov refuses automated downloads. The State Department publishes the same country information as open data at cadataapi.state.gov.
- **Decision:** Use the open data. Each entry links its JSON record.
- **Trade-offs:** The data lists one post per place (the embassy), not every consulate, and its link is a raw record rather than a reader-friendly page.

## D5. A static copy inside the page, refreshed by tools (16 December 2026)

- **Context:** The principles call for one file that works offline and fetches nothing. Embassy data changes slowly; a stale copy is a known risk.
- **Options:** (a) fetch live from the sources (blocked by their servers for browsers, and a privacy leak); (b) a bundled copy with dates, and tools to refresh it.
- **Decision:** (b). `tools/fetch_sources.py` and `tools/build_data.py` rebuild the data in about 20 minutes. The README says how. The data sits at the end of the file so that refreshing it doesn't move the script's line numbers.
- **Trade-offs:** About 0.5 MB, and the copy ages until someone refreshes it. The page says it is a copy and shows the dates.

## D6. Plain UTF-8 page, not ASCII (16 December 2026)

- **Context:** The principles prefer ASCII files. The page is for Chinese and English readers, and the ministry's data is Chinese.
- **Decision:** UTF-8, declared with `<meta charset="utf-8">`. Escaping all Chinese as `\u` codes would make the file unreadable to edit and check.
- **Trade-offs:** page-check reports a note (not a failure) for non-ASCII.

## D7. Place names and codes from Unicode CLDR (16 December 2026)

- **Context:** The three sources name places differently. Names of some places are politically sensitive.
- **Decision:** Match every source to ISO 3166 codes, and show CLDR's English and Chinese names, which are neutral short names used by operating systems. Each source's own name is kept in its source line. A place appears if any source has it.
- **Trade-offs:** CLDR's short names may differ from a government's official name. The Chinese ministry's pages don't cover Hong Kong, Macao or Taiwan, so the page shows no Chinese mission there.
