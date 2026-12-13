# Life game restructure — Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the life game source-labelled, law-referenced, fair (no random punishment), recovery-based (no death from money or mood), with confirm/cancel UI and an automatic content checker.

**Architecture:** Data blocks (`LLAW`, `LMETA`, `LCASE`, `LHELP`) are added next to the existing life-game code in `money/index.html`. The existing engine functions (`lpGen`, `lpApply`, `lpOver`, `lpRescue`, `lpShow`) are changed to read them. A Node test loads the built page in Playwright and checks the data and simulated lives.

**Tech Stack:** Single-file vanilla JS app (`money/index.html`), Python build (`money/web/build.py`), Playwright tests in the scratchpad (`runall.sh`).

**Spec:** `docs/superpowers/specs/2026-12-13-life-sim-restructure-design.md`

## Global Constraints
- Correct data only: every law value comes from an official Thai source with a URL and a check date of 2026-12-13.
- No personal data of real people; real cases name nobody.
- Death never results from debt, stress, loneliness, low happiness or low stability, in any mode.
- Never show unsupported functions as working; don't break existing features. The full `runall.sh` must pass.
- Thai first. New Thai strings get English in `money/tools/i18n/extra.json`, and the dictionary is rebuilt with `mkdict.py`.
- APPV goes to 13.43 with a NEWS entry. No model IDs in commits; the commit trailer is used.

## Review Focus
1. Saved lives from 13.42 (no `fut`, no `meta`, maybe `over` set to joy/rel/stb) must load and continue. Test: an old ranked run with `over={k:"stb"}` is resumed into recovery and not left ended.
2. AI-written events that mention laws or self-harm: the law text is dropped, the choice is replaced by a help option, and the event is labelled ⚪. Test: `lpSafeEv` on a crafted event.
3. Tapping two choices quickly, or tapping cancel and then a different choice: only the confirmed choice applies. Test: in the UI test, select A, cancel, select B, confirm, and B's result is shown.
4. A deterministic risk gives the same result for the same state twice. Test: in the sim test, clone the state, apply the same choice twice, and compare.
5. A ranked life never stalls in recovery forever: the exit happens by month+6 at the latest. Test: in the sim test.

---

### Task 1: Research and law register `LLAW` + help register `LHELP`
**Files:** Modify `money/index.html` (new block before `const LPT=[`), research notes in `scratchpad/law_notes.md`.
**Interfaces — Produces:** `LLAW: {[id]:{n,rule,v?,from,to,u,chk}}`, `lawV(id)->number|undefined`, `LHELP: {[topic]:[{n,tel?,u}]}`.
- [ ] Verify with web searches (official sources) at least these: credit card interest cap and minimum payment (BOT), personal loan cap (BOT), maximum civil interest of 15% (Interest Overcharge Act), default interest 5% (CCC 224, amended 2564), credit card claim limitation of 2 years (CCC 193/34), loan limitation of 10 years, severance pay tiers (LPA s.118), social security unemployment benefit for layoff and resignation, personal bankruptcy threshold of 1,000,000 baht, discharge after 3 years, Debt Collection Act 2558, guarantor rules (CCC 681/1, 685/1 amended 2557), heirs' liability up to the estate (CCC 1601), mule accounts (Royal Decree 2566), กยศ. Act 2566, minimum wage.
- [ ] Write the `LLAW` entries with `u` pointing to an official page and `chk:"2026-12-13"`.
- [ ] Replace the hard-coded numbers in the engine (16%, 25%, severance tiers, unemployment, 1,000,000 bankruptcy) with `lawV(id)`.
- [ ] Commit.

### Task 2: Event metadata `LMETA`, `LCASE` engine, labels
**Interfaces — Produces:** `lpMeta(ev)->{kind,topic,src,law}`, `lpCaseEv(r,case)->ev`, `LCASE` array; events carry `ev.meta`.
- [ ] `LMETA` keys every `LPT` k, every `lpXProc`/`lpProc`/`lpForced` event family; default `{kind:"fiction"}`, plus `law:[...]` where the event text states a law.
- [ ] `lpGen` gives `LCASE` entries that fit (`st`, `when(r)`, not used) a 25% share, and weights topics by context (debt/income > 6 → debt ×2; jobless → job ×2; flood-prone province → disaster ×2).
- [ ] At least 7 cases, one per topic (debt, job loss, business loss, family, lawsuit, health, disaster), each with `src` (title, URL, date) and `lsn {pro,con,risk,real}`.
- [ ] Card label 🟢/🟡/⚪ with a tap sheet listing the sources and laws with check dates.
- [ ] AI events go through `lpSafeEv(ev)`: kind fiction, no law, and self-harm options replaced.

### Task 3: Fair outcomes and timeline
**Interfaces — Produces:** `lpRiskScore(r,risk)->{s:number,f:string[]}`; `r.fut:[{at,fx,r,why}]`; `lpFutTick(r)->string[]` notes.
- [ ] `lpApply` uses `s>=.5` instead of `Math.random()<p`. The score is p adjusted by the emergency fund (≥6 months −.2, <1 month +.15), insurance (−.1 for health, accident or disaster), skill (sk>60 −.1), wise rate (>60% −.05) and debt ratio (>12 months of income +.1). `f` lists the human reasons.
- [ ] `c.later` items are queued in `r.fut`, then released in `lpTurn`/`lpTick` with "ผลจากการตัดสินใจ: …".
- [ ] Test: same state, same choice, same result.

### Task 4: Recovery instead of death
**Interfaces — Produces:** `lpRecover(r,k)->notes`; `r.rec={k,until,steps}`.
- [ ] `lpOver` ends only on: hp≤0 with age≥75, age≥100, or player end. Ranked joy/rel/stb at 0, and hp at 0 before 75, call `lpRecover`.
- [ ] Remove the death texts in `lpCauseJoy`/`lpCauseRel`/`lpCauseStb`, and debt-stress deaths from `lpCause`.
- [ ] The recovery event offers help choices by cause using `LHELP`. Bars are floored at 5 for the period. Exit when the bar is ≥25 or the period has run 6 months, with a bonus of +20 score for a ranked recovery.
- [ ] Migration: a saved run with `over.k` in joy/rel/stb/debt, or hp before 75, clears `over` and enters recovery.

### Task 5: Confirm/cancel UI and learning card
- [ ] Tapping a choice selects it and shows the `#lpCf` box: "คุณเลือก: …", the cost, and buttons `ยกเลิก` / `ยืนยัน`. Only `ยืนยัน` applies.
- [ ] A `← กลับ` button at the top pauses the game.
- [ ] After confirming, `#lpL` shows the learning card: why (result plus risk factors), pros and cons (from the deltas or `lsn`), the risks ahead (`later`), real-life steps (`lsn.real` or `LHELP[topic]`), and the laws (name, link, check date).

### Task 6: Checker, tests, version, i18n, deploy
**Files:** Create `scratchpad/tlife.js` (copy to `money/tools/tlife.js`), add it to `runall.sh`.
- [ ] Data checks: meta coverage; real/adapted cases have sources; laws are complete; no banned words; no personal-data patterns (13-digit ID, phone `0\d{8,9}`, account numbers).
- [ ] Simulate 300 normal and 300 ranked lives × 120 turns: no NaN, no money/mood ending, real cases don't repeat, recovery exits ≤ 6 months, and the outcome is deterministic.
- [ ] UI: confirm, then cancel, then pick a different choice; the label sheet; the learning card; the recovery screen; no page errors.
- [ ] APPV 13.43 and NEWS; English strings; full suite; build; deploy (branch, site repo, kcs main, artifact); report.
