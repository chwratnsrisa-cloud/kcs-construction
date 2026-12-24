const {chromium}=require('playwright');
const URL='file:///home/user/kcs-construction/money/index.html';
const OUT='/tmp/claude-0/s/186562664521/scratchpad/';
let pass=0,fail=0; const assert=(c,m)=>{ if(c){pass++;console.log('ok  ',m);} else {fail++;console.log('FAIL',m);} };
const DOCS={};
const CL=`window.__AI=window.__AI||'ok'; window.__AIN=0;
window.claude={use:async(n)=>{ await new Promise(r=>setTimeout(r,30));
  if(n==='user') return {can:async()=>true,id:async()=>window.__UID||'u1',me:async()=>({id:window.__UID||'u1'})};
  if(n==='sample'){ if(window.__AI==='none') return null;
    const f=async()=>{ throw {code:'nope'}; };
    f.json=async(prompt)=>{ window.__AIN++; window.__LASTP=prompt; await new Promise(r=>setTimeout(r,60));
      if(window.__AI==='deny') throw {code:'not_granted',message:'no'};
      if(window.__AI==='bad') return {title:'x'};
      if(prompt.includes('The player wrote their own choice')) return {label:'ทางของฉัน',result:'ผลจากทางที่คิดเอง <b>x</b>',wise:2,money:-100,health:1,happy:2,skill:3,relation:1,chance:null};
      const ev=i=>({title:'เรื่องใหม่ที่ '+window.__AIN+'.'+i+' <img src=x onerror=window.__XSS=1>',story:'เพื่อนชวนทำสิ่งใหม่ <b>หนา</b>',
        choices:[{label:'ลองทำ <i>ดู</i>',result:'ได้เรียนรู้',wise:2,money:-500,income_pct:3,cost_pct:0,debt:0,save:0,invest:0,health:2,happy:3,skill:4,relation:1,insurance:false,chance:null},
                 {label:'ไม่ทำ',result:'ปลอดภัย',wise:0,money:999999999,health:-99,happy:0,skill:0,relation:0,chance:{p:0.5,result:'โชคช่วย',money:100,health:0,happy:1,debt:0}}],lesson:'คิดก่อนใช้'});
      return {events:[ev(1),ev(2),ev(3)]}; };
    f.limits=async()=>({images:false}); return f; }
  if(n!=='db') return null;
  const snap=(id,v)=>({id,exists:v!=null,data:()=>v});
  return { doc:(p)=>({get:async()=>snap(p.split('/').pop(),await window.dbsrv('get',p)),set:async(v)=>{await window.dbsrv('set',p,v);},delete:async()=>{await window.dbsrv('del',p);}}),
    collection:(c)=>{const q={where:(f,o,v)=>{q.f=f;q.v=v;return q;},get:async()=>{const r=await window.dbsrv('list',c,q.f,q.v);return {docs:r.map(([id,v])=>snap(id,v))};}};return q;} };
}};`;
async function ctxNew(b,cloud,uid,ai){
  const ctx=await b.newContext({viewport:{width:400,height:860}});
  if(cloud){ await ctx.exposeFunction('dbsrv',(op,p,a,c)=>{
    if(op==='get') return DOCS[p]===undefined?null:JSON.parse(JSON.stringify(DOCS[p]));
    if(op==='set'){ DOCS[p]=JSON.parse(JSON.stringify(a)); return; }
    if(op==='del'){ delete DOCS[p]; return; }
    if(op==='list') return Object.keys(DOCS).filter(k=>k.startsWith(p+'/')&&(!a||DOCS[k][a]===c)).map(k=>[k.slice(p.length+1),DOCS[k]]);
  }); await ctx.addInitScript('window.__UID='+JSON.stringify(uid||'u1')+';window.__AI='+JSON.stringify(ai||'ok')+';'); await ctx.addInitScript(CL); }
  return ctx;
}
async function page(ctx,errs){ const p=await ctx.newPage(); p.on('pageerror',e=>errs.push(e.message)); await p.goto(URL); return p; }
async function signup(p,u,pw,name){ await p.waitForSelector('#auth.on'); await p.click('#authSeg [data-m=up]'); await p.fill('#aName',name); await p.fill('#aUser',u); await p.fill('#aPass',pw); await p.fill('#aPass2',pw); await p.click('#aGo'); }
async function calm(p){ await p.waitForTimeout(1300); for(let i=0;i<3;i++){ if(await p.$('#celeb')&&await p.isVisible('#modal.on')){ await p.click('#celeb [data-close]'); await p.waitForTimeout(500); } else break; } }
async function onboard(p,inc){ await p.waitForSelector('#oA'); await p.fill('#oA',String(inc)); await p.click('#oGo'); await p.click('#obDone'); await p.waitForSelector('#modal:not(.on)',{state:'attached'}); await calm(p); }
async function settle(p){ await p.waitForFunction(()=>document.querySelector('#syncTxt').textContent==='บันทึกแล้ว',null,{timeout:15000}); }
// วาวาแจ้งอัปเดต: new account not told, older account told once (sheet + chat + dot), not again after reload or on a 2nd device
(async()=>{ const b=await chromium.launch(); const ctx=await ctxNew(b,true,'tu1','none'); const errs=[];
 const p=await page(ctx,errs); await signup(p,'upduser','pass1234','ทดสอบ'); await onboard(p,10000); await settle(p); await calm(p);
 const V=await p.evaluate(()=>APPV);
 await p.waitForTimeout(3000);
 assert(!(await p.isVisible('#modal.on'))||!(await p.textContent('#sheet')).includes('วาวามีอัปเดต'),'brand-new account: no update popup');
 // pretend this account last saw an older version
 const prev=await p.evaluate(()=>{ const L=Object.keys(NEWS).sort((a,b)=>verNum(b)-verNum(a)); return L[2]; });
 await p.evaluate(v=>{ S.verSeen=v; saveState(); lsSet('aomt:ver',v); },prev); await settle(p);
 const e2=[]; const p2=await page(ctx,e2); await p2.waitForSelector('#jars [data-adj]',{timeout:20000});
 await p2.waitForFunction(()=>document.querySelector('#modal.on')&&/วาวามีอัปเดต/.test(document.querySelector('#sheet').textContent),null,{timeout:15000});
 const t=await p2.textContent('#sheet');
 assert(t.includes('รุ่น '+V)&&t.includes('วาวาบอกอัปเดต'),'Wawa popup shows the newest update ('+V+')');
 assert((await p2.$$('#sheet .updC')).length===2,'popup lists the updates missed since '+prev);
 assert(await p2.$('#sheet .chAv svg')!==null,'Wawa is in the popup');
 assert(await p2.evaluate(()=>document.querySelector('.chatb.updnew')!==null),'red dot on the Wawa button');
 await p2.click('#upOk'); await p2.waitForTimeout(500); await settle(p2);
 assert(await p2.evaluate(v=>S.verSeen===v,V),'seen version saved with the account');
 // chat: Wawa posts the update
 await p2.evaluate(()=>chatOpen()); await p2.waitForSelector('#chLog'); await p2.waitForTimeout(400);
 const log=await p2.textContent('#chLog');
 assert(log.includes('อัปเดตเป็นรุ่น '+V)&&log.includes('วาวาบอกอัปเดต'),'Wawa says the update in chat');
 assert(await p2.evaluate(()=>document.querySelector('.chatb.updnew')===null),'red dot gone after reading');
 // ask Wawa what's new
 await p2.fill('#chTxt','มีอะไรใหม่'); await p2.press('#chTxt','Enter'); await p2.waitForTimeout(1500);
 const log2=await p2.textContent('#chLog');
 assert((log2.match(/ตอนนี้ Aom-T รุ่น/g)||[]).length===1&&log2.includes('มีอะไรใหม่ในแอป'),'"มีอะไรใหม่" gets the latest updates from Wawa');
 await p2.fill('#chTxt','กินข้าว 60'); await p2.press('#chTxt','Enter'); await p2.waitForTimeout(1200);
 assert(await p2.evaluate(()=>items(curM()).some(x=>x.a===60&&x.j!=='mv')),'"กินข้าว 60" still saves an expense');
 await p2.click('#sheet .x'); await p2.waitForTimeout(400);
 // settings row
 await p2.evaluate(()=>go('me')); await p2.waitForTimeout(600); await p2.evaluate(()=>document.querySelector('[data-act=upd]').click()); await p2.waitForTimeout(400);
 const t3=await p2.textContent('#sheet'); assert(t3.includes('มีอะไรใหม่ในแอป')&&(await p2.$$('#sheet .updC')).length>=5,'ฉัน → มีอะไรใหม่ในแอป lists past updates');
 await p2.click('#upAsk'); await p2.waitForSelector('#chLog'); assert(true,'"ถามวาวา" opens the chat');
 await p2.click('#sheet .x'); await settle(p2);
 // reload: not told again
 const e3=[]; const p3=await page(ctx,e3); await p3.waitForSelector('#jars [data-adj]',{timeout:20000}); await p3.waitForTimeout(4500);
 assert(!(await p3.isVisible('#modal.on')),'after reload: not told again');
 // second device, fresh browser: not told again
 const c4=await ctxNew(b,true,'tu1','none'); const e4=[]; const p4=await page(c4,e4); await p4.waitForSelector('#auth.on');
 await p4.click('#authSeg [data-m=in]'); await p4.fill('#aUser','upduser'); await p4.fill('#aPass','pass1234'); await p4.click('#aGo');
 await p4.waitForSelector('#jars [data-adj]',{timeout:20000}); await p4.waitForTimeout(4500);
 assert(!(await p4.isVisible('#modal.on'))||!(await p4.textContent('#sheet')).includes('วาวามีอัปเดต'),'second device: not told again');
 assert(!errs.length&&!e2.length&&!e3.length&&!e4.length,'no page errors '+[...errs,...e2,...e3,...e4].join(' | '));
 await b.close(); console.log(`PASS ${pass} FAIL ${fail}`); process.exit(fail?1:0); })().catch(e=>{ console.error(e); process.exit(1); });
