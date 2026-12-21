#!/usr/bin/env python3
"""Checks for tools/news.py (no network): python3 tools/tnews_py.py"""
import os, sys, json, time, tempfile, email.utils, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import news as N

ok = bad = 0
def check(c, m):
    global ok, bad
    if c: ok += 1; print("ok  ", m)
    else: bad += 1; print("FAIL", m)

c = N.classify("Fed cuts interest rates by half a point, signals more easing", "Reuters", [])
check(c["lv"] == 3 and c["sc"] == "mkt", "rate decision from Reuters is red and market-wide")
c = N.classify("กนง. มีมติคงอัตราดอกเบี้ยนโยบายที่ 1.25%", "กรุงเทพธุรกิจ", [])
check(c["lv"] == 3 and c["im"] == "neu", "Thai policy rate held: red, neutral impact")
c = N.classify("บริษัทจัดกิจกรรม CSR ปลูกป่าชายเลน มอบทุนการศึกษา", "ข่าวหุ้น", ["PTT"])
check(c["lv"] == 1, "CSR activity is green")
c = N.classify("Stock market crash is coming, says this guy", "randomblog.xyz", [])
check(c["lv"] <= 2, "unknown publisher can never be red")
check(N.classify("กำไรพุ่ง 40% สูงสุดเป็นประวัติการณ์", "ข่าวหุ้น", ["CPALL"])["im"] == "pos", "profit jump is positive")
check(N.classify("ขาดทุนหนัก 3 ไตรมาสติด", "ข่าวหุ้น", ["XYZ"])["im"] == "neg", "heavy loss is negative")
check(N.classify("Shares surge then plunge after earnings", "CNBC", ["AAPL"])["im"] == "unk", "mixed signals stay unknown")
check(N.classify("Company names new chief financial officer", "Reuters", ["MSFT"])["lv"] == 2, "executive change is yellow")
c = N.classify("Nvidia earnings beat estimates as AI demand soars", "Reuters", ["NVDA.US"])
check(c["lv"] == 3 and c["im"] == "pos" and c["why"], "big-company earnings surprise is red, positive, with reasons")
check(all(isinstance(w, str) and w for w in c["why"]), "reasons are Thai text")

check(N.classify("Recession Risk Is Rising. Here's When to Worry.", "WSJ", [])["lv"] <= 2, "opinion piece is never red")
check(N.classify("ดาวโจนส์ปิดลบ 155 จุด กังวลเฟดขึ้นดอกเบี้ยต่อ", "ข่าวหุ้น", [])["lv"] == 2, "daily market wrap that mentions the Fed is yellow")
check(N.classify("The Fed raised rates by a quarter point", "Reuters", [])["ev"] == "rate", "past tense rate decision is found")
check(N.classify("Gold price crash wipes out a year of gains", "Reuters", [])["lv"] >= 2, "big gold move is at least yellow")
check(N.keep_pub("KuCoin", 1) is False and N.keep_pub("Reuters", 1) and N.keep_pub("เว็บไทยเล็ก ๆ", 0), "English needs a known publisher; Thai sources kept")
check(N.classify("Recession Risk Is Rising. Here\u2019s When to Worry.", "WSJ", [])["lv"] <= 2, "curly apostrophe opinion piece is never red")
check(N.classify("Fed's Cook says central bank has more rate hikes ahead of it", "Reuters", [])["lv"] == 2, "a Fed official's view is yellow, not a decision")
check(N.parse("<item><title>CCET ยอดขายทุบสถิติ - มิติหุ้น</title><link>https://a</link><pubDate>%s</pubDate><source url='x'>มิติหุ้น</source></item>" % email.utils.formatdate(time.time(), usegmt=True), "th", 0, int(time.time()))[0]["t"] == "CCET ยอดขายทุบสถิติ", "publisher name is cut from the headline")
check(N.keep_pub("Vietnam.vn", 0) is False, "known content farms are left out")
a = {"t": "Apple to buy startup for $2 billion", "s": "Reuters", "u": "https://x/1", "at": 100, "c": ["us"]}
b = {"t": "Apple to buy startup for $2 billion - Reuters", "s": "Yahoo", "u": "https://x/2", "at": 90, "c": ["tech"]}
d = N.dedupe([a, b])
check(len(d) == 1 and set(d[0]["c"]) == {"us", "tech"}, "same story from two feeds is one item with both categories")

check(N.tickers("PTT และ CPALL กำไรโต", {"PTT", "CPALL", "AOT"}, {}) == ["PTT", "CPALL"], "Thai tickers found as whole words")
check(N.tickers("Apple and Microsoft rally", set(), {"apple": "AAPL.US", "microsoft": "MSFT.US"}) == ["AAPL.US", "MSFT.US"], "US names map to tickers")
check(N.tickers("PTTEP rises", {"PTT", "PTTEP"}, {}) == ["PTTEP"], "no partial ticker match")

# run(): failing fetch keeps the old items and says so
D = tempfile.mkdtemp()
now = int(time.time())
old = {"v": 1, "at": "x", "src": {}, "it": [{"id": "o1", "t": "เก่า", "s": "Reuters", "u": "https://a", "at": now - 3600, "c": ["us"],
       "lv": 2, "im": "unk", "why": ["x"], "tk": [], "ev": "x", "sc": "co", "en": 0}]}
json.dump(old, open(os.path.join(D, "news.json"), "w"))
def fail(url): raise OSError("down")
r = N.run(D, fetch=fail)
j = json.load(open(os.path.join(D, "news.json")))
check(any(x["id"] == "o1" for x in j["it"]), "feed down: old news kept")
check(j["src"]["gn"]["ok"] is False and j["src"]["gn"]["err"], "feed down: status says so")
check(j["src"]["ms"]["ok"] is False and j["src"]["ms"].get("wait"), "Morningstar shows waiting without a key")

