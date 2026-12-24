const {chromium}=require('playwright'); const SYM=process.env.SYM;
const URL='https://aom-t.github.io/';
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
  const ctx=await b.newContext({viewport:{width:400,height:860},deviceScaleFactor:3});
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
async function learn(p){ await p.click('[data-tab=learn]'); await p.waitForSelector('#lLife #lpGoB'); }
async function startLife(p,age,ai){
  await learn(p); await p.click('#lLife #lpGoB'); await p.waitForSelector('#lpMake');
  await p.fill('#lpA',String(age)); if(ai!==undefined&&await p.$('#lpAi')){ if((await p.isChecked('#lpAi'))!==ai) await p.click('#lpAi'); }
  await p.click('#lpMake'); await p.waitForSelector('#lpGo'); }
async function past(p){ /* birthday reports come between events */
  for(let i=0;i<3;i++){ await p.waitForSelector('#lpCh [data-i]:not([disabled]), #lpBd, #lpHeir',{timeout:20000}); if(await p.$('#lpBd')){ await p.click('#lpBd'); await p.waitForTimeout(80); } else return; } }
async function playTurn(p,pickI){
  await past(p);
  if(await p.$('#lpHeir')) return 'สรุป';
  const n=await p.$$eval('#lpCh [data-i]',b=>b.length); await p.click(`#lpCh [data-i="${pickI==null?Math.floor(Math.random()*n):Math.min(pickI,n-1)}"]`); await p.click('#lpCfY');
  await p.waitForSelector('#lpN:not([hidden])'); const t=await p.textContent('#lpN'); await p.click('#lpN'); return t; }
(async()=>{ const b=await chromium.launch(); const ctx=await ctxNew(b,true,'v88'); const errs=[];
  const p=await page(ctx,errs); await signup(p,'wa'+Date.now()%100000,'12345678','ต้นกล้า'); await onboard(p,30000);
  const D=OUT+'kv2/cap/APP_';
  await p.evaluate(()=>{ S.guideOff=1; saveState(); changed(); }); await p.waitForTimeout(1500);
  await p.screenshot({path:D+'home.png'});
  await p.click('#fab'); await p.waitForTimeout(1200); await p.screenshot({path:D+'add.png'});
  await p.keyboard.press('Escape'); await p.waitForTimeout(600);
  try{ await p.click('#modal.on [data-close]',{timeout:2000}); }catch(e){}
  await p.waitForTimeout(600);
  await p.click('[data-tab=stk]'); await p.waitForTimeout(3500); await p.screenshot({path:D+'stk.png'});
  await p.click('[data-tab=learn]'); await p.waitForTimeout(2500); await p.screenshot({path:D+'learn.png'});
  await p.click('[data-tab=news]'); await p.waitForTimeout(3500); await p.screenshot({path:D+'news.png'});
  console.log('errs',errs.slice(0,3)); await b.close(); })();
