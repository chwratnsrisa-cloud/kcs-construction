#!/usr/bin/env python3
"""Aom-T: every Thai stock (SET, mai, DRs) and every US stock, for "หุ้นของฉัน".

Writes into DATA_DIR (and reads what an earlier run left there):
  i.json            search list  {"x": [[key, name, market], ...]}   market: T Thai, D Thai DR, U US stock, E US ETF
  q/NN.json         prices and quick numbers for every stock, 32 files by hash(key)
  d/XX.json         chart, financials and news, 256 files by hash(key); refreshed a slice per run
  c/XX.json         candles for the technical chart (same 256 buckets): {"s": {key: {"n": decimals, "d": series (about 1 year daily),
                    "w": series (about 2 years weekly), "at": time}}}; see pack_bars for the series format
  claude/*.json     the same packed into a few documents for the Claude link
Keys: Thai stocks as on SET ("PTT", "NVDA80"); US stocks with ".US" ("NVDA.US"); everything else as Yahoo writes it:
  world stocks with their exchange ("7203.T", "0700.HK"), indices "^N225", commodities "GC=F", crypto "BTC-USD".
  markets: T Thai, D Thai DR, U US stock, E US ETF, G world stock, I index, C commodity, K crypto.
Prices stay in the currency the market quotes (GBp = pence, USX = US cents); q files carry each quote's currency
  and "fxm": baht for one unit of every currency seen, from Yahoo's XXXTHB=X rates, with "fat" (when).
Usage: python3 tools/stx.py DATA_DIR [--deep N]
"""
import json, os, sys, re, time, math, datetime, urllib.request, urllib.parse, html, email.utils

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stocks as Y   # Yahoo helpers, Thai news, the popular Thai list

NQ, ND = 32, 256
ETF = ("SPY VOO IVV VTI QQQ QQQM VT VEA VWO VXUS SCHD VIG VYM DGRO JEPI JEPQ SCHG VUG IWM DIA XLK XLF XLE XLV SMH SOXX "
       "ARKK GLD IAU SLV TLT BND AGG IBIT VNQ EEM EFA IEMG ITOT SPLG RSP MGK VGT XLY XLP XLI XLU COWZ "
       "USO BNO UNG CPER EWJ EWH MCHI FXI EWY EWT INDA EWU EWG EWQ EWL EWA EWC EWS").split()
US_CORE = ("NVDA AAPL MSFT GOOGL AMZN META TSLA AVGO BRK-B TSM LLY JPM V MA NFLX COST WMT KO PEP MCD DIS NKE SBUX "
           "AMD INTC QCOM ORCL CRM ADBE PLTR UBER ABNB SHOP PYPL JNJ PG XOM UNH BAC HD").split()
# world exchanges: Yahoo screener code, symbol suffix, how many (largest first), currencies the company may report in
WORLD = [("JPX", ".T", 60, "JPY"), ("SHH", ".SS", 40, "CNY"), ("SHZ", ".SZ", 30, "CNY"), ("HKG", ".HK", 50, "HKD CNY USD"),
         ("KSC", ".KS", 40, "KRW"), ("TAI", ".TW", 40, "TWD"), ("NSI", ".NS", 50, "INR"), ("LSE", ".L", 50, "GBP USD"),
         ("PAR", ".PA", 40, "EUR USD"), ("AMS", ".AS", 25, "EUR USD"), ("EBS", ".SW", 30, "CHF USD"), ("ASX", ".AX", 40, "AUD USD"),
         ("SES", ".SI", 30, "SGD"), ("TOR", ".TO", 40, "CAD USD"), ("GER", ".DE", 40, "EUR")]
# order matters: a company is kept on the first exchange it is found on, so home exchanges come before Toronto and Xetra,
# which list many other countries' companies too
# home companies that report in dollars although a US copy of them trades too
USD_HOME = set("ULVR.L SHEL.L AZN.L HSBA.L BP.L RIO.L GLEN.L TTE.PA NOVN.SW ABBN.SW UBSG.SW BHP.AX RIO.AX WDS.AX SHOP.TO BN.TO BAM.TO TRI.TO "
               "NTR.TO AEM.TO WPM.TO FNV.TO ABX.TO ASML.AS".split())
