// K.C.S AI ตัวกลาง (Cloudflare Worker) — วางทับโค้ดเดิมทั้งหมดได้เลย ไม่ต้องแก้อะไรในไฟล์นี้
// รับข้อความจากแอพ K.C.S บน GitHub แล้วส่งให้ Gemini ตอบ
// รหัส Gemini เก็บใน Secret ชื่อ GEMINI_KEY ของ Cloudflare เท่านั้น ห้ามใส่ในไฟล์นี้
// (ถ้ามี) ที่เก็บแชท: D1 binding ชื่อ DB + Secret ชื่อ OWNER_KEY = รหัสที่เจ้าของใช้เปิดกล่องแชทในแอพ

const ALLOW = [
  "https://chwratnsrisa-cloud.github.io",
  "https://kcs-construction.github.io",
];
const MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-flash-lite-latest", "gemini-flash-latest"]; // รุ่นที่ลองก่อน
const THINK = [{ thinkingLevel: "minimal" }, { thinkingLevel: "low" }, { thinkingBudget: 0 }, null]; // ให้ตอบเร็ว ไม่คิดนาน
let good = null;      // จำรุ่นที่ใช้ได้ไว้
let found = null, foundAt = 0; // รายชื่อรุ่นที่ Google เปิดให้ใช้ (ค้นเองอัตโนมัติ ไม่ต้องแก้โค้ดเมื่อ Google เปลี่ยนรุ่น)

async function listModels(key) {
  if (found && Date.now() - foundAt < 6 * 3600e3) return found;
  try {
    const r = await fetch("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", { headers: { "x-goog-api-key": key } });
    if (!r.ok) return MODELS;
    const d = await r.json();
    const ver = n => parseFloat((n.match(/gemini-(\d+(?:\.\d+)?)/) || [])[1] || 0);
    const names = (d.models || [])
      .filter(m => (m.supportedGenerationMethods || []).includes("generateContent"))
      .map(m => String(m.name || "").replace(/^models\//, ""))
      .filter(n => /^gemini-[\d.]+-flash/.test(n) && !/(image|tts|audio|live|exp|preview|thinking|embedding|vision)/.test(n))
      .sort((a, b) => (ver(b) - ver(a)) || ((/lite/.test(b) ? 1 : 0) - (/lite/.test(a) ? 1 : 0)));
    found = [...new Set([...MODELS.filter(m => names.includes(m)), ...names.slice(0, 4), ...MODELS])];
    foundAt = Date.now();
    return found;
  } catch (e) { return MODELS; }
}
const MAX_LEN = 40000;   // ความยาวข้อความสูงสุดต่อครั้ง
const PER_MIN = 12;      // ข้อความสูงสุดต่อคนต่อนาที
const TIMEOUT = 20000;   // รอ Gemini ไม่เกิน 20 วินาทีต่อครั้ง
const hits = new Map();

function headers(origin) {
  const h = { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" };
  if (origin) {
    h["Access-Control-Allow-Origin"] = origin;
    h["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS";
    h["Access-Control-Allow-Headers"] = "Content-Type, X-Owner-Key";
    h["Vary"] = "Origin";
  }
  return h;
}
const json = (obj, status, origin) => new Response(JSON.stringify(obj), { status: status || 200, headers: headers(origin) });

function tooMany(ip, max) {
  const now = Date.now();
  const list = (hits.get(ip) || []).filter(t => now - t < 60000);
  list.push(now);
  hits.set(ip, list);
  if (hits.size > 5000) hits.clear();
  return list.length > (max || PER_MIN);
}

async function askGemini(key, prompt, model, think) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), TIMEOUT);
  try {
    const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
      method: "POST",
      signal: ctl.signal,
      headers: { "Content-Type": "application/json", "x-goog-api-key": key },
      body: JSON.stringify({
        contents: [{ role: "user", parts: [{ text: prompt }] }],
        generationConfig: Object.assign({ temperature: 0.4, maxOutputTokens: 1024 }, think ? { thinkingConfig: think } : {}),
      }),
    });
    if (!r.ok) { let msg = ""; try { msg = ((await r.json()).error || {}).message || ""; } catch (e) {} return { status: r.status, msg: String(msg).slice(0, 160) }; }
    const d = await r.json();
    const parts = (((d.candidates || [])[0] || {}).content || {}).parts || [];
    return { status: 200, text: parts.map(p => p.text || "").join("").trim() };
  } catch (e) {
    return { status: e && e.name === "AbortError" ? 504 : 502, msg: String(e && e.message || "").slice(0, 160) };
  } finally {
    clearTimeout(timer);
  }
}

