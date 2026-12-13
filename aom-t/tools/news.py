#!/usr/bin/env python3
"""Aom-T daily stock news ("ข่าวหุ้นประจำวัน"): real headlines only, ranked red / yellow / green by importance.

Writes into DATA_DIR (and keeps what earlier runs left there):
  news.json              {"v":1, "at": iso, "src": {id: status}, "it": [item, ...]}   the last 3 days, newest first
  news/YYYY-MM-DD.json   {"it": [...]} every item seen on that Thai date; 30 days are kept
item: id, t (headline as published), en (1 = English), s (publisher), u (https link), at (unix time), c (categories),
  lv (3 red: must know, 2 yellow: worth knowing, 1 green: low impact), im (pos / neg / neu / unk: separate from lv),
  why (Thai reasons for the level), tk (related stock keys as in i.json), ev (event type), sc (mkt / ind / co).
Colour is importance only, never a buy or sell signal. Unknown publishers are never red.

Sources:
  gn  Google News RSS search feeds (Thai and English publishers; headline, publisher, time and link only)
  ms  Morningstar: needs a licensing agreement and an API key (GitHub secret MORNINGSTAR_KEY). Until then: waiting.
Usage: python3 tools/news.py DATA_DIR   (skips if the last run was under 4 minutes ago; --force to run anyway)
"""
import json, os, re, sys, time, html, hashlib, email.utils, urllib.request, urllib.parse, datetime

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
KEEP_S, HIST_DAYS, BKK, PER_FEED = 3 * 86400, 30, 7 * 3600, 30
TH, EN = ("th", "TH", "TH:th"), ("en-US", "US", "US:en")
FEEDS = [  # (category, query, language)
    ("th", "หุ้นไทย OR ตลาดหลักทรัพย์ OR ดัชนี SET", TH), ("us", "หุ้นสหรัฐ OR ดาวโจนส์ OR แนสแด็ก OR S&P 500", TH),
    ("eu", "ตลาดหุ้นยุโรป", TH), ("asia", "หุ้นเอเชีย OR นิกเกอิ OR ฮั่งเส็ง OR หุ้นจีน", TH), ("gold", "ราคาทองคำ", TH),
    ("etf", "กองทุน ETF OR กองทุนรวมหุ้น", TH), ("macro", "เศรษฐกิจโลก OR เฟด OR กนง. OR เงินเฟ้อ", TH),
    ("tech", "หุ้นเทคโนโลยี OR หุ้น AI OR หุ้นชิป", TH), ("ind", "อุตสาหกรรม หุ้น", TH),
    ("us", "stock market Wall Street", EN), ("eu", "European stocks", EN), ("asia", "Asian stocks markets", EN),
    ("gold", "gold prices", EN), ("etf", "ETF flows", EN), ("macro", "Federal Reserve OR inflation OR global economy", EN),
    ("tech", "tech stocks AI chipmakers", EN), ("ind", "sector stocks industry", EN),
]
TRUST = ("reuters", "bloomberg", "cnbc", "wall street journal", "wsj", "financial times", "associated press", "ap news",
    "nikkei", "barron", "marketwatch", "the economist", "yahoo finance", "investing.com", "fortune", "forbes", "business insider",
    "axios", "morningstar", "kitco", "the guardian", "bbc", "cnn", "new york times", "south china morning post", "the japan times",
    "bangkok post", "the nation", "กรุงเทพธุรกิจ", "bangkokbiznews", "ประชาชาติ", "prachachat", "ฐานเศรษฐกิจ", "thansettakij",
    "ข่าวหุ้น", "kaohoon", "ทันหุ้น", "thunhoon", "the standard", "infoquest", "อินโฟเควสท์", "efinance", "ผู้จัดการ", "mgr online",
    "thai pbs", "ไทยพีบีเอส", "ไทยรัฐ", "thairath", "มติชน", "matichon", "money channel", "โพสต์ทูเดย์", "posttoday", "เดลินิวส์",
    "dailynews", "bangkok insight", "ไทยโพสต์", "thaipost", "สำนักข่าวไทย", "อสมท", "pptv", "ch3", "amarin", "workpoint", "brandinside",
    "longtunman", "the momentum", "spring news", "ไทยรัฐออนไลน์", "set.or.th", "ตลาดหลักทรัพย์", "ธนาคารแห่งประเทศไทย", "bot.or.th", "federal reserve", "european central bank")