RSS = """<rss><channel><item><title>Fed raises interest rates, stocks tumble - Reuters</title><link>https://news.google.com/a</link>
<pubDate>%s</pubDate><source url="https://reuters.com">Reuters</source></item>
<item><title>บริษัท ABC จัดกิจกรรมวันเด็ก - ข่าวหุ้น</title><link>https://news.google.com/b</link><pubDate>%s</pubDate><source url="x">ข่าวหุ้น</source></item>
<item><title>old one</title><link>https://news.google.com/c</link><pubDate>Mon, 01 Jan 2001 00:00:00 GMT</pubDate><source url="x">Reuters</source></item>
</channel></rss>"""
import email.utils
pd = email.utils.formatdate(now - 600, usegmt=True)
D2 = tempfile.mkdtemp()
r = N.run(D2, fetch=lambda url: (RSS % (pd, pd)).encode())
j = json.load(open(os.path.join(D2, "news.json")))
check(j["src"]["gn"]["ok"] is True, "feed up: status ok")
check(all(x["u"].startswith("https://") and x["s"] and x["at"] for x in j["it"]), "every item has publisher, time and https link")
check(not any(x["t"] == "old one" for x in j["it"]), "items older than 3 days are dropped")
check(len({x["id"] for x in j["it"]}) == len(j["it"]), "ids are unique")
fed = [x for x in j["it"] if x["t"].startswith("Fed raises")]
check(fed and fed[0]["lv"] == 3 and fed[0]["en"] == 1 and fed[0]["im"] == "neg", "English Fed story: red, marked English, negative")
day = time.strftime("%Y-%m-%d", time.gmtime(now + 7 * 3600))
check(os.path.exists(os.path.join(D2, "news", day + ".json")), "daily history file written (Thai date)")
for f in ["2000-01-01.json"]: json.dump({"it": []}, open(os.path.join(D2, "news", f), "w"))
N.run(D2, fetch=lambda url: (RSS % (pd, pd)).encode())
check(not os.path.exists(os.path.join(D2, "news", "2000-01-01.json")), "history older than 30 days removed")

R2 = """<rss><channel>""" + "".join(f"""<item><title>Bitcoin pumps {i} - KuCoin</title><link>https://news.google.com/k{i}</link><pubDate>{pd}</pubDate><source url="x">KuCoin</source></item>""" for i in range(3)) + "".join(f"""<item><title>ราคาทองวันนี้ รอบที่ {i} ขยับ {i} บาท</title><link>https://news.google.com/g{i}</link><pubDate>{pd}</pubDate><source url="x">ข่าวหุ้น</source></item>""" for i in range(80)) + "</channel></rss>"
D3 = tempfile.mkdtemp()
j = N.run(D3, fetch=lambda url: R2.encode())
check(not any("KuCoin" == x["s"] for x in j["it"]), "English items from unknown publishers are left out")
check(len([x for x in j["it"] if x["t"].startswith("ราคาทองวันนี้")]) <= N.PER_FEED, "one feed cannot flood the list")
import push as P
NW = {"it": [{"id": "r1", "t": "Fed raises rates", "s": "Reuters", "at": int(time.time()) - 600, "lv": 3},
             {"id": "y1", "t": "CEO resigns", "s": "Reuters", "at": int(time.time()) - 60, "lv": 2}]}
row = {"th": "h1", "sub": {"endpoint": "https://x"}, "lad": [{"s": "#news", "d": "ข่าว", "u": "", "k": "r", "lv": []}], "al": {}}
pl = P.plan([row], {}, NW)
check(len(pl) == 1 and len(pl[0][2]) == 1 and pl[0][2][0][1] == "r1" and "Fed raises rates" in pl[0][2][0][2]["t"], "phone that asked for red news hears the new red story only")
row["al"] = {"#news": "r1"}
check(P.plan([row], {}, NW) == [], "the same red story is not sent twice")
check(P.plan([dict(row, al={}, lad=[])], {}, NW) == [], "phones that did not ask hear nothing")
old = {"it": [{"id": "r0", "t": "old", "s": "Reuters", "at": int(time.time()) - 20 * 3600, "lv": 3}]}
check(P.plan([dict(row, al={})], {}, old) == [], "red news older than 6 hours is not pushed")

# ---- official sources (free, public): Federal Reserve and ECB press feeds; faster refresh ----
pdo = email.utils.formatdate(time.time() - 1800, usegmt=True)
FEDX = f"""<rss><channel><item>
            <title>Federal Reserve issues FOMC statement</title>
            <link><![CDATA[https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm]]></link>
            <pubDate><![CDATA[{pdo}]]></pubDate></item>
<item><title>Minutes of the Federal Open Market Committee, November 4-5</title><link><![CDATA[https://www.federalreserve.gov/newsevents/pressreleases/monetary20261124a.htm]]></link><pubDate><![CDATA[{pdo}]]></pubDate></item>
</channel></rss>"""
ECBX = f"""<rss><channel><item><title>Monetary policy decisions</title><link>https://www.ecb.europa.eu//press/pr/date/2026/html/ecb.mp261210~1.en.html</link><pubDate>{pdo}</pubDate></item>
<item><title> Frank Elderson: Interview with Milano Finanza</title><link>https://www.ecb.europa.eu//press/inter/date/2026/html/ecb.in261209~5.en.html</link><pubDate>{pdo}</pubDate></item></channel></rss>"""
of = N.parse_official(FEDX, "Federal Reserve", ["macro", "us"], int(time.time()))
check(len(of) == 2 and of[0]["s"] == "Federal Reserve" and of[0]["u"].startswith("https://www.federalreserve.gov/") and of[0]["en"] == 1 and set(of[0]["c"]) == {"macro", "us"}, "Fed feed parsed: CDATA link and date, publisher, categories")
ec = N.parse_official(ECBX, "European Central Bank", ["macro", "eu"], int(time.time()), keep=r"/press/pr/")
check(len(ec) == 1 and ec[0]["t"] == "Monetary policy decisions" and ec[0]["u"].startswith("https://www.ecb.europa.eu/press/"), "ECB feed keeps press releases only, link cleaned")
check(N.classify("Federal Reserve issues FOMC statement", "Federal Reserve", [])["lv"] == 3, "FOMC statement from the Fed is red")
check(N.classify("Monetary policy decisions", "European Central Bank", [])["lv"] == 3, "ECB monetary policy decision is red")
check(N.classify("Minutes of the Federal Open Market Committee, November 4-5", "Federal Reserve", [])["lv"] == 2, "FOMC minutes are yellow, not a decision")
check(N.classify("Federal Reserve Board issues enforcement actions with former employee of a bank", "Federal Reserve", [])["lv"] <= 2, "Fed enforcement notice is not red")
def route(url):
    if "federalreserve.gov" in url: return FEDX.encode()
    if "ecb.europa.eu" in url: return ECBX.encode()
    return (RSS % (pd, pd)).encode()