// ---------- ที่เก็บแชท (D1) ----------
let dbReady = false;
async function dbInit(env) {
  if (dbReady) return;
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS docs (path TEXT PRIMARY KEY, data TEXT NOT NULL, at INTEGER NOT NULL)").run();
  dbReady = true;
}
function sameKey(a, b) {
  a = String(a || ""); b = String(b || "");
  if (!a || !b || a.length !== b.length) return false;
  let x = 0; for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return x === 0;
}
function cleanChat(d) {
  d = d && typeof d === "object" ? d : {};
  const msgs = (Array.isArray(d.msgs) ? d.msgs : []).slice(-200).map(m => {
    const o = { id: String(m.id || "").slice(0, 40), r: ["u", "a", "d"].includes(m.r) ? m.r : "u", t: String(m.t || "").slice(0, 4000), at: +m.at || Date.now() };
    if (m.img && String(m.img).length < 150000) o.img = String(m.img);
    return o;
  });
  return Object.assign({}, d, { msgs });
}
async function handleDb(req, env, origin) {
  if (!env.DB) return json({ error: "nostore" }, 503, origin);
  await dbInit(env);
  let b = {};
  try { b = await req.json(); } catch (e) {}
  const owner = !!env.OWNER_KEY && sameKey(req.headers.get("X-Owner-Key"), env.OWNER_KEY);
  const op = String(b.op || ""), path = String(b.path || "");
  if (op === "check") return json({ owner }, 200, origin);
  if (op === "list") {
    if (!owner) return json({ error: "owner" }, 403, origin);
    if (path !== "chats") return json({ error: "path" }, 400, origin);
    const r = await env.DB.prepare("SELECT path, data FROM docs WHERE path LIKE 'chats/%' ORDER BY at DESC LIMIT 300").all();
    return json({ docs: (r.results || []).map(x => ({ id: x.path.slice(6), data: JSON.parse(x.data) })) }, 200, origin);
  }
  if (!/^chats\/[A-Za-z0-9_-]{8,64}$/.test(path)) return json({ error: "path" }, 400, origin);
  if (op === "get") {
    const r = await env.DB.prepare("SELECT data FROM docs WHERE path = ?").bind(path).first();
    return json(r ? { exists: true, data: JSON.parse(r.data) } : { exists: false }, 200, origin);
  }
  if (op === "set") {
    const had = await env.DB.prepare("SELECT 1 FROM docs WHERE path = ?").bind(path).first();
    if (!had) { const c = await env.DB.prepare("SELECT COUNT(*) AS n FROM docs").first(); if (c && c.n >= 5000) return json({ error: "full" }, 507, origin); }
    const text = JSON.stringify(cleanChat(b.data));
    if (text.length > 900000) return json({ error: "big" }, 413, origin);
    await env.DB.prepare("INSERT OR REPLACE INTO docs (path, data, at) VALUES (?, ?, ?)").bind(path, text, Date.now()).run();
    return json({ ok: true }, 200, origin);
  }
  return json({ error: "op" }, 400, origin);
}

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const allowed = ALLOW.includes(origin);

    // เปิดลิงก์ตรงๆ เพื่อเช็กว่าเซิร์ฟเวอร์พร้อมไหม (ไม่บอกรหัส บอกแค่ว่าใส่รหัสแล้วหรือยัง)
    if (req.method === "GET") {
      const u = new URL(req.url);
      if (u.searchParams.get("test") === "1" && env.GEMINI_KEY && !tooMany("test")) {
        const out = [];
        const list = await listModels(env.GEMINI_KEY);
        outer: for (const m of list.slice(0, 4)) for (const t of THINK) {
          const t0 = Date.now(); const r = await askGemini(env.GEMINI_KEY, "ตอบคำเดียว: สวัสดี", m, t);
          out.push({ model: m, think: t, status: r.status, ms: Date.now() - t0, ok: !!r.text, msg: r.msg || "" });
          if (r.text) break outer;
        }
        return json({ ok: true, models: list, test: out }, 200);
      }
      return json({ ok: true, name: "kcs-ai", v: 4, key: !!env.GEMINI_KEY, store: !!env.DB, owner: !!env.OWNER_KEY, using: good }, 200, allowed ? origin : "");
    }

    if (!allowed) return json({ error: "origin" }, 403);
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: headers(origin) });
    if (req.method !== "POST") return json({ error: "method" }, 405, origin);
    if (new URL(req.url).pathname === "/db") {
      if (tooMany("db:" + (req.headers.get("CF-Connecting-IP") || "?"), 40)) return json({ error: "busy" }, 429, origin);
      try { return await handleDb(req, env, origin); } catch (e) { return json({ error: "db", msg: String(e && e.message || "").slice(0, 120) }, 500, origin); }
    }
    if (!env.GEMINI_KEY) return json({ error: "nokey" }, 500, origin);
    if (tooMany(req.headers.get("CF-Connecting-IP") || "?")) return json({ error: "busy" }, 429, origin);

    let prompt = "";
    try { prompt = String((await req.json()).prompt || ""); } catch (e) {}
    if (!prompt.trim() || prompt.length > MAX_LEN) return json({ error: "bad" }, 400, origin);

    const tries = [];
    if (good) tries.push(good);
    const list = env.GEMINI_MODEL ? [env.GEMINI_MODEL] : await listModels(env.GEMINI_KEY);
    for (const m of list.slice(0, 4)) for (const t of THINK) tries.push({ m, t });
    let last = 0, n = 0, bad = new Set();
    const t0 = Date.now();
    for (const x of tries) {
      if (++n > 10 || Date.now() - t0 > 40000) break;
      if (bad.has(x.m)) continue;
      const r = await askGemini(env.GEMINI_KEY, prompt, x.m, x.t);
      if (r.status === 200 && r.text) { good = x; return json({ text: r.text, model: x.m }, 200, origin); }
      last = r.status;
      if (good === x) good = null;
      if (r.status === 404 || r.status === 503 || r.status === 504) bad.add(x.m); // รุ่นนี้ไม่มี/คนใช้เยอะ ข้ามไปรุ่นอื่น
      if (r.status === 429 || r.status === 401 || r.status === 403) break; // โควตาหมดหรือรหัสผิด ลองต่อไม่ช่วย
    }
    return json({ error: "ai", status: last }, last === 429 ? 429 : 502, origin);
  },
};
