// K.C.S AI ตัวกลาง (Cloudflare Worker) — วางทับโค้ดเดิมทั้งหมดได้เลย ไม่ต้องแก้อะไรในไฟล์นี้
// รับข้อความจากแอพ K.C.S บน GitHub แล้วส่งให้ Gemini ตอบ
// รหัส Gemini เก็บใน Secret ชื่อ GEMINI_KEY ของ Cloudflare เท่านั้น ห้ามใส่ในไฟล์นี้

const ALLOW = [
  "https://chwratnsrisa-cloud.github.io",
];
const MODELS = ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.0-flash", "gemini-2.5-flash-lite"]; // ลองตามลำดับ ถ้าตัวแรกใช้ไม่ได้
const THINK = [{ thinkingBudget: 0 }, { thinkingLevel: "low" }, null]; // ปิดการคิดนานเพื่อให้ตอบเร็ว
let good = null; // จำรุ่นที่ใช้ได้ไว้
const MAX_LEN = 40000;   // ความยาวข้อความสูงสุดต่อครั้ง
const PER_MIN = 12;      // ข้อความสูงสุดต่อคนต่อนาที
const TIMEOUT = 20000;   // รอ Gemini ไม่เกิน 20 วินาทีต่อครั้ง
const hits = new Map();

function headers(origin) {
  const h = { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" };
  if (origin) {
    h["Access-Control-Allow-Origin"] = origin;
    h["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS";
    h["Access-Control-Allow-Headers"] = "Content-Type";
    h["Vary"] = "Origin";
  }
  return h;
}
const json = (obj, status, origin) => new Response(JSON.stringify(obj), { status: status || 200, headers: headers(origin) });

function tooMany(ip) {
  const now = Date.now();
  const list = (hits.get(ip) || []).filter(t => now - t < 60000);
  list.push(now);
  hits.set(ip, list);
  if (hits.size > 5000) hits.clear();
  return list.length > PER_MIN;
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

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const allowed = ALLOW.includes(origin);

    // เปิดลิงก์ตรงๆ เพื่อเช็กว่าเซิร์ฟเวอร์พร้อมไหม (ไม่บอกรหัส บอกแค่ว่าใส่รหัสแล้วหรือยัง)
    if (req.method === "GET") {
      const u = new URL(req.url);
      if (u.searchParams.get("test") === "1" && env.GEMINI_KEY && !tooMany("test")) {
        const out = [];
        outer: for (const m of MODELS) for (const t of THINK) {
          const t0 = Date.now(); const r = await askGemini(env.GEMINI_KEY, "ตอบคำเดียว: สวัสดี", m, t);
          out.push({ model: m, think: t, status: r.status, ms: Date.now() - t0, ok: !!r.text, msg: r.msg || "" });
          if (r.text) break outer;
        }
        return json({ ok: true, test: out }, 200);
      }
      return json({ ok: true, name: "kcs-ai", v: 2, key: !!env.GEMINI_KEY, using: good }, 200, allowed ? origin : "");
    }

    if (!allowed) return json({ error: "origin" }, 403);
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: headers(origin) });
    if (req.method !== "POST") return json({ error: "method" }, 405, origin);
    if (!env.GEMINI_KEY) return json({ error: "nokey" }, 500, origin);
    if (tooMany(req.headers.get("CF-Connecting-IP") || "?")) return json({ error: "busy" }, 429, origin);

    let prompt = "";
    try { prompt = String((await req.json()).prompt || ""); } catch (e) {}
    if (!prompt.trim() || prompt.length > MAX_LEN) return json({ error: "bad" }, 400, origin);

    const tries = [];
    if (good) tries.push(good);
    for (const m of (env.GEMINI_MODEL ? [env.GEMINI_MODEL] : MODELS)) for (const t of THINK) tries.push({ m, t });
    let last = 0, n = 0;
    for (const x of tries) {
      if (++n > 6) break;
      const r = await askGemini(env.GEMINI_KEY, prompt, x.m, x.t);
      if (r.status === 200 && r.text) { good = x; return json({ text: r.text, model: x.m }, 200, origin); }
      last = r.status;
      if (good === x) good = null;
      if (r.status === 429 || r.status === 401 || r.status === 403) break; // โควตาหมดหรือรหัสผิด ลองต่อไม่ช่วย
    }
    return json({ error: "ai", status: last }, last === 429 ? 429 : 502, origin);
  },
};