US_NAMES = {"apple": "AAPL.US", "microsoft": "MSFT.US", "nvidia": "NVDA.US", "alphabet": "GOOGL.US", "google": "GOOGL.US",
    "amazon": "AMZN.US", "meta": "META.US", "facebook": "META.US", "tesla": "TSLA.US", "broadcom": "AVGO.US", "berkshire": "BRK-B.US",
    "tsmc": "TSM.US", "taiwan semiconductor": "TSM.US", "eli lilly": "LLY.US", "jpmorgan": "JPM.US", "visa": "V.US",
    "mastercard": "MA.US", "netflix": "NFLX.US", "costco": "COST.US", "walmart": "WMT.US", "coca-cola": "KO.US", "pepsico": "PEP.US",
    "mcdonald's": "MCD.US", "disney": "DIS.US", "nike": "NKE.US", "starbucks": "SBUX.US", "amd": "AMD.US", "intel": "INTC.US",
    "oracle": "ORCL.US", "salesforce": "CRM.US", "boeing": "BA.US", "exxon": "XOM.US", "chevron": "CVX.US", "pfizer": "PFE.US",
    "goldman sachs": "GS.US", "bank of america": "BAC.US", "palantir": "PLTR.US", "micron": "MU.US", "qualcomm": "QCOM.US",
    "adobe": "ADBE.US", "uber": "UBER.US", "openai": "", "anthropic": ""}
BIG = {v for v in US_NAMES.values() if v} | {"PTT", "PTTEP", "AOT", "CPALL", "ADVANC", "DELTA", "GULF", "SCB", "KBANK", "BBL",
    "KTB", "BDMS", "CPN", "CPF", "TRUE", "BH", "SCC", "PTTGC", "TOP", "IVL", "MINT", "CRC", "HMPRO", "BEM", "OR", "EGCO", "GPSC"}
NOT_TK = set("AI CEO CFO GDP SET ETF IPO EV USD THB US UK EU FED SEC ESG CPI PMI IMF ECB BOJ BOT OK TV IT PR CSR NEW ON AT "
             "SME BOI EEC THE AND FOR CNBC IN TO OF".split())
