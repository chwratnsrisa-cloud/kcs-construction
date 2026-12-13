#!/usr/bin/env python3
"""Checks for tools/news.py (no network): python3 tools/tnews_py.py"""
import os, sys, json, time, tempfile, email.utils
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
print(f"{ok} passed, {bad} failed")
sys.exit(1 if bad else 0)
