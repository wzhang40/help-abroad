#!/usr/bin/env python3
"""Download the official source pages into tools/cache/ (not committed).

Standard library only. HTTPS only, with timeouts and a pause between requests.
Run:  python3 tools/fetch_sources.py [us] [uk] [cn]
Then: python3 tools/build_data.py
"""
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

CACHE = pathlib.Path(__file__).resolve().parent / "cache"
PAUSE = 0.5  # seconds between requests, to be polite to the government servers
TIMEOUT = 60

US_API = "https://cadataapi.state.gov/api/CountryTravelInformation"
UK_INDEX = "https://www.gov.uk/api/content/foreign-travel-advice"
CN_ROOT = "https://www.mfa.gov.cn/web/gjhdq_676201/gj_676203/"
CN_HOTLINE = "https://cs.mfa.gov.cn/zggmcgx/lsbhyxz/12308lbrx/"
CN_CONTINENTS = ["yz_676205", "fz_677316", "oz_678770", "bmz_679954", "nmz_680924", "dyz_681240"]


def get(url):
    if not url.startswith("https://"):
        raise ValueError("refusing non-https URL: " + url)
    time.sleep(PAUSE)
    req = urllib.request.Request(url, headers={"User-Agent": "help-abroad data refresh (python urllib)"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def save(name, body):
    path = CACHE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    return path


def fetch_us():
    save("us/CountryTravelInformation.json", get(US_API))


def fetch_uk():
    index = json.loads(save("uk/index.json", get(UK_INDEX)).read_text())
    for child in index["links"]["children"]:
        slug = child["details"]["country"]["slug"]
        save(f"uk/{slug}.json", get("https://www.gov.uk/api/content/foreign-travel-advice/" + slug))
        print("uk", slug, file=sys.stderr)


def js_redirect(html):
    """The MFA site moves some folders with a tiny page holding only a script redirect."""
    if len(html) > 3000:
        return None
    m = re.search(r'location\.href\s*=\s*"([^"]+)"', html)
    return m.group(1) if m else None


def get_page(url):
    """Follow the MFA site's JavaScript redirects (at most 3)."""
    for _ in range(4):
        html = get(url).decode("utf-8", "replace")
        nxt = js_redirect(html)
        if not nxt:
            return url, html
        url = urllib.parse.urljoin(url, nxt)
    raise RuntimeError("too many redirects at " + url)


def fetch_cn():
    url, html = get_page(CN_HOTLINE)
    save("cn/hotline.html", html.encode("utf-8"))
    save("cn/hotline.url", url.encode("utf-8"))
    manifest = []
    for cont in CN_CONTINENTS:
        cont_url = CN_ROOT + cont + "/"
        _, html = get_page(cont_url)
        countries = re.findall(r'href="\./(1206_\d+)/"[^>]*>([^<]+)<', html)
        for code, name in countries:
            country_url = cont_url + code + "/"
            url, html = get_page(country_url)
            m = re.search(r'href="([^"]+)"[^>]*>\s*(?:外交|代表)机构信息\s*<', html)
            if not m:
                manifest.append({"name": name, "country_url": country_url, "error": "no 外交机构信息 link"})
                continue
            mission_url, html = get_page(urllib.parse.urljoin(url, m.group(1)))
            if not re.search("我驻该国(?:外交|代表)机构信息", html):
                manifest.append({"name": name, "country_url": country_url, "error": "no 我驻该国外交机构信息 page"})
                continue
            entry = {"name": name, "country_url": country_url, "url": mission_url,
                     "file": f"cn/{code}.html", "consulates": []}
            save(entry["file"], html.encode("utf-8"))
            for href, title in re.findall(r'<a href="(\./\d{6}/t\d+_\d+\.shtml)"[^>]*>([^<]+)</a>', html):
                curl = urllib.parse.urljoin(mission_url, href)
                cfile = f"cn/{code}_{href.split('/')[-1].replace('.shtml', '')}.html"
                save(cfile, get(curl))
                entry["consulates"].append({"title": title, "url": curl, "file": cfile})
            manifest.append(entry)
            print("cn", name, len(entry["consulates"]), file=sys.stderr)
    save("cn/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1).encode("utf-8"))


if __name__ == "__main__":
    which = sys.argv[1:] or ["us", "uk", "cn"]
    for w in which:
        {"us": fetch_us, "uk": fetch_uk, "cn": fetch_cn}[w]()
    stamp = CACHE / "fetched.json"
    dates = json.loads(stamp.read_text()) if stamp.exists() else {}
    dates.update({w: time.strftime("%Y-%m-%d", time.gmtime()) for w in which})
    save("fetched.json", json.dumps(dates, indent=1).encode())