D4 = tempfile.mkdtemp(); j = N.run(D4, fetch=route)
check(any(x["s"] == "Federal Reserve" and x["lv"] == 3 for x in j["it"]) and any(x["s"] == "European Central Bank" for x in j["it"]), "run: official items join the list")
check(j["src"]["of"]["ok"] is True and j["src"]["gn"]["ok"] is True, "run: official sources status ok")
def route2(url):
    if "google" in url: return (RSS % (pd, pd)).encode()
    raise OSError("down")
j = N.run(tempfile.mkdtemp(), fetch=route2)
check(j["src"]["of"]["ok"] is False and j["src"]["of"]["err"] and j["src"]["gn"]["ok"] is True, "run: official down is reported, Google still works")
check(N.parse_official(FEDX.replace("https://www.federalreserve.gov/", "https://evil.example/"), "Federal Reserve", ["macro"], int(time.time()), "", "www.federalreserve.gov") == [], "official feed: links to other sites are refused")
check(N.MIN_GAP <= 5 * 60, "news refreshes at least every 5 minutes")
check(P.plan([dict(row, al={})], {}, NW, news=False) == [], "price job can skip news alerts (only the news job sends them)")
NWa = {"it": [dict(NW["it"][0], ai={"th": "เฟดขึ้นดอกเบี้ย"})]} if NW.get("it") else NW
ms = P.news_msg(dict(row, al={}), {}, NWa) if NW.get("it") else None
check(ms is not None and ms[2]["t"] == "🔴 ข่าวสำคัญ: เฟดขึ้นดอกเบี้ย", "phone alert uses the Thai headline when the AI wrote one")

# ---- Yahoo Finance feeds ----
pdn = email.utils.formatdate(time.time() - 600, usegmt=True)
YFX = f"""<rss><channel><item><title>Nvidia shares tumble after export curbs on AI chips</title>
<description>The chipmaker said new rules could cut sales in China.</description><guid>x1</guid>
<link>https://finance.yahoo.com/news/nvidia-shares-tumble-123.html?.tsrc=rss</link><pubDate>{pdn}</pubDate></item>
<item><title>3 Top AI Stocks to Buy Right Now</title><description>Here are our picks.</description>
<link>https://www.fool.com/investing/2026/12/13/3-top-ai-stocks/</link><pubDate>{pdn}</pubDate></item>
<item><title>Acme Corp announces new product line</title><description>Acme today announced.</description>
<link>https://www.globenewswire.com/news-release/2026/12/13/1.html</link><pubDate>{pdn}</pubDate></item>
<item><title>Free crypto signals</title><link>https://www.kucoin.com/news/x</link><pubDate>{pdn}</pubDate></item>
<item><title>Old story</title><link>https://finance.yahoo.com/old</link><pubDate>{email.utils.formatdate(time.time() - 9 * 86400, usegmt=True)}</pubDate></item>
<item><title>Not https</title><link>http://finance.yahoo.com/x</link><pubDate>{pdn}</pubDate></item>
</channel></rss>"""
ys = N.parse_yf(YFX.encode(), ["tech", "us"], int(time.time()))
check(len(ys) == 3, "Yahoo: content farms, stale and non-https items are left out")
check(ys[0]["t"] == "Nvidia shares tumble after export curbs on AI chips" and ys[0]["d"] == "The chipmaker said new rules could cut sales in China.", "Yahoo: headline and blurb kept word for word")
check(ys[0]["u"] == "https://finance.yahoo.com/news/nvidia-shares-tumble-123.html" and ys[0]["s"] == "Yahoo Finance" and ys[0]["via"] == "yf", "Yahoo: link to the full article, publisher from the link, via Yahoo")
check(ys[1]["s"] == "The Motley Fool" and ys[2]["s"] == "GlobeNewswire", "Yahoo: the original newsroom is named")
check("headline?s=" in N.yf_url("NVDA,AAPL") and "NVDA%2CAAPL" in N.yf_url("NVDA,AAPL"), "Yahoo: feed URL carries the symbols")
check(len(N.YF) >= 10 and N.YF_PER_RUN <= 4, "Yahoo: many baskets, only a few per run (gentle use)")

def route3(url):
    if "feeds.finance.yahoo.com" in url: return YFX.encode()
    if "federalreserve.gov" in url: return FEDX.encode()
    if "ecb.europa.eu" in url: return ECBX.encode()
    return (RSS % (pd, pd)).encode()
D5 = tempfile.mkdtemp(); j = N.run(D5, fetch=route3)
yi = [x for x in j["it"] if x.get("via") == "yf"]
check(len(yi) == 3 and j["src"]["yf"]["ok"] and j["src"]["yf"]["n_new"] > 0, "run: Yahoo items join, status ok")
fo = next(x for x in yi if x["s"] == "The Motley Fool")
check(fo["lv"] == 1 and fo.get("op") == 1, "run: stock-pick article from an opinion site is green and marked opinion")
gw = next(x for x in yi if x["s"] == "GlobeNewswire")
check(gw.get("pr") == 1 and gw["lv"] <= 2, "run: company press release is marked and never red")
nv = next(x for x in yi if x["t"].startswith("Nvidia"))
check("NVDA.US" in nv["tk"] and "semi" in nv["ind"] and "ai" in nv["ind"] and "us" in nv["cc"] and "tech" in nv["c"] and "co" in nv["c"], "run: tickers, industry, country and topic tags")
check(all(x.get("ft") for x in j["it"]), "run: every item has a received time")
r1 = j["src"]["yf"]["rot"]; j2 = N.run(D5, fetch=route3)
check(j2["src"]["yf"]["rot"] == r1 + N.YF_PER_RUN and j2["src"]["gn"]["rot"] > 0, "run: next run asks for the next baskets")
check(next(x for x in j2["it"] if x["id"] == nv["id"])["ft"] == nv["ft"], "run: received time kept across runs")
def yfdown(url):
    if "yahoo" in url: raise OSError("429")
    return route3(url)
