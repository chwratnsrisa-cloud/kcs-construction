# Ladder alerts for phones with the app closed: run by the stock data job right after new prices are written.
#   python3 tools/push.py data --no-news      (prices; the news job sends red-news alerts)
#   python3 tools/push.py news --news-only    (red-news alerts only, every 5 minutes)
# Needs two GitHub secrets: VAPID_PRIVATE (the private push key made in the app's developer page) and
# AOMT_DEV (the developer code). Without them it does nothing. The site address, public key and the
# public database key come from tools/push.json, written by build.py.
import json, os, sys, glob, time, urllib.request

def rpc(cf, fn, body):
    req = urllib.request.Request(cf["url"].rstrip("/") + "/rest/v1/rpc/" + fn, data=json.dumps(body).encode(), method="POST",
        headers={"content-type": "application/json", "apikey": cf["key"], **({"authorization": "Bearer " + cf["key"]} if cf["key"].startswith("eyJ") else {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        t = r.read().decode() or "null"
    return json.loads(t)

def px(v):
    v = float(v); return f"{v:,.4f}" if v < 1 else f"{v:,.2f}"

def hit(x, p):
    k = 0
    for z in x.get("lv") or []:
        if isinstance(z, list) and len(z) == 2 and z[0] > 0 and p <= float(z[1]) * 1.002 and z[0] > k: k = z[0]
    return k

def news_msg(x, al, NW):
    """the newest red story (last 6 hours) this phone has not heard yet; the app adds a "#news" entry when red alerts are on"""
    red = [n for n in (NW or {}).get("it") or [] if isinstance(n, dict) and n.get("lv") == 3 and n.get("id")
           and int(n.get("at") or 0) > time.time() - 6 * 3600]
    if not red: return None
    n = max(red, key=lambda n: n["at"])
    if al.get("#news") == n["id"] or x.get("al") == n["id"]: return None
    th = n.get("ai").get("th") if isinstance(n.get("ai"), dict) and isinstance(n["ai"].get("th"), str) else ""
    return ("#news", n["id"], {"t": ("🔴 ข่าวสำคัญ: " + (th or str(n.get("t") or "")))[:120],
        "b": (str(n.get("s") or "") + " · แตะเพื่ออ่านสรุปและผลกระทบในแอป (สีแดง = ข่าวสำคัญ ไม่ใช่สัญญาณซื้อขาย)")[:300], "s": "#news", "key": n["id"]})

def plan(rows, Q, NW=None, news=True):
    """-> [(th, sub, [(stock, key, message)])] for every phone with something new to hear"""
    out = []
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("sub"), dict): continue
        al = r.get("al") if isinstance(r.get("al"), dict) else {}
        said = []
        for x in r.get("lad") or []:
            if not isinstance(x, dict): continue
            s = str(x.get("s") or "")
            if s == "#news":
                if not news: continue
                m = news_msg(x, al, NW)
                if m: said.append(m)
                continue
            q = Q.get(s)
            if not s or not isinstance(q, list) or not q: continue
            try: p = float(q[0])
            except Exception: continue
            if not p > 0: continue
            k = hit(x, p)
            if not k: continue
            key = f"{k}@{x.get('k','')}"
            if al.get(s) == key or x.get("al") == key: continue
            st = next((z[1] for z in x["lv"] if z[0] == k), 0)
            d, u = str(x.get("d") or s)[:12], str(x.get("u") or "")[:10]
            said.append((s, key, {"t": f"🥄 {d} ลงมาถึงไม้ที่ {k+1} แล้ว",
                "b": f"ราคา {px(p)} {u} (ไม้ที่ {k+1} ตั้งไว้ {px(st)}) อ่านข่าวกับงบก่อนตัดสินใจ ซื้อแล้วกด ✓ ในแอป", "s": s, "key": key}))
        if said: out.append((r.get("th"), r["sub"], said))
    return out

def main():
    D = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "data"
    only, nonews = "--news-only" in sys.argv, "--no-news" in sys.argv  # news job: red-news alerts only; price job: no news
    priv, dev = os.environ.get("VAPID_PRIVATE", "").strip(), os.environ.get("AOMT_DEV", "").strip()
    cfp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "push.json")
    if not priv or not dev or not os.path.exists(cfp):
        print("push: not set up, skipped"); return
    cf = json.load(open(cfp))
    if not cf.get("url") or not cf.get("key"): print("push: no site database, skipped"); return
    from pywebpush import webpush, WebPushException
    Q = {}
    for f in ([] if only else glob.glob(os.path.join(D, "q", "*.json"))):
        try: Q.update((json.load(open(f)) or {}).get("q") or {})
        except Exception: pass
    rows = rpc(cf, "aomt_push_all", {"p_key": dev}) or []
    try: NW = json.load(open(os.path.join(D, "news.json"), encoding="utf-8"))
    except Exception: NW = None
    sent = gone = bad = 0
    for th, sub, said in plan(rows, Q, NW, news=not nonews):
        al = {}
        for s, key, msg in said:
            try:
                webpush(subscription_info=sub, data=json.dumps(msg, ensure_ascii=False), vapid_private_key=priv,
                        vapid_claims={"sub": cf.get("site") or "https://aom-t.github.io"}, ttl=3 * 3600, timeout=15)
                al[s] = key; sent += 1
            except WebPushException as e:
                code = getattr(getattr(e, "response", None), "status_code", 0)
                if code in (404, 410):
                    rpc(cf, "aomt_push_mark", {"p_key": dev, "p_th": th, "p_al": None, "p_drop": True}); gone += 1; al = {}; break
                bad += 1; print("push failed", code, str(e)[:160])
            except Exception as e:
                bad += 1; print("push failed", type(e).__name__, str(e)[:160])
        if al: rpc(cf, "aomt_push_mark", {"p_key": dev, "p_th": th, "p_al": al, "p_drop": False})
    print(f"push: {len(rows)} phones, sent {sent}, gone {gone}, failed {bad}")
    if only: return
    devnews(cf, dev, priv, webpush, WebPushException)

def devnews(cf, dev, priv, webpush, WebPushException):
    """someone new signed up since the last news: one push to the developer's phone (web/supabase-devnews.sql)"""
    try:
        d = rpc(cf, "aomt_dev_news", {"p_key": dev}) or {}
    except Exception as e:
        print("dev news: not set up (", str(e)[:80], ")"); return
    now, seen, sub = int(d.get("now") or 0), d.get("seen"), d.get("sub")
    if not isinstance(sub, dict) or seen is None or now <= int(seen):
        print(f"dev news: {now} accounts, nothing to say"); return
    k = now - int(seen)
    msg = {"t": f"🎉 มีคนสมัครใหม่ +{k} คน", "b": f"ตอนนี้มี {now:,} บัญชีบนเว็บ (ใหม่ใน 24 ชม. {int(d.get('day') or 0)}) แตะเพื่อเปิดแดชบอร์ด", "go": "dev"}
    drop = False
    try:
        webpush(subscription_info=sub, data=json.dumps(msg, ensure_ascii=False), vapid_private_key=priv,
                vapid_claims={"sub": cf.get("site") or "https://aom-t.github.io"}, ttl=12 * 3600, timeout=15)
        print(f"dev news: told +{k}")
    except WebPushException as e:
        code = getattr(getattr(e, "response", None), "status_code", 0)
        if code not in (404, 410): print("dev news push failed", code, str(e)[:160]); return
        drop = True
    except Exception as e:
        print("dev news push failed", type(e).__name__, str(e)[:160]); return
    rpc(cf, "aomt_dev_seen", {"p_key": dev, "p_n": now, "p_drop": drop})

if __name__ == "__main__":
    main()