MKT = r"dow|s&p|nasdaq|wall street|stock market|stocks|markets|set index|ดัชนี|ตลาดหุ้น|หุ้นไทย|หุ้นทั่วโลก|เศรษฐกิจ|economy|fed\b|เฟด|กนง|inflation|เงินเฟ้อ|gdp|จีดีพี|recession|tariff|ภาษีนำเข้า"
IND = r"sector|industry|chipmakers|banks|automakers|airlines|อุตสาหกรรม|กลุ่มธุรกิจ|กลุ่มแบงก์|กลุ่มพลังงาน|กลุ่มอสังหา|กลุ่มเทคโนโลยี|ทั้งกลุ่ม"
SURP = r"beat|beats|tops|miss|misses|falls short|surprise|unexpected|above estimates|below estimates|than expected|ผิดคาด|เกินคาด|ต่ำกว่าคาด|ดีกว่าคาด|แย่กว่าคาด"
LONG = r"long-term|for years|structural|decade|ระยะยาว|หลายปี|ถาวร"
MOVE = r"plunge|tumble|soar|surge|crash|record|ร่วงหนัก|ดิ่ง|พุ่ง|ทะยาน|นิวไฮ|ทรุด|ทุบสถิติ"
EV = [  # (code, level, regex, Thai reason)
    ("rate", 3, r"interest rate|monetary policy decision|federal open market committee|rate cut|rate hike|rate decision|(?:raise|raises|raised|hike|hikes|hiked|cut|cuts|hold|holds|held) (?:interest )?rates|fomc|fed (?:holds|cuts|raises)|ดอกเบี้ยนโยบาย|กนง|ขึ้นดอกเบี้ย|ลดดอกเบี้ย|คงดอกเบี้ย|คงอัตราดอกเบี้ย|ประชุมเฟด",
        "เป็นเรื่องอัตราดอกเบี้ย ซึ่งกระทบต้นทุนเงินและราคาหุ้นทั้งตลาด"),
    ("crisis", 3, r"recession|financial crisis|debt crisis|default|bank run|market crash|stock market crash|วิกฤต|ถดถอย|ผิดนัดชำระ",
        "เป็นสัญญาณวิกฤตหรือเศรษฐกิจถดถอย ซึ่งกระทบวงกว้าง"),
    ("halt", 3, r"bankrupt|chapter 11|delist|trading halt|halts trading|ล้มละลาย|ฟื้นฟูกิจการ|เพิกถอน|ห้ามซื้อขาย|พักการซื้อขาย",
        "เป็นเรื่องล้มละลาย เพิกถอน หรือหยุดซื้อขาย ซึ่งกระทบผู้ถือหุ้นโดยตรง"),
    ("trade", 3, r"tariff|sanction|trade war|\bwar\b|ภาษีนำเข้า|ภาษีตอบโต้|สงคราม|คว่ำบาตร",
        "เป็นเรื่องภาษีการค้า สงคราม หรือการคว่ำบาตร ซึ่งกระทบหลายประเทศและหลายอุตสาหกรรม"),
    ("mna", 2, r"acquire|acquisition|merger|takeover|to buy .{0,40}(?:billion|bn)|ควบรวม|เข้าซื้อกิจการ|เทคโอเวอร์|ซื้อกิจการ",
        "เป็นการควบรวมหรือซื้อกิจการ"),
    ("macro", 2, r"\bcpi\b|inflation|jobs report|payrolls|unemployment rate|\bgdp\b|เงินเฟ้อ|จีดีพี|ตัวเลขการจ้างงาน|ส่งออก",
        "เป็นตัวเลขเศรษฐกิจที่ตลาดใช้ตัดสินใจ"),
    ("earn", 2, r"earnings|quarterly results|revenue|profit|net income|guidance|กำไร|ขาดทุน|ผลประกอบการ|งบไตรมาส|รายได้",
        "เป็นผลประกอบการของบริษัท"),
    ("mgmt", 2, r"\bceo\b|\bcfo\b|chief .{0,20}officer|resign|steps down|appoint|names new|ผู้บริหาร|แต่งตั้ง|ลาออก|ซีอีโอ|กรรมการผู้จัดการ",
        "เป็นการเปลี่ยนแปลงผู้บริหาร"),
    ("expand", 2, r"expand|expansion|new plant|new factory|investment plan|capex|invests|ขยาย|ลงทุนเพิ่ม|โรงงานใหม่|สาขาใหม่|เงินลงทุน",
        "เป็นการขยายธุรกิจหรือลงทุนเพิ่ม"),
    ("analyst", 2, r"upgrade|downgrade|price target|ปรับเป้า|ราคาเป้าหมาย|แนะนำซื้อ|แนะนำขาย|ปรับคำแนะนำ",
        "นักวิเคราะห์ปรับมุมมองหรือราคาเป้าหมาย"),
    ("payout", 2, r"dividend|buyback|share repurchase|ปันผล|ซื้อหุ้นคืน", "เป็นเรื่องเงินปันผลหรือการซื้อหุ้นคืน"),
    ("ipo", 2, r"\bipo\b|ไอพีโอ|เข้าจดทะเบียน|เสนอขายหุ้นครั้งแรก", "เป็นหุ้นเข้าตลาดใหม่ (IPO)"),
    ("pr", 1, r"\bcsr\b|charity|donat|award|sponsor|รางวัล|มอบทุน|มอบเงิน|กิจกรรม|ปลูกป่า|ทุนการศึกษา|สัมมนา|ฉลอง|แคมเปญ|ร่วมสนับสนุน",
        "เป็นข่าวประชาสัมพันธ์หรือกิจกรรมของบริษัท ผลต่อราคาหุ้นน้อย"),
]
POS = r"\bbeat|\btops\b|surge|soar|jump|rall(?:y|ies)|record high|\brises\b|\bgains\b|upgrade|raises guidance|raises outlook|wins contract|approv|กำไรเพิ่ม|กำไรโต|กำไรพุ่ง|พุ่ง|ทะยาน|นิวไฮ|ทุบสถิติ|สูงสุดเป็นประวัติการณ์|ปันผลเพิ่ม|ได้งาน|ฟื้นตัว|ปิดบวก|ดีกว่าคาด|เกินคาด|อนุมัติ"
NEG = r"\bmiss|falls short|plunge|tumble|slump|\bsinks?\b|\bdrops?\b|\bfalls\b|downgrade|layoff|job cuts|lawsuit|\bsues\b|probe|fraud|bankrupt|recall|\bloss(?:es)?\b|warns|raises rates|rate hike|ขาดทุน|ร่วง|ดิ่ง|ทรุด|วูบ|ติดลบ|ฉุด|ต่ำกว่าคาด|แย่กว่าคาด|ฟ้อง|ล้มละลาย|ปลดพนักงาน|เลิกจ้าง|หั่น|ขึ้นดอกเบี้ย|ปิดลบ"
NEU = r"\bholds\b|unchanged|steady|\bflat\b|คงดอกเบี้ย|คงอัตราดอกเบี้ย|ทรงตัว|คงที่"
FARMS = ("vietnam.vn", "kucoin", "primexbt", "binance", "coinpedia", "benzinga pro", "msn")
RATE_DEC = r"(?:raise|raises|raised|hike|hikes|hiked|cut|cuts|holds|held|keeps|kept|lowers|lowered) (?:its |key |benchmark |interest |policy )*rates?|rate decision|fomc statement|monetary policy decisions?$|มีมติ|มติ.{0,20}ดอกเบี้ย|ประกาศ.{0,10}ดอกเบี้ย"
OPIN = r"here's|here is|what to|how to|should you|forget |\bbest\b|top \d|\b\d+ (?:stocks|etfs|reports|reasons|things)|prediction|could |may |might |\?|ควร|คาดการณ์|มุมมอง|บทวิเคราะห์|เปิดโผ|น่าจับตา"
WRAP = r"ปิดลบ|ปิดบวก|ปิดตลาด|ปิดตัว|ปิดร่วง|ปิดพุ่ง|\bclose[sd]? (?:higher|lower|up|down|mixed)|stocks (?:rise|fall|edge|slip)|ราคาทองวันนี้|ทองเปิดตลาด|ทองคำแท่ง"
ASSET = r"gold|oil|bitcoin|crude|ทองคำ|ราคาทอง|น้ำมัน|บิตคอยน์"
SC_WHY = {"mkt": "กระทบตลาดโดยรวม", "ind": "กระทบทั้งอุตสาหกรรม", "co": "กระทบบริษัทเป็นหลัก"}

