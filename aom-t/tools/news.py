#!/usr/bin/env python3
"""Aom-T daily stock news ("ข่าวหุ้นประจำวัน"): real headlines only, ranked red / yellow / green by importance.

Writes into DATA_DIR (and keeps what earlier runs left there):
  news.json              {"v":1, "at": iso, "src": {id: status}, "it": [item, ...]}   the last 3 days, newest first
  news/YYYY-MM-DD.json   {"it": [...]} every item seen on that Thai date; 30 days are kept
item: id, t (headline as published), en (1 = English), s (publisher), u (https link), at (unix time), c (categories),
  lv (3 red: must know, 2 yellow: worth knowing, 1 green: low impact), im (pos / neg / neu / unk: separate from lv),
  why (Thai reasons for the level), tk (related stock keys as in i.json), ev (event type), sc (mkt / ind / co),
  ft (unix time this app first received it), cc (countries / markets), ind (industries and assets),
  src [{s, u, at, t}] every newsroom that reported the same event, ns (how many), up (time a new newsroom joined),
  via "yf" + d (Yahoo Finance feed blurb, word for word) or "gd" (found through GDELT), of (1 = official site), op (1 = opinion or stock pick), pr (1 = company press release),
  ai {th, sum, what, why, stk, ind, st, lt, kind, lw, co, at}: Claude's Thai explanation, the app's own analysis.
Colour is importance only, never a buy or sell signal. Unknown publishers and opinion pieces are never red.

Sources:
  gn  Google News RSS search feeds (Thai and English publishers; headline, publisher, time and link only)
  yf  Yahoo Finance headline RSS per symbol basket, a few baskets per run (see the note above YF)
  gd  GDELT DOC API, one query per run, known newsrooms only (open data: credit and link the GDELT Project)
  of  official feeds: Fed, ECB, Bank of England, Bank of Japan, Reserve Bank of Australia, Bank of Canada, US BEA
  ai  Claude (GitHub secret ANTHROPIC_API_KEY; model NEWS_AI_MODEL, daily cap NEWS_AI_DAY_MAX). Without a key: waiting.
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
GX = [  # more of the world, a few each run (all of them about every 20 minutes): (categories, query)
    (["asia"], "Japan stocks Nikkei OR Bank of Japan"), (["asia"], "China stocks OR Hong Kong Hang Seng OR PBOC"),
    (["asia"], "South Korea KOSPI OR Taiwan stocks TAIEX"), (["asia"], "India stocks Sensex OR Nifty OR RBI"),
    (["eu"], "FTSE 100 OR Bank of England"), (["eu"], "DAX Germany stocks OR France CAC 40"),
    (["us"], "Canada TSX stocks OR Bank of Canada"), (["asia"], "Australia ASX stocks OR RBA"),
    (["em"], "emerging markets stocks Brazil OR Mexico OR Indonesia OR Vietnam"),
    (["tech"], "semiconductor OR data center OR cloud computing stocks"), (["tech"], "cybersecurity OR robotics OR space stocks"),
    (["energy"], "oil prices OR OPEC OR natural gas OR energy stocks"), (["crypto"], "bitcoin OR crypto market"),
    (["macro"], "Treasury yields OR bond market OR dollar index"), (["macro"], "tariffs OR sanctions OR trade deal"),
    (["macro"], "jobs report OR CPI OR GDP data"), (["co"], "earnings results OR merger acquisition OR share buyback"),
    (["co"], "analyst downgrade OR upgrade OR price target"), (["tech"], "electric vehicle stocks OR healthcare stocks OR biotech FDA"),
    (["macro"], "war OR conflict markets oil stocks OR geopolitical risk"), (["gold"], "silver prices OR gold demand central banks"),
]
GX_PER_RUN = 6
TRUST = ("reuters", "bloomberg", "cnbc", "wall street journal", "wsj", "financial times", "associated press", "ap news",
    "nikkei", "barron", "marketwatch", "the economist", "yahoo finance", "investing.com", "fortune", "forbes", "business insider",
    "axios", "morningstar", "kitco", "the guardian", "bbc", "cnn", "new york times", "south china morning post", "the japan times",
    "bangkok post", "the nation", "กรุงเทพธุรกิจ", "bangkokbiznews", "ประชาชาติ", "prachachat", "ฐานเศรษฐกิจ", "thansettakij",
    "ข่าวหุ้น", "kaohoon", "ทันหุ้น", "thunhoon", "the standard", "infoquest", "อินโฟเควสท์", "efinance", "ผู้จัดการ", "mgr online",
    "thai pbs", "ไทยพีบีเอส", "ไทยรัฐ", "thairath", "มติชน", "matichon", "money channel", "โพสต์ทูเดย์", "posttoday", "เดลินิวส์",
    "dailynews", "bangkok insight", "ไทยโพสต์", "thaipost", "สำนักข่าวไทย", "อสมท", "pptv", "ch3", "amarin", "workpoint", "brandinside",
    "longtunman", "the momentum", "spring news", "ไทยรัฐออนไลน์", "set.or.th", "ตลาดหลักทรัพย์", "ธนาคารแห่งประเทศไทย", "bot.or.th", "federal reserve", "european central bank",
    "bank of england", "bank of japan", "reserve bank of australia", "bank of canada", "bureau of economic analysis")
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
    ("rate", 3, r"interest rate|statement on monetary policy|policy rate|bank rate|\bcash rate\b|monetary policy decision|federal open market committee|rate cut|rate hike|rate decision|(?:raise|raises|raised|hike|hikes|hiked|cut|cuts|hold|holds|held) (?:interest )?rates|fomc|fed (?:holds|cuts|raises)|ดอกเบี้ยนโยบาย|กนง|ขึ้นดอกเบี้ย|ลดดอกเบี้ย|คงดอกเบี้ย|คงอัตราดอกเบี้ย|ประชุมเฟด",
        "เป็นเรื่องอัตราดอกเบี้ย ซึ่งกระทบต้นทุนเงินและราคาหุ้นทั้งตลาด"),
    ("crisis", 3, r"recession|financial crisis|debt crisis|default|bank run|bank failure|bank collapse|banking crisis|market crash|stock market crash|วิกฤต|ถดถอย|ผิดนัดชำระ",
        "เป็นสัญญาณวิกฤตหรือเศรษฐกิจถดถอย ซึ่งกระทบวงกว้าง"),
    ("halt", 3, r"bankrupt|chapter 11|delist|trading halt|halts trading|ล้มละลาย|ฟื้นฟูกิจการ|เพิกถอน|ห้ามซื้อขาย|พักการซื้อขาย",
        "เป็นเรื่องล้มละลาย เพิกถอน หรือหยุดซื้อขาย ซึ่งกระทบผู้ถือหุ้นโดยตรง"),
    ("trade", 3, r"tariff|sanction|trade war|\bwar\b|ภาษีนำเข้า|ภาษีตอบโต้|สงคราม|คว่ำบาตร",
        "เป็นเรื่องภาษีการค้า สงคราม หรือการคว่ำบาตร ซึ่งกระทบหลายประเทศและหลายอุตสาหกรรม"),
    ("capital", 2, r"share offering|stock offering|capital raise|rights offering|raises \$[\d.]+ ?(?:billion|million|bn|m)\b in (?:a )?(?:share|stock)|เพิ่มทุน|ออกหุ้นใหม่|ขายหุ้นเพิ่มทุน",
        "เป็นการระดมทุนหรือเพิ่มทุน ซึ่งอาจทำให้สัดส่วนของผู้ถือหุ้นเดิมลดลง"),
    ("mna", 2, r"acquire|acquisition|merger|takeover|to buy .{0,40}(?:billion|bn)|ควบรวม|เข้าซื้อกิจการ|เทคโอเวอร์|ซื้อกิจการ",
        "เป็นการควบรวมหรือซื้อกิจการ"),
    ("supply", 2, r"energy crisis|opec\+? (?:cut|agree|decide)|supply disruption|pipeline (?:attack|shut)|วิกฤตพลังงาน|โอเปก",
        "เป็นเรื่องอุปทานพลังงาน ซึ่งกระทบราคาน้ำมัน ต้นทุนธุรกิจ และเงินเฟ้อ"),
    ("disaster", 2, r"earthquake|hurricane|typhoon|tsunami|wildfire|flooding|floods\b|แผ่นดินไหว|พายุ|น้ำท่วม|ไฟป่า|สึนามิ",
        "เป็นภัยธรรมชาติที่อาจกระทบการผลิต การขนส่ง หรือบริษัทประกันภัย"),
    ("macro", 2, r"\bcpi\b|inflation|jobs report|payrolls|unemployment rate|\bgdp\b|trade in goods|trade balance|trade deficit|personal income|\bpce\b|tankan|price index|retail sales|industrial production|เงินเฟ้อ|จีดีพี|ตัวเลขการจ้างงาน|ส่งออก",
        "เป็นตัวเลขเศรษฐกิจที่ตลาดใช้ตัดสินใจ"),
    ("earn", 2, r"earnings|quarterly results|revenue|profit|net income|guidance|กำไร|ขาดทุน|ผลประกอบการ|งบไตรมาส|รายได้",
        "เป็นผลประกอบการของบริษัท"),
    ("mgmt", 2, r"\bceo\b|\bcfo\b|chief .{0,20}officer|resign|steps down|appoint|names new|ผู้บริหาร|แต่งตั้ง|ลาออก|ซีอีโอ|กรรมการผู้จัดการ",
        "เป็นการเปลี่ยนแปลงผู้บริหาร"),
    ("expand", 2, r"expand|expansion|new plant|new factory|investment plan|capex|invests|ขยาย|ลงทุนเพิ่ม|โรงงานใหม่|สาขาใหม่|เงินลงทุน",
        "เป็นการขยายธุรกิจหรือลงทุนเพิ่ม"),
    ("analyst", 2, r"upgrade|downgrade|price target|ปรับเป้า|ราคาเป้าหมาย|แนะนำซื้อ|แนะนำขาย|ปรับคำแนะนำ",
        "นักวิเคราะห์ปรับมุมมองหรือราคาเป้าหมาย"),
    ("legal", 2, r"lawsuit|\bsues\b|\bsued\b|antitrust|probe|investigation|class action|settlement|ฟ้อง|สอบสวน|คดี|ปรับเงิน",
        "เป็นคดีความหรือการสอบสวน ซึ่งอาจมีค่าปรับหรือกระทบชื่อเสียงบริษัท"),
    ("insider", 2, r"insider (?:buy|sell|trad)|(?:ceo|cfo|chairman|director|founder) (?:buys|sells|sold|bought) (?:\$[\d.]+ ?\w+ (?:of|in) )?(?:shares|stock)|ผู้บริหาร(?:ซื้อ|ขาย)หุ้น",
        "ผู้บริหารหรือผู้ถือหุ้นใหญ่ซื้อขายหุ้นของบริษัทตัวเอง"),
    ("payout", 2, r"dividend|buyback|share repurchase|ปันผล|ซื้อหุ้นคืน", "เป็นเรื่องเงินปันผลหรือการซื้อหุ้นคืน"),
    ("ipo", 2, r"\bipo\b|ไอพีโอ|เข้าจดทะเบียน|เสนอขายหุ้นครั้งแรก", "เป็นหุ้นเข้าตลาดใหม่ (IPO)"),
    ("product", 2, r"\blaunch(?:es|ed)?\b|unveil|introduces|rolls out|debuts|เปิดตัว",
        "เป็นการเปิดตัวสินค้าหรือบริการใหม่"),
    ("pr", 1, r"\bcsr\b|charity|donat|award|sponsor|รางวัล|มอบทุน|มอบเงิน|กิจกรรม|ปลูกป่า|ทุนการศึกษา|สัมมนา|ฉลอง|แคมเปญ|ร่วมสนับสนุน",
        "เป็นข่าวประชาสัมพันธ์หรือกิจกรรมของบริษัท ผลต่อราคาหุ้นน้อย"),
]
POS = r"\bbeat|\btops\b|surge|soar|jump|rall(?:y|ies)|record high|\brises\b|\bgains\b|upgrade|raises guidance|raises outlook|wins contract|approv|กำไรเพิ่ม|กำไรโต|กำไรพุ่ง|พุ่ง|ทะยาน|นิวไฮ|ทุบสถิติ|สูงสุดเป็นประวัติการณ์|ปันผลเพิ่ม|ได้งาน|ฟื้นตัว|ปิดบวก|ดีกว่าคาด|เกินคาด|อนุมัติ"
NEG = r"\bmiss|falls short|plunge|tumble|slump|\bsinks?\b|\bdrops?\b|\bfalls\b|downgrade|layoff|job cuts|lawsuit|\bsues\b|probe|fraud|bankrupt|recall|\bloss(?:es)?\b|warns|raises rates|rate hike|ขาดทุน|ร่วง|ดิ่ง|ทรุด|วูบ|ติดลบ|ฉุด|ต่ำกว่าคาด|แย่กว่าคาด|ฟ้อง|ล้มละลาย|ปลดพนักงาน|เลิกจ้าง|หั่น|ขึ้นดอกเบี้ย|ปิดลบ"
NEU = r"\bholds\b|unchanged|steady|\bflat\b|คงดอกเบี้ย|คงอัตราดอกเบี้ย|ทรงตัว|คงที่"
FARMS = ("vietnam.vn", "kucoin", "primexbt", "binance", "coinpedia", "benzinga pro", "msn")
RATE_DEC = r"(?:raise|raises|raised|hike|hikes|hiked|cut|cuts|holds|held|keeps|kept|lowers|lowered|maintains|leaves) (?:its |the |key |benchmark |interest |policy )*rates?|(?:bank|policy|cash) rate (?:maintained|unchanged|held|kept)|statement on monetary policy|rate decision|fomc statement|monetary policy decisions?$|มีมติ|มติ.{0,20}ดอกเบี้ย|ประกาศ.{0,10}ดอกเบี้ย"
OPIN = r"here's|here is|what to|how to|should you|forget |\bbest\b|top \d|\b\d+ (?:stocks|etfs|reports|reasons|things)|prediction|could |may |might |\?|ควร|คาดการณ์|มุมมอง|บทวิเคราะห์|เปิดโผ|น่าจับตา"
WRAP = r"ปิดลบ|ปิดบวก|ปิดตลาด|ปิดตัว|ปิดร่วง|ปิดพุ่ง|\bclose[sd]? (?:higher|lower|up|down|mixed)|stocks (?:rise|fall|edge|slip)|ราคาทองวันนี้|ทองเปิดตลาด|ทองคำแท่ง"
ASSET = r"gold|oil|bitcoin|crude|ทองคำ|ราคาทอง|น้ำมัน|บิตคอยน์"
SC_WHY = {"mkt": "กระทบตลาดโดยรวม", "ind": "กระทบทั้งอุตสาหกรรม", "co": "กระทบบริษัทเป็นหลัก"}

def trusted(pub):
    p = (pub or "").lower().strip()
    return p in TRUST_EXACT or any(t in p for t in TRUST)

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
OFFICIAL = [  # (publisher, feed, categories, links to keep): central banks and statistics offices, from their own sites
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_monetary.xml", ["macro", "us"], ""),
    ("European Central Bank", "https://www.ecb.europa.eu/rss/press.html", ["macro", "eu"], r"/press/pr/"),
    ("Bank of England", "https://www.bankofengland.co.uk/rss/news", ["macro", "eu"], r"/news/"),
    ("Bank of Japan", "https://www.boj.or.jp/en/rss/whatsnew.xml", ["macro", "asia"], r"/mopo/(?:mpmdeci|outlook)/|/statistics/tk/|/statistics/pi/|/intl_finance/|/announcements/"),
    ("Reserve Bank of Australia", "https://www.rba.gov.au/rss/rss-cb-media-releases.xml", ["macro", "asia"], ""),
    ("Bank of Canada", "https://www.bankofcanada.ca/content_type/press-releases/feed/", ["macro"], ""),
    ("U.S. Bureau of Economic Analysis", "https://apps.bea.gov/rss/rss.xml", ["macro", "us"], r"^(?!.*(?:state|county|metropolitan|territor|-area|puerto-rico))"),
]
MIN_GAP = 4 * 60  # the news job runs every 5 minutes; a run sooner than this is skipped

def site(h): return re.sub(r"^(?:www|apps)\.", "", (h or "").lower())

def parse_official(raw, pub, cats, now, keep="", home=None):
    x = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    cd = lambda v: html.unescape(re.sub(r"^\s*<!\[CDATA\[|\]\]>\s*$", "", v.strip())).strip()
    out = []
    for it in re.findall(r"<item[ >](.*?)</item>", x, re.S):
        t = re.search(r"<title>(.*?)</title>", it, re.S); l = re.search(r"<link>(.*?)</link>", it, re.S)
        d = re.search(r"<(pubDate|dc:date)>(.*?)</(?:pubDate|dc:date)>", it, re.S)
        if not (t and l and d): continue
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cd(t.group(1)))).strip()
        link = re.sub(r"(?<=[a-z])//+", "/", cd(l.group(1)))
        if home and link.startswith("http://" + home + "/"): link = "https://" + link[7:]
        if not title or not link.startswith("https://") or (keep and not re.search(keep, link)): continue
        if home and site(urllib.parse.urlsplit(link).hostname) != site(home): continue  # an official feed links to its own site only
        try:
            ds = cd(d.group(2))
            dt = email.utils.parsedate_to_datetime(ds) if d.group(1) == "pubDate" else datetime.datetime.fromisoformat(ds.replace("Z", "+00:00"))
            if dt.tzinfo is None: continue
            at = int(dt.timestamp())
        except Exception: continue
        if at < now - KEEP_S or at > now + 3600: continue
        out.append({"t": title[:240], "s": pub, "u": link[:600], "at": at, "c": list(cats), "en": 1, "of": 1})
    return out

# ---------------- Yahoo Finance headline feeds ----------------
# Yahoo's terms for its RSS feeds: show the content as provided, without modification, credit Yahoo and link to the
# full article, no advertising in the feed, no high-volume use. So: the headline and blurb are kept word for word (t, d),
# every item links to the article and says it came through Yahoo Finance (via "yf"), and only a few baskets of symbols
# are asked for per run (each basket comes round about every 15 minutes). Anything Thai the app adds is its own
# explanation, shown apart from Yahoo's text.
YF_URL = "https://feeds.finance.yahoo.com/rss/2.0/headline?"
YF = [  # (categories, symbols)
    (["us"], "^GSPC,^DJI,^IXIC,SPY,QQQ"),
    (["tech", "us"], "NVDA,AAPL,MSFT,GOOGL,AMZN,META,TSLA,AVGO,AMD,TSM"),
    (["asia"], "^N225,^HSI,000001.SS,^KS11,^TWII,^NSEI,^AXJO"),
    (["eu"], "^FTSE,^GDAXI,^FCHI,^STOXX50E,ASML,SAP"),
    (["gold"], "GC=F,SI=F,GLD"),
    (["energy"], "CL=F,BZ=F,NG=F,XOM,CVX"),
    (["crypto"], "BTC-USD,ETH-USD,SOL-USD"),
    (["macro"], "^TNX,DX-Y.NYB,EURUSD=X,JPY=X"),
    (["etf"], "VOO,VTI,IWM,VNQ,SCHD"),
    (["asia"], "BABA,0700.HK,7203.T,005930.KS,2330.TW,INFY"),
    (["em"], "EEM,EWZ,EWW,INDA,VWO"),
    (["th"], "^SET.BK,PTT.BK,AOT.BK,CPALL.BK,KBANK.BK"),
]
YF_PER_RUN = 4
YF_HOSTS = {"finance.yahoo.com": "Yahoo Finance", "reuters.com": "Reuters", "fool.com": "The Motley Fool", "investors.com": "Investor's Business Daily",
    "barrons.com": "Barron's", "marketwatch.com": "MarketWatch", "cnbc.com": "CNBC", "bloomberg.com": "Bloomberg", "stocktwits.com": "Stocktwits",
    "247wallst.com": "24/7 Wall St.", "zacks.com": "Zacks", "seekingalpha.com": "Seeking Alpha", "benzinga.com": "Benzinga", "financialpost.com": "Financial Post",
    "investopedia.com": "Investopedia", "beincrypto.com": "BeInCrypto", "intellinews.com": "bne IntelliNews", "thestreet.com": "TheStreet",
    "globenewswire.com": "GlobeNewswire", "prnewswire.com": "PR Newswire", "businesswire.com": "Business Wire", "accesswire.com": "Accesswire",
    "kiplinger.com": "Kiplinger", "insidermonkey.com": "Insider Monkey", "gurufocus.com": "GuruFocus", "simplywall.st": "Simply Wall St",
    "apnews.com": "Associated Press", "ft.com": "Financial Times", "wsj.com": "Wall Street Journal", "fortune.com": "Fortune", "forbes.com": "Forbes",
    "businessinsider.com": "Business Insider", "investing.com": "Investing.com", "coindesk.com": "CoinDesk", "kitco.com": "Kitco", "morningstar.com": "Morningstar"}
OPIN_HOSTS = ("fool.com", "247wallst.com", "insidermonkey.com", "gurufocus.com", "simplywall.st", "zacks.com", "seekingalpha.com", "kiplinger.com",
    "investopedia.com", "stocktwits.com", "beincrypto.com")  # mostly picks, lists and opinion: kept, never above green
WIRE_HOSTS = ("globenewswire.com", "prnewswire.com", "businesswire.com", "accesswire.com")  # the company's own press release

def host_of(u):
    h = (urllib.parse.urlsplit(u).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h

def yf_url(syms): return YF_URL + urllib.parse.urlencode({"s": syms, "region": "US", "lang": "en-US"})

def parse_yf(raw, cats, now):
    x = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    cd = lambda v: html.unescape(re.sub(r"^\s*<!\[CDATA\[|\]\]>\s*$", "", (v or "").strip())).strip()
    out = []
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        t = re.search(r"<title>(.*?)</title>", it, re.S); l = re.search(r"<link>(.*?)</link>", it, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S); ds = re.search(r"<description>(.*?)</description>", it, re.S)
        if not (t and l and d): continue
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cd(t.group(1)))).strip()
        link = re.sub(r"[?&]\.tsrc=rss$", "", cd(l.group(1)))
        if not title or not link.startswith("https://") or re.search(r"[฀-๿]", title): continue
        h = host_of(link)
        if any(f in h for f in FARMS): continue
        try: at = int(email.utils.parsedate_to_datetime(cd(d.group(1))).timestamp())
        except Exception: continue
        if at < now - KEEP_S or at > now + 3600: continue
        desc = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cd(ds.group(1)) if ds else "")).strip()
        pub = YF_HOSTS.get(h) or next((v for k, v in YF_HOSTS.items() if h.endswith("." + k)), h)
        out.append({"t": title[:240], "d": desc[:400], "s": pub[:60], "u": link[:600], "at": at, "c": list(cats), "en": 1, "via": "yf", "h": h})
    return out

# ---------------- GDELT (a free index of the world's online news) ----------------
# The GDELT Project's datasets are open for any use, commercial included, as long as the GDELT Project is credited and
# linked (https://www.gdeltproject.org/about.html). GDELT finds the articles; each one stays its publisher's: only the
# headline, the newsroom and the link are kept, and the app says it was found through GDELT. One query per run, in turn,
# because GDELT asks for no more than one request every five seconds. Only newsrooms on the list below are kept: the open
# web has many copy sites.
GD_URL = "https://api.gdeltproject.org/api/v2/doc/doc?"
GD = [  # (categories, query)
    (["us"], '("stock market" OR "wall street" OR "s&p 500" OR nasdaq)'),
    (["asia"], '(nikkei OR "hang seng" OR kospi OR sensex OR "asian markets" OR "asia stocks")'),
    (["eu"], '(ftse OR dax OR "stoxx 600" OR "european shares" OR "european stocks")'),
    (["macro"], '("central bank" OR inflation OR "interest rates" OR "bond yields")'),
    (["co"], '(earnings OR acquisition OR merger OR "profit warning" OR ipo)'),
    (["em"], '("emerging markets" OR "indonesia stocks" OR "vietnam stocks" OR "brazil stocks" OR "mexico peso")'),
    (["energy", "gold"], '("oil prices" OR opec OR "gold prices" OR "copper prices")'),
    (["tech"], '(semiconductor OR chipmaker OR "artificial intelligence" OR "data center") (stocks OR shares)'),
    (["crypto"], '(bitcoin OR ethereum OR "crypto market")'),
    (["th"], '(thailand OR thai OR baht OR "bank of thailand") (economy OR stocks OR baht OR exports OR tourism)'),
]
GD_HOSTS = {"theguardian.com": "The Guardian", "bbc.com": "BBC", "bbc.co.uk": "BBC", "nytimes.com": "New York Times", "cnn.com": "CNN",
    "apnews.com": "Associated Press", "reuters.com": "Reuters", "cnbc.com": "CNBC", "bloomberg.com": "Bloomberg", "ft.com": "Financial Times",
    "wsj.com": "Wall Street Journal", "marketwatch.com": "MarketWatch", "barrons.com": "Barron's", "fortune.com": "Fortune", "forbes.com": "Forbes",
    "businessinsider.com": "Business Insider", "axios.com": "Axios", "npr.org": "NPR", "economist.com": "The Economist", "investing.com": "Investing.com",
    "asia.nikkei.com": "Nikkei Asia", "scmp.com": "South China Morning Post", "japantimes.co.jp": "The Japan Times", "straitstimes.com": "The Straits Times",
    "channelnewsasia.com": "CNA", "koreaherald.com": "The Korea Herald", "koreatimes.co.kr": "The Korea Times", "focustaiwan.tw": "Focus Taiwan",
    "taipeitimes.com": "Taipei Times", "economictimes.indiatimes.com": "The Economic Times", "livemint.com": "Mint", "business-standard.com": "Business Standard",
    "thehindubusinessline.com": "BusinessLine", "theedgemalaysia.com": "The Edge Malaysia", "abc.net.au": "ABC News (Australia)", "afr.com": "Australian Financial Review",
    "theglobeandmail.com": "The Globe and Mail", "cbc.ca": "CBC", "bnnbloomberg.ca": "BNN Bloomberg", "dw.com": "DW", "france24.com": "France 24",
    "euronews.com": "Euronews", "aljazeera.com": "Al Jazeera", "independent.co.uk": "The Independent", "cityam.com": "City A.M.", "thisismoney.co.uk": "This is Money",
    "kitco.com": "Kitco", "coindesk.com": "CoinDesk", "oilprice.com": "OilPrice.com", "mining.com": "MINING.COM", "bangkokpost.com": "Bangkok Post",
    "nationthailand.com": "The Nation Thailand", "thestar.com.my": "The Star (Malaysia)", "vnexpress.net": "VnExpress", "jakartaglobe.id": "Jakarta Globe"}
TRUST_EXACT = {v.lower() for v in GD_HOSTS.values()}  # whole names only: short ones such as "dw" or "mint" sit inside other names
GD_PER_RUN = 1

def gd_url(q): return GD_URL + urllib.parse.urlencode({"query": q + " sourcelang:english", "mode": "artlist", "format": "json",
    "maxrecords": "75", "timespan": "6h", "sort": "datedesc"})

def gd_pub(h): return GD_HOSTS.get(h) or next((v for k, v in GD_HOSTS.items() if h.endswith("." + k)), None)

def parse_gd(raw, cats, now):
    x = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    try: arts = (json.loads(x) or {}).get("articles") or []
    except ValueError: raise ValueError("GDELT ตอบกลับไม่ใช่ข้อมูลข่าว: " + re.sub(r"\s+", " ", x)[:80])
    out = []
    for a in arts:
        if not isinstance(a, dict): continue
        title = re.sub(r"\s+", " ", html.unescape(str(a.get("title") or ""))).strip()
        link = str(a.get("url") or "")
        if not title or not link.startswith("https://") or re.search(r"[฀-๿]", title) or len(title) < 15: continue
        h = host_of(link); pub = gd_pub(h)
        if not pub or (a.get("language") or "English") != "English": continue
        try: at = int(datetime.datetime.strptime(str(a.get("seendate")), "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc).timestamp())
        except ValueError: continue
        if at < now - KEEP_S or at > now + 3600: continue
        out.append({"t": title[:240], "s": pub, "u": link[:600], "at": at, "c": list(cats), "en": 1, "via": "gd", "h": h})
    return out

# ---------------- country / market and industry tags ----------------
CC = [("us", r"wall street|s&p 500|\bs&p\b|nasdaq|dow jones|\bdow\b|federal reserve|\bfed\b|u\.s\.|united states|\bamerican?\b|treasur|หุ้นสหรัฐ|ดาวโจนส์|แนสแด็ก|เฟด|สหรัฐ"),
    ("jp", r"japan|nikkei|tokyo|\bboj\b|bank of japan|\byen\b|ญี่ปุ่น|นิกเกอิ|เยน"),
    ("cn", r"china|chinese|shanghai|shenzhen|beijing|\bpboc\b|yuan|จีน|หยวน"),
    ("hk", r"hong kong|hang seng|ฮ่องกง|ฮั่งเส็ง"),
    ("kr", r"korea|kospi|seoul|samsung|hyundai|เกาหลี"),
    ("tw", r"taiwan|taiex|tsmc|ไต้หวัน"),
    ("in", r"\bindia|sensex|nifty|mumbai|rupee|อินเดีย"),
    ("uk", r"\bu\.?k\.?\b|britain|british|ftse|london|bank of england|sterling|อังกฤษ"),
    ("de", r"german|\bdax\b|frankfurt|bundesbank|เยอรมนี"),
    ("fr", r"france|french|cac 40|paris|ฝรั่งเศส"),
    ("eu", r"europe|euro ?zone|\becb\b|stoxx|\beuro\b|ยุโรป|อียู"),
    ("ca", r"canada|canadian|\btsx\b|toronto|bank of canada|แคนาดา"),
    ("au", r"australia|\basx\b|aussie|\brba\b|ออสเตรเลีย"),
    ("th", r"\bthai|thailand|\bset index|bangkok|ไทย|กนง|ธปท|ตลาดหลักทรัพย์แห่งประเทศไทย"),
    ("em", r"emerging market|brazil|mexico|indonesia|vietnam|turkey|south africa|saudi|ตลาดเกิดใหม่|เวียดนาม|อินโดนีเซีย")]
CC_REG = {"us": "us", "jp": "asia", "cn": "asia", "hk": "asia", "kr": "asia", "tw": "asia", "in": "asia", "au": "asia",
    "uk": "eu", "de": "eu", "fr": "eu", "eu": "eu", "th": "th", "em": "em"}
TK_CC = [(r"\.US$", "us"), (r"\.T$", "jp"), (r"\.HK$", "hk"), (r"\.(?:SS|SZ)$", "cn"), (r"\.(?:KS|KQ)$", "kr"), (r"\.TW$", "tw"),
    (r"\.(?:NS|BO)$", "in"), (r"\.L$", "uk"), (r"\.DE$", "de"), (r"\.PA$", "fr"), (r"\.TO$", "ca"), (r"\.AX$", "au"), (r"^[A-Z0-9&]+$", "th")]
INDS = [("ai", r"\bai\b|artificial intelligence|openai|anthropic|chatgpt|generative|ปัญญาประดิษฐ์|\bเอไอ"),
    ("semi", r"\bchips?\b|chipmaker|semiconductor|nvidia|tsmc|\bamd\b|intel\b|micron|asml|broadcom|qualcomm|ชิป|เซมิคอนดักเตอร์"),
    ("dc", r"data cent(?:er|re)|ดาต้าเซ็นเตอร์|ศูนย์ข้อมูล"),
    ("cloud", r"\bcloud\b|\baws\b|azure|คลาวด์"),
    ("cyber", r"cyber|hacker|hacked|ransomware|data breach|ไซเบอร์|แฮก"),
    ("robot", r"robot|humanoid|automation|หุ่นยนต์"),
    ("ev", r"\bevs?\b|electric vehicle|tesla|\bbyd\b|รถยนต์ไฟฟ้า|\bอีวี"),
    ("energy", r"\boil\b|crude|opec|natural gas|\blng\b|energy|solar|power plant|utilit|refiner|น้ำมัน|พลังงาน|ก๊าซ|โรงไฟฟ้า"),
    ("health", r"pharma|\bdrugs?\b|drugmaker|biotech|\bfda\b|vaccine|healthcare|hospital|medical|โรงพยาบาล|การแพทย์|เวชภัณฑ์"),
    ("space", r"\bspace\b|satellite|rocket|spacex|อวกาศ|ดาวเทียม"),
    ("fin", r"\bbanks?\b|banking|lender|insurer|insurance|brokerage|fintech|ธนาคาร|แบงก์|ประกันภัย|ประกันชีวิต"),
    ("gold", r"\bgold\b|ทองคำ|ราคาทอง"), ("silver", r"\bsilver\b|โลหะเงิน"),
    ("crypto", r"bitcoin|crypto|ethereum|\bbtc\b|stablecoin|บิตคอยน์|คริปโต"),
    ("bond", r"\bbonds?\b|treasur|\byields?\b|พันธบัตร|บอนด์"),
    ("fx", r"\bdollar\b|currenc|forex|\byen\b|\beuro\b|yuan|ค่าเงิน|ดอลลาร์"),
    ("etf", r"\betfs?\b|index fund|กองทุน"),
    ("reit", r"\breits?\b|real estate investment trust|\bรีท|กองทรัสต์")]
IND_CAT = {"ai": "tech", "semi": "tech", "dc": "tech", "cloud": "tech", "cyber": "tech", "robot": "tech", "space": "tech",
    "ev": "tech", "energy": "energy", "gold": "gold", "silver": "gold", "crypto": "crypto", "etf": "etf", "reit": "etf",
    "bond": "macro", "fx": "macro"}
CO_EV = {"earn", "mna", "mgmt", "expand", "analyst", "payout", "ipo", "halt", "legal", "insider", "product", "capital", "pr"}

def tags(x):
    """cc: countries/markets, ind: industries and assets; c gains the regions and topics they belong to"""
    t = (x.get("t", "") + " " + x.get("d", "") + (" " + x.get("s", "") if x.get("of") else "")).lower()  # an official source's name says its country
    cc = [k for k, rx in CC if re.search(rx, t)]
    for k in x.get("tk") or []:
        for rx, c in TK_CC:
            if re.search(rx, k):
                if c not in cc: cc.append(c)
                break
    for c in x.get("c") or []:
        if c in ("us", "th") and c not in cc: cc.append(c)
    ind = [k for k, rx in INDS if re.search(rx, t)]
    c = list(x.get("c") or [])
    add = [CC_REG[k] for k in cc if k in CC_REG] + [IND_CAT[k] for k in ind if k in IND_CAT]  # Canada belongs to no region tab
    if x.get("tk") or x.get("ev") in CO_EV: add.append("co")
    if x.get("ev") in ("rate", "crisis", "macro", "trade", "supply"): add.append("macro")
    for a in add:
        if a not in c: c.append(a)
    return {"cc": cc[:6], "ind": ind[:6], "c": c}

# ---------------- the same event from several newsrooms ----------------
STOP = set("the a an and or of to in on for as at by with from its it after over amid says say said stock stocks shares share new more than into "
    "what how why this that these those will could may might are is be been has have had was were report reports update updates just now "
    "today week year his her their our your you we they he she not but about up down out off ahead".split())
def toks(t):
    t = re.sub(r"\s[-|–]\s[^-|–]{2,40}$", "", t or "").lower()
    w = re.findall(r"[a-z][a-z'&.]+|[฀-๿]+|\d+(?:[.,]\d+)?", t)
    nums = {re.sub(r",", "", v) for v in w if v[0].isdigit()}
    return {v.strip(".'") for v in w if not v[0].isdigit() and v not in STOP and len(v) >= 3}, nums

def same_event(a, b):
    if abs(a["at"] - b["at"]) > 36 * 3600: return False
    if tkey(a["t"]) == tkey(b["t"]): return True
    (wa, na), (wb, nb) = a["_k"], b["_k"]
    if na and nb and na != nb: return False  # different figures: a different story or a later update with new numbers
    if len(wa) < 4 or len(wb) < 4: return False
    j = len(wa & wb) / len(wa | wb)
    return j >= 0.6 or j >= 0.45 and bool(set(a.get("tk") or []) & set(b.get("tk") or []))

def dedupe(items, now=None):
    """one item per event. The copy already shown keeps its id (alerts and AI notes stay with it); otherwise the most
    trusted, earliest copy leads. Every newsroom that reported it is listed in src, with its own headline and link."""
    now = now or int(time.time())
    xs = []
    for x in items:
        if not tkey(x.get("t")): continue
        x = dict(x, c=list(x.get("c") or [])); x["_k"] = toks(x["t"]); xs.append(x)
    xs.sort(key=lambda x: (0 if x.get("_o") else 1, not trusted(x["s"]), x["at"]))
    groups = []
    for x in xs:
        g = next((g for g in groups if same_event(g[0], x)), None)
        if g is None: groups.append([x])
        else: g.append(x)
    out = []
    for g in groups:
        p = dict(g[0])
        seen, src = set(), []
        for y in sorted(g + [{"s": s.get("s"), "u": s.get("u"), "at": s.get("at"), "t": s.get("t")} for s in (p.get("src") or [])], key=lambda y: y["at"] or 0):
            k = (y.get("s") or "").lower()
            if not k or k in seen or not str(y.get("u") or "").startswith("https://"): continue
            seen.add(k); src.append({"s": y["s"], "u": y["u"], "at": y["at"], "t": (y.get("t") or "")[:240]})
        for y in g[1:]:
            p["c"] = sorted(set(p["c"]) | set(y.get("c") or []))
            p["tk"] = list(dict.fromkeys((p.get("tk") or []) + (y.get("tk") or [])))[:8]
            if y.get("lv", 0) > p.get("lv", 0) and trusted(y["s"]):
                p["lv"] = y["lv"]; p["why"] = y.get("why") or p.get("why")
            if p.get("_o") and not y.get("_o") and y["s"].lower() not in {s["s"].lower() for s in (p.get("src") or [])}: p["up"] = now
        p["src"] = src[:8]; p["ns"] = len(src)
        p.pop("_k", None); p.pop("_o", None); out.append(p)
    return out

# ---------------- AI: Thai explanation of each story (Claude, server side) ----------------
# Needs the GitHub secret ANTHROPIC_API_KEY. Reads only the headline and the feed's blurb, never invents numbers
# (any number not found in the source text removes that line), and can move the colour one step at most
# (an unknown newsroom or an opinion piece can never be red). A daily cap keeps the cost known.
AI_MODEL = os.environ.get("NEWS_AI_MODEL") or "claude-opus-5-5"
AI_DAY_MAX = int(os.environ.get("NEWS_AI_DAY_MAX", "300") or 300)
AI_RUN_MAX, AI_BATCH = 20, 10
AI_FIELDS = ("th", "sum", "what", "why", "stk", "ind", "st", "lt")
AI_SYS = """You write short Thai explanations of financial news for a Thai investing app used by beginners.
For each story you get only a headline and sometimes a one-line blurb from the news feed. You have not read the article.
Rules:
- Use only facts in the headline and blurb. Never add names, numbers, dates, prices, percentages or events that are not there.
- Do not write any digit that does not appear in the source text. If a figure would help but is not given, leave it out.
- If the text is not enough to judge something, write exactly: ยังประเมินไม่ได้จากหัวข่าว
- Say clearly when a story is an opinion, a forecast or a stock pick rather than something that happened.
- Simple, natural Thai. No advice to buy or sell. No markdown.
Fields: th = faithful Thai translation of the headline (keep company names and tickers in English);
sum = 1-2 sentence summary; what = what happened; why = why it matters to investors; stk = likely effect on the companies or stocks named;
ind = likely effect on their industry; st = short-term effect (days to weeks); lt = long-term effect (months to years);
kind = fact, opinion or mixed; impact = pos, neg, neu or unk for the companies or market named;
level = 3 must-know (changes the direction of markets, big rate decision, crisis, war affecting markets, a major company's shock), 2 worth knowing (one company or industry), 1 low impact;
level_why = one Thai sentence on why that level; companies = company names exactly as written in the source."""
AI_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["items"], "properties": {"items": {"type": "array", "items": {
    "type": "object", "additionalProperties": False,
    "required": ["id", "th", "sum", "what", "why", "stk", "ind", "st", "lt", "kind", "impact", "level", "level_why", "companies"],
    "properties": {"id": {"type": "string"}, "th": {"type": "string"}, "sum": {"type": "string"}, "what": {"type": "string"},
        "why": {"type": "string"}, "stk": {"type": "string"}, "ind": {"type": "string"}, "st": {"type": "string"}, "lt": {"type": "string"},
        "kind": {"type": "string", "enum": ["fact", "opinion", "mixed"]}, "impact": {"type": "string", "enum": ["pos", "neg", "neu", "unk"]},
        "level": {"type": "integer", "enum": [1, 2, 3]}, "level_why": {"type": "string"},
        "companies": {"type": "array", "items": {"type": "string"}}}}}}}
NOINFO = "ยังประเมินไม่ได้จากหัวข่าว"
THD = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")

def nums_in(s):
    s = (s or "").translate(THD)
    return {re.sub(r"[,]", "", v).rstrip(".0") or "0" for v in re.findall(r"\d+(?:[.,]\d+)*", s)}

def ai_clean(x, a):
    """keep the AI's Thai lines that add no number of their own; returns the stored note or None"""
    if not isinstance(a, dict): return None
    srcn = nums_in(x.get("t", "") + " " + x.get("d", ""))
    out, dropped = {}, 0
    for f in AI_FIELDS:
        v = re.sub(r"<[^>]*>", "", str(a.get(f) or "")).strip()[:400]
        if not v: v = NOINFO
        if nums_in(v) - srcn: v = NOINFO; dropped += 1
        out[f] = v
    if out["th"] == NOINFO: return None
    out["kind"] = a.get("kind") if a.get("kind") in ("fact", "opinion", "mixed") else "mixed"
    out["im"] = a.get("impact") if a.get("impact") in ("pos", "neg", "neu", "unk") else "unk"
    lv = a.get("level") if a.get("level") in (1, 2, 3) else x["lv"]
    lw = re.sub(r"<[^>]*>", "", str(a.get("level_why") or "")).strip()[:300]
    out["lw"] = lw if lw and not (nums_in(lw) - srcn) else ""
    low = (x.get("t", "") + " " + x.get("d", "")).lower()
    out["co"] = [c[:60] for c in (a.get("companies") or []) if isinstance(c, str) and c.strip() and c.lower() in low][:6]
    out["lv"] = lv; out["drop"] = dropped
    return out

def ai_level(x, note):
    """the AI may move the colour one step; unknown newsrooms and opinion pieces stay below red"""
    rule = x.get("lvr", x["lv"])
    cap = 3
    if not trusted(x["s"]) or note["kind"] == "opinion" or x.get("op"): cap = 2
    if x.get("op"): cap = 1
    return max(1, min(cap, max(rule - 1, min(rule + 1, note["lv"]))))

def ai_call_sdk(payload):
    import anthropic  # installed by the news job only when the key is set
    client = anthropic.Anthropic(max_retries=2, timeout=180)
    r = client.beta.messages.create(
        model=AI_MODEL, max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": AI_SCHEMA}},
        system=AI_SYS,
        messages=[{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}])
    if r.stop_reason in ("refusal", "max_tokens"): raise RuntimeError("AI stopped: " + str(r.stop_reason))
    return json.loads(next(b.text for b in r.content if b.type == "text"))

def ai_enrich(items, src, now, call=None):
    prev = src.get("ai") or {}
    day = thday(now)
    used = prev.get("used", 0) if prev.get("day") == day else 0
    st = {"n": "AI แปลและวิเคราะห์ข่าว (Claude)", "day": day, "used": used, "max": AI_DAY_MAX, "at": prev.get("at"), "err": ""}
    if call is None:
        if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
            st.update(ok=False, wait=1, err="ยังไม่ได้ตั้งค่า ANTHROPIC_API_KEY ในระบบดึงข่าว"); src["ai"] = st; return
        call = ai_call_sdk
    todo = [x for x in items if not x.get("ai") and x.get("aif", 0) < 2 and x["at"] >= now - 86400 and x.get("en")]
    todo.sort(key=lambda x: (-x["lv"], -(x.get("ns") or 1), -x["at"]))
    todo = todo[:max(0, min(AI_RUN_MAX, AI_DAY_MAX - used))]
    ok = fail = 0
    for i in range(0, len(todo), AI_BATCH):
        part = todo[i:i + AI_BATCH]
        payload = {"stories": [{"id": x["id"], "headline": x["t"], "blurb": x.get("d", ""), "newsroom": x["s"],
                                "published_utc": iso(x["at"]), "rule_level": x["lv"]} for x in part]}
        try:
            res = call(payload); by = {a.get("id"): a for a in (res or {}).get("items") or [] if isinstance(a, dict)}
        except Exception as e:
            by = {}; st["err"] = (type(e).__name__ + ": " + str(e))[:160]
        for x in part:
            note = ai_clean(x, by.get(x["id"]))
            if not note: x["aif"] = x.get("aif", 0) + 1; fail += 1; continue
            x.setdefault("lvr", x["lv"]); nl = ai_level(x, note)
            if nl != x["lv"]: x["why"] = list(x.get("why") or []) + ["AI ปรับระดับ: " + (note["lw"] or "ประเมินจากเนื้อหาหัวข่าว")]
            x["lv"] = nl; x["im"] = note["im"] if note["im"] != "unk" or x.get("im") == "unk" else x["im"]
            if note["kind"] == "opinion": x["op"] = 1
            x["ai"] = {k: note[k] for k in AI_FIELDS + ("kind", "lw", "co")}; x["ai"]["at"] = now; ok += 1
    st["used"] = used + ok + fail
    st.update(ok=fail == 0 or ok > 0, at=iso(now) if ok else st["at"], n_new=ok)
    if fail and not st["err"]: st["err"] = f"{fail} ข่าวรอบนี้ AI ตอบไม่ได้ จะลองใหม่รอบหน้า"
    if st["used"] >= AI_DAY_MAX: st["err"] = (st["err"] + " · " if st["err"] else "") + "ครบโควตาวันนี้ ข่าวที่เหลือแสดงหัวข่าวต้นฉบับ"
    src["ai"] = st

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

# ---- 13.85 a free-licence picture for each story, from Wikimedia (Wikipedia's page images, files on Wikimedia Commons).
# Never a newsroom's photo: those are licensed to the newsroom. A picture here only illustrates the story's company or
# topic, so the app labels it "รูปประกอบ" and credits the author and licence with a link, as the licences ask.
# Polite use: an identifying User-Agent, a few batched requests a run, results cached for days, and no retry on refusal.
WM_API = "https://en.wikipedia.org/w/api.php"
WM_UA = "AomT-news/1.0 (https://aom-t.github.io/; illustration pictures for a finance news list)"
WM_TTL, WM_NEG, WM_REQ, WM_SEARCH = 14 * 86400, 2 * 86400, 24, 2
WM_OK_LIC = re.compile(r"^(CC0|CC BY(-SA)?( \d(\.\d)?)?|Public domain|PD\b|Attribution)", re.I)
WM_TOPIC = {  # several pages per topic so stories on one topic do not all show one picture
    "gold": ["Gold bar", "Gold coin", "Bullion", "Gold mining"],
    "crypto": ["Bitcoin", "Cryptocurrency", "Ethereum", "Bitcoin ATM"],
    "energy": ["Oil platform", "Oil refinery", "Oil tanker", "Pumpjack"],
    "macro_us": ["Federal Reserve", "Marriner S. Eccles Federal Reserve Board Building", "United States Department of the Treasury"],
    "macro_eu": ["European Central Bank", "Eurotower", "Bank of England"],
    "macro_th": ["Bank of Thailand"],
    "macro_asia": ["Bank of Japan", "People's Bank of China", "Reserve Bank of Australia"],
    "macro": ["Central bank", "Federal Reserve", "European Central Bank", "Bank of Japan"],
    "tech": ["Semiconductor", "Data center", "Wafer (electronics)", "Integrated circuit"],
    "th": ["Stock Exchange of Thailand", "Bangkok", "Sathorn Road", "Silom Road"],
    "us": ["New York Stock Exchange", "Wall Street", "Nasdaq", "Charging Bull"],
    "asia": ["Tokyo Stock Exchange", "Hong Kong Stock Exchange", "Shanghai Stock Exchange", "Singapore Exchange"],
    "eu": ["Frankfurt Stock Exchange", "London Stock Exchange", "Euronext", "Canary Wharf"],
    "em": ["Bombay Stock Exchange", "B3 (stock exchange)", "Johannesburg Stock Exchange"],
    "cc_jp": ["Tokyo Stock Exchange", "Bank of Japan"], "cc_cn": ["Shanghai Stock Exchange", "Shenzhen Stock Exchange"],
    "cc_hk": ["Hong Kong Stock Exchange"], "cc_in": ["Bombay Stock Exchange", "National Stock Exchange of India"],
    "cc_kr": ["Korea Exchange"], "cc_tw": ["Taiwan Stock Exchange"], "cc_uk": ["London Stock Exchange", "Bank of England"],
    "cc_ca": ["Toronto Stock Exchange", "Bank of Canada"], "cc_au": ["Australian Securities Exchange", "Reserve Bank of Australia"],
    "cc_fr": ["Euronext Paris", "Palais Brongniart"], "cc_de": ["Frankfurt Stock Exchange"],
    "any": ["Stock exchange", "Stock market", "Trading floor", "Stock market index"],
}
WM_FIND = {  # Commons categories per topic: many different pictures, so no two stories need to share one
    "gold": ["Gold bars", "Gold bullion", "Gold coins", "Gold mines", "Gold nuggets", "Jewelry shops"],
    "crypto": ["Bitcoin", "Cryptocurrency", "Bitcoin ATMs", "Cryptocurrency mining"],
    "energy": ["Oil refineries", "Oil platforms", "Oil tankers", "Pumpjacks", "Filling stations", "LNG carriers"],
    "macro_us": ["Marriner S. Eccles Federal Reserve Board Building", "Federal Reserve Bank of New York", "United States dollar banknotes"],
    "macro_eu": ["European Central Bank headquarters", "Euro banknotes", "Bank of England"],
    "macro_th": ["Bank of Thailand", "Banknotes of Thailand", "Coins of Thailand"],
    "macro_asia": ["Bank of Japan", "Banknotes of Japan", "People's Bank of China"],
    "macro": ["Central banks", "Banknotes"],
    "tech": ["Semiconductor wafers", "Data centers", "Integrated circuits", "Server rooms"],
    "th": ["Skyline of Bangkok", "Stock Exchange of Thailand", "Sathon Road", "Silom Road", "Skyscrapers in Bangkok"],
    "us": ["New York Stock Exchange", "Wall Street", "Nasdaq MarketSite", "Skyline of Lower Manhattan", "Charging Bull"],
    "asia": ["Tokyo Stock Exchange", "Skyline of Hong Kong", "Skyline of Singapore", "Lujiazui"],
    "eu": ["Skyline of Frankfurt am Main", "Skyline of the City of London", "Euronext Paris", "Canary Wharf"],
    "em": ["Bombay Stock Exchange", "Skyline of Mumbai", "Skyline of São Paulo", "Skyline of Johannesburg"],
    "cc_jp": ["Tokyo Stock Exchange", "Marunouchi"], "cc_cn": ["Shanghai Stock Exchange", "Lujiazui", "Skyline of Shenzhen"],
    "cc_hk": ["Exchange Square (Hong Kong)", "Skyline of Hong Kong"], "cc_in": ["Bombay Stock Exchange", "Skyline of Mumbai"],
    "cc_kr": ["Korea Exchange", "Yeouido"], "cc_tw": ["Taipei 101", "Taiwan Stock Exchange"],
    "cc_uk": ["London Stock Exchange", "Skyline of the City of London"], "cc_ca": ["Toronto Stock Exchange", "Financial District, Toronto"],
    "cc_au": ["Australian Securities Exchange", "Skyline of Sydney"], "cc_fr": ["Palais Brongniart", "La Défense"],
    "cc_de": ["Frankfurt Stock Exchange", "Skyline of Frankfurt am Main"],
    "any": ["Stock exchanges", "Trading floors", "Stock tickers"],
}
WM_FIND_PER_RUN = 15
WM_NEAR = {  # where to look next when a topic has run out, before any picture is used twice
    "th": ["macro_th"], "macro_th": ["th"], "cc_cn": ["cc_hk", "asia"], "cc_hk": ["cc_cn", "asia"], "cc_in": ["em"], "em": ["cc_in"],
    "cc_jp": ["asia"], "cc_kr": ["asia"], "cc_tw": ["asia"], "cc_au": ["asia"], "asia": ["cc_jp", "cc_hk", "cc_kr"],
    "macro_us": ["us", "macro"], "us": ["macro_us"], "macro_asia": ["cc_jp", "asia"], "macro_eu": ["eu", "cc_uk"],
    "eu": ["cc_uk", "cc_fr", "cc_de"], "cc_uk": ["eu"], "cc_fr": ["eu"], "cc_de": ["eu"], "cc_ca": ["us"], "macro": ["macro_us", "macro_eu"],
}
WM_PLACES = ["any", "us", "eu", "asia", "em", "th"] + [k for k in WM_FIND if k.startswith("cc_")]  # finance places, fine for any story
CO_NAME = {}
for _n, _t in US_NAMES.items():
    if _t and len(_n) > len(CO_NAME.get(_t, "")): CO_NAME[_t] = _n

def wm_topic(x):
    c = x.get("c") or []
    cc = [k for k in (x.get("cc") or []) if k not in ("us", "th", "eu", "em")]
    if cc and "cc_" + cc[0] in WM_TOPIC and not any(k in c for k in ("gold", "crypto", "energy")):
        return "cc_" + cc[0]  # a story about one country shows that country's exchange or central bank
    if "gold" in c: return "gold"
    if "crypto" in c: return "crypto"
    if "energy" in c: return "energy"
    if x.get("ev") == "rate" or "macro" in c:
        for r in ("th", "us", "eu", "asia"):
            if r in c: return "macro_" + r
        return "macro"
    for r in ("th", "tech", "us", "asia", "eu", "em"):
        if r in c: return r
    return "any"

def wm_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": WM_UA, "Api-User-Agent": WM_UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()

def wm_q(fetch, **kw):
    kw.update(action="query", format="json", formatversion="2")
    d = json.loads(fetch(WM_API + "?" + urllib.parse.urlencode(kw))) or {}
    if "error" in d: raise RuntimeError("Wikipedia: " + str(d["error"].get("code", "error"))[:60])
    return d.get("query") or {}

def wm_pages(q, asked):
    """map each asked title to (page title, thumbnail url, file name), following normalisation and redirects"""
    hop = {}
    for k in ("normalized", "redirects"):
        for r in q.get(k) or []: hop[r.get("from")] = r.get("to")
    pg = {p.get("title"): p for p in q.get("pages") or []}
    out = {}
    for t in asked:
        u, n = t, 0
        while u in hop and n < 4: u = hop[u]; n += 1
        p = pg.get(u) or {}
        th = (p.get("thumbnail") or {}).get("source", "")
        th = th.split("?")[0]  # drop the tracking query Wikimedia adds
        out[t] = (u, th if th.startswith(("https://upload.wikimedia.org/", "https://thumb.wikimedia.org/")) else "", p.get("pageimage", ""))
    return out

def wm_clean(v, n=80):
    v = html.unescape(re.sub(r"<[^>]+>", " ", str(v or "")))
    return re.sub(r"\s+", " ", v).strip()[:n]

def wm_meta(ii):
    """credit fields of one file, or None unless it has a free licence without trademark restrictions"""
    m = ii.get("extmetadata") or {}
    g = lambda key: (m.get(key) or {}).get("value", "")
    lic = wm_clean(g("LicenseShortName"), 40)
    if not lic or str(g("NonFree")).lower() == "true" or not WM_OK_LIC.match(lic): return None
    if "trademark" in str(g("Restrictions")).lower(): return None
    page = ii.get("descriptionurl", "")
    if not page.startswith(("https://commons.wikimedia.org/", "https://en.wikipedia.org/")): return None
    lu = str(g("LicenseUrl"))
    return {"a": wm_clean(g("Artist")) or wm_clean(g("Credit")) or "ไม่ระบุชื่อผู้สร้าง", "l": lic,
            "lu": lu if lu.startswith(("https://", "http://creativecommons.org/")) else "", "p": page}

def wm_info(fetch, files):
    """licence and author of each file; only free licences without trademark restrictions are kept"""
    q = wm_q(fetch, titles="|".join("File:" + f for f in files), prop="imageinfo", iiprop="extmetadata|url",
             iiextmetadatafilter="Artist|LicenseShortName|LicenseUrl|NonFree|Restrictions|Credit")
    hop = {r.get("from"): r.get("to") for r in q.get("normalized") or []}
    pg = {p.get("title"): p for p in q.get("pages") or []}
    out = {}
    for f in files:
        k = "File:" + f; p = pg.get(hop.get(k, k)) or pg.get(k.replace("_", " ")) or {}
        meta = wm_meta((p.get("imageinfo") or [{}])[0])
        if meta: out[f] = meta
    return out

WM_COMMONS = "https://commons.wikimedia.org/w/api.php"
WM_BAD_NAME = re.compile(r"logo|wordmark|icon|\.svg|map|flag|chart|graph|diagram|seal|coat.of.arms|screenshot|signature|stamp|"
                         r"poster|nude|naked|porn|sex|portrait|selfie|crop", re.I)

def wm_search(fetch, cat):
    """one request: up to 50 pictures from a Commons category (curated, and lighter for Wikimedia than a search),
    each with its thumbnail and credit; only free, wide photos"""
    raw = fetch(WM_COMMONS + "?" + urllib.parse.urlencode(dict(
        action="query", format="json", formatversion="2", generator="categorymembers", gcmtitle="Category:" + cat,
        gcmtype="file", gcmlimit="50", prop="imageinfo", iiprop="url|extmetadata|mime|size",
        iiurlwidth="500", iiextmetadatafilter="Artist|LicenseShortName|LicenseUrl|NonFree|Restrictions|Credit")))
    d = json.loads(raw) or {}
    if "error" in d or not ("query" in d or "batchcomplete" in d):  # refused or busy: try again next run, do not remember "none"
        raise RuntimeError("Commons: " + str(d.get("error", {}).get("code", "no result"))[:60])
    out = []
    for p in (d.get("query") or {}).get("pages") or []:
        ii = (p.get("imageinfo") or [{}])[0]; name = p.get("title", "")
        if ii.get("mime") != "image/jpeg" or WM_BAD_NAME.search(name): continue
        w, h = ii.get("width") or 0, ii.get("height") or 0
        if w < 800 or w < h: continue  # cards are wide: landscape photos only
        th = (ii.get("thumburl") or "").split("?")[0]
        if not th.startswith(("https://upload.wikimedia.org/", "https://thumb.wikimedia.org/")): continue
        meta = wm_meta(ii)
        if meta: out.append(dict(meta, u=th, q=re.sub(r"^File:|\.\w+$", "", name).replace("_", " ")[:60]))
    return out

def wm_usable(name):
    return bool(name) and not re.search(r"logo|wordmark|icon|\.svg$", name, re.I)

def wm_cats(C, key):
    """a topic's categories, with the sub-categories found for those whose pictures all sit one level down"""
    out = []
    for q in WM_FIND.get(key, []):
        for c in [q] + ((C.get("sub:" + q) or {}).get("subs") or []):
            if c not in out: out.append(c)
    return out

def wm_subcats(fetch, cat):
    raw = fetch(WM_COMMONS + "?" + urllib.parse.urlencode(dict(action="query", format="json", formatversion="2",
        list="categorymembers", cmtitle="Category:" + cat, cmtype="subcat", cmlimit="12")))
    d = json.loads(raw) or {}
    if "error" in d or not ("query" in d or "batchcomplete" in d): raise RuntimeError("Commons: " + str(d.get("error", {}).get("code", "no result"))[:60])
    return [m["title"][9:] for m in (d.get("query") or {}).get("categorymembers") or [] if m.get("title", "").startswith("Category:")][:8]

def wm_pool(C, key):
    """every picture for a topic: the Wikipedia page pictures first, then the Commons categories"""
    out = [(C.get("t:" + t) or {}).get("img") for t in WM_TOPIC.get(key, [])]
    for q in wm_cats(C, key): out += (C.get("s:" + q) or {}).get("imgs") or []
    return [m for m in out if m]

def wm_assign(items, C):
    """a picture per story, never the same picture on two stories while enough pictures exist.
    Stories keep the picture they already have, so pictures do not jump around between runs."""
    pools = {k: wm_pool(C, k) for k in set(WM_TOPIC) | set(WM_FIND)}
    known = {m["u"] for p in pools.values() for m in p} | {(C[k].get("img") or {}).get("u") for k in C if k.startswith("t:") and isinstance(C[k].get("img"), dict)}
    used, n, todo = {}, 0, []
    for x in items:
        m = x.get("img")
        if isinstance(m, dict) and m.get("v") == 2 and m.get("u") in known and m["u"] not in used:
            used[m["u"]] = 1; n += 1
        else:
            x.pop("img", None); todo.append(x)
    for x in todo:
        key = wm_topic(x); h = int(hashlib.sha1(str(x.get("id", x.get("t", ""))).encode()).hexdigest()[:8], 16)
        cands = []
        tk = next((t for t in (x.get("tk") or []) if (C.get("co:" + t) or {}).get("t")), None)
        if tk: cands.append((C.get("t:" + C["co:" + tk]["t"]) or {}).get("img"))
        pool = pools.get(key, [])
        cands += [pool[(h + i) % len(pool)] for i in range(len(pool))]
        regions = [r for r in ("th", "us", "asia", "eu", "em") if r in (x.get("c") or []) and r != key]
        for r in WM_NEAR.get(key, []) + regions + ["any"] + WM_PLACES:
            cands += pools.get(r, [])
        cands = [m for m in cands if m]
        pick = next((m for m in cands if m["u"] not in used), None)
        if not pick and pool:  # more stories than pictures: the least used picture of its own topic
            pick = min(pool, key=lambda m: used.get(m["u"], 0))
        if pick:
            x["img"] = dict(pick, v=2); used[pick["u"]] = used.get(pick["u"], 0) + 1; n += 1
    return n

def wm_images(items, D, now, fetch=None):
    """give each story an "img" from the cache, filling the cache with a few batched requests per run"""
    fetch = fetch or wm_get
    cp = os.path.join(D, "wm2.json"); C = jload(cp, {}) or {}  # wm.json held wrong "no picture" results from 13.85
    C = {k: v for k, v in C.items() if isinstance(v, dict) and now - v.get("at", 0) < (WM_TTL if v.get("img") else WM_NEG)}
    reqs, err = 0, ""
    def fill(titles):  # one batch: page images for up to 20 titles, then the licence of their files (2 requests)
        nonlocal reqs
        reqs += 1
        res = wm_pages(wm_q(fetch, titles="|".join(titles), prop="pageimages", piprop="thumbnail|name",
                            pithumbsize="500", pilicense="free", pilimit="50", redirects="1"), titles)
        files = sorted({f for _, th, f in res.values() if th and wm_usable(f)})
        info = {}
        if files: reqs += 1; info = wm_info(fetch, files)
        for t, (pt, th, f) in res.items():
            C["t:" + t] = {"at": now, "img": dict(info[f], u=th, q=pt) if th and f in info else None}
    try:
        need = [t for pool in WM_TOPIC.values() for t in pool]
        need += [v["t"] for k, v in C.items() if k.startswith("co:") and v.get("t")]
        need = [t for i, t in enumerate(need) if t not in need[:i] and "t:" + t not in C]
        while need and reqs + 2 <= WM_REQ:  # topics first, a whole batch at a time
            fill(need[:20]); need = need[20:]
        demand = {}
        for x in items: demand[wm_topic(x)] = demand.get(wm_topic(x), 0) + 1
        hollow = [q for k in WM_FIND for q in WM_FIND[k] if "s:" + q in C and not C["s:" + q].get("imgs") and "sub:" + q not in C]
        for q in list(dict.fromkeys(hollow))[:10]:  # an empty category: look one level down, once
            if fetch is wm_get and reqs: time.sleep(1)
            reqs += 1; subs = wm_subcats(fetch, q)
            C["sub:" + q] = {"at": now, "subs": subs, "img": 1 if subs else None}
        todo = [q for k in sorted(WM_FIND, key=lambda k: -demand.get(k, 0)) for q in wm_cats(C, k)]
        todo = [q for i, q in enumerate(todo) if q not in todo[:i] and "s:" + q not in C]
        for q in todo[:WM_FIND_PER_RUN]:  # the topics with the most stories first
            if fetch is wm_get and reqs: time.sleep(1)  # one request at a time, gently
            reqs += 1; got = wm_search(fetch, q)
            C["s:" + q] = {"at": now, "imgs": got, "img": 1 if got else None}
        want = []
        for x in items:
            tk = next((t for t in (x.get("tk") or []) if t in CO_NAME), None)
            if tk and "co:" + tk not in C and tk not in want: want.append(tk)
        for tk in want[:WM_SEARCH]:
            if reqs >= WM_REQ: break
            reqs += 1; name = CO_NAME[tk]
            q = wm_q(fetch, generator="search", gsrsearch=name + " company", gsrlimit="1", gsrnamespace="0")
            pt = ((q.get("pages") or [{}])[0]).get("title", "")
            C["co:" + tk] = {"at": now, "t": pt if name.split()[0] in pt.lower() else "", "img": 1 if pt else None}
    except Exception as e:
        err = (type(e).__name__ + ": " + str(e))[:160]
    jsave(cp, C)
    n = wm_assign(items, C)
    return {"n": "Wikimedia Commons (รูปประกอบที่ใช้สัญญาอนุญาตเสรี)", "ok": not err, "at": iso(now) if not err else None,
            "n_img": n, "n_req": reqs, "err": err, "n_pics": len({m["u"] for k in WM_FIND for m in wm_pool(C, k)}),
            "n_diff": len({x["img"]["u"] for x in items if x.get("img")}),
            "empty": sorted({q for k in WM_FIND for q in wm_cats(C, k) if "s:" + q in C and not C["s:" + q].get("imgs")})[:20]}

def run(D, fetch=http_get, ai_call=None):
    now = int(time.time())
    old = jload(os.path.join(D, "news.json"), {}) or {}
    th_keys = universe(D)
    got, fails, err = [], 0, ""
    src = dict(old.get("src") or {})
    gx = (src.get("gn") or {}).get("rot", 0) % len(GX)
    gl = [([cat], q, lang) for cat, q, lang in FEEDS] + [(c, q, EN) for c, q in (GX + GX)[gx:gx + GX_PER_RUN]]
    for cats, q, lang in gl:
        try:
            xs = [x for x in parse(fetch(gn_url(q, lang)), cats[0], lang is EN, now) if keep_pub(x["s"], x["en"])]
            for x in xs: x["c"] = list(cats)
            got += sorted(xs, key=lambda x: -x["at"])[:PER_FEED]
        except Exception as e:
            fails += 1; err = (type(e).__name__ + ": " + str(e))[:160]
    ofails, oerr = 0, ""
    for pub, url, cats, kp in OFFICIAL:
        try: got += parse_official(fetch(url), pub, cats, now, kp, urllib.parse.urlsplit(url).hostname)
        except Exception as e:
            ofails += 1; oerr = (pub + ": " + type(e).__name__ + ": " + str(e))[:160]
    yr = (src.get("yf") or {}).get("rot", 0) % len(YF)
    yfails, yerr, ygot = 0, "", 0
    for i, (cats, syms) in enumerate((YF + YF)[yr:yr + YF_PER_RUN]):
        if i and fetch is http_get: time.sleep(2)  # a gentle pace for Yahoo's feeds
        try:
            xs = parse_yf(fetch(yf_url(syms)), cats, now)
            got += xs; ygot += len(xs)
        except Exception as e:
            yfails += 1; yerr = (type(e).__name__ + ": " + str(e))[:160]
    gr = (src.get("gd") or {}).get("rot", 0) % len(GD)
    gfails, gerr, ggot = 0, "", 0
    for cats, q in (GD + GD)[gr:gr + GD_PER_RUN]:
        try:
            try: raw = fetch(gd_url(q))
            except Exception as e:  # GDELT asks for one request every 5 seconds; a shared runner may have just used it
                if "429" not in str(e): raise
                if fetch is http_get: time.sleep(6)
                raw = fetch(gd_url(q))
            xs = sorted(parse_gd(raw, cats, now), key=lambda x: -x["at"])[:PER_FEED]
            got += xs; ggot += len(xs)
        except Exception as e:
            gfails += 1; gerr = (type(e).__name__ + ": " + str(e))[:160]
    for x in got:
        x["tk"] = tickers(x["t"], th_keys, US_NAMES)
        x.update(classify(x["t"], x["s"], x["tk"]))
        if x.get("via") == "yf":
            h = x.get("h", "")
            if any(h == o or h.endswith("." + o) for o in OPIN_HOSTS):
                x["op"] = 1; x["lv"] = 1; x["why"] = x["why"] + ["เป็นบทความแนะนำหุ้นหรือความเห็นจากเว็บวิเคราะห์ จึงจัดเป็นข่าวเขียว"]
            elif any(h == o or h.endswith("." + o) for o in WIRE_HOSTS):
                x["pr"] = 1; x["lv"] = min(x["lv"], 2); x["why"] = x["why"] + ["เป็นข่าวประชาสัมพันธ์ที่บริษัทออกเอง"]
        x.update(tags(x))
        x["id"] = hashlib.sha1(tkey(x["t"]).encode()).hexdigest()[:12]
        x["ft"] = now
    keep = [x for x in (old.get("it") or []) if isinstance(x, dict) and x.get("at", 0) >= now - KEEP_S and x.get("id")]
    keep = [dict(x, _o=1) for x in keep]
    for x in keep:  # stories from before received-time existed count as received when published
        x.setdefault("ft", x["at"])
    items = dedupe(keep + got, now)
    items.sort(key=lambda x: (-x["at"], -x["lv"]))
    items = items[:600]
    try: ai_enrich(items, src, now, ai_call)
    except Exception as e: src["ai"] = dict(src.get("ai") or {}, ok=False, err=("AI: " + type(e).__name__ + ": " + str(e))[:160])
    pg = src.get("gn") or {}
    if fails == len(gl):
        src["gn"] = {"n": "Google News (หัวข่าวจากสำนักข่าวต่าง ๆ)", "ok": False, "at": pg.get("at"), "err": err or "ดึงข่าวไม่ได้", "rot": gx + GX_PER_RUN}
    else:
        src["gn"] = {"n": "Google News (หัวข่าวจากสำนักข่าวต่าง ๆ)", "ok": True, "at": iso(now), "n_new": len(got) - ygot - ggot, "rot": gx + GX_PER_RUN,
                     "err": f"{fails} จาก {len(gl)} หมวดดึงไม่ได้รอบนี้" if fails else ""}
    py = src.get("yf") or {}
    src["yf"] = {"n": "Yahoo Finance (หัวข่าวตามหุ้น ดัชนี และสินทรัพย์)", "ok": yfails < YF_PER_RUN, "rot": yr + YF_PER_RUN,
                 "at": iso(now) if yfails < YF_PER_RUN else py.get("at"), "n_new": ygot, "err": yerr if yfails else ""}
    pd = src.get("gd") or {}
    src["gd"] = {"n": "GDELT (ดัชนีข่าวออนไลน์ทั่วโลก ข้อมูลเปิด)", "ok": gfails < GD_PER_RUN, "rot": gr + GD_PER_RUN,
                 "at": iso(now) if gfails < GD_PER_RUN else pd.get("at"), "n_new": ggot, "err": gerr if gfails else ""}
    po = src.get("of") or {}
    src["of"] = {"n": "ธนาคารกลางและหน่วยงานสถิติ จากเว็บทางการ (Fed, ECB, อังกฤษ, ญี่ปุ่น, ออสเตรเลีย, แคนาดา, BEA สหรัฐฯ)", "ok": ofails < len(OFFICIAL),
                 "at": iso(now) if ofails < len(OFFICIAL) else po.get("at"), "err": oerr if ofails else ""}
    src["ms"] = morningstar()
    try: src["wm"] = wm_images(items, D, now, None if fetch is http_get else fetch)
    except Exception as e: src["wm"] = {"n": "Wikimedia Commons", "ok": False, "err": (type(e).__name__ + ": " + str(e))[:160]}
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
