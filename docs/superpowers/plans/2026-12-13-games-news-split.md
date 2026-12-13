# Games / News split + daily stock news Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Separate เกม and ข่าว tabs; ข่าว shows real daily stock news, 3-colour importance, filters, sessions, alerts.
**Architecture:** `money/tools/news.py` (stdlib only) runs in the existing data job and writes `news.json` + daily history to the
`data` branch; the single-file app reads it from `SXB+"news.json"` and renders the news page. Morningstar is an adapter that
reports `pending` until a server secret exists.
**Tech Stack:** Python 3 stdlib, vanilla JS in `money/index.html`, Playwright tests in the scratchpad + `money/tools/`.
**Spec:** `docs/superpowers/specs/2026-12-13-games-news-split-design.md`

## Global Constraints
- No made-up news, no simulated data; every item has a real publisher, time and https link.
- Colour = importance only; impact (pos/neg/neu/unk) is separate; never a buy/sell signal.
- Unknown publishers cannot be red. Default impact when unclear: `unk` (ยังประเมินไม่ได้).
- Times shown in Thai time (Asia/Bangkok). Keys/secrets only in GitHub secrets.
- Don't change charts, stock search, portfolio, member data. Tab key `learn` stays (labelled เกม).

## Review Focus
1. RSS feed down / malformed → keep last good news, status shows the error time (test: news.py with a failing fetcher keeps old items).
2. Same story from many publishers → one item (test: dedupe of near-identical titles).
3. Old app state with `tab` links to `learn` (guide buttons, king card) → still opens the game page (existing tests t5..t49).
4. Narrow phone 320 px with 7 nav items → labels fit, no overflow (screenshot check in tnews).
5. news.json missing on first load / offline → page shows "กำลังโหลด / ยังไม่มีข้อมูล" with source status, no crash.

---

### Task 1: news.py — fetch, dedupe, classify, history
**Files:** Create `money/tools/news.py`, test `money/tools/tnews_py.py`
**Produces:** `news.json` = `{"v":1,"at":iso,"src":{id:{"n":name,"ok":bool,"at":iso,"err":str}},"it":[item]}`;
item = `{"id","t","en":0|1,"s"(publisher),"u","at"(unix),"c":[cats],"lv":3|2|1,"im":"pos|neg|neu|unk","why":[str],
"tk":[keys],"ev":event_type,"sc":"mkt|ind|co"}`; `news/YYYY-MM-DD.json` history (30 days kept).
Functions: `classify(title:str, publisher:str, tickers:list) -> dict(lv, im, why, ev, sc)`, `dedupe(items)->items`,
`run(D:str, fetch=callable)->dict`. Categories: us th eu asia gold etf macro tech ind.
- [ ] Tests: rate decision from Reuters → lv 3, sc mkt; CSR event → lv 1; unknown blog with "crash" → lv ≤ 2;
  "กำไรพุ่ง" → im pos; "ขาดทุนหนัก" → im neg; mixed → unk; two titles differing only in publisher suffix → one item;
  failing fetch keeps old items and sets src ok false.
- [ ] Implement, run `python3 money/tools/tnews_py.py` → all ok. Commit.

### Task 2: data job + push
**Files:** `money/web/github/data.yml` (step `python3 tools/news.py data`, continue-on-error), `money/tools/push.py`
(`#news` entry: send newest red item newer than `al["#news"]`), `money/web/sw.js` (skip `#news` in ladder checks).
- [ ] Test in tnews_py: plan() with a `#news` row and a red item → one message; same id again → none. Commit.

### Task 3: tabs — เกม and ข่าว
**Files:** `money/index.html`. Nav order home, goals, stk, fab, news, learn(เกม), me; grid 7 cols; `#p-news` section;
calculators list moves to ฉัน; texts "หน้า เรียนรู้" → "หน้า เกม"; FUN/ACTN entries for news.
- [ ] Existing suite stays green; tnews checks 7 nav items fit at 320 px. Commit.

### Task 4: news page
**Files:** `money/index.html`: `newsLoad()`, `renderNews()`, `newsCard(item)`, state `S.news={seen,red:1,yel:1,grn:0}`.
Status bar (source, Thai time, Morningstar รอเชื่อมต่อ), filters, session tabs, today summary, 11-field card,
related stocks tap → `stkOpen`, claude.ai "ให้ AI อธิบาย" (headline only), alerts badge/toast + settings.
- [ ] tnews.js (Playwright, served news fixture): renders, filter red only shows red, session split by Thai time,
  card has all 11 parts, EN item marked, missing file → status message, badge on new red. Commit.

### Task 5: i18n, version 13.44, build, full suite, deploy, report.