def trusted(pub):
    p = (pub or "").lower()
    return any(t in p for t in TRUST)

def keep_pub(pub, en):
    """English headlines only from known newsrooms (the open web is full of crypto exchanges and content farms)"""
    p = (pub or "").lower()
    if any(f in p for f in FARMS): return False
    return trusted(pub) if en else True

def classify(title, publisher, tk):
    """-> {"lv", "im", "why", "ev", "sc"} from the 7 criteria: severity, company size, industry, whole market,
    surprise vs expectations, how long it lasts, how reliable the source is"""
    t = (title or "").lower().replace("\u2019", "'").replace("\u2018", "'")
    ev, lv, why = "gen", 1, []
    for code, l, rx, w in EV:
        if re.search(rx, t):
            ev, lv = code, l; why.append(w); break
    big = [k for k in tk if k in BIG]
    surp, move = bool(re.search(SURP, t)), bool(re.search(MOVE, t))
    sc = "mkt" if ev in ("rate", "crisis", "trade", "macro") or re.search(MKT, t) and not tk else "ind" if re.search(IND, t) or len(tk) >= 3 else "co"
    if ev == "gen" and sc == "mkt": lv = 2; why.append("เป็นความเคลื่อนไหวของตลาดโดยรวม")
    if ev in ("earn", "macro") and surp: lv = 3; why.append("ผลออกมาต่างจากที่ตลาดคาดไว้")
    elif ev == "earn" and big and move: lv = 3; why.append("ตัวเลขเปลี่ยนแรงในบริษัทขนาดใหญ่")
    if ev == "mna" and (big or re.search(r"billion|bn\b|พันล้าน|หมื่นล้าน|แสนล้าน", t)): lv = 3; why.append("เป็นดีลขนาดใหญ่")
    if ev == "gen" and sc == "mkt" and re.search(r"plunge|tumble|crash|ร่วงหนัก|ดิ่งหนัก|ทรุดหนัก", t): lv = 3; why.append("ตลาดเคลื่อนไหวรุนแรง")
    if ev == "gen" and re.search(ASSET, t) and re.search(MOVE, t): lv = max(lv, 2); why.append("ราคาสินทรัพย์หลักเคลื่อนไหวแรง")
    if ev == "rate" and lv == 3 and not re.search(RATE_DEC, t): lv = 2; why.append("เป็นความเห็นหรือการคาดการณ์เรื่องดอกเบี้ย ยังไม่ใช่การตัดสินใจจริง")
    if lv == 3 and re.search(WRAP, t): lv = 2; why.append("เป็นข่าวสรุปตลาดประจำวัน")
    if lv == 3 and re.search(OPIN, t): lv = 2; why.append("เป็นบทความมุมมองหรือคาดการณ์ ไม่ใช่เหตุการณ์ที่เกิดแล้ว")
    if big: why.append("เกี่ยวกับบริษัทขนาดใหญ่ (" + ", ".join(k.replace(".US", "") for k in big[:3]) + ")")
    if ev != "pr": why.append(SC_WHY[sc])
    if re.search(LONG, t): why.append("ผลอาจต่อเนื่องระยะยาว")
    if trusted(publisher): why.append("มาจากสำนักข่าวหลัก (" + publisher + ")")
    else:
        if lv == 3: lv = 2
        why.append("แหล่งข่าวยังไม่อยู่ในรายชื่อสำนักข่าวหลัก จึงไม่จัดเป็นข่าวแดง")
    if ev == "gen" and lv == 1: why.insert(0, "เป็นความเคลื่อนไหวทั่วไป ผลต่อตลาดน้อย")
    p, n = bool(re.search(POS, t)), bool(re.search(NEG, t))
    im = "unk" if p and n else "pos" if p else "neg" if n else "neu" if re.search(NEU, t) else "unk"
    return {"lv": lv, "im": im, "why": why, "ev": ev, "sc": sc}

