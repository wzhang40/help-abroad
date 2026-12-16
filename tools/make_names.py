#!/usr/bin/env python3
"""Write data/names.json: English and Chinese names of places from Unicode CLDR.

One-time step. Get CLDR's territory names with
  npm pack cldr-localenames-full@49.0.0 && tar -xzf cldr-localenames-full-49.0.0.tgz
then run:  python3 tools/make_names.py path/to/package
"""
import json
import pathlib
import re
import sys

pkg = pathlib.Path(sys.argv[1])
out = {}
for lang in ("en", "zh"):
    t = json.loads((pkg / f"main/{lang}/territories.json").read_text(encoding="utf-8"))
    t = t["main"][lang]["localeDisplayNames"]["territories"]
    for key, name in t.items():
        code = key.split("-")[0]
        if not re.fullmatch("[A-Z]{2}", code) or code in ("EU", "EZ", "UN", "QO", "XA", "XB", "ZZ"):
            continue
        entry = out.setdefault(code, {})
        if key == code:
            entry[lang] = name
        else:
            entry.setdefault(lang + "_alt", []).append(name)
root = pathlib.Path(__file__).resolve().parent.parent
(root / "data/names.json").write_text(
    json.dumps({"source": "Unicode CLDR 49.0.0 (cldr-localenames-full), Unicode License v3", "names": out},
               ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
print(len(out), "places")
