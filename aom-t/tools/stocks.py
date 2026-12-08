#!/usr/bin/env python3
"""Aom-T stock data: prices, 6 months of daily closes, key financials and news for popular Thai stocks.
Writes one compact JSON (default: money/web/stocks.json). Source: Yahoo Finance public endpoints (delayed quotes).
Usage: python3 money/tools/stocks.py [out.json] [SYM ...]"""
import json, sys, time, math, urllib.request, urllib.parse, http.cookiejar, datetime, os

UNI = ("ADVANC AOT AWC BANPU BBL BDMS BEM BGRIM BH BJC BTS CBG CENTEL CPALL CPF CPN CRC DELTA EA EGCO GPSC GULF HMPRO "
       "IVL KBANK KTB KTC LH MINT MTC OR OSP PTT PTTEP PTTGC RATCH SCB SCC SCGP TISCO TOP TRUE TTB TU WHA "
       "AP BCP BLA CCET CHG COM7 DOHOME GLOBAL HANA ICHI JMART JMT KCE KKP MEGA PLANB QH SAWAD SPALI STA STGT "
       "THANI TIDLOR TLI TOA VGI BCH BAM M SIRI AMATA BEC CK ITC SJWD BTG AURA").split()

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", UA)]

def get(url, tries=3):
    for i in range(tries):
        try:
            return json.loads(op.open(url, timeout=20).read())
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(2 + 3 * i)

def crumb():
    try: op.open("https://fc.yahoo.com", timeout=15)
    except Exception: pass
    return op.open("https://query1.finance.yahoo.com/v1/test/getcrumb", timeout=15).read().decode()

def r(x, n=2):
    return None if x is None or not isinstance(x, (int, float)) or not math.isfinite(x) else round(x, n)

def raw(d, k):
    v = (d or {}).get(k)
    return v.get("raw") if isinstance(v, dict) else (v if isinstance(v, (int, float)) else None)

RISK = ("ขาดทุน", "กำไรลด", "กำไรหด", "กำไรวูบ", "ถูกชอร์ต", "ปรับลด", "ลดเป้า", "หั่นเป้า", "ขายสุทธิ", "ถูกขาย", "เทขาย",
        "ฟ้อง", "คดี", "ผิดนัด", "หนี้เสีย", "NPL", "ล้มละลาย", "ฟื้นฟูกิจการ", "ทุจริต", "กล่าวโทษ", "ลดปันผล", "งดจ่ายปันผล", "งดปันผล",
        "เพิ่มทุน", "ขึ้นเครื่องหมาย", "ห้ามซื้อขาย", "ถูกลดอันดับ", "ลดอันดับเครดิต", "ปิดโรงงาน", "เลิกจ้าง", "ขาดสภาพคล่อง")

def thai_news(sym, n=5):
    """newest Thai headlines that name the stock (Google News), with a red flag for words that usually mean risk"""
    import re, html, email.utils
    q = urllib.parse.quote(f'"{sym}" หุ้น when:30d')
    try:
        x = op.open(f"https://news.google.com/rss/search?q={q}&hl=th&gl=TH&ceid=TH:th", timeout=20).read().decode("utf-8", "replace")
    except Exception:
        return None
    out, seen = [], set()
    word = re.compile(r"(?<![A-Za-z0-9])" + re.escape(sym) + r"(?![A-Za-z0-9])")
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        t = re.search(r"<title>(.*?)</title>", it, re.S); l = re.search(r"<link>(.*?)</link>", it, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it); src = re.search(r"<source[^>]*>(.*?)</source>", it, re.S)
        if not (t and l and d): continue
        title = html.unescape(re.sub(r"<[^>]+>", "", t.group(1))).strip()
        sname = html.unescape(src.group(1)).strip() if src else ""
        if sname and title.endswith(" - " + sname): title = title[: -len(sname) - 3].strip()
        title = title.split(" | ")[0].strip()
        if not word.search(title) or sname.lower() in ("facebook", "youtube", "tiktok"): continue
        key = re.sub(r"\W+", "", title)[:30]
        if key in seen: continue
        seen.add(key)
        try: at = int(email.utils.parsedate_to_datetime(d.group(1)).timestamp())
        except Exception: continue
        link = html.unescape(l.group(1)).strip()
        out.append({"t": title[:200], "s": sname[:40], "at": at, "u": link if link.startswith("https://") else "", "r": 1 if any(w in title for w in RISK) else 0})
    out.sort(key=lambda n: -n["at"])
    return out[:n]

