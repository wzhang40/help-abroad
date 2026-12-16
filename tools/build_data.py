#!/usr/bin/env python3
"""Turn the downloaded official pages (tools/cache/) into data/data.json, then put
that data inside index.html between the DATA markers.

Standard library only. Nothing is guessed: every text line shown on the page is
copied from an official source, with HTML tags removed and spaces tidied.

Run:  python3 tools/build_data.py            (needs tools/cache/ from fetch_sources.py)
      python3 tools/build_data.py --embed    (only copy data/data.json into index.html)
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "tools" / "cache"
DATA = ROOT / "data" / "data.json"
NAMES = ROOT / "data" / "names.json"
PAGE = ROOT / "index.html"
START, END = '<script type="application/json" id="data">', "</script>"

# Source names that are not plain English or Chinese country names, mapped to ISO 3166-1
# alpha-2 codes by hand. One source entry may cover several places.
UK_MAP = {
    "The Gambia": ["GM"], "St Helena, Ascension and Tristan da Cunha": ["SH", "AC", "TA"],
    "Federated States of Micronesia": ["FM"], "Trinidad and Tobago": ["TT"], "The Bahamas": ["BS"],
    "Bonaire/Sint Eustatius/Saba": ["BQ"], "Bosnia and Herzegovina": ["BA"], "USA": ["US"],
    "Congo": ["CG"], "Democratic Republic of the Congo": ["CD"], "Wallis and Futuna": ["WF"],
    "Pitcairn Island": ["PN"], "Antigua and Barbuda": ["AG"], "St Kitts and Nevis": ["KN"],
    "St Martin and St Barthélemy": ["MF", "BL"], "St Vincent and the Grenadines": ["VC"],
    "Turks and Caicos Islands": ["TC"], "Antarctica/British Antarctic Territory": ["AQ"],
    "South Georgia and the South Sandwich Islands": ["GS"], "Cook Islands, Tokelau and Niue": ["CK", "TK", "NU"],
    "São Tomé and Principe": ["ST"],
}
US_MAP = {
    "AntiguaandBarbuda": ["AG"], "BonaireSintEustatiusandSaba": ["BQ"], "BosniaandHerzegovina": ["BA"],
    "Burma": ["MM"], "CotedIvoire": ["CI"], "Curacao": ["CW"], "DemocraticRepublicoftheCongoDRC": ["CD"],
    "FrenchWestIndies": ["GP", "MQ", "BL", "MF"], "IsraeltheWestBankandGaza": ["IL", "PS"], "Macau": ["MO"],
    "Macedonia": ["MK"], "FederatedStatesOfMicronesia": ["FM"], "KoreaDemocraticPeoplesRepublicof": ["KP"],
    "RepublicoftheCongo": ["CG"], "RussianFederation": ["RU"], "SaintKittsandNevis": ["KN"],
    "SaintLucia": ["LC"], "SaintVincentandtheGrenadines": ["VC"], "SaoTomeandPrincipe": ["ST"],
    "SyrianArabRepublic": ["SY"], "TheGambia": ["GM"], "TrinidadandTobago": ["TT"],
    "TurksandCaicosIslands": ["TC"],
}
CN_MAP = {
    "阿联酋": ["AE"], "刚果(布)": ["CG"], "刚果(金)": ["CD"], "中非": ["CF"], "波黑": ["BA"],
    "多米尼加": ["DO"],  # the Dominican Republic; Dominica is 多米尼克
    "密克罗尼西亚联邦": ["FM"],
}

# Consulates that the ministry lists under a country but that sit in one of its overseas
# places, which have their own ISO code. Matched by the start of the consulate's title.
CN_ALSO_IN = {"驻威廉斯塔德总领事馆": "CW", "驻帕皮提领事馆": "PF", "驻圣但尼总领事馆": "RE"}

# Places the page offers as "current country" are those in at least one source. Antarctica
# has no emergency services; the US entry for it is kept because it says whom to call.


def norm(s):
    return re.sub(r"[^a-z]", "", s.lower().replace("&", "and"))


def text(fragment):
    """HTML fragment -> plain text: tags removed, entities decoded, spaces tidied."""
    fragment = re.sub(r"<br\s*/?>", "\n", fragment, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", "", fragment))
    t = t.replace("　", " ").replace("\xa0", " ")
    lines = [re.sub(r"[ \t\r\f\v]+", " ", x).strip() for x in t.split("\n")]
    return "\n".join(x for x in lines if x)


def load_names():
    """English and Chinese names of each place, from Unicode CLDR (data/names.json)."""
    return json.loads(NAMES.read_text(encoding="utf-8"))["names"]


def matcher(names, lang):
    table = {}
    for code, n in names.items():
        for v in [n[lang]] + n.get(lang + "_alt", []):
            table.setdefault(norm(v) if lang == "en" else v, code)
    return table


def build_uk(names):
    en = matcher(names, "en")
    index = json.loads((CACHE / "uk/index.json").read_text())
    out, unmatched = {}, []
    for child in index["links"]["children"]:
        country = child["details"]["country"]
        codes = UK_MAP.get(country["name"]) or ([en[norm(country["name"])]] if norm(country["name"]) in en else None)
        if not codes:
            unmatched.append(country["name"])
            continue
        doc = json.loads((CACHE / f"uk/{country['slug']}.json").read_text())
        parts = [p for p in doc["details"].get("parts", []) if p["slug"] == "getting-help"]
        lines = []
        if parts:
            # The section starts at a heading whose id begins "emergency-services" and runs
            # to the next level-2 heading.
            m = re.search(r'<h[23] id="emergency-services[^"]*">.*?</h[23]>(.*?)(?=<h2|\Z)', parts[0]["body"], re.S)
            if m:
                for block in re.findall(r"<(?:p|li|h3)[^>]*>(.*?)</(?:p|li|h3)>", m.group(1), re.S):
                    t = text(block)
                    if t:
                        lines.append(t)
        entry = {
            "name": country["name"],
            "url": "https://www.gov.uk/foreign-travel-advice/" + country["slug"] + "/getting-help",
            "updated": doc.get("public_updated_at", "")[:10],
            "lines": lines,
        }
        for c in codes:
            out[c] = entry
    return out, unmatched


US_FIELDS = ["Embassy Name", "Street Address", "Phone", "Emergency Phone", "Fax", "Email", "Web"]


def build_us(names):
    en = matcher(names, "en")
    records = json.loads((CACHE / "us/CountryTravelInformation.json").read_text())
    out, unmatched = {}, []
    for r in records:
        area = r["geopoliticalarea"]
        codes = US_MAP.get(area) or ([en[norm(area)]] if norm(area) in en else None)
        if not codes:
            unmatched.append(area)
            continue
        block = r.get("travel_embassyAndConsulate") or ""
        # Fields look like <b>Phone:</b> value <br/> ... ; one record may list several posts.
        pieces = re.split(r"<b>\s*([A-Za-z ]+):\s*</b>", block)
        posts, cur = [], None
        intro = text(pieces[0])
        for label, value in zip(pieces[1::2], pieces[2::2]):
            label = label.strip()
            if label == "Embassy Name" or cur is None:
                cur = []
                posts.append(cur)
            cur.append([label, text(value)])
        entry = {
            "name": area,
            "url": "https://cadataapi.state.gov/api/CountryTravelInformation/" + r["tag"],
            "updated": re.sub(r"^Last Updated:\s*", "", r.get("last_update_date", "")).strip(),
            "intro": intro,
            "posts": [[f for f in p if f[1]] for p in posts],
            "dial": us_dial_sentences(r),
        }
        for c in codes:
            out[c] = entry
    return out, unmatched


# A sentence that tells the reader to dial or call a 2- to 4-digit number, about an emergency.
DIAL = re.compile(r"\b(?:dial|dialing|call|calling)\s+\d{2,4}\b", re.I)
ABOUT = re.compile(r"emergenc|police|ambulance|fire|medical|rescue", re.I)


def us_dial_sentences(record):
    """Sentences from the State Department's Health and Safety sections that give an
    emergency number: a second government's word on the same numbers."""
    words = text(record.get("health", "") + "\n" + record.get("safety_and_security", ""))
    words = words.replace("\u202f", " ")
    # Split into sentences, but not after "U.S." or "e.g.".
    sentences = re.split(r"(?<!U\.S\.)(?<!e\.g\.)(?<=[.!?])\s+|\n", words)
    out = []
    for s in sentences:
        s = re.sub(r"\s+([.,])", r"\1", s.strip())
        if DIAL.search(s) and ABOUT.search(s) and s not in out:
            out.append(s)
    return out