# not companies: name (Thai first, for Thai search), news search words (Thai, English)
FIXED = {
    "C": [("GC=F", "ทองคำโลก Gold (COMEX)", "ราคาทองคำโลก", "gold price"), ("SI=F", "เงิน Silver (COMEX)", "ราคาแร่เงิน", "silver price"),
          ("PL=F", "แพลทินัม Platinum (NYMEX)", "ราคาแพลทินัม", "platinum price"), ("HG=F", "ทองแดง Copper (COMEX)", "ราคาทองแดง", "copper price"),
          ("ALI=F", "อะลูมิเนียม Aluminum (COMEX)", "ราคาอะลูมิเนียม", "aluminum price"), ("CL=F", "น้ำมันดิบ WTI Crude Oil (NYMEX)", "ราคาน้ำมันดิบ", "oil price WTI"),
          ("BZ=F", "น้ำมันดิบเบรนต์ Brent Crude (ICE)", "น้ำมันเบรนท์", "Brent crude"), ("NG=F", "ก๊าซธรรมชาติ Natural Gas (NYMEX)", "ราคาก๊าซธรรมชาติ", "natural gas price"),
          ("ZC=F", "ข้าวโพด Corn (CBOT)", "ราคาข้าวโพด", "corn futures"), ("ZW=F", "ข้าวสาลี Wheat (CBOT)", "ราคาข้าวสาลี", "wheat futures"),
          ("ZS=F", "ถั่วเหลือง Soybeans (CBOT)", "ราคาถั่วเหลือง", "soybean futures"), ("ZR=F", "ข้าว Rough Rice (CBOT)", "ราคาข้าว ส่งออก", "rice prices"),
          ("KC=F", "กาแฟ Coffee (ICE)", "ราคากาแฟ", "coffee futures"), ("SB=F", "น้ำตาล Sugar (ICE)", "ราคาน้ำตาล", "sugar futures"),
          ("CC=F", "โกโก้ Cocoa (ICE)", "ราคาโกโก้", "cocoa futures")],
    "I": [("^SET.BK", "ดัชนี SET ตลาดหุ้นไทย", "ดัชนี SET", "Thai stocks SET index"), ("^GSPC", "ดัชนี S&P 500 อเมริกา", "S&P 500", "S&P 500"),
          ("^NDX", "ดัชนี Nasdaq 100 อเมริกา", "Nasdaq", "Nasdaq 100"), ("^DJI", "ดัชนี Dow Jones อเมริกา", "ดาวโจนส์", "Dow Jones"),
          ("^N225", "ดัชนี Nikkei 225 ญี่ปุ่น", "นิกเคอิ", "Nikkei 225"), ("^HSI", "ดัชนี Hang Seng ฮ่องกง", "ฮั่งเส็ง", "Hang Seng index"),
          ("000001.SS", "ดัชนี Shanghai Composite จีน", "ตลาดหุ้นเซี่ยงไฮ้", "Shanghai Composite"), ("^KS11", "ดัชนี KOSPI เกาหลีใต้", "ตลาดหุ้นเกาหลี KOSPI", "KOSPI"),
          ("^TWII", "ดัชนี TAIEX ไต้หวัน", "ตลาดหุ้นไต้หวัน", "Taiwan stocks TAIEX"), ("^NSEI", "ดัชนี Nifty 50 อินเดีย", "ตลาดหุ้นอินเดีย", "Nifty 50"),
          ("^FTSE", "ดัชนี FTSE 100 อังกฤษ", "ตลาดหุ้นลอนดอน", "FTSE 100"), ("^GDAXI", "ดัชนี DAX เยอรมนี", "ตลาดหุ้นเยอรมนี", "DAX index"),
          ("^FCHI", "ดัชนี CAC 40 ฝรั่งเศส", "ตลาดหุ้นฝรั่งเศส", "CAC 40"), ("^SSMI", "ดัชนี SMI สวิตเซอร์แลนด์", "ตลาดหุ้นสวิส", "Swiss SMI index"),
          ("^AXJO", "ดัชนี ASX 200 ออสเตรเลีย", "ตลาดหุ้นออสเตรเลีย", "ASX 200"), ("^GSPTSE", "ดัชนี S&P/TSX แคนาดา", "ตลาดหุ้นแคนาดา", "TSX index"),
          ("^STI", "ดัชนี STI สิงคโปร์", "ตลาดหุ้นสิงคโปร์", "Straits Times Index")],
    "K": [("BTC-USD", "บิตคอยน์ Bitcoin", "บิตคอยน์", "Bitcoin"), ("ETH-USD", "อีเธอเรียม Ethereum", "อีเธอเรียม", "Ethereum"),
          ("SOL-USD", "โซลานา Solana", "Solana", "Solana crypto"), ("BNB-USD", "BNB", "BNB", "BNB crypto"), ("XRP-USD", "XRP", "XRP", "XRP crypto"),
          ("ADA-USD", "คาร์ดาโน Cardano", "Cardano", "Cardano crypto"), ("DOGE-USD", "ดอจคอยน์ Dogecoin", "Dogecoin", "Dogecoin")]}
FIXQ = {k: (th, en) for g in FIXED.values() for k, n, th, en in g}
# Thai gold: the Gold Traders Association's own bar price (96.5%, selling price), from its public website; never worked out from world gold
TG, TGN = "THGOLD", "ทองคำแท่ง 96.5% สมาคมค้าทองคำ"
FIXQ[TG] = ("ราคาทองคำวันนี้ สมาคมค้าทองคำ", "gold price")
KEY_RE = re.compile(r"[A-Z][A-Z0-9&\-]{0,9}(\.US)?|[A-Z0-9][A-Z0-9&\-]{0,9}\.(T|SS|SZ|HK|KS|TW|NS|AX|TO|SI|L|DE|PA|AS|SW)|\^[A-Z0-9]{2,8}(\.BK)?|[A-Z]{1,3}=F|[A-Z0-9]{2,6}-USD")
def plain(k): return "^" in k or "=" in k or k.endswith("-USD") or bool(re.search(r"\.[A-Z]{1,2}$", k)) and not k.endswith(".US")
CORE = ["GC=F", "CL=F", "BTC-USD", "^SET.BK", "^GSPC", "7203.T", "2330.TW", "0700.HK"] + Y.UNI + [s + ".US" for s in US_CORE + ETF[:12]]
GENERIC = {"the", "first", "american", "united", "general", "international", "national", "global", "new", "bank", "great",
           "western", "southern", "northern", "eastern", "royal", "capital", "group", "trust", "invesco", "ishares", "vanguard", "spdr"}
EN_RISK = ("lawsuit", "sues ", "sued", "probe", "investigation", "fraud", "downgrade", "bankrupt", "chapter 11", "recall", "layoff",
           "job cuts", "cuts forecast", "cuts outlook", "lowers guidance", "cuts guidance", "slashes", "misses", "sec charges", "delist",
           "default", "short seller", "dilution", "share offering", "accounting", "antitrust", "fined", "penalty", "warning")
EN_GOOD = ("beats", "record", "upgrade", "raises guidance", "raises outlook", "raises forecast", "surge", "soars", "jumps", "rallies",
           "buyback", "dividend increase", "hikes dividend", "all-time high", "wins contract", "approval", "approved", "partnership")
TH_GOOD = ("กำไรเพิ่ม", "กำไรโต", "กำไรพุ่ง", "พุ่ง", "นิวไฮ", "ทะยาน", "ทุบสถิติ", "สูงสุดเป็นประวัติการณ์", "ปันผลเพิ่ม", "ได้งาน",
           "คว้างาน", "ชนะประมูล", "อัปเกรด", "ปรับเป้าขึ้น", "ฟื้นตัว", "โตแรง", "เติบโต", "ซื้อหุ้นคืน", "ได้รับอนุมัติ",
           "เชียร์", "แนะนำซื้อ", "น่าลงทุน", "อัพไซด์", "อัปไซด์", "ขึ้นเป้า", "ปรับขึ้นเป้า")