j3 = N.run(tempfile.mkdtemp(), fetch=yfdown)
check(j3["src"]["yf"]["ok"] is False and "429" in j3["src"]["yf"]["err"] and j3["src"]["gn"]["ok"], "run: Yahoo down is reported, others still work")

# ---- more central banks and statistics offices ----
import datetime as _dt
nowt = int(time.time()); iso1 = _dt.datetime.fromtimestamp(nowt - 3600, _dt.timezone(_dt.timedelta(hours=10))).isoformat(timespec="minutes")
RBAX = f"""<rdf:RDF><item rdf:about="x"><title>Statement by the Reserve Bank Board: Monetary Policy Decision</title>
<link>https://www.rba.gov.au/media-releases/2026/mr-26-36.html</link><dc:date>{iso1}</dc:date></item>
<item><title>No zone</title><link>https://www.rba.gov.au/x.html</link><dc:date>2026-12-10T15:45</dc:date></item></rdf:RDF>"""
ra = N.parse_official(RBAX, "Reserve Bank of Australia", ["macro", "asia"], nowt, "", "www.rba.gov.au")
check(len(ra) == 1 and ra[0]["at"] == nowt - 3600 - (nowt - 3600) % 60 and ra[0].get("of") == 1, "official: ISO dc:date read with its time zone, a date without a zone is skipped")
BOJX = f"""<rss><channel><item><title>Tankan (Dec.): Summary and Outline</title><link>http://www.boj.or.jp/en/statistics/tk/tankan12a.htm</link><pubDate>{pd}</pubDate></item>
<item><title>Bank of Japan Accounts (December 10)</title><link>http://www.boj.or.jp/en/statistics/boj/other/acmai/ac.htm</link><pubDate>{pd}</pubDate></item>
<item><title>Spoof</title><link>http://evil.example/en/statistics/tk/x.htm</link><pubDate>{pd}</pubDate></item></channel></rss>"""
bj = N.parse_official(BOJX, "Bank of Japan", ["macro", "asia"], nowt, N.OFFICIAL[3][3], "www.boj.or.jp")
check(len(bj) == 1 and bj[0]["u"] == "https://www.boj.or.jp/en/statistics/tk/tankan12a.htm", "official: BoJ keeps the Tankan, drops routine tables, its own http links become https, other sites refused")
BEAX = f"""<rss><channel><item><title>Gross Domestic Product, 3rd Quarter 2026 (Second Estimate)</title><link>https://www.bea.gov/news/2026/gdp-third-quarter-2026</link><pubDate>{pd}</pubDate></item>
<item><title>GDP by County, 2025</title><link>https://www.bea.gov/news/2026/gdp-county-2025</link><pubDate>{pd}</pubDate></item></channel></rss>"""
be = N.parse_official(BEAX, "U.S. Bureau of Economic Analysis", ["macro", "us"], nowt, N.OFFICIAL[6][3], "apps.bea.gov")
check(len(be) == 1 and be[0]["t"].startswith("Gross Domestic Product"), "official: BEA national releases kept (feed on apps.bea.gov, links on www.bea.gov), county and state ones left out")
check(len(N.OFFICIAL) >= 7 and all(u.startswith("https://") for _, u, _, _ in N.OFFICIAL), "official: seven sources, all over https")
for tt, pub, lv in [("Bank of Canada raises the policy rate by 25 basis points to 2¾%", "Bank of Canada", 3), ("Bank Rate maintained at 3.75% - December 2026", "Bank of England", 3),
                    ("Statement on Monetary Policy", "Bank of Japan", 3), ("Analysts see policy rate cut next year", "Reuters", 2),
                    ("U.S. International Trade in Goods and Services, October 2026", "U.S. Bureau of Economic Analysis", 2), ("Tankan (Dec.): Summary and Outline", "Bank of Japan", 2)]:
    check(N.classify(tt, pub, [])["lv"] == lv, f"classify official: {tt[:40]} -> {lv}")
check(N.trusted("Bank of England") and N.trusted("Mint") and not N.trusted("Crowdwisdom") and not N.trusted("Mintable news"), "trust: newsroom names on the GDELT list match whole names only")

