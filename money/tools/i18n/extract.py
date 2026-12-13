import re, json, sys
s = open("/home/user/kcs-construction/money/index.html", encoding="utf-8").read()
s = re.sub(r'data:[a-z/+]+;base64,[A-Za-z0-9+/=]+', '', s)
TH = re.compile(r'[฀-๿]')
# split on delimiters that end a piece of text in source: quotes, backticks, tags, interpolation, newline
parts = re.split(r'["\'`<>\n]|\$\{|\}', s)
seen = {}
for p in parts:
    if not TH.search(p): continue
    if re.search(r'\(\?[!=:]|\\[dsbw]|\|.*\|', p) and re.search(r'[()|\\]', p): continue   # regex source
    q = p.strip(" \t\r")
    q = re.sub(r'^[\s·:,;.+\-–]+(?=[฀-๿])', '', q)
    if not q or not TH.search(q): continue
    seen[q] = seen.get(q, 0) + 1
F = sorted(seen, key=lambda k: (-len(k), k))
json.dump(F, open("/tmp/claude-0/s/186562664521/scratchpad/i18n/frags.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(F), sum(len(x) for x in F), sum(1 for x in F if len(x) <= 3))
for x in F[:3]+F[-15:]: print(repr(x[:140]))
