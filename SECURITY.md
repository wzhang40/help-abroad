# Security

Help Abroad shows emergency numbers and embassy contacts copied from official sources. Its main risk is not an attack on the device but wrong information in an emergency, so both are covered here.

## What it protects against

- **Wrong or invented information.** Every line is copied word for word from an official government page, with a link to that page and its date. Nothing is reworded, merged or guessed. The build stops if a source names a place it can't match. Spot checks typed by hand from the official pages, and a comparison of two governments' emergency numbers, test the copying (see the README). Where the two governments differ, both are shown. The page tells readers to check the official page before relying on a number.
- **Text from the sources running as code.** Copied text is only ever written with `.textContent`, never as HTML. As a second lock, the Content Security Policy (line 5 of `index.html`) lets only the page's own script and styles run, matched by SHA-256 fingerprint, and `require-trusted-types-for 'script'` makes Chrome and Edge refuse to turn text into HTML. The data block is JSON with `</` escaped, so source text can't end it early.
- **Unsafe links.** Only `https` addresses become links, with `rel="noopener noreferrer"`. Embassy sites published as `http` are shown as text, not links. The tests check every link on the result.
- **Information leaving the device.** `default-src 'none'` blocks every request the page could make, `form-action 'none'` blocks forms, and the referrer policy is `no-referrer`. The choices (citizenship, place) are not saved or put in the address bar. The browser tests check that the only request is for the page itself.
- **Unwanted permissions.** No storage, cookies, clipboard, location, notifications or network calls. `npm test` checks the script for them.
- **Changed dependencies.** The page has none. The tools use Python's standard library only, download only over `https` with timeouts, and never pass downloaded text to a shell. The test tool (Playwright) is pinned with an integrity hash in `package-lock.json`, and the GitHub workflow pins its actions to commit SHAs, with read-only permissions.

## What it can't protect against

- **Out-of-date or wrong sources.** The page is a copy made on the dates it shows. Governments change numbers and move embassies, and some official pages were last edited years ago. A wrong line on an official page is copied as it is.
- **Missing coverage.** Only US and Chinese citizens; the US data lists one post per place; some places have no entry. The page says so in each case, but can't fill the gap.
- **A changed copy.** Someone could host a modified `index.html` with false numbers. Use the live page at wzhang40.github.io/help-abroad, or compare a downloaded file with the one in this repository.
- **Following a link.** The linked official pages are outside this project's control.
- **The browser and everything with power over it:** extensions, a compromised device.
- **Framing.** A web page can't forbid other sites from showing it inside a frame without a server header (`frame-ancestors`), which GitHub Pages doesn't send.

## Reporting a problem

Please report security problems, or a number or address that differs from its official source, privately. On GitHub, open this repository's **Security** tab and choose **Report a vulnerability**. If that option isn't there, open an issue (for a wrong number, an issue with the place and the official page is fine).