def one(sym, cr, old=None):
    y = sym + ".BK"
    ch = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{y}?range=1y&interval=1d")["chart"]["result"][0]
    m = ch["meta"]; q = ch["indicators"]["quote"][0]
    rows = [(t, c, l, h) for t, c, l, h in zip(ch.get("timestamp") or [], q["close"], q["low"], q["high"]) if c]
    if len(rows) < 30: raise ValueError("short history")
    closes = [c for _, c, _, _ in rows]
    ma = lambda n: sum(closes[-n:]) / min(n, len(closes))
    o = {"n": "", "p": r(m.get("regularMarketPrice")), "pc": r(closes[-2] if len(closes) > 1 and (rows[-1][0] + 7 * 3600) // 86400 >= (int(m.get("regularMarketTime") or 0) + 7 * 3600) // 86400 else closes[-1]),
         "t": int(m.get("regularMarketTime") or rows[-1][0]),
         "h52": r(max(h for *_, h in rows if h)), "l52": r(min(l for _, _, l, _ in rows if l)),
         "ma50": r(ma(50)), "ma200": r(ma(200)),
         "d": [r(c, 2) for c in closes[-60:]], "w": [r(c, 2) for c in closes[::-5][:53][::-1]]}
    o["n"] = (m.get("longName") or m.get("shortName") or sym).replace(" Public Company Limited", "").replace(" PCL", "")[:60]
    mods = "summaryDetail,defaultKeyStatistics,financialData,incomeStatementHistory,assetProfile"
    try:
        s = get(f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{y}?modules={mods}&crumb={urllib.parse.quote(cr)}")["quoteSummary"]["result"][0]
    except Exception:
        s = {}
    sd, ks, fd, ap = s.get("summaryDetail", {}), s.get("defaultKeyStatistics", {}), s.get("financialData", {}), s.get("assetProfile", {})
    pct = lambda v: r(v * 100, 1) if isinstance(v, (int, float)) else None
    o.update({"sec": ap.get("sector") or "", "ind": ap.get("industry") or "",
              "pe": r(raw(sd, "trailingPE"), 1), "fpe": r(raw(sd, "forwardPE"), 1), "pbv": r(raw(ks, "priceToBook"), 2),
              "dy": pct(raw(sd, "dividendYield")), "pay": pct(raw(sd, "payoutRatio")), "beta": r(raw(sd, "beta"), 2),
              "mcap": r((raw(sd, "marketCap") or 0) / 1e9, 1) or None,
              "roe": pct(raw(fd, "returnOnEquity")), "npm": pct(raw(fd, "profitMargins")), "de": r(raw(fd, "debtToEquity"), 0),
              "cr": r(raw(fd, "currentRatio"), 2), "rg": pct(raw(fd, "revenueGrowth")), "eg": pct(raw(fd, "earningsGrowth")),
              "fcf": r((raw(fd, "freeCashflow") or 0) / 1e9, 2) if raw(fd, "freeCashflow") is not None else None,
              "tgt": r(raw(fd, "targetMeanPrice")), "nan": raw(fd, "numberOfAnalystOpinions"),
              "vol": r((raw(sd, "averageVolume") or 0) * (o["p"] or 0) / 1e6, 1)})
    inc = (s.get("incomeStatementHistory") or {}).get("incomeStatementHistory") or []
    o["fy"] = [[str(datetime.datetime.fromtimestamp(raw(x, "endDate"), datetime.timezone.utc).year) if raw(x, "endDate") else "",
                r((raw(x, "totalRevenue") or 0) / 1e9, 2), r((raw(x, "netIncome") or 0) / 1e9, 2)] for x in inc[:4]][::-1]
    old = old or {}
    if old.get("na") and time.time() - old["na"] < 2 * 3600:   # news every 2 hours is plenty
        o["news"], o["na"] = old.get("news", []), old["na"]
    else:
        n = thai_news(sym)
        o["news"], o["na"] = (n, int(time.time())) if n is not None else (old.get("news", []), old.get("na"))
    return {k: v for k, v in o.items() if v not in (None, "", [])}

def quotes(syms):
    """light mode: price, previous close and time only (for frequent updates)"""
    Q = {}
    for sym in syms:
        try:
            m = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.BK?range=1d&interval=1d")["chart"]["result"][0]["meta"]
            p = r(m.get("regularMarketPrice"))
            if p: Q[sym] = [p, r(m.get("chartPreviousClose") or m.get("previousClose")), int(m.get("regularMarketTime") or 0)]
        except Exception: pass
        time.sleep(0.3)
    return Q

def main():
    if "--quotes" in sys.argv:
        out = sys.argv[sys.argv.index("--quotes") + 1]
        syms = [a.upper() for a in sys.argv[sys.argv.index("--quotes") + 2:]] or UNI
        doc = {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "q": quotes(syms)}
        json.dump(doc, open(out, "w"), separators=(",", ":")); print(f"wrote {out}: {len(doc['q'])} quotes"); return
    out = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".json") else os.path.join(os.path.dirname(__file__), "..", "web", "stocks.json")
    syms = [a.upper() for a in sys.argv[1:] if not a.endswith(".json")] or UNI
    old = {}
    try: old = json.load(open(out)).get("s", {})
    except Exception: pass
    cr = crumb(); bad = []
    S = dict(old) if syms is not UNI else {}   # a few named stocks: keep the rest of the file
    for i, sym in enumerate(syms):
        try:
            S[sym] = one(sym, cr, old.get(sym))
            if sym in old and old[sym].get("th"): S[sym]["th"] = old[sym]["th"]   # keep Thai notes written earlier
        except Exception as e:
            bad.append(sym)
            if sym in old: S[sym] = old[sym]
        time.sleep(0.4)
    doc = {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "src": "Yahoo Finance (ราคาล่าช้าราว 15-30 นาที)", "s": S}
    json.dump(doc, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {out}: {len(S)} stocks, {os.path.getsize(out)} bytes; failed: {' '.join(bad) or '-'}")

if __name__ == "__main__":
    main()
