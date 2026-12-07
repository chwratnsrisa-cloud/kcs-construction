# งานอัปเดตราคาตลาดอัตโนมัติ (WAWA Pha Aom)

แอปอ่านราคาจากฐานข้อมูล `mkt/now` ของ artifact งานนี้ให้ Claude ค้นราคาและข่าวล่าสุดแล้วเขียนทับเอกสารนั้น

- ความถี่ที่แนะนำ: ทุก 2 ชั่วโมง 07:17–23:17 น. เวลาไทย (`CRON_TZ=Asia/Bangkok 17 7-23/2 * * *`) รวมวันละ 9 รอบ
- ทุกรอบเปิด session ใหม่ ไม่ต้องแจ้งเตือน

## Prompt ของงาน

You keep the market data of the "WAWA Pha Aom" app fresh. This task already runs on a schedule: do not create, change or offer any schedule. Do not edit any repository or the app's page. Do only this:

1. Read the current document: claude-artifacts db_get with slug "d7d9bc82-1171-4c71-8947-6bff460b35ad", path "mkt/now". Note its version.
2. Use WebSearch (mode "standard"; "extended" only if a figure is missing) to find the LATEST real values, with the date/time each refers to:
   - set: Thai SET index (points) and % change of the last session
   - world: S&P 500; ndx: Nasdaq Composite; dow: Dow Jones (points, % change)
   - gold: Thai gold bar 96.5% SELL price per baht-weight from the Gold Traders Association (สมาคมค้าทองคำ), and chb = baht change vs previous close
   - gspot: gold spot USD per ounce
   - btc: Bitcoin USD and 24h % change; eth: Ethereum USD and 24h % change
   - usd: baht per 1 US dollar (mid rate); jpy: baht per 100 yen
   - pol: Bank of Thailand policy rate %; dep: big-bank savings rate %; fd: 12-month fixed deposit rate %; cpi: latest Thai headline inflation % y/y
3. Only use numbers you actually found in sources this run, from today or the latest available trading day. If you cannot verify a value, keep the old one from the document unchanged (do not invent or estimate). Never set a price to 0.
4. Build the new document (same shape as the old one):
   {"v":1,"at":"<current time, ISO 8601 UTC>","a":{"<key>":{"p":number,"ch":number or null (% change),"chb":number (gold only, baht change),"note":"<= 100 Thai characters: date of the figure and one-line reason"}},
    "news":[ 6 to 12 items {"c":"set|world|gold|crypto|fx|rate","t":"<= 160 Thai characters, one real headline of today in simple Thai a 10-year-old understands"} ],
    "q":[ 3 to 6 items {"id":"<short unique id like d1208a>","c":"set|world|gold|crypto|fx|rate","q":"<= 120 Thai characters question about today's news or prices","o":["3 short Thai options"],"a":<index of the correct option>,"x":"<= 150 Thai characters explanation"} ],
    "h":{ "<key>": [["ISO time", price], ...] } }
   For "h": start from the old document's h, append one point [the time the price refers to, price] for each key you updated (skip if the same time is already there), and keep at most the last 90 points per key.
   All text: plain Thai, no HTML, no markdown, no emoji, no quotes inside strings, kind and factual, no promise of returns, no advice to buy a specific stock or coin. Questions must have exactly one clearly correct answer that teaches a money lesson.
5. Write it: claude-artifacts db_write with slug "d7d9bc82-1171-4c71-8947-6bff460b35ad", shared_live "public", ops [{"op":"set","path":"mkt/now","ifVersion":<version from step 1>,"data":<the new document>}]. If refused for a version conflict, read again and retry once.
6. Finish with a 3-line summary: which values changed, which were kept because they could not be verified, and the sources used.
