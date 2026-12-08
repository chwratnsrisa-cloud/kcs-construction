#!/usr/bin/env python3
"""Put web/stocks.json into index.html as the built-in snapshot (between /*STK0*/ and /*STK0END*/). Run from money/."""
import json, re
d = json.load(open("web/stocks.json"))
assert d.get("s") and len(d["s"]) > 20
for x in d["s"].values():   # keep the page small: 3 headlines without links (fresh data brings the links)
    x["news"] = [{k: v for k, v in n.items() if k != "u"} for n in x.get("news", [])[:3]]
s = open("index.html").read()
a, b = s.index("/*STK0*/") + 8, s.index("/*STK0END*/")
js = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
open("index.html", "w").write(s[:a] + js + s[b:])
print("embedded", len(d["s"]), "stocks,", len(js), "bytes, at", d["at"])
