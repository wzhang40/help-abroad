#!/usr/bin/env python3
"""Compare the emergency numbers on the page (from GOV.UK) with the numbers the US State
Department's country records tell travellers to dial. A second, independent government
source: where both name a number, they should agree.

Run after build_data.py:  python3 tools/cross_check.py
Prints one line per place where the State Department names a number that GOV.UK doesn't.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "data/data.json").read_text(encoding="utf-8"))
records = json.loads((ROOT / "tools/cache/us/CountryTravelInformation.json").read_text())
by_url = {"https://cadataapi.state.gov/api/CountryTravelInformation/" + r["tag"]: r for r in records}

# "dial 112", "call 911", "dialing 15 or 112": short numbers (2 to 4 digits) after these verbs.
VERB = re.compile(r"\b(?:dial|dialing|call|calling)\s+((?:\d{2,4})(?:\s*(?:,|or|/)\s*\d{2,4})*)\b", re.I)

agree = differ = only_us = 0
for code, us in sorted(data["us"].items()):
    r = by_url[us["url"]]
    words = html.unescape(re.sub(r"<[^>]+>", " ", r.get("health", "") + " " + r.get("safety_and_security", "")))
    us_numbers = {n for m in VERB.finditer(words) for n in re.findall(r"\d{2,4}", m.group(1))}
    if not us_numbers:
        continue
    uk = data["emergency"].get(code)
    if not uk:
        only_us += 1
        print(f"{code} {data['places'][code]['en']}: no GOV.UK numbers; State Department names {sorted(us_numbers)}")
        continue
    uk_numbers = set(re.findall(r"(?<!\d)\d{2,4}(?!\d)", " ".join(uk["lines"])))
    missing = us_numbers - uk_numbers
    if missing:
        differ += 1
        print(f"{code} {data['places'][code]['en']}: State Department names {sorted(missing)}, not on GOV.UK ({' | '.join(uk['lines'])[:200]})")
    else:
        agree += 1
print(f"\nagree: {agree}, State Department names a number GOV.UK doesn't: {differ}, no GOV.UK entry: {only_us}")
