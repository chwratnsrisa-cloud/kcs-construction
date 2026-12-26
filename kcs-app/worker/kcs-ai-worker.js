// K.C.S AI ตัวกลาง (Cloudflare Worker): รับข้อความจากแอพบน GitHub แล้วส่งให้ Gemini ตอบ
// รหัส Gemini เก็บใน Secret ชื่อ GEMINI_KEY ของ Cloudflare เท่านั้น ห้ามใส่ในไฟล์นี้
const ALLOW = ["https://chwratnsrisa-cloud.github.io"];
const MAX_LEN = 40000, PER_MIN = 12, hits = new Map();
const cors = o => ({ "Access-Control-Allow-Origin": o, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Content-Type": "application/json; charset=utf-8" });
export default {
  async fetch(req, env) {
    const o = req.headers.get("Origin") || "";
    if (!ALLOW.includes(o)) return new Response('{"error":"origin"}', { status: 403 });
    if (req.method === "OPTIONS") return new Response(null, { headers: cors(o) });
    if (req.method !== "POST") return new Response('{"error":"method"}', { status: 405, headers: cors(o) });
    const ip = req.headers.get("CF-Connecting-IP") || "?", now = Date.now();
    const list = (hits.get(ip) || []).filter(t => now - t < 60000); list.push(now); hits.set(ip, list);
    if (list.length > PER_MIN) return new Response('{"error":"busy"}', { status: 429, headers: cors(o) });
    let prompt = "";
    try { prompt = String((await req.json()).prompt || ""); } catch (e) {}
    if (!prompt || prompt.length > MAX_LEN) return new Response('{"error":"bad"}', { status: 400, headers: cors(o) });
    const model = env.GEMINI_MODEL || "gemini-flash-latest";
    const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-goog-api-key": env.GEMINI_KEY },
      body: JSON.stringify({ contents: [{ role: "user", parts: [{ text: prompt }] }], generationConfig: { temperature: 0.4, maxOutputTokens: 800 } })
    });
    if (!r.ok) return new Response(JSON.stringify({ error: "ai", status: r.status }), { status: 502, headers: cors(o) });
    const d = await r.json();
    const text = (((d.candidates || [])[0] || {}).content || {}).parts?.map(p => p.text || "").join("") || "";
    return new Response(JSON.stringify({ text }), { headers: cors(o) });
  }
};