def cn_page(path):
    """One MFA mission page -> title, English title, lines of the body."""
    s = (CACHE / path).read_text(encoding="utf-8", errors="replace")
    det = re.search(r'<div class="news-details">(.*?)(?:<div class="newsBd">|<div class="news-foot")', s, re.S)
    if not det:
        return None
    d = det.group(1)
    h1 = re.search(r"<h1>(.*?)</h1>", d, re.S)
    if not h1:
        return None
    # The mission's name in another language (English, or the local language), if given.
    sub = re.search(r'<p class="(?:time|subdoctitle)">([^<]*[^\W\d_][^<]*)</p>', d)
    body = re.search(r'<div class="news-main"[^>]*>(.*)', d, re.S)
    lines = []
    for block in re.findall(r"<p[^>]*>(.*?)</p>", body.group(1) if body else "", re.S):
        t = text(block)
        if t:
            lines.append(t)
    return {"title": text(h1.group(1)), "subtitle": text(sub.group(1)) if sub else "", "lines": lines}


def build_cn(names):
    zh = matcher(names, "zh")
    manifest = json.loads((CACHE / "cn/manifest.json").read_text(encoding="utf-8"))
    out, unmatched, problems = {}, [], []
    for e in manifest:
        codes = CN_MAP.get(e["name"]) or ([zh[e["name"]]] if e["name"] in zh else None)
        if not codes:
            unmatched.append(e["name"])
            continue
        if "error" in e:
            problems.append((e["name"], e["error"]))
            continue
        missions = []
        main = cn_page(e["file"])
        if main:
            main["url"] = e["url"]
            missions.append(main)
        for c in e["consulates"]:
            p = cn_page(c["file"])
            if p:
                p["url"] = c["url"]
                missions.append(p)
            else:
                problems.append((e["name"], "unreadable " + c["url"]))
        entry = {"name": e["name"], "url": e["url"], "missions": missions}
        for c in codes:
            out[c] = entry
        for m in missions:
            for prefix, code in CN_ALSO_IN.items():
                if m["title"].startswith(prefix):
                    out.setdefault(code, {"name": e["name"], "url": e["url"], "missions": []})["missions"].append(m)
    found = {m["title"].split("（")[0] for v in out.values() for m in v["missions"]}
    for prefix in CN_ALSO_IN:
        if prefix not in found:
            problems.append(("CN_ALSO_IN", "no consulate titled " + prefix))
    return out, unmatched, problems


