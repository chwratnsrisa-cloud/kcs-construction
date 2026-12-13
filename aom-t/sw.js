/* Aom-T: works offline. Pages: network first (new versions show up), cache as fallback. Fonts: cache first.
   Ladder alerts: the app keeps its waiting steps in the "aomt-lad" cache; a push from the stock data job,
   or a periodic check while the app is closed, pops a notification when a price reaches a step. */
const C="aomt-v4", LC="aomt-lad", SXB="https://raw.githubusercontent.com/aom-t/aom-t.github.io/data/";
self.addEventListener("install",e=>{ e.waitUntil(caches.open(C).then(c=>c.addAll(["./","./manifest.webmanifest","./icon-192.png","./icon-512.png"])).then(()=>self.skipWaiting())); });
self.addEventListener("activate",e=>{ e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x!==LC).map(x=>caches.delete(x)))).then(()=>self.clients.claim())); });
self.addEventListener("fetch",e=>{
  const r=e.request, u=new URL(r.url); if(r.method!=="GET") return;
  if(u.origin===location.origin){
    if(u.pathname.endsWith("/__lad")) return;
    /* pages always ask the server for the newest copy (no stale browser cache), then keep it for offline */
    const net=r.mode==="navigate"?fetch(r.url,{cache:"no-cache",credentials:"same-origin"}):fetch(r);
    e.respondWith(net.then(res=>{ if(res.ok){ const cp=res.clone(); caches.open(C).then(c=>c.put(r,cp)); } return res; })
      .catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match("./"))));
  } else if(/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)){
    e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{ const cp=res.clone(); caches.open(C).then(c=>c.put(r,cp)); return res; })));
  }
});

/* ---------- notifications ---------- */
const NO={icon:"icon-192.png",badge:"icon-192.png",vibrate:[200,100,200,100,300],renotify:true,lang:"th"};
const hb=k=>{ let h=5381; for(let i=0;i<k.length;i++) h=(Math.imul(h,33)+k.charCodeAt(i))>>>0; return h; };
const px=v=>(+v).toLocaleString("th-TH",{minimumFractionDigits:2,maximumFractionDigits:+v<1?4:2});
async function ladGet(){ try{ const c=await caches.open(LC), r=await c.match("./__lad"); return r?await r.json():null; }catch(e){ return null; } }
async function ladPut(D){ try{ const c=await caches.open(LC); await c.put("./__lad",new Response(JSON.stringify(D),{headers:{"content-type":"application/json"}})); }catch(e){} }
/* the deepest step the price has reached ("i@steps"), or "" */
function ladHit(x,p){ let k=-1; (x.lv||[]).forEach(z=>{ if(Array.isArray(z)&&z[0]>0&&p<=z[1]*1.002&&z[0]>k) k=z[0]; }); return k>0?k:0; }
async function ladCheck(){
  const D=await ladGet(); if(!D||!D.on||!Array.isArray(D.it)||!D.it.length) return;
  try{ if(self.Notification&&self.Notification.permission!=="granted") return; }catch(e){}
  const Q={}, B=[...new Set(D.it.filter(x=>!String(x.s).startsWith("#")).map(x=>hb(String(x.s))%32))];
  await Promise.all(B.map(async b=>{ try{ const r=await fetch(SXB+"q/"+String(b).padStart(2,"0")+".json",{cache:"no-cache"}); if(r.ok){ const d=await r.json(); if(d&&d.q) Object.assign(Q,d.q); } }catch(e){} }));
  if(!D.al||typeof D.al!=="object") D.al={}; let ch=false;
  for(const x of D.it){
    const q=Q[x.s], p=q&&+q[0]; if(!(p>0)) continue;
    const k=ladHit(x,p); if(!k) continue; const key=k+"@"+x.k;
    if((D.al[x.s]||x.al)===key) continue;
    D.al[x.s]=key; ch=true; const st=(x.lv.find(z=>z[0]===k)||[0,0])[1];
    await self.registration.showNotification("🥄 "+x.d+" ลงมาถึงไม้ที่ "+(k+1)+" แล้ว",Object.assign({},NO,{tag:"lad-"+x.s,
      body:"ราคา "+px(p)+" "+x.u+" (ไม้ที่ "+(k+1)+" ตั้งไว้ "+px(st)+") อ่านข่าวกับงบก่อนตัดสินใจ ซื้อแล้วกด ✓ ในแอป",data:{s:x.s}}));
  }
  if(ch) await ladPut(D);
}
self.addEventListener("periodicsync",e=>{ if(e.tag==="aomt-lad") e.waitUntil(ladCheck()); });
/* a push from the stock data job: {t,b,s,key} */
self.addEventListener("push",e=>{
  let d={}; try{ d=e.data?e.data.json():{}; }catch(x){ d={b:e.data?e.data.text():""}; }
  e.waitUntil((async()=>{
    if(d.s&&d.key){ const D=await ladGet(); if(D){ if(!D.al||typeof D.al!=="object") D.al={};
      if(D.al[d.s]===d.key||(Array.isArray(D.it)&&D.it.some(x=>x&&x.s===d.s&&x.al===d.key))) return; D.al[d.s]=d.key; await ladPut(D); } }
    await self.registration.showNotification(String(d.t||"Aom-T").slice(0,120),Object.assign({},NO,{body:String(d.b||"").slice(0,300),tag:d.s?"lad-"+d.s:d.go==="dev"?"aomt-dev":"aomt",data:{s:d.s||"",go:d.go==="dev"?"dev":""}}));
  })());
});
/* tapped: bring the app forward on that stock */
self.addEventListener("notificationclick",e=>{
  e.notification.close(); const s=(e.notification.data&&e.notification.data.s)||"", dv=(e.notification.data&&e.notification.data.go)==="dev";
  e.waitUntil((async()=>{
    const L=await self.clients.matchAll({type:"window",includeUncontrolled:true});
    for(const c of L){ if(new URL(c.url).origin===location.origin&&"focus" in c){ try{ await c.focus(); }catch(x){} if(dv) c.postMessage({t:"dev"}); else if(s) c.postMessage({t:"stk",s}); return; } }
    await self.clients.openWindow("./"+(dv?"#dev":s?"?stk="+encodeURIComponent(s):""));
  })());
});