TH_WARN = ("ร่วง", "ดิ่ง", "ฉุด", "ทรุด", "วูบ", "ผวา", "หั่น", "เลื่อนงบ", "ติดลบ", "แผ่ว", "กดดัน")
EN_WARN = ("plunge", "tumble", "slump", "sinks", "falls", "drops", "cuts price target", "downgrade", "delay", "probe", "sell-off", "selloff")

def tone(n):
    """r: worth a careful look, g: good news; the rest is neutral"""
    t = n.get("t", ""); low = t.lower()
    r = n.get("r") or any(w in t for w in TH_WARN + Y.RISK) or any(w in low for w in EN_WARN + EN_RISK)
    n["r"] = 1 if r else 0
    n["g"] = 0 if r else 1 if any(w in t for w in TH_GOOD) or any(w in low for w in EN_GOOD) else 0
    return n
NEWS_DAYS, NEWS_KEEP = 5, 15

def hb(k):
    h = 5381
    for c in k: h = (h * 33 + ord(c)) & 0xffffffff
    return h

def ysym(k): return k[:-3] if k.endswith(".US") else k if plain(k) else k + ".BK"
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def jload(p, d=None):
    try: return json.load(open(p))
    except Exception: return d
def jsave(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".tmp", "w") as f: json.dump(o, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(p + ".tmp", p)

def nm(n, s):
    n = html.unescape(str(n or s)).strip()
    n = re.sub(r"\s+(Common Stock|Ordinary Shares|Class [A-C] (Common|Ordinary|Subordinate)[\w ]*|Common Shares[\w ,.]*|American Depositary Shares[\w ,.()]*|"
               r"Depositary Shares[\w ,.()]*|Sponsored ADR[\w ,.()]*|ADS[\w ,.()]*)$", "", n, flags=re.I)
    for a, b in ((" Public Company Limited", ""), (" Public Co., Ltd.", ""), (" Public Co Ltd", ""), (" PCL", ""), (" Corporation", " Corp"),
                 (" Incorporated", " Inc"), (" Inc.", " Inc"), (" Holdings", " Hldgs"), (" Company", " Co")):
        n = n.replace(a, b)
    return re.sub(r"\s+", " ", n).strip(" ,.")[:36] or s

# ---------- who is on the list ----------
def universe(cr):
    th, off = [], 0
    while off < 4000:
        body = json.dumps({"size": 250, "offset": off, "sortField": "intradaymarketcap", "sortType": "DESC", "quoteType": "EQUITY",
                           "query": {"operator": "AND", "operands": [{"operator": "eq", "operands": ["exchange", "SET"]}]}}).encode()
        rq = urllib.request.Request("https://query1.finance.yahoo.com/v1/finance/screener?crumb=" + urllib.parse.quote(cr), data=body,
                                    headers={"Content-Type": "application/json"})
        res = json.loads(Y.op.open(rq, timeout=30).read())["finance"]["result"][0]["quotes"]
        th += res; off += 250
        if len(res) < 250: break
        time.sleep(0.5)
    T, D = [], []
    for x in th:
        s = (x.get("symbol") or "")[:-3]
        if not re.fullmatch(r"[A-Z][A-Z0-9&\-]{0,9}", s) or re.search(r"-(R|F|Q)$", s): continue   # NVDR and foreign-board copies
        dr = "_DR" in (x.get("shortName") or "")
        (D if dr else T).append([s, nm(x.get("longName") or x.get("shortName"), s), "D" if dr else "T"])
    rq = urllib.request.Request("https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=10000&download=true", headers={"User-Agent": Y.UA, "Accept": "application/json"})
    rows = json.loads(urllib.request.build_opener().open(rq, timeout=60).read())["data"]["rows"]
    def mc(r):
        try: return float(r.get("marketCap") or 0)
        except Exception: return 0
    U = []
    for r in sorted(rows, key=lambda r: -mc(r)):
        s = (r.get("symbol") or "").strip().replace("/", "-")
        if not re.fullmatch(r"[A-Z][A-Z0-9\-]{0,7}", s) or mc(r) <= 0: continue
        U.append([s + ".US", nm(r.get("name"), s), "U"])
    try:
        en = {x["symbol"]: x.get("longName") or x.get("shortName") for x in Y.get("https://query1.finance.yahoo.com/v7/finance/quote?symbols=" + ",".join(ETF) + "&crumb=" + urllib.parse.quote(cr))["quoteResponse"]["result"]}
    except Exception:
        en = {}
    E = [[s + ".US", nm(en.get(s), s), "E"] for s in ETF]
    if len(T) < 300 or len(U) < 2000: raise RuntimeError(f"list too short: {len(T)} Thai, {len(U)} US")
    try: G = world(cr, {r[0][:-3] for r in U}, {key_name(r[1]) for r in U})
    except Exception as e: print("world list failed:", e); G = []
    F = [[k, n, g] for g, rows in FIXED.items() for k, n, _, _ in rows]
    seen, out = set(), []
    for r in T + U + E + D + G + F:
        if r[0] not in seen: seen.add(r[0]); out.append(r)
    return out

def key_name(n):
    n = re.sub(r"[^a-z0-9 ]", " ", (n or "").lower())
    w = [x for x in n.split() if x not in ("inc", "corp", "co", "ltd", "plc", "sa", "se", "ag", "nv", "the", "limited", "corporation", "company", "hldgs", "holdings", "group", "class", "a", "b")]
    return " ".join(w[:3])

def world(cr, us_sym, us_names):
    """the biggest companies of each exchange in WORLD, without other countries' companies listed there too"""
    out, names = [], set()
    def take(res, n, ex, suf, want, curs):
        for x in res:
            s = x.get("symbol") or ""; name = nm(x.get("longName") or x.get("shortName"), s); kn = key_name(name); fc = x.get("financialCurrency")
            if n >= want or not s.endswith(suf) or not KEY_RE.fullmatch(s) or not (x.get("averageDailyVolume3Month") or 0) > 0: continue
            if fc and fc not in curs.split() and s not in USD_HOME: continue   # Apple on Xetra reports in dollars
            if re.search(r"\bCDR\b|\(CAD|\bCDI\b|\bADR\b", name, re.I): continue   # receipts for a company listed elsewhere
            if ex == "GER" and (re.search(r"\d", s[:-3]) and s not in ("DB1.DE", "P911.DE", "HNR1.DE", "1COV.DE") or re.search(r"\b(S\.A|S\.p\.A|N\.V|SpA)\b", name)):
                continue   # Xetra also trades Spanish, Italian, Dutch and US companies under made-up codes
            if (fc == "USD" or not fc) and s not in USD_HOME and (s[:-len(suf)] in us_sym or kn in us_names): continue   # Apple on Toronto
            if not kn or kn in names: continue                                 # second share class, or listed on two exchanges
            names.add(kn); out.append([s, name, "G"]); n += 1
        return n
    for ex, suf, want, curs in WORLD:
        n = 0
        for off in (0, 250, 500):   # Xetra lists hundreds of foreign companies above its own: look further down when needed
            if n >= want: break
            try:
                body = json.dumps({"size": 250, "offset": off, "sortField": "intradaymarketcap", "sortType": "DESC", "quoteType": "EQUITY",
                                   "query": {"operator": "AND", "operands": [{"operator": "eq", "operands": ["exchange", ex]}]}}).encode()
                rq = urllib.request.Request("https://query1.finance.yahoo.com/v1/finance/screener?crumb=" + urllib.parse.quote(cr), data=body,
                                            headers={"Content-Type": "application/json"})
                res = json.loads(Y.op.open(rq, timeout=30).read())["finance"]["result"][0]["quotes"]
            except Exception as e:
                print("world", ex, "failed:", e); break
            n = take(res, n, ex, suf, want, curs)
            if len(res) < 250: break
            time.sleep(0.5)
        time.sleep(0.5)
    return out

# ---------- prices for everybody ----------
def quotes(keys, cr):
    Q, fx, curs = {}, None, set()
    ks = list(keys) + ["THB=X"]
    for i in range(0, len(ks), 200):
        part = ks[i:i + 200]
        ys = [k if k == "THB=X" else ysym(k) for k in part]
        back = dict(zip(ys, part))
        try:
            res = Y.get("https://query1.finance.yahoo.com/v7/finance/quote?symbols=" + urllib.parse.quote(",".join(ys)) + "&crumb=" + urllib.parse.quote(cr))["quoteResponse"]["result"]
        except Exception:
            time.sleep(3); continue
        for x in res:
            k = back.get(x.get("symbol"))
            p = Y.r(x.get("regularMarketPrice"), 4 if (x.get("regularMarketPrice") or 0) < 1 else 2)
            if not k or not p: continue
            if k == "THB=X": fx = Y.r(p, 3); continue
            cur = x.get("currency")
            if not cur or not re.fullmatch(r"[A-Za-z]{3}", cur): continue
            if (k.endswith(".US") and cur != "USD") or (not plain(k) and not k.endswith(".US") and cur != "THB"): continue
            curs.add(cur)
            dyv = x.get("trailingAnnualDividendYield")
            dr = k.endswith(".US") is False and "_DR" in (x.get("shortName") or "")
            dv = SUB.get(cur, ("", 1))[1]   # pence or cents: book value and trading value in the whole currency
            vol = (x.get("averageDailyVolume3Month") or 0) * p / 1e6 / dv
            Q[k] = [p, Y.r(x.get("regularMarketPreviousClose")), int(x.get("regularMarketTime") or 0),
                    Y.r(x.get("fiftyTwoWeekHigh")), Y.r(x.get("fiftyTwoWeekLow")), Y.r(x.get("fiftyDayAverage")), Y.r(x.get("twoHundredDayAverage")),
                    Y.r(x.get("trailingPE"), 1), Y.r((x.get("priceToBook") or 0) / dv, 2) or None, Y.r(dyv * 100, 2) if isinstance(dyv, (int, float)) else None,
                    None if dr or k in FIXQ else Y.r((x.get("marketCap") or 0) / 1e9, 2) or None, None if k in FIXQ else Y.r(vol, 2) or None, cur]
        time.sleep(0.25)
    return Q, fx, fx_table(curs, fx, cr)

SUB = {"GBp": ("GBP", 100), "USX": ("USD", 100), "ZAc": ("ZAR", 100), "ILA": ("ILS", 100)}   # quoted in the hundredth of a currency
def fx_table(curs, usd, cr=""):
    """baht for one unit of each currency, from Yahoo (XXXTHB=X); a currency without a rate is left out, never guessed"""
    base = sorted({SUB.get(c, (c, 1))[0] for c in curs} - {"THB", "USD"})
    rate = {"THB": 1.0}
    if usd: rate["USD"] = usd
    for i in range(0, len(base), 40):
        try:
            res = Y.get("https://query1.finance.yahoo.com/v7/finance/quote?symbols=" + urllib.parse.quote(",".join(b + "THB=X" for b in base[i:i + 40])) + "&crumb=" + urllib.parse.quote(cr))["quoteResponse"]["result"]
            for x in res:
                b, p = (x.get("symbol") or "")[:3], x.get("regularMarketPrice")
                if isinstance(p, (int, float)) and p > 0: rate[b] = p
        except Exception as e:
            print("fx failed:", e)
    out = {}
    for c in curs | {"THB", "USD"}:
        b, d = SUB.get(c, (c, 1))
        if b in rate: out[c] = round(rate[b] / d, 6 if rate[b] / d < 1 else 4)
    return out

# ---------- news ----------
def gnews(q, hl, gl, ceid, must, risk, days=30):
    qq = urllib.parse.quote(q + f" when:{days}d")
    try:
        x = Y.op.open(f"https://news.google.com/rss/search?q={qq}&hl={hl}&gl={gl}&ceid={ceid}", timeout=20).read().decode("utf-8", "replace")
    except Exception:
        return None
    out, seen = [], set()
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        t = re.search(r"<title>(.*?)</title>", it, re.S); l = re.search(r"<link>(.*?)</link>", it, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it); src = re.search(r"<source[^>]*>(.*?)</source>", it, re.S)
        if not (t and l and d): continue
        title = html.unescape(re.sub(r"<[^>]+>", "", t.group(1))).strip()
        sname = html.unescape(src.group(1)).strip() if src else ""
        if sname and title.endswith(" - " + sname): title = title[: -len(sname) - 3].strip()
        title = title.split(" | ")[0].strip()
        if not must.search(title) or sname.lower() in ("facebook", "youtube", "tiktok"): continue
        key = re.sub(r"\W+", "", title.lower())[:30]
        if key in seen: continue
        seen.add(key)
        try: at = int(email.utils.parsedate_to_datetime(d.group(1)).timestamp())
        except Exception: continue
        link = html.unescape(l.group(1)).strip()
        low = title.lower()
        rk = 1 if any(w.lower() in low for w in risk) else 0
        out.append({"t": title[:200], "s": sname[:40], "at": at, "u": link if link.startswith("https://") else "", "r": rk,
                    "g": 0 if rk else 1 if any(w.lower() in low for w in EN_GOOD + TH_GOOD) else 0})
    out.sort(key=lambda n: -n["at"])
    return out[:20]

def news_for(k, name, mk):
    if mk == "D": return []
    if k in FIXQ:
        th_q, en_q = FIXQ[k]
        must = re.compile(".")
        th = gnews(th_q, "th", "TH", "TH:th", must, Y.RISK) or []
        en = gnews(en_q, "en-US", "US", "US:en", must, EN_RISK, 7) or []
        if not th and not en: return None
        return [tone(x) for x in sorted(th + en, key=lambda n: -n["at"])[:30]]
    if mk == "G":
        w = [x for x in re.sub(r"[^A-Za-z0-9& ]", " ", name or "").split() if len(x) >= 3 and x.lower() not in GENERIC]
        alt = w[0] if w else " ".join((name or "").split()[:2])
        if not alt or re.fullmatch(r"\d+", alt): return []
        must = re.compile(r"(?<![A-Za-z0-9])" + re.escape(alt) + r"(?![A-Za-z0-9])", re.I)
        th = gnews(f'"{alt}" หุ้น', "th", "TH", "TH:th", must, Y.RISK) or []
        en = gnews(f'"{alt}" shares', "en-US", "US", "US:en", must, EN_RISK, 14)
        if en is None and not th: return None
        return [tone(x) for x in sorted(th + (en or []), key=lambda n: -n["at"])[:30]]
    if not k.endswith(".US"):
        n = Y.thai_news(k, 20)
        return [tone(x) for x in n] if n is not None else None
    s = k[:-3]
    first = re.sub(r"[^A-Za-z0-9&]", "", (name or "").split(" ")[0])
    alt = first if len(first) >= 4 and first.lower() not in GENERIC and first.upper() != s else ""
    must = re.compile(r"(?<![A-Za-z0-9])(" + re.escape(s) + (r"|" + re.escape(alt) if alt else "") + r")(?![A-Za-z0-9])", re.I if alt else 0)
    th = gnews(f'"{s}" หุ้น' if not alt else f'({s} OR {alt}) หุ้น', "th", "TH", "TH:th", must, Y.RISK) or []
    recent = [n for n in th if n["at"] > time.time() - NEWS_DAYS * 86400]
    if len(recent) >= 6: return [tone(x) for x in th]
    en = gnews(f'"{s}" stock' if not alt else f'"{alt}" OR "{s}" stock', "en-US", "US", "US:en", must, EN_RISK, 14)
    if en is None and not th: return None
    return [tone(x) for x in sorted(th + (en or []), key=lambda n: -n["at"])[:30]]

def news_merge(new, old):
    """keep 5 days of news: today's fetch plus what earlier runs saw; if the stock is quiet, the newest few older ones"""
    seen, out = set(), []
    for n in sorted((new or []) + (old or []), key=lambda n: -(n.get("at") or 0)):
        key = re.sub(r"\W+", "", n.get("t", "").lower())[:30]
        if not key or key in seen: continue
        seen.add(key); out.append(n)
    cut = time.time() - NEWS_DAYS * 86400
    recent = [n for n in out if n["at"] >= cut][:NEWS_KEEP]
    return recent if len(recent) >= 3 else out[:max(3, len(recent))]

def refresh_news(k, name, mk, o, old):
    n = news_for(k, name, mk)
    if n is None: o["news"], o["na"] = (old or {}).get("news", []), (old or {}).get("na")
    else: o["news"], o["na"] = news_merge(n, (old or {}).get("news")), int(time.time())

# ---------- cash flow and balance sheet, 4 fiscal years (Yahoo fundamentals timeseries; no crumb needed) ----------
FIN = {"ocf": "annualOperatingCashFlow", "cap": "annualCapitalExpenditure", "fcf": "annualFreeCashFlow",
       "ta": "annualTotalAssets", "tl": "annualTotalLiabilitiesNetMinorityInterest", "eq": "annualStockholdersEquity",
       "cash": "annualCashCashEquivalentsAndShortTermInvestments", "debt": "annualTotalDebt", "rev": "annualOperatingRevenue", "ni": "annualNetIncome",
       "rev2": "annualTotalRevenue"}
def fin(y):
    now = int(time.time())
    r = Y.get(f"https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{urllib.parse.quote(y)}?type={','.join(FIN.values())}&period1={now - 6 * 366 * 86400}&period2={now}")
    by, cur = {}, ""
    for it in (r.get("timeseries") or {}).get("result") or []:
        t = ((it.get("meta") or {}).get("type") or [""])[0]
        k = next((a for a, b in FIN.items() if b == t), None)
        if not k: continue
        for v in it.get(t) or []:
            if not v or not v.get("asOfDate"): continue
            raw = (v.get("reportedValue") or {}).get("raw")
            if not isinstance(raw, (int, float)): continue
            by.setdefault(v["asOfDate"][:4], {})[k] = Y.r(raw / 1e9, 3)
            cur = cur or v.get("currencyCode") or ""
    yrs = sorted(by)[-4:]
    if len(yrs) < 2 or not any("ocf" in by[y] or "ta" in by[y] for y in yrs): return None
    o = {"y": yrs, "cur": cur[:3]}
    for k in FIN:
        if k != "rev2": o[k] = [by[y].get(k) for y in yrs]
    o["rev"] = [by[y].get("rev", by[y].get("rev2")) for y in yrs]
    o["tl"] = [l if l is not None else Y.r(a - e, 3) if a is not None and e is not None else None for l, a, e in zip(o["tl"], o["ta"], o["eq"])]
    return o

def pack_bars(bars, nd):
    """[[day, o, h, l, c, vol], ...] -> {"u": volume unit, "r": flat ints}, 6 per bar, all in 1/10**nd of the currency:
    day (days since 1970-01-01, market time; from the 2nd bar the gap to the previous bar), close (from the 2nd bar the change
    from the previous close), open - close, high - max(open, close), min(open, close) - low, volume / u"""
    f = 10 ** nd; vm = max([b[5] for b in bars] + [1]); u = 10 ** max(0, len(str(int(vm))) - 4)
    out, pd, pc = [], None, None
    for d, o, h, l, c, v in bars:
        O, H, L, C = (round(x * f) for x in (o, h, l, c))
        out += [d if pd is None else d - pd, C if pc is None else C - pc, O - C, H - max(O, C), min(O, C) - L, round(v / u)]
        pd, pc = d, C
    return {"u": u, "r": out}

def deep(k, cr, name, mk, old):
    y = ysym(k)
    ch = Y.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(y)}?range=2y&interval=1d")["chart"]["result"][0]
    m = ch["meta"]; q = ch["indicators"]["quote"][0]
    n0 = len(q.get("close") or [])
    col = lambda f: (q.get(f) or [None] * n0) + [None] * max(0, n0 - len(q.get(f) or []))
    full = [(t, o, h, l, c, v) for t, o, h, l, c, v in zip(ch.get("timestamp") or [], col("open"), col("high"), col("low"), col("close"), col("volume")) if c]
    if len(full) < 10: raise ValueError("short history")
    cut = full[-1][0] - 366 * 86400
    rows = [(t, c, l, h) for t, o, h, l, c, v in full if t >= cut]
    closes = [c for _, c, _, _ in rows]
    nd = 4 if closes[-1] < 1 else 2
    off = int(m.get("gmtoffset") or 0)
    def bar(t, o, h, l, c, v):
        o = o or c; h = max(x for x in (h, o, c) if x); l = min(x for x in (l, o, c) if x)
        return [(t + off) // 86400, Y.r(o, nd), Y.r(h, nd), Y.r(l, nd), Y.r(c, nd), int(v or 0)]
    daily = [bar(*x) for x in full if x[0] >= cut]
    weekly = []
    for x in full:   # weeks start on Monday (1970-01-01 was a Thursday)
        b = bar(*x); wk = (b[0] + 3) // 7
        if weekly and weekly[-1][6] == wk:
            w = weekly[-1]; w[2] = max(w[2], b[2]); w[3] = min(w[3], b[3]); w[4] = b[4]; w[5] += b[5]
        else:
            weekly.append(b + [wk])
    candles = {"n": nd, "d": pack_bars(daily, nd), "w": pack_bars([w[:6] for w in weekly], nd), "at": int(full[-1][0])}
    ma = lambda n: sum(closes[-n:]) / min(n, len(closes))
    o = {"n": name, "cur": m.get("currency") or "", "p": Y.r(m.get("regularMarketPrice"), nd), "pc": Y.r(m.get("chartPreviousClose")), "t": int(m.get("regularMarketTime") or rows[-1][0]),
         "h52": Y.r(max(h for *_, h in rows if h)), "l52": Y.r(min(l for _, _, l, _ in rows if l)), "ma50": Y.r(ma(50)), "ma200": Y.r(ma(200)) if len(closes) >= 120 else None,
         "d": [Y.r(c, nd) for c in closes[-60:]], "w": [Y.r(c, nd) for c in closes[::-5][:53][::-1]]}
    s = {}
    if mk not in "DICK":
        try:
            s = Y.get(f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{urllib.parse.quote(y)}?modules=summaryDetail,defaultKeyStatistics,financialData,incomeStatementHistory,assetProfile&crumb={urllib.parse.quote(cr)}")["quoteSummary"]["result"][0]
        except Exception:
            s = {}
    sd, ks, fd, ap = s.get("summaryDetail", {}), s.get("defaultKeyStatistics", {}), s.get("financialData", {}), s.get("assetProfile", {})
    raw = Y.raw
    pct = lambda v: Y.r(v * 100, 1) if isinstance(v, (int, float)) else None
    o.update({"sec": ap.get("sector") or "", "ind": ap.get("industry") or "",
              "pe": Y.r(raw(sd, "trailingPE"), 1), "fpe": Y.r(raw(sd, "forwardPE"), 1), "pbv": Y.r(raw(ks, "priceToBook"), 2),
              "dy": pct(raw(sd, "dividendYield")), "pay": pct(raw(sd, "payoutRatio")), "beta": Y.r(raw(sd, "beta"), 2),
              "mcap": Y.r((raw(sd, "marketCap") or 0) / 1e9, 1) or None,
              "roe": pct(raw(fd, "returnOnEquity")), "npm": pct(raw(fd, "profitMargins")), "de": Y.r(raw(fd, "debtToEquity"), 0),
              "cr": Y.r(raw(fd, "currentRatio"), 2), "rg": pct(raw(fd, "revenueGrowth")), "eg": pct(raw(fd, "earningsGrowth")),
              "fcf": Y.r((raw(fd, "freeCashflow") or 0) / 1e9, 2) if raw(fd, "freeCashflow") is not None else None,
              "tgt": Y.r(raw(fd, "targetMeanPrice")), "nan": raw(fd, "numberOfAnalystOpinions"),
              "vol": Y.r((raw(sd, "averageVolume") or 0) * (o["p"] or 0) / 1e6, 1) or None})
    if o["cur"] in SUB:   # priced in pence or cents: book value and trading value are in the whole currency
        d = SUB[o["cur"]][1]
        if o["pbv"]: o["pbv"] = Y.r(o["pbv"] / d, 2)
        if o["vol"]: o["vol"] = Y.r(o["vol"] / d, 1)
    inc = (s.get("incomeStatementHistory") or {}).get("incomeStatementHistory") or []
    o["fy"] = [[str(datetime.datetime.fromtimestamp(raw(x, "endDate"), datetime.timezone.utc).year) if raw(x, "endDate") else "",
                Y.r((raw(x, "totalRevenue") or 0) / 1e9, 2), Y.r((raw(x, "netIncome") or 0) / 1e9, 2)] for x in inc[:4]][::-1]
    o["_c"] = candles
    old = old or {}
    if mk not in "DICK":   # financial statements change once a quarter: fetch them once a day
        if old.get("fin") and time.time() - (old.get("fa") or 0) < 20 * 3600: o["fin"], o["fa"] = old["fin"], old["fa"]
        else:
            try: f = fin(y)
            except Exception: f = None
            o["fin"], o["fa"] = (f, int(time.time())) if f else (old.get("fin"), old.get("fa"))
        if len(o["fy"]) < 2 and o.get("fin") and o["fin"].get("rev"):
            o["fy"] = [[yy, rv, ni] for yy, rv, ni in zip(o["fin"]["y"], o["fin"]["rev"], o["fin"]["ni"]) if rv is not None]
    if old.get("na") and time.time() - old["na"] < 30 * 60:
        o["news"], o["na"] = old.get("news", []), old["na"]
    else:
        refresh_news(k, name, mk, o, old)
    o["da"] = int(time.time())
    return {k2: v for k2, v in o.items() if v not in (None, "", [])}

def gt_get(path):
    rq = urllib.request.Request("https://www.goldtraders.or.th/api/GoldPrices/" + path, headers={"User-Agent": Y.UA, "Accept": "application/json"})
    with urllib.request.urlopen(rq, timeout=40) as r: return json.load(r)

def thgold(old, oldc):
    """the association's latest bar price, and its hourly history made into daily and weekly candles (history at most once an hour)"""
    L = gt_get("Latest?readjson=false")
    p, b = float(L["bL_SellPrice"]), float(L["bL_BuyPrice"])
    if not (10000 < p < 300000 and 0 < b <= p): raise ValueError("odd Thai gold price")
    tz = datetime.timezone(datetime.timedelta(hours=7))
    t = int(datetime.datetime.fromisoformat(L["asTime"][:19]).replace(tzinfo=tz).timestamp())
    old = old or {}
    o = {k: v for k, v in old.items() if k in ("h52", "l52", "ma50", "ma200", "d", "w", "ha", "news", "na")}
    c = oldc
    if not c or time.time() - (old.get("ha") or 0) > 55 * 60:
        H = gt_get("ohlc?readjson=true"); days = {}
        for r in H:
            d = (datetime.date.fromisoformat(r["hour"][:10]) - datetime.date(1970, 1, 1)).days
            o_, h_, l_, c_ = (float(r[f]) for f in ("open", "high", "low", "close"))
            if not all(10000 < v < 300000 for v in (o_, h_, l_, c_)): continue
            if d in days: z = days[d]; z[2] = max(z[2], h_); z[3] = min(z[3], l_); z[4] = c_
            else: days[d] = [d, o_, h_, l_, c_, 0]
        bars = [days[d] for d in sorted(days)]
        if len(bars) < 60: raise ValueError("short Thai gold history")
        daily = [x for x in bars if x[0] > bars[-1][0] - 366]
        weekly = []
        for x in bars:
            if x[0] <= bars[-1][0] - 3 * 366: continue
            wk = (x[0] + 3) // 7
            if weekly and weekly[-1][6] == wk: w = weekly[-1]; w[2] = max(w[2], x[2]); w[3] = min(w[3], x[3]); w[4] = x[4]
            else: weekly.append(list(x) + [wk])
        c = {"n": 2, "d": pack_bars(daily, 2), "w": pack_bars([w[:6] for w in weekly], 2), "at": t}
        closes = [x[4] for x in daily]; ma = lambda n: round(sum(closes[-n:]) / min(n, len(closes)), 2)
        o.update({"h52": max(x[2] for x in daily), "l52": min(x[3] for x in daily), "ma50": ma(50), "ma200": ma(200),
                  "d": closes[-60:], "w": closes[::-5][:53][::-1], "ha": int(time.time())})
    pcd = L.get("priceChangeFromPrevDayLast")
    o.update({"n": TGN, "cur": "THB", "p": p, "b": b, "t": t, "seq": L.get("seq"), "spot": L.get("goldSpot"), "bfx": L.get("bahtPerUSD"),
              "pc": round(p - float(pcd), 2) if isinstance(pcd, (int, float)) else None})
    if not old.get("na") or time.time() - old["na"] > 30 * 60: refresh_news(TG, TGN, "C", o, old)
    o["da"] = int(time.time())
    return {k: v for k, v in o.items() if v not in (None, "", [])}, c

# ---------- the Claude link: a few big documents ----------
def pack_claude(D, I, QF, det, at):
    out = os.path.join(D, "claude")
    os.makedirs(out, exist_ok=True)
    parts, size = [[]], 0
    for r in I["x"]:
        if size > 170000: parts.append([]); size = 0
        parts[-1].append(r); size += len(r[0]) + len(r[1]) * 2 + 12
    for i in range(4):
        jsave(os.path.join(out, f"si{i}.json"), {"v": 1, "at": I["at"], "x": parts[i] if i < len(parts) else []})
    for i in range(4):
        q = {}
        for b in range(i * 8, i * 8 + 8): q.update(QF[b]["q"])
        jsave(os.path.join(out, f"sq{i}.json"), {"v": 1, "at": at, "fx": QF[0].get("fx"), "fxm": QF[0].get("fxm"), "fat": QF[0].get("fat"), "q": q})
    jsave(os.path.join(out, "core.json"), {"v": 1, "at": at, "s": {k: det[k] for k in CORE if k in det}})

def main():
    D = sys.argv[1] if len(sys.argv) > 1 else "stx-data"
    N = int(sys.argv[sys.argv.index("--deep") + 1]) if "--deep" in sys.argv else 150
    T0 = time.time(); os.makedirs(D, exist_ok=True)
    cr = Y.crumb(); at = now()
    I = jload(os.path.join(D, "i.json"))
    old_list = I and not any(r[2] in "GICK" for r in I.get("x") or [])   # a list made before world markets: rebuild now
    if not I or old_list or time.time() - (I.get("ts") or 0) > 20 * 3600 or "--universe" in sys.argv:
        try:
            I = {"v": 1, "at": at, "ts": int(time.time()), "x": universe(cr)}
            jsave(os.path.join(D, "i.json"), I)
        except Exception as e:
            print("list update failed, keeping the old one:", e)
            if not I: raise
    if not any(r[0] == TG for r in I["x"]):   # Thai gold in the search list, saved so the app can find it
        I["x"].append([TG, TGN, "C"]); jsave(os.path.join(D, "i.json"), I)
    keys = [r[0] for r in I["x"]]; name = {r[0]: r[1] for r in I["x"]}; mk = {r[0]: r[2] for r in I["x"]}
    Q, fx, fxm = quotes([k for k in keys if k != TG], cr)
    QF = []
    ok_fx = lambda old: len(fxm) > 2 and len(fxm) >= len(old.get("fxm") or {})   # a failed rate call must not replace a fuller table
    for b in range(NQ):
        old = jload(os.path.join(D, "q", f"{b:02d}.json"), {}) or {}
        q = {k: v for k, v in (old.get("q") or {}).items() if k in name}   # keep yesterday's price if today's call failed
        QF.append({"v": 1, "at": at, "fx": fx or old.get("fx"), "fxm": fxm if ok_fx(old) else old.get("fxm"), "fat": at if ok_fx(old) else old.get("fat"), "q": q})
    for k, v in Q.items(): QF[hb(k) % NQ]["q"][k] = v
    for b in range(NQ): jsave(os.path.join(D, "q", f"{b:02d}.json"), QF[b])
    # deep slice: popular ones every 2 hours, then never-seen ones by size, then the oldest
    DF = [jload(os.path.join(D, "d", f"{b:02x}.json"), None) or {"v": 1, "s": {}} for b in range(ND)]
    CF = [jload(os.path.join(D, "c", f"{b:02x}.json"), None) or {"v": 1, "s": {}} for b in range(ND)]
    det = {}
    for f in DF: det.update(f.get("s") or {})
    have = (set(Q) | {k for f in QF for k in f["q"]}) - {TG}   # Thai gold is not on Yahoo: done on its own below
    core = [k for k in CORE if k in have and time.time() - (det.get(k, {}).get("da") or 0) > 2 * 3600]
    new = [k for k in keys if k in have and k not in det]
    T, U, R = [k for k in new if mk[k] == "T"], [k for k in new if mk[k] in "UE"], [k for k in new if mk[k] == "D"]
    W = [k for k in new if mk[k] in "GICK"]
    fresh = [k for k in new if mk[k] in "ICK"] + [k for pair in zip(T, U) for k in pair] + T[len(U):] + U[len(T):] + [k for k in W if mk[k] == "G"] + R   # Thai and US by size, taking turns
    stale = sorted((k for k in det if k in have), key=lambda k: det[k].get("da") or 0)
    todo, seen = [], set()
    for k in [k for k in new if mk[k] in "ICK"] + core + fresh + stale:   # a new index, commodity or coin first: there are few
        if k not in seen and len(todo) < N: seen.add(k); todo.append(k)
    ok = bad = 0
    for k in todo:
        if time.time() - T0 > 30 * 60: break
        try:
            o = deep(k, cr, name.get(k, k), mk.get(k, "T"), det.get(k))
            CF[hb(k) % ND]["s"][k] = o.pop("_c")
            if k in Q:   # the batch price is newer than the chart's
                o["p"], o["t"] = Q[k][0], Q[k][2]
                if Q[k][1]: o["pc"] = Q[k][1]
            det[k] = o; DF[hb(k) % ND]["s"][k] = o; ok += 1
        except Exception as e:
            bad += 1
        time.sleep(0.3)
    try:   # Thai gold from the association: price, candles, news; a failed call keeps the last good copy
        o, c = thgold(det.get(TG), CF[hb(TG) % ND]["s"].get(TG))
        det[TG] = o; DF[hb(TG) % ND]["s"][TG] = o; CF[hb(TG) % ND]["s"][TG] = c
        qb = hb(TG) % NQ
        QF[qb]["q"][TG] = [o["p"], o.get("pc"), o["t"], o.get("h52"), o.get("l52"), o.get("ma50"), o.get("ma200"), None, None, None, None, None, "THB"]
        jsave(os.path.join(D, "q", f"{qb:02d}.json"), QF[qb])
    except Exception as e:
        print("Thai gold failed, keeping the last one:", e)
    sweep = sorted((k for k in CORE if k in det and k not in todo and time.time() - (det[k].get("na") or 0) > 15 * 60), key=lambda k: det[k].get("na") or 0)
    nn = 0
    for k in sweep:
        if time.time() - T0 > 33 * 60 or nn >= 160: break
        o = dict(det[k]); refresh_news(k, name.get(k, k), mk.get(k, "T"), o, det[k])
        det[k] = o; DF[hb(k) % ND]["s"][k] = o; nn += 1; time.sleep(0.15)
    for b in range(ND):
        DF[b]["s"] = {k: v for k, v in DF[b]["s"].items() if k in name}
        DF[b]["at"] = at
        jsave(os.path.join(D, "d", f"{b:02x}.json"), DF[b])
        CF[b]["s"] = {k: v for k, v in CF[b]["s"].items() if k in name}
        CF[b]["at"] = at
        jsave(os.path.join(D, "c", f"{b:02x}.json"), CF[b])
    pack_claude(D, I, QF, det, at)
    jsave(os.path.join(D, "meta.json"), {"v": 1, "at": at, "fx": fx, "fxm": fxm, "n": len(keys), "q": len(have), "deep": len(det), "run": {"ok": ok, "bad": bad, "news": nn, "s": round(time.time() - T0)}})
    print(f"{len(keys)} stocks, {len(Q)} prices now, fx {fx}, deep {ok} ok {bad} failed, {len(det)} with charts, {round(time.time() - T0)}s")

if __name__ == "__main__":
    main()
