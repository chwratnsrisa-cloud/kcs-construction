/* K.C.S อัปเดตงานก่อสร้าง — offline cache */
const C='kcsu-v1';
const SHELL=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{ e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)).catch(()=>{})); self.skipWaiting(); });
self.addEventListener('activate',e=>{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); });
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET') return;
  const u=new URL(r.url); if(u.origin!==location.origin) return;
  // รูปใน media/ ไม่เคยเปลี่ยนชื่อ → ใช้แคชก่อน (วิดีโอปล่อยผ่าน เพราะเล่นแบบ Range)
  if(u.pathname.includes('/media/')){
    if(!/\.(jpe?g|png|webp)$/i.test(u.pathname)||r.headers.has('range')) return;
    e.respondWith(caches.open(C).then(c=>c.match(r).then(hit=>hit||fetch(r).then(res=>{ if(res.status===200) c.put(r,res.clone()); return res; }))));
    return;
  }
  // หน้าเว็บ + data.json → เอาของใหม่จากเน็ตก่อน ถ้าออฟไลน์ค่อยใช้แคช
  const key=u.origin+u.pathname;
  e.respondWith(fetch(r).then(res=>{ if(res.status===200){ const cl=res.clone(); caches.open(C).then(c=>c.put(key,cl)); } return res; })
    .catch(()=>caches.match(key).then(h=>h||caches.match('index.html'))));
});