# ---- GDELT ----
sd = lambda off: _dt.datetime.fromtimestamp(nowt - off, _dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
GDX = json.dumps({"articles": [
    {"url": "https://www.scmp.com/business/markets/article/1/hang-seng-jumps", "title": "Hang Seng jumps as tech rally lifts Hong Kong stocks", "seendate": sd(600), "domain": "scmp.com", "language": "English"},
    {"url": "https://economictimes.indiatimes.com/markets/x.cms", "title": "Sensex, Nifty end higher on banking gains", "seendate": sd(900), "domain": "economictimes.indiatimes.com", "language": "English"},
    {"url": "https://copysite.example/news/1", "title": "Hang Seng jumps as tech rally lifts Hong Kong stocks", "seendate": sd(600), "domain": "copysite.example", "language": "English"},
    {"url": "https://www.dw.com/es/x", "title": "Las bolsas de Asia suben con fuerza hoy", "seendate": sd(600), "domain": "dw.com", "language": "Spanish"},
    {"url": "http://www.bbc.com/news/x", "title": "Not https story about the markets", "seendate": sd(600), "domain": "bbc.com", "language": "English"},
    {"url": "https://www.bbc.com/news/old", "title": "An old story about the markets", "seendate": sd(9 * 86400), "domain": "bbc.com", "language": "English"},
    {"url": "https://www.bbc.com/news/bad", "title": "A story with a broken date stamp", "seendate": "yesterday", "domain": "bbc.com", "language": "English"}]})
gs = N.parse_gd(GDX.encode(), ["asia"], nowt)
check(len(gs) == 2 and gs[0]["s"] == "South China Morning Post" and gs[1]["s"] == "The Economic Times", "GDELT: only listed newsrooms, English, https, recent, dated; newsroom named from the link")
check(gs[0]["via"] == "gd" and gs[0]["at"] == nowt - 600 and gs[0]["u"].startswith("https://www.scmp.com/") and gs[0]["c"] == ["asia"], "GDELT: via, time, link and topic kept")
try: N.parse_gd(b"Please limit requests to one every 5 seconds", ["us"], nowt); check(False, "GDELT: a refusal page is an error")
except ValueError as e: check("GDELT" in str(e), "GDELT: a refusal page is reported as an error, not as no news")
check(N.parse_gd(b'{}', ["us"], nowt) == [], "GDELT: empty answer is no news")
u = N.gd_url(N.GD[0][1])
check(u.startswith("https://api.gdeltproject.org/api/v2/doc/doc?") and "sourcelang%3Aenglish" in u and "format=json" in u and N.GD_PER_RUN == 1, "GDELT: one English JSON query per run")
def route4(url):
    if "gdeltproject" in url: return GDX.encode()
    if "rba.gov.au" in url: return RBAX.encode()
    if "boj.or.jp" in url: return BOJX.encode()
    return route3(url)
D7 = tempfile.mkdtemp(); j = N.run(D7, fetch=route4)
gi = [x for x in j["it"] if x.get("via") == "gd"]
check(len(gi) == 2 and j["src"]["gd"]["ok"] and j["src"]["gd"]["n_new"] == 2 and "hk" in gi[0]["cc"], "run: GDELT items join with tags, status ok")
check(any(x["s"] == "Reserve Bank of Australia" and x["lv"] == 3 for x in j["it"]) and any(x["s"] == "Bank of Japan" for x in j["it"]), "run: new central banks join (RBA decision is red)")
r = j["src"]["gd"]["rot"]; j2 = N.run(D7, fetch=route4)
check(j2["src"]["gd"]["rot"] == r + 1, "run: GDELT takes the next query next time")
def gddown(url):
    if "gdeltproject" in url: raise OSError("timed out")
    return route4(url)
j3 = N.run(tempfile.mkdtemp(), fetch=gddown)
check(j3["src"]["gd"]["ok"] is False and "timed out" in j3["src"]["gd"]["err"] and j3["src"]["gn"]["ok"] and j3["src"]["of"]["ok"], "run: GDELT down is reported, others still work")
check(j3["src"]["gn"]["n_new"] == j["src"]["gn"]["n_new"], "run: the Google count leaves GDELT stories out")
calls = []
def gdonce(url):
    if "gdeltproject" in url:
        calls.append(url)
        if len(calls) == 1: raise OSError("HTTP Error 429: Too Many Requests")
    return route4(url)
j4 = N.run(tempfile.mkdtemp(), fetch=gdonce)
check(len(calls) == 2 and j4["src"]["gd"]["ok"] and j4["src"]["gd"]["n_new"] == 2, "run: GDELT busy once, asked again once, works")
calls.clear()
def gdbusy(url):
    if "gdeltproject" in url: calls.append(url); raise OSError("HTTP Error 429: Too Many Requests")
    return route4(url)
j5 = N.run(tempfile.mkdtemp(), fetch=gdbusy)
check(len(calls) == 2 and j5["src"]["gd"]["ok"] is False and "429" in j5["src"]["gd"]["err"], "run: GDELT still busy: only one retry, reported")
calls.clear()
def gdto(url):
    if "gdeltproject" in url: calls.append(url); raise OSError("timed out")
    return route4(url)
N.run(tempfile.mkdtemp(), fetch=gdto)
check(len(calls) == 1, "run: other GDELT errors are not retried")

# ---- tags ----
t = N.tags({"t": "Bank of Canada raises the policy rate; TSX and ASX stocks move", "c": ["macro"], "tk": ["SHOP.TO", "BHP.AX"]})
check("ca" in t["cc"] and "au" in t["cc"] and "asia" in t["c"], "tags: Canada and Australia stories are tagged without breaking (Canada has no region tab)")
for pub, cc in [("Bank of Japan", "jp"), ("Bank of England", "uk"), ("Reserve Bank of Australia", "au"), ("Bank of Canada", "ca"), ("U.S. Bureau of Economic Analysis", "us"), ("European Central Bank", "eu")]:
    check(cc in N.tags({"t": "Summary and Outline", "s": pub, "of": 1, "c": [], "tk": []})["cc"], f"tags: official story from {pub} gets {cc}")
check("jp" not in N.tags({"t": "Summary and Outline", "s": "Bank of Japan", "c": [], "tk": []})["cc"], "tags: a newsroom's name alone does not set the country")
check(set(k for k, _ in N.CC) - set(N.CC_REG) <= {"ca"}, "tags: every country but Canada maps to a region tab")
t = N.tags({"t": "Nikkei hits record as yen weakens; Bank of Japan holds", "c": ["asia"], "tk": []})
check("jp" in t["cc"] and "asia" in t["c"] and "fx" in t["ind"], "tags: Japan story gets jp, asia and fx")
t = N.tags({"t": "Bitcoin tops $100,000", "c": [], "tk": []})
check("crypto" in t["ind"] and "crypto" in t["c"], "tags: crypto")
t = N.tags({"t": "Toyota profit jumps", "c": [], "tk": ["7203.T"]})
check("jp" in t["cc"] and "asia" in t["c"] and "co" in t["c"], "tags: country from a ticker suffix")
t = N.tags({"t": "OPEC+ agrees to cut oil output", "c": [], "tk": [], "ev": "supply"})
check("energy" in t["ind"] and "energy" in t["c"] and "macro" in t["c"], "tags: energy supply is energy and macro")

# ---- the same event from several newsrooms ----
n0 = int(time.time())
A = {"t": "Nvidia shares tumble after US tightens AI chip export rules - Reuters", "s": "Reuters", "u": "https://r/1", "at": n0 - 3000, "c": ["us"], "lv": 3, "tk": ["NVDA.US"], "why": ["r"]}
B = {"t": "Nvidia shares tumble as US tightens export rules on AI chips", "s": "CNBC", "u": "https://c/1", "at": n0 - 2000, "c": ["tech"], "lv": 2, "tk": ["NVDA.US"], "why": ["c"]}
C = {"t": "Apple unveils new iPhone lineup", "s": "CNBC", "u": "https://c/2", "at": n0 - 1000, "c": ["tech"], "lv": 2, "tk": ["AAPL.US"], "why": ["c"]}
d = N.dedupe([B, A, C], n0)
m = next(x for x in d if "Nvidia" in x["t"])
check(len(d) == 2 and m["ns"] == 2 and {s["s"] for s in m["src"]} == {"Reuters", "CNBC"}, "cluster: two newsrooms, one event, both listed")
check(m["s"] == "Reuters" and all(s["u"].startswith("https://") for s in m["src"]), "cluster: most trusted newsroom leads, every link kept")
D1 = {"t": "US jobs report shows 150,000 jobs added in November", "s": "Reuters", "u": "https://r/2", "at": n0, "c": [], "lv": 2, "tk": []}
D2 = {"t": "US jobs report shows 250,000 jobs added in November", "s": "CNBC", "u": "https://c/3", "at": n0, "c": [], "lv": 2, "tk": []}
check(len(N.dedupe([D1, D2], n0)) == 2, "cluster: different figures are not merged")
O = dict(A, id="keep1", ft=n0 - 3000, _o=1, ai={"th": "x"})
d = N.dedupe([dict(B, id="new1", ft=n0), O], n0)
check(len(d) == 1 and d[0]["id"] == "keep1" and d[0].get("ai") and d[0].get("up") == n0, "cluster: the story already shown keeps its id and note, and is marked updated")
check("_o" not in d[0] and "_k" not in d[0], "cluster: no working fields left behind")
far = dict(B, at=n0 - 50 * 3600)
check(len(N.dedupe([A, far], n0)) == 2, "cluster: stories days apart are not merged")

# ---- AI explanation ----
X = {"id": "a1", "t": "Fed raises interest rates by 0.25 point", "d": "", "s": "Reuters", "lv": 3, "at": n0 - 600, "en": 1, "im": "unk", "why": []}
good = {"id": "a1", "th": "เฟดขึ้นดอกเบี้ย 0.25 จุด", "sum": "เฟดขึ้นดอกเบี้ย", "what": "เฟดประกาศขึ้นดอกเบี้ย", "why": "ต้นทุนเงินสูงขึ้น",
        "stk": "หุ้นเติบโตอาจถูกกดดัน", "ind": "ธนาคารอาจได้ประโยชน์", "st": "ตลาดผันผวน", "lt": "ยังประเมินไม่ได้จากหัวข่าว",
        "kind": "fact", "impact": "neg", "level": 3, "level_why": "การตัดสินใจดอกเบี้ยกระทบทั้งตลาด", "companies": ["Fed", "Goldman"]}
n = N.ai_clean(X, good)
check(n and n["th"] == "เฟดขึ้นดอกเบี้ย 0.25 จุด" and n["kind"] == "fact" and n["drop"] == 0, "AI: clean answer kept")
check(n["co"] == ["Fed"], "AI: company names not in the source are dropped")
bad_n = N.ai_clean(X, dict(good, why="หุ้นอาจตก 5% ภายในสัปดาห์", st="ดัชนีอาจลง ๓๐๐ จุด"))
check(bad_n["why"] == N.NOINFO and bad_n["st"] == N.NOINFO and bad_n["drop"] == 2, "AI: lines with numbers not in the source (incl. Thai digits) are removed")
check(N.ai_clean(X, dict(good, th="ขึ้น 0.5 จุด")) is None, "AI: a translation with a made-up number is not used")
check(N.ai_clean(X, {"id": "a1"}) is None and N.ai_clean(X, None) is None, "AI: empty answer is not used")
Y = dict(X, s="randomblog.xyz", lv=1)
check(N.ai_level(Y, dict(n, lv=3)) == 2, "AI: unknown newsroom can never become red, and moves one step at most")
check(N.ai_level(dict(X, op=1), dict(n, lv=3)) == 1, "AI: opinion piece stays green")
check(N.ai_level(X, dict(n, lv=1)) == 2, "AI: can lower by one step only")
calls = []
def fake(payload):
    calls.append(payload)
    return {"items": [dict(good, id=s["id"]) for s in payload["stories"]]}
items = [dict(X, id="i%d" % i, at=n0 - i * 60) for i in range(25)] + [dict(X, id="th1", en=0)]
src = {}
N.ai_enrich(items, src, n0, fake)
done = [x for x in items if x.get("ai")]
check(len(done) == N.AI_RUN_MAX and len(calls) == 2 and all(len(c["stories"]) <= N.AI_BATCH for c in calls), "AI: per-run cap and batches")
check(not next(x for x in items if x["id"] == "th1").get("ai"), "AI: Thai headlines are not sent")
check(src["ai"]["used"] == N.AI_RUN_MAX and src["ai"]["ok"] and src["ai"]["day"], "AI: daily use counted")
check(all(set(c["stories"][0]) == {"id", "headline", "blurb", "newsroom", "published_utc", "rule_level"} for c in calls), "AI: only the headline, blurb and facts about it are sent")
src2 = {"ai": {"day": src["ai"]["day"], "used": N.AI_DAY_MAX - 3}}
items2 = [dict(X, id="j%d" % i) for i in range(10)]
N.ai_enrich(items2, src2, n0, fake)
check(sum(1 for x in items2 if x.get("ai")) == 3 and "โควตา" in src2["ai"]["err"], "AI: daily cap stops it and says so")
def boom(payload): raise RuntimeError("overloaded")
items3 = [dict(X, id="k1")]; src3 = {}
N.ai_enrich(items3, src3, n0, boom)
check(not items3[0].get("ai") and items3[0]["aif"] == 1 and "overloaded" in src3["ai"]["err"], "AI: failure is reported, story kept, tried again later")
N.ai_enrich(items3, src3, n0, boom); N.ai_enrich(items3, src3, n0, fake)
check(not items3[0].get("ai"), "AI: gives up on a story after two failures")
old_key = os.environ.pop("ANTHROPIC_API_KEY", None); src4 = {}
N.ai_enrich([dict(X)], src4, n0)
check(src4["ai"]["ok"] is False and src4["ai"].get("wait") and "ANTHROPIC_API_KEY" in src4["ai"]["err"], "AI: no key shows waiting, nothing sent")
if old_key: os.environ["ANTHROPIC_API_KEY"] = old_key
def fake2(payload): return {"items": [dict(good, id=s["id"], th="ข่าวแปลไทย") for s in payload["stories"]]}
D6 = tempfile.mkdtemp(); j = N.run(D6, fetch=route3, ai_call=fake2)
check(any(x.get("ai") for x in j["it"]) and all(x["ai"]["th"] for x in j["it"] if x.get("ai")), "run: AI notes stored with the stories")
check(N.AI_MODEL and "anthropic" not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "news.py")).read().split("def ai_call_sdk")[0].split("import json")[1][:200], "AI: the SDK is only imported when it is used")