def tickers(title, th_keys, us_names):
    out = []
    for w in re.findall(r"(?<![A-Za-z0-9])[A-Z][A-Z0-9&]{1,9}(?![A-Za-z0-9])", title or ""):
        if w in th_keys and w not in NOT_TK and w not in out: out.append(w)
    low = (title or "").lower()
    for name, k in us_names.items():
        if k and re.search(r"(?<![a-z])" + re.escape(name) + r"(?![a-z])", low) and k not in out: out.append(k)
    return out

def tkey(t):
    t = re.sub(r"\s[-|–]\s[^-|–]{2,40}$", "", t or "")
    return re.sub(r"\W+", "", t.lower())[:60]

def dedupe(items):
    """one item per story: the most trusted publisher's copy, every category it was found in"""
    by = {}
    for x in items:
        k = tkey(x["t"])
        if not k: continue
        y = by.get(k)
        if y is None: by[k] = dict(x, c=list(x.get("c") or [])); continue
        cats = sorted(set(y["c"]) | set(x.get("c") or []))
        if trusted(x["s"]) and not trusted(y["s"]) or x["at"] < y["at"] and trusted(x["s"]) == trusted(y["s"]):
            keep = dict(x)
        else:
            keep = y
        keep["c"] = cats; by[k] = keep
    return list(by.values())

