# How Help Abroad works

This explains the page and its data step by step, for a reader who knows a little HTML. Excerpts give line numbers in `index.html`; `npm test` checks that each excerpt still matches those lines, with `...` standing for text left out.

## 1. The idea: copy, don't interpret

Emergency numbers and embassy addresses are safety information, so the page never writes its own. It shows lines copied from three official sources (GOV.UK, the US State Department and China's Ministry of Foreign Affairs), each under a link to the page it came from and the date that page was last updated. The work is in collecting those lines faithfully (sections 2 to 4); the page itself only shows them (sections 5 to 8).

## 2. Downloading the sources: `tools/fetch_sources.py`

Python's standard library only. It refuses any address that isn't `https://`, waits half a second between requests, and gives up on a request after 60 seconds. It saves the raw pages in `tools/cache/`, which isn't kept in the repository.

- **GOV.UK:** the Content API lists every travel advice country (`/api/content/foreign-travel-advice`), then gives each one as JSON, with its "Getting help" part as HTML.
- **State Department:** one JSON file of all its country records (`/api/CountryTravelInformation`).
- **China:** the ministry's country lists, one per continent, link to each country's pages. Some folders on that site are tiny pages that only redirect with a script (`window.location.href=...`); `get_page` follows those. On each country page the tool finds the link named 外交机构信息 (or 代表机构信息), then the page 我驻该国外交机构信息, which shows the embassy and links its consulates. It also downloads the 12308 hotline page.

## 3. Turning pages into data: `tools/build_data.py`

For each source, `build_data.py` finds the part that matters and turns its HTML into plain text with `text()`: line breaks for `<br>` and paragraphs, tags removed, entities like `&amp;` decoded, runs of spaces made single. Nothing else is changed.

- **GOV.UK:** the section from the heading whose id starts `emergency-services` to the next main heading. Each paragraph, list item and subheading becomes one line, so "Police: 17" stays exactly as published.
- **State Department:** the "Embassy and Consulate" block is a list of `<b>Label:</b> value` pairs, kept as pairs. From the Health and Safety sections, `us_dial_sentences()` keeps each sentence that says "dial" or "call" followed by a 2- to 4-digit number and is about an emergency, police, ambulance, fire, medical care or rescue.
- **China:** each mission page has a title (`<h1>`), a name in another language, and paragraphs, each paragraph becoming one line.

Each source names places its own way ("USA", "UnitedArabEmirates", "阿联酋"). The tool matches them to two-letter ISO 3166 codes through the English and Chinese names in Unicode CLDR (`data/names.json`), and through small hand-made tables (`UK_MAP`, `US_MAP`, `CN_MAP`) for the rest. It stops with an error if any name is left over, so no place is dropped quietly. One source entry can cover several places: GOV.UK's "St Helena, Ascension and Tristan da Cunha" is used for all three.

The result goes into `data/data.json` and then, with `--embed`, into the block at the end of `index.html`. Inside a `<script>` element the text `</` would end the element early, so it is written `<\/`, which JSON reads the same.

## 4. Checking the data

- `npm test` checks the block in the page equals `data/data.json`; every place has two names; every link matches its source's address pattern; dates look like dates; and 20 lines typed by hand from the official pages are found in the data.
- `tools/cross_check.py` compares GOV.UK's numbers with the short numbers in the State Department's sentences, as an independent second government. Where they differ, the page shows both, rather than choosing one.

## 5. The security policy

**index.html lines 5-5: the Content Security Policy**

```html
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-...'; style-src 'sha256-...'; base-uri 'none'; form-action 'none'; require-trusted-types-for 'script'">
```

`default-src 'none'` blocks every request. Only the script and style whose SHA-256 fingerprints are listed may run. The data block is `type="application/json"`, which browsers never run, so it needs no fingerprint. Links to official pages still work, because following a link isn't a request the page makes.

## 6. Making text safe on screen

**index.html lines 60-83: elements with text only, and safe links**

```js
// Make an element with plain text (never HTML).
function el(tag, text, className) {
  const e = document.createElement(tag);
  if (text) e.textContent = text;
  if (className) e.className = className;
  return e;
}

// A link to an official page. Only https links are made clickable; anything else is shown as text.
function link(url, label) {
  if (!/^https:\/\/[^\s]+$/.test(url)) return el("span", label || url);
  const a = el("a", label || url);
  a.href = url;
  a.rel = "noopener noreferrer";
  return a;
}
...
function lines(parent, list) {
```

All text, including everything copied from the sources, goes through `textContent`, so a source line that looked like HTML would be shown as text. Links are made only for `https` addresses, and `rel="noopener noreferrer"` stops the opened page from controlling this one or learning where the visitor came from.

## 7. What is shown

**index.html lines 162-177: choosing the sections**

```js
function show() {
  result.replaceChildren();
  const home = homeBox.value;
  const here = hereBox.value;
  if (!here || !DATA.places[here]) return;
  emergency(here);
  if ((home === "us" && here === "US") || (home === "cn" && here === "CN")) {
...
  } else if (home === "us") {
    usEmbassy(here);
  } else if (home === "cn") {
    cnMissions(here);
  } else {
...
  }
}
```

Emergency numbers come first, for everyone. `emergency()` shows GOV.UK's lines, then the State Department's sentences, and says so plainly when neither has any. `usEmbassy()` and `cnMissions()` show the embassy entries and the government's worldwide 24-hour line, or a sentence saying the source lists nothing for that place.

## 8. Starting

**index.html lines 179-196: reading the data once the page has loaded**

```js
// ---- The page ----
// The data block comes after this script, at the end of the page, so start once it is there.
document.addEventListener("DOMContentLoaded", () => {
  DATA = JSON.parse(document.getElementById("data").textContent);
...
  show();
});
</script>
```

The data is at the end of the file so that refreshing it never moves the lines of the script, and the excerpts above stay right. The page starts on a Chinese citizen in New Zealand: the China option is marked `selected` in the HTML, and the script sets the place box to `NZ` once the list is filled. To change the starting choice, change those two.

## 9. How to verify a line yourself

Choose a citizenship and a place, then open the link under any entry. The official page should show the same words. For the State Department, the link opens the raw record (JSON); its `travel_embassyAndConsulate` and `health` fields hold the text.

## 10. How to modify

- **Add a place name the tools can't match:** add it to `UK_MAP`, `US_MAP` or `CN_MAP` in `tools/build_data.py`.
- **Add a citizenship:** add a source to `fetch_sources.py`, a `build_...` function and a test pattern for its links, a `...Missions()` function in the page, and an `<option>` in the citizenship box. Add spot checks typed from that government's pages.
- **Change the look:** edit the `<style>` block, then run `node tests/page-check.mjs index.html --fix-fingerprints`.

## Standards and references

- [Content Security Policy Level 3](https://www.w3.org/TR/CSP3/) and [Trusted Types](https://w3c.github.io/trusted-types/dist/spec/)
- [ISO 3166-1](https://www.iso.org/iso-3166-country-codes.html) country codes, with names from [Unicode CLDR](https://cldr.unicode.org/)
- [GOV.UK Content API](https://content-api.publishing.service.gov.uk/), [State Department Consular Affairs data](https://cadataapi.state.gov/)
