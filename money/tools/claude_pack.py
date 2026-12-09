#!/usr/bin/env python3
"""Aom-T: pack stock data for the Claude link's database.

Downloads what tools/stx.py published on the "data" branch and writes, into OUT_DIR, one JSON file per
database document (all under collection "mkt"):
  si0..si3  search list        sq0..sq3  prices of every stock
  stk, stk1, stk2, stk3  charts, financials and news: the stocks people added (KEY arguments) first, then popular ones
Usage: python3 tools/claude_pack.py OUT_DIR [KEY ...]     KEY like PTT, NVDA.US, 7203.T, ^N225, GC=F or BTC-USD (anything else is ignored)
"""
import json, os, re, sys, time, urllib.request

BASE = os.environ.get("AOMT_DATA", "https://raw.githubusercontent.com/aom-t/aom-t.github.io/data/")
CAP = 230000

KEY_RE = re.compile(r"[A-Z][A-Z0-9&\-]{0,9}(\.US)?|[A-Z0-9][A-Z0-9&\-]{0,9}\.(T|SS|SZ|HK|KS|TW|NS|AX|TO|SI|L|DE|PA|AS|SW)|\^[A-Z0-9]{2,8}(\.BK)?|[A-Z]{1,3}=F|[A-Z0-9]{2,6}-USD")   # as in stx.py
def hb(k):
    h = 5381
    for c in k: h = (h * 33 + ord(c)) & 0xffffffff
    return h

def get(path):
    for i in range(3):
        try:
            if not BASE.startswith("http"): return json.load(open(os.path.join(BASE, path)))
            return json.loads(urllib.request.urlopen(BASE + path + "?t=" + str(int(time.time())), timeout=30).read())
        except Exception:
            if i == 2: raise
            time.sleep(2 + 3 * i)

def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    want = []
    for a in sys.argv[2:]:
        for k in re.split(r"[\s,]+", a.upper().replace("^", "^")):
            if KEY_RE.fullmatch(k) and k not in want: want.append(k)
    want = want[:80]
    for i in range(4):
        for p in ("si", "sq"):
            d = get(f"claude/{p}{i}.json")
            json.dump(d, open(os.path.join(out, f"{p}{i}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    core = get("claude/core.json"); at = core.get("at")
    det, shards = {}, {}
    for k in want:
        b = f"{hb(k) % 256:02x}"
        if b not in shards:
            try: shards[b] = get(f"d/{b}.json").get("s") or {}
            except Exception: shards[b] = {}
        if k in shards[b]: det[k] = shards[b][k]
    for k, v in (core.get("s") or {}).items():
        if k not in det: det[k] = v
    docs, size = [{}], 0
    for k, v in det.items():
        if len(v.get("news") or []) > 8: v = dict(v, news=v["news"][:8])   # the database documents are small: the newest 8 headlines
        n = len(json.dumps(v, ensure_ascii=False).encode()) + len(k) + 4
        if size + n > CAP:
            if len(docs) == 4: break
            docs.append({}); size = 0
        docs[-1][k] = v; size += n
    for i in range(4):
        name = "stk" if i == 0 else f"stk{i}"
        json.dump({"v": 1, "at": at, "src": "Yahoo Finance (ราคาล่าช้าราว 15-30 นาที)", "s": docs[i] if i < len(docs) else {}},
                  open(os.path.join(out, name + ".json"), "w"), ensure_ascii=False, separators=(",", ":"))
    got = [k for k in want if k in det]
    print(f"packed {sum(len(d) for d in docs)} stocks with charts ({len(got)} of {len(want)} asked), at {at}; files: " + " ".join(sorted(os.listdir(out))))

if __name__ == "__main__":
    main()