def parse(raw, cat, en, now):
    x = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    out = []
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        t = re.search(r"<title>(.*?)</title>", it, re.S); l = re.search(r"<link>(.*?)</link>", it, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it); s = re.search(r"<source[^>]*>(.*?)</source>", it, re.S)
        if not (t and l and d and s): continue
        title = html.unescape(re.sub(r"<[^>]+>", "", t.group(1))).strip()
        pub = html.unescape(s.group(1)).strip()
        if title.endswith(" - " + pub): title = title[: -len(pub) - 3].strip()
        link = html.unescape(l.group(1)).strip()
        if not title or not pub or not link.startswith("https://") or pub.lower() in ("facebook", "youtube", "tiktok", "x"): continue
        try: at = int(email.utils.parsedate_to_datetime(d.group(1)).timestamp())
        except Exception: continue
        if at < now - KEEP_S or at > now + 3600: continue
        out.append({"t": title[:240], "s": pub[:60], "u": link[:600], "at": at, "c": [cat], "en": 0 if re.search(r"[\u0e00-\u0e7f]", title) else 1})
    return out

# Official sources: free and public, first-hand for the news that matters most (rate decisions).
# (publisher, feed, categories, links to keep). Big newsrooms' own RSS feeds are for personal use only, so they come
# in through Google News headlines with a link to the original instead.
OFFICIAL = [
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_monetary.xml", ["macro", "us"], ""),
    ("European Central Bank", "https://www.ecb.europa.eu/rss/press.html", ["macro", "eu"], r"/press/pr/"),
]
MIN_GAP = 4 * 60  # the news job runs every 5 minutes; a run sooner than this is skipped

def parse_official(raw, pub, cats, now, keep="", home=None):
    x = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    cd = lambda v: html.unescape(re.sub(r"^\s*<!\[CDATA\[|\]\]>\s*$", "", v.strip())).strip()
    out = []
    for it in re.findall(r"<item[ >](.*?)</item>", x, re.S):
        t = re.search(r"<title>(.*?)</title>", it, re.S); l = re.search(r"<link>(.*?)</link>", it, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S)
        if not (t and l and d): continue
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cd(t.group(1)))).strip()
        link = re.sub(r"(?<=[a-z])//+", "/", cd(l.group(1)))
        if not title or not link.startswith("https://") or (keep and not re.search(keep, link)): continue
        if home and urllib.parse.urlsplit(link).hostname != home: continue  # an official feed links to its own site only
        try: at = int(email.utils.parsedate_to_datetime(cd(d.group(1))).timestamp())
        except Exception: continue
        if at < now - KEEP_S or at > now + 3600: continue
        out.append({"t": title[:240], "s": pub, "u": link[:600], "at": at, "c": list(cats), "en": 1})
    return out

def gn_url(q, lang):
    hl, gl, ceid = lang
    return "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q + " when:2d", "hl": hl, "gl": gl, "ceid": ceid})

def http_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()

def jload(p, d=None):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception: return d

def jsave(p, o):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(o, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, p)

def iso(ts): return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def thday(ts): return time.strftime("%Y-%m-%d", time.gmtime(ts + BKK))

def universe(D):
    I = jload(os.path.join(D, "i.json"), {}) or {}
    return {k for k, *_ in (I.get("x") or []) if isinstance(k, str) and re.fullmatch(r"[A-Z][A-Z0-9&]{1,9}", k)} | {k for k in BIG if "." not in k}

def morningstar():
    if not os.environ.get("MORNINGSTAR_KEY", "").strip():
        return {"n": "Morningstar", "ok": False, "wait": 1, "err": "รอสัญญาการใช้ข้อมูลและกุญแจ API จาก Morningstar"}
    # the endpoint and fields come with the licence; nothing is fetched until they are set here from Morningstar's documentation
    return {"n": "Morningstar", "ok": False, "wait": 1, "err": "มีกุญแจแล้ว รอตั้งค่าตัวเชื่อมตามเอกสาร API ของสัญญา"}