# ---- 13.85 Wikimedia pictures (mocked; the real API is reached only from the scheduled job)
import urllib.parse as _up
WMCALLS = []
def wmfake(url):
    WMCALLS.append(url)
    if url.startswith(N.WM_COMMONS) and "cmtype=subcat" in url:
        q = dict(_up.parse_qsl(url.split("?", 1)[1])); c = q["cmtitle"][9:]
        return json.dumps({"query": {"categorymembers": [{"title": "Category:%s by maker" % c}, {"title": "Category:%s in vaults" % c}]}}).encode()
    if url.startswith(N.WM_COMMONS) and "Gold+bars&" in url and "by+maker" not in url and "in+vaults" not in url:
        return json.dumps({"batchcomplete": True}).encode()  # a category whose pictures all sit in sub-categories
    if url.startswith(N.WM_COMMONS):  # a Commons category: 50 pictures, some of them not usable
        q = dict(_up.parse_qsl(url.split("?", 1)[1])); assert q["generator"] == "categorymembers" and q["gcmtype"] == "file"; base = q["gcmtitle"][9:].replace(" ", "_")
        pages = []
        for i in range(50):
            name = "File:%s_%d.jpg" % (base, i); mime, w, h, lic = "image/jpeg", 1600, 1000, "CC BY 4.0"
            if i % 10 == 1: name = "File:%s_logo_%d.jpg" % (base, i)
            if i % 10 == 2: w, h = 600, 900
            if i % 10 == 3: lic = "All rights reserved"
            if i % 10 == 4: mime = "image/png"
            pages.append({"title": name, "imageinfo": [{"mime": mime, "width": w, "height": h,
                "thumburl": "https://upload.wikimedia.org/wikipedia/commons/thumb/z/%s/500px-%s?utm=1" % (name[5:], name[5:]),
                "descriptionurl": "https://commons.wikimedia.org/wiki/" + name,
                "extmetadata": {"Artist": {"value": "Ann"}, "LicenseShortName": {"value": lic}}}]})
        return json.dumps({"query": {"pages": pages}}).encode()
    assert url.startswith(N.WM_API), url
    q = dict(_up.parse_qsl(url.split("?", 1)[1]))
    if q.get("generator") == "search":
        name = q["gsrsearch"].split()[0]
        return json.dumps({"query": {"pages": [{"title": "Nvidia" if name == "nvidia" else "Banana"}]}}).encode()
    if q.get("prop") == "pageimages":
        assert q.get("pilicense") == "free", "only free page images are asked for"
        ts = q["titles"].split("|"); pages = []
        for t in ts:
            fn = {"Gold bar": "Gold_bars.jpg", "Nvidia": "Nvidia_HQ.jpg", "Bitcoin": "Bitcoin_logo.svg", "Oil platform": "Rig.jpg",
                  "Bullion": "Bullion.jpg"}.get(t)
            p = {"title": t}
            if fn: p.update(thumbnail={"source": "https://thumb.wikimedia.org/wikipedia/commons/thumb/x/" + fn + "/500px-" + fn + "?utm_source=en.wikipedia.org"}, pageimage=fn)
            pages.append(p)
        return json.dumps({"query": {"pages": pages}}).encode()
    if q.get("prop") == "imageinfo":
        pages = []
        for t in q["titles"].split("|"):
            lic = {"File:Gold_bars.jpg": "CC BY-SA 4.0", "File:Nvidia_HQ.jpg": "CC BY 2.0", "File:Rig.jpg": "All rights reserved", "File:Bullion.jpg": "CC0"}.get(t, "")
            pages.append({"title": t.replace("_", " "), "imageinfo": [{"descriptionurl": "https://commons.wikimedia.org/wiki/" + t,
                "extmetadata": {"Artist": {"value": '<a href="//x">Jane <b>Doe</b></a>'}, "LicenseShortName": {"value": lic},
                                "LicenseUrl": {"value": "https://creativecommons.org/licenses/by-sa/4.0"}}}]})
        return json.dumps({"query": {"normalized": [{"from": t, "to": t.replace("_", " ")} for t in q["titles"].split("|")], "pages": pages}}).encode()
    raise OSError("unexpected")
