# Games / News split and daily stock news — design (approved 2026-12-13)

## Intent
Two clear worlds in the app: **เกม** (all games, separate game data) and **ข่าว** ("ข่าวหุ้นประจำวัน"): a professional
daily news hub with 3-colour importance, Morningstar as the primary source once licensed. User: "ทำอะไรได้ทำมาเลยแต่ต้องดี ดีและ สะดวก".

## Facts that shape it
- Morningstar has no free news API; Editorial/News needs a redistribution or licensing contract and an enterprise key.
  We cannot sign it. The Morningstar adapter shows "รอเชื่อมต่อ" until the owner adds the key as a server secret.
- The data job (GitHub Actions, every 10 min in market hours) already keeps secrets server-side and already reads real
  headlines from Google News RSS (Thai + English publishers, with links). RSS gives headline, publisher, time, link only.
- The web site has no AI; claude.ai has `window.claude` sampling.

## Approaches
1. Morningstar only, empty page until licensed. Honest but useless now.
2. **Picked (user: "ทำอะไรได้ทำมาเลย")**: build the full hub now on the real headlines we already collect, each labelled
   with its publisher; Morningstar plugs in as the primary source with no page change.
3. Scrape Morningstar pages. Rejected: breaks their terms.

## Design
- Nav: หน้าหลัก · เป้าหมาย · หุ้น · ＋ · ข่าว · เกม · ฉัน. Internal tab key `learn` stays for the game page
  (labelled เกม) so saved state and links keep working; new tab `news`. Calculators move to ฉัน.
- Server `tools/news.py` (run by the data job): category feeds (US, TH, EU, Asia, gold, ETF, world economy, tech/AI,
  industries), dedupe by normalised title, classify, write `news.json` (last 3 days) + `news/YYYY-MM-DD.json` history (30 days),
  `status` per source with last success time. Failure keeps the last good file.
- Classification = automatic rules over the 7 criteria (severity, company size, industry reach, market-wide reach,
  surprise vs expectations, duration, source reliability). Unknown publishers cannot be red. Each item carries the
  reasons. Impact is separate: บวก / ลบ / กลาง / ยังประเมินไม่ได้ (default when unclear). Colour never means buy/sell.
- Card: Thai title (English titles keep the original, marked EN; on claude.ai a "ให้ AI อธิบาย" button translates and
  explains from the headline only), colour, summary built from facts we have, what happened = the headline + "read the
  original", why it matters = the criteria hits, related stocks (tap → stock), market impact scope, general short/long-term
  effects of this kind of event (labelled general), publisher, Thai time, link.
- Filters: all / red / yellow / green + the 9 categories. Sessions in Thai time on SET hours: ก่อนตลาดเปิด (<10:00),
  ระหว่างตลาดเปิด (10:00–16:30), หลังตลาดปิด (>16:30), and สรุปวันนี้ (red first).
- Alerts: red → in-app badge + toast, and phone push through the existing push job (a `#news` entry in the phone's
  list, no database change); yellow → in the daily summary; green → none. Settings in ข่าว page.
- Not touched: charts, stock search, portfolio, member data.