def run(D, fetch=http_get):
    now = int(time.time())
    old = jload(os.path.join(D, "news.json"), {}) or {}
    th_keys = universe(D)
    got, fails, err = [], 0, ""
    for cat, q, lang in FEEDS:
        try:
            xs = [x for x in parse(fetch(gn_url(q, lang)), cat, lang is EN, now) if keep_pub(x["s"], x["en"])]
            got += sorted(xs, key=lambda x: -x["at"])[:PER_FEED]
        except Exception as e:
            fails += 1; err = (type(e).__name__ + ": " + str(e))[:160]
    ofails, oerr = 0, ""
    for pub, url, cats, kp in OFFICIAL:
        try: got += parse_official(fetch(url), pub, cats, now, kp, urllib.parse.urlsplit(url).hostname)
        except Exception as e:
            ofails += 1; oerr = (pub + ": " + type(e).__name__ + ": " + str(e))[:160]
    for x in got:
        x["tk"] = tickers(x["t"], th_keys, US_NAMES)
        x.update(classify(x["t"], x["s"], x["tk"]))
        x["id"] = hashlib.sha1(tkey(x["t"]).encode()).hexdigest()[:12]
    keep = [x for x in (old.get("it") or []) if isinstance(x, dict) and x.get("at", 0) >= now - KEEP_S and x.get("id")]
    items = dedupe(got + keep)
    items.sort(key=lambda x: (-x["at"], -x["lv"]))
    items = items[:500]
    src = dict(old.get("src") or {})
    pg = src.get("gn") or {}
    if fails == len(FEEDS):
        src["gn"] = {"n": "Google News (หัวข่าวจากสำนักข่าวต่าง ๆ)", "ok": False, "at": pg.get("at"), "err": err or "ดึงข่าวไม่ได้"}
    else:
        src["gn"] = {"n": "Google News (หัวข่าวจากสำนักข่าวต่าง ๆ)", "ok": True, "at": iso(now), "n_new": len(got),
                     "err": f"{fails} จาก {len(FEEDS)} หมวดดึงไม่ได้รอบนี้" if fails else ""}
    po = src.get("of") or {}
    src["of"] = {"n": "ธนาคารกลางสหรัฐฯ (Fed) และธนาคารกลางยุโรป (ECB) จากเว็บทางการ", "ok": ofails < len(OFFICIAL),
                 "at": iso(now) if ofails < len(OFFICIAL) else po.get("at"), "err": oerr if ofails else ""}
    src["ms"] = morningstar()
    out = {"v": 1, "at": iso(now), "src": src, "it": items}
    jsave(os.path.join(D, "news.json"), out)
    H = os.path.join(D, "news")
    days = {}
    for x in got: days.setdefault(thday(x["at"]), []).append(x)
    for day, xs in days.items():
        p = os.path.join(H, day + ".json"); h = jload(p, {}) or {}
        have = {y.get("id"): y for y in (h.get("it") or []) if isinstance(y, dict)}
        for y in xs: have.setdefault(y["id"], y)
        jsave(p, {"it": sorted(have.values(), key=lambda y: -y["at"])})
    if os.path.isdir(H):
        cut = thday(now - HIST_DAYS * 86400)
        for f in os.listdir(H):
            if re.fullmatch(r"\d{4}-\d\d-\d\d\.json", f) and f[:10] < cut: os.remove(os.path.join(H, f))
    return out

def main():
    D = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "data"
    old = jload(os.path.join(D, "news.json"), {}) or {}
    try: last = datetime.datetime.strptime(old.get("at", ""), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
    except Exception: last = 0
    if "--force" not in sys.argv and time.time() - last < MIN_GAP:
        print("news: fresh enough, skipped"); return
    o = run(D)
    c = {l: sum(1 for x in o["it"] if x["lv"] == l) for l in (3, 2, 1)}
    print(f"news: {len(o['it'])} items (red {c[3]}, yellow {c[2]}, green {c[1]}) · gn {o['src']['gn']}")

if __name__ == "__main__":
    main()