DW = tempfile.mkdtemp()
its = [{"id": "a1", "t": "Gold hits record", "c": ["gold"]}, {"id": "a2", "t": "Nvidia beats", "c": ["us", "tech"], "tk": ["NVDA.US"]},
       {"id": "a3", "t": "Bitcoin falls", "c": ["crypto"]}, {"id": "a4", "t": "Oil up", "c": ["energy"]}, {"id": "a5", "t": "Tesla", "c": ["us"], "tk": ["TSLA.US"]}]
st = N.wm_images(its, DW, 1_800_000_000, wmfake)
check(st["ok"] and st["n_req"] <= N.WM_REQ, "wm: a few batched requests per run (%s)" % st["n_req"])
FREE = lambda m: bool(m) and m["u"].startswith(("https://upload.wikimedia.org/", "https://thumb.wikimedia.org/")) and "?" not in m["u"] and re.match(r"(CC|Public domain)", m["l"])
check(FREE(its[0].get("img")), "wm: gold story gets a free-licence picture")
check(N.wm_meta({"descriptionurl": "https://commons.wikimedia.org/wiki/File:X.jpg", "extmetadata": {"Artist": {"value": '<a href="//x">Jane <b>Doe</b></a>'}, "LicenseShortName": {"value": "CC BY 2.0"}}})["a"] == "Jane Doe" and its[0]["img"]["p"].startswith("https://commons.wikimedia.org/"), "wm: author (HTML stripped) and file page kept for credit")
check(not any("svg" in (x.get("img") or {}).get("u", "").lower() or "logo" in (x.get("img") or {}).get("u", "").lower() for x in its), "wm: logos (svg) are never used")
check(not any((x.get("img") or {}).get("q") == "Oil platform" or (x.get("img") or {}).get("l") == "All rights reserved" for x in its), "wm: a file without a free licence is never used")
check(not (its[4].get("img") or {}).get("q") == "Banana", "wm: a search hit that does not match the company is dropped")
for _ in range(10): N.wm_images([dict(x) for x in its], DW, 1_800_000_000 + 60, wmfake)  # later runs finish the topic list and the companies
its = [dict(x) for x in its]; N.wm_images(its, DW, 1_800_000_000 + 120, wmfake)
check(its[1].get("img", {}).get("q") == "Nvidia", "wm: within a few runs a company story gets that company's picture")
n0 = len(WMCALLS); its2 = [dict(x) for x in its]
st2 = N.wm_images(its2, DW, 1_800_000_000 + 300, wmfake)
check(its2[0].get("img") == its[0].get("img"), "wm: the cache gives the same picture next run")
check(len(WMCALLS) - n0 == 0, "wm: once everything is cached nothing is asked again")
check(N.wm_topic({"c": ["asia"], "cc": ["jp"]}) == "cc_jp" and N.wm_topic({"c": ["gold"], "cc": ["jp"]}) == "gold" and N.wm_topic({"c": ["asia"]}) == "asia", "wm: a story about Japan gets a Japanese picture; gold stays gold")
# no repeats: many stories on one topic each get their own picture
DU = tempfile.mkdtemp(); many = [{"id": "g%d" % i, "t": "gold %d" % i, "c": ["gold"]} for i in range(60)] + [{"id": "t%d" % i, "t": "set %d" % i, "c": ["th"]} for i in range(40)]
for r in range(6): N.wm_images(many, DU, 1_800_000_000 + r * 300, wmfake)
us = [x["img"]["u"] for x in many if x.get("img")]
check(len(us) == 100 and len(set(us)) == 100, "wm: 100 stories, 100 different pictures (%d of %d different)" % (len(set(us)), len(us)))
check(all("gold" in x["img"]["q"].lower() or "jewelry" in x["img"]["q"].lower() or "bullion" in x["img"]["q"].lower() or x["img"]["q"] in ("Gold bar", "Bullion") for x in many[:60]), "wm: gold stories get gold pictures")
check(not any(re.search("logo", x["img"]["u"]) for x in many) and all(x["img"]["u"].startswith(("https://upload.wikimedia.org/", "https://thumb.wikimedia.org/")) and "?" not in x["img"]["u"] for x in many), "wm: no logos, no tall or non-free or non-JPEG files, clean links")
before = {x["id"]: x["img"]["u"] for x in many}
more = [{"id": "new", "t": "gold new", "c": ["gold"]}] + many
N.wm_images(more, DU, 1_800_000_000 + 3000, wmfake)
check(all(x["img"]["u"] == before[x["id"]] for x in many) and more[0]["img"]["u"] not in before.values(), "wm: stories keep their picture; a new story gets an unused one")
def wmerr(url): return json.dumps({"error": {"code": "ratelimited"}}).encode()
DE = tempfile.mkdtemp(); ste = N.wm_images([{"id": "e", "t": "x", "c": ["gold"]}], DE, 1_800_000_000, wmerr)
check(ste["ok"] is False and "ratelimited" in ste["err"] and not any(k.startswith("s:") for k in json.load(open(os.path.join(DE, "wm2.json")))), "wm: an error answer is not remembered as 'no pictures'")
CS = json.load(open(os.path.join(DU, "wm2.json")))
check(CS.get("sub:Gold bars", {}).get("subs") == ["Gold bars by maker", "Gold bars in vaults"] and CS.get("s:Gold bars by maker", {}).get("imgs"), "wm: an empty category is followed one level down into its sub-categories")
# a topic that runs out borrows from a related one before any picture is used twice
CN = {"t:" + t: {"at": 1, "img": None} for p in N.WM_TOPIC.values() for t in p}
CN.update({"s:" + q: {"at": 1, "imgs": []} for k in N.WM_FIND for q in N.WM_FIND[k]})
mk = lambda tag, n: [{"u": "https://upload.wikimedia.org/x/%s%d.jpg" % (tag, i), "a": "A", "l": "CC0", "lu": "", "p": "https://commons.wikimedia.org/wiki/F", "q": tag} for i in range(n)]
CN["s:Stock Exchange of Thailand"]["imgs"] = mk("set", 3); CN["s:Bank of Thailand"]["imgs"] = mk("bot", 3); CN["s:New York Stock Exchange"]["imgs"] = mk("nyse", 10)
ths = [{"id": "th%d" % i, "t": "x", "c": ["th"]} for i in range(12)]
N.wm_assign(ths, CN)
qs = [x["img"]["q"] for x in ths]
check(len({x["img"]["u"] for x in ths}) == 12 and qs[:6].count("set") + qs[:6].count("bot") == 6 and "nyse" in qs, "wm: Thai stories use Thai pictures first, then Bank of Thailand, then other finance places; none twice")
def wm429(url): raise OSError("HTTP Error 429: Too Many Requests")
its3 = [{"id": "z", "t": "x", "c": ["gold"]}]; st3 = N.wm_images(its3, tempfile.mkdtemp(), 1_800_000_000, wm429)
check(st3["ok"] is False and "429" in st3["err"] and not its3[0].get("img"), "wm: refused requests show as an error, no picture, no retry loop")
check(json.load(open(os.path.join(DW, "wm2.json"))), "wm: cache saved next to news.json")
print(f"{ok} passed, {bad} failed")
sys.exit(1 if bad else 0)
