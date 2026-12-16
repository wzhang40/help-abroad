# Lessons

What building this taught, especially surprises and mistakes. Lessons marked **(general)** are also in https://github.com/wzhang40/workbench/blob/main/LESSONS.md.

## Data

- **(general) Look for a government's open data before scraping its website.** travel.state.gov refused automated downloads, but the State Department publishes the same country information as JSON at cadataapi.state.gov. GOV.UK has a Content API that returns any page as JSON.
- **(general) A web page summariser is not a source of truth.** A summarising web reader said the Chinese ministry's US page lists a Houston consulate, which closed in 2020 and isn't on the page. Read the raw page for anything safety-critical.
- **(general) Two official sources disagree more than you'd expect.** GOV.UK and the State Department named different emergency numbers for 66 of 167 places, mostly through omissions (112, tourist police, hotlines) rather than contradictions. Showing both is safer than choosing.
- **Official sites move folders with tiny script-redirect pages.** The Chinese ministry's site uses `window.location.href=` pages; a redirect follower must only follow them on small pages, or it follows the search box's script.
- **Wording varies between countries on the same site.** Most pages say 外交机构信息; the Dominican Republic's says 代表机构信息. The build lists every country it couldn't read, so these are found.
- **A source's overseas territories hide under the parent country.** The Chinese consulates in Papeete, Saint-Denis and Willemstad are listed under France and the Netherlands; without a fix, a reader in Curaçao would see "no Chinese mission".

## Tools

- **(general) `toLowerCase()` can change a string's length.** The Turkish capital dotted I (İ) becomes two characters, so an index found in the lowercased text points to the wrong place in the original. page-check used this to find `</script>`, and with "TÜRKİYE" in the data it missed the page's script. Fixed with a case-insensitive search, here and in workbench/tools/page-check (commit 7483432).
- **page-check's `--fix-fingerprints` keeps other sources in `script-src`,** so a placeholder such as `'none'` stays and then fails the hash-only rule. Start a new page's policy without a placeholder.