def build_hotlines(us):
    """The two governments' worldwide 24-hour numbers, copied from the same sources."""
    cn_html = (CACHE / "cn/hotline.html").read_text(encoding="utf-8")
    body = text(re.sub(r"<script.*?</script>|<style.*?</style>", "", cn_html, flags=re.S))
    m = re.search(r"[^。\n]*拨打[^。\n]*12308[^。\n]*。", body)
    if not m:
        sys.exit("The 12308 hotline sentence was not found on the MFA page.")
    aq = us.get("AQ")
    us_line = [v for k, v in aq["posts"][0] if k == "Emergency Phone"] if aq else []
    if not us_line or "1-888-407-4747" not in us_line[0]:
        sys.exit("The State Department's worldwide numbers were not found in the Antarctica record.")
    return {
        "cn": {"text": m.group(0).strip(), "url": (CACHE / "cn/hotline.url").read_text().strip()},
        "us": {"text": us_line[0], "url": aq["url"]},
    }


def embed():
    data = DATA.read_text(encoding="utf-8")
    # "</" must not appear inside the script element; JSON allows "<\/".
    data = data.replace("</", "<\\/")
    page = PAGE.read_text(encoding="utf-8")
    a = page.index(START) + len(START)
    b = page.index(END, a)
    PAGE.write_text(page[:a] + "\n" + data.strip() + "\n" + page[b:], encoding="utf-8")


def main():
    if sys.argv[1:] == ["--embed"]:
        embed()
        return
    names = load_names()
    fetched = json.loads((CACHE / "fetched.json").read_text())
    uk, uk_un = build_uk(names)
    us, us_un = build_us(names)
    cn, cn_un, cn_problems = build_cn(names)
    report = {"unmatched_uk": uk_un, "unmatched_us": us_un, "unmatched_cn": cn_un, "cn_problems": cn_problems}
    print(json.dumps(report, ensure_ascii=False, indent=1), file=sys.stderr)
    if uk_un or us_un or cn_un:
        sys.exit("Some source names have no ISO code: add them to the *_MAP tables.")
    codes = sorted(set(uk) | set(us) | set(cn))
    data = {
        "checked": fetched,
        "places": {c: {"en": names[c]["en"], "zh": names[c]["zh"]} for c in codes},
        "emergency": uk,
        "us": us,
        "cn": cn,
        "hotlines": build_hotlines(us),
    }
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    embed()
    print(f"{len(codes)} places; emergency {len(uk)}, US {len(us)}, China {len(cn)}", file=sys.stderr)


if __name__ == "__main__":
    main()
