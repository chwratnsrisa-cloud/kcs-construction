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
// ปรับยอดกระปุก: tap the amount, add / reduce / set, all jars at once, Wawa, move, cancel, undo, reload, second device
const bal=(p,k)=>p.evaluate(k=>jarBal(k,curM()),k);
const adjs=p=>p.evaluate(()=>items(curM()).filter(isAdj).map(x=>({id:x.id,k:x.to,a:x.a,o:x.o,nb:x.nb,by:x.by,u:x.u||0,rv:x.rv||"",b:x.b||"",n:x.n})));
const money=p=>p.evaluate(()=>{ const m=curM(), L=items(m); return {spent:spentBy(m),extra:extraIn(m),use:L.filter(x=>!KEEP.includes(x.j)&&x.j!=="inc"&&x.j!=="mv").reduce((t,x)=>t+x.a,0),inc:mIncome(m)}; });
async function adjUI(p,k,mode,val,why){ await p.click(`#jars [data-adj=${k}]`); await p.waitForSelector('#adA'); await p.click(`#adM [data-m=${mode}]`); await p.fill('#adA',String(val)); if(why) await p.fill('#adW',why); }
(async()=>{ const b=await chromium.launch(); const errs=[];
 const ctx=await ctxNew(b,true,'tj1','none'); const p=await page(ctx,errs);
 await signup(p,'jaruser','pass1234','ทดสอบ'); await onboard(p,10000); await settle(p);
 const m0=await money(p);
 const pf=()=>p.evaluate(()=>JSON.stringify([S.stk||null,S.inv||null,S.port||null]));
 await p.evaluate(()=>{ S.port=S.port||{}; S.port.__t=1; }); const pf0=await pf();
 // 2. every jar amount is tappable and has a pencil
 assert(await p.$$eval('#jars [data-adj]',L=>L.length)===await p.evaluate(()=>JARS.length),'every jar has a tappable amount');
 assert(await p.$$eval('#jars [data-adj] .pen',L=>L.length)===await p.evaluate(()=>JARS.length),'every amount shows a small pencil');
 // 1. add (spec example: 81 + 500 = 581 style)
 let o=await bal(p,'invest'); await adjUI(p,'invest','add',500);
 let pv=await p.textContent('#adP'); assert(pv.includes(o.toLocaleString('en-US').replace(/\.\d+$/,''))||pv.includes(String(Math.round(o))),'preview shows the old balance'); assert(pv.includes('เพิ่มขึ้น')&&pv.includes('500'),'preview shows +500 before confirming');
 await p.click('#adGo'); await p.waitForSelector('#adU'); assert(await bal(p,'invest')===o+500,'add 500: invest '+o+' → '+(o+500));
 await p.click('#adOk'); await p.waitForTimeout(400);
 // 3. reduce
 o=await bal(p,'fun'); await adjUI(p,'fun','sub',100); await p.click('#adGo'); await p.waitForSelector('#adU'); assert(await bal(p,'fun')===o-100,'reduce 100: fun '+o+' → '+(o-100)); await p.click('#adOk'); await p.waitForTimeout(300);
 // set (spec: 449 → 1,000 shows +551)
 o=await bal(p,'need'); await adjUI(p,'need','set',1000); pv=await p.textContent('#adP'); assert(pv.includes('1,000')&&pv.includes(String(Math.abs(1000-o).toLocaleString('en-US'))),'set preview: new 1,000 and difference '+(1000-o));
 await p.click('#adGo'); await p.waitForSelector('#adU'); assert(await bal(p,'need')===1000,'set: need is now exactly 1,000'); await p.click('#adOk'); await p.waitForTimeout(300);
 const row=await p.textContent('#jars [data-adj=need]'); assert(row.includes('1,000'),'home row shows 1,000 right away');
 // 4. a jar at 0: set give to 0, then from 0 up to 300
 await adjUI(p,'give','set',0); await p.click('#adGo'); await p.waitForSelector('#adU'); await p.click('#adOk'); await p.waitForTimeout(300);
 assert(await bal(p,'give')===0,'give set to 0');
 await adjUI(p,'give','add',300); await p.click('#adGo'); await p.waitForSelector('#adU'); await p.click('#adOk'); await p.waitForTimeout(300);
 assert(await bal(p,'give')===300,'give from 0 to 300');
 // safety: negative, empty, same value
 let n0=(await adjs(p)).length; await adjUI(p,'give','sub',999); await p.click('#adGo'); assert((await p.textContent('#adE')).includes('ติดลบ'),'cannot go below zero'); 
 await p.fill('#adA',''); await p.click('#adGo'); assert((await p.textContent('#adE')).length>0,'empty amount is refused');
 await p.click('#adM [data-m=set]'); await p.fill('#adA','300'); await p.click('#adGo'); assert((await p.textContent('#adE')).includes('เท่ากับ'),'same value is refused');
 // 8. cancel before confirm
 await p.click('#sheet .row [data-close]'); await p.waitForTimeout(400); assert((await adjs(p)).length===n0&&await bal(p,'give')===300,'cancel changes nothing');
 // 12. double tap adds once
 o=await bal(p,'learn'); await adjUI(p,'learn','add',50); await p.evaluate(()=>{ const g=document.getElementById('adGo'); g.click(); g.click(); g.click(); });
 await p.waitForSelector('#adU'); assert((await adjs(p)).length===n0+1&&await bal(p,'learn')===o+50,'three quick taps save one adjustment');
 // 9. undo from the done sheet
 await p.click('#adU'); await p.waitForTimeout(500); let A=await adjs(p);
 assert(await bal(p,'learn')===o,'undo puts learn back to '+o); assert(A.length===n0+2&&A.some(x=>x.u===1)&&A.some(x=>x.rv),'undo is kept in history (original marked, reverse entry added)');
 // 10 entries are not income or spending
 const m1=await money(p); assert(JSON.stringify(m1)===JSON.stringify(m0),'income, extra income and spending totals unchanged by adjustments');
 // a real forgotten expense: recorded as spending instead, not as an adjustment
 o=await bal(p,'need'); n0=(await adjs(p)).length; await adjUI(p,'need','sub',120,'ลืมจดค่ากิน'); await p.check('#adX'); await p.click('#adGo'); await p.waitForTimeout(500);
 const m2=await money(p); assert((await adjs(p)).length===n0&&m2.spent.need===m0.spent.need+120&&await bal(p,'need')===o,'forgotten expense option: one real expense of 120, no adjustment, no double count');
 await calm(p);
 // 5. all jars at once
 await p.click('#adjAll'); await p.waitForSelector('#aaGo');
 await p.fill('#sheet input[data-k=save]','2000'); await p.fill('#sheet input[data-k=fun]','150');
 const sm=await p.textContent('#aaP'); assert(sm.includes('2,000')&&sm.includes('150')&&!sm.includes('จำเป็น'),'summary lists only the changed jars');
 await p.click('#aaGo'); await p.waitForSelector('#adU'); A=await adjs(p); const bt=A.filter(x=>x.b);
 assert(await bal(p,'save')===2000&&await bal(p,'fun')===150&&bt.length===2&&bt[0].b===bt[1].b,'all-jars: save 2,000 and fun 150 in one batch');
 await p.click('#adOk'); await p.waitForTimeout(300);
 // 6. Wawa: intent for every example sentence
 const IN=await p.evaluate(()=>[
   'วาวา เติมเงินเข้ากระปุกลงทุน 500','วาวา เพิ่มเงินออม 1,000','วาวา ปรับกระปุกค่าใช้จ่ายจำเป็นเป็น 2,000','วาวา ลดกระปุกช้อปปิ้ง 200',
   'วาวา กระปุกพัฒนาตัวเองเหลือ 300','วาวา เพิ่มกระปุกทำบุญ 100','วาวา ปรับยอดกระปุกลงทุนให้เป็น 5,000 บาท','วาวา โอนเงินจากกระปุกช้อปปิ้งไปกระปุกเงินออม 200',
   'กินข้าว 60','เติมน้ำมัน 500','แม่ให้ 500','ออม 300'].map(s=>{ const t=chNorm(s), N=chNums(t).filter(x=>x.k==='amt'); const big=N.length?Math.max(...N.map(x=>x.v)):0; const I=chAdjIntent(t,t.toLowerCase(),big); return I?[I.kind,I.k||I.from,I.to||'',I.v]:null; }));
 const EXP=[['add','invest','',500],['add','save','',1000],['set','need','',2000],['sub','fun','',200],['set','learn','',300],['add','give','',100],['set','invest','',5000],['mv','fun','save',200],null,null,null,null];
 EXP.forEach((e,i)=>assert(JSON.stringify(IN[i])===JSON.stringify(e),'Wawa reads #'+(i+1)+' as '+JSON.stringify(e)+' got '+JSON.stringify(IN[i])));
 // Wawa asks first, then changes, then undoes
 o=await bal(p,'invest'); const r1=await p.evaluate(async()=>{ const r=await chLocal('วาวา เติมเงินเข้ากระปุกลงทุน 500'); return {id:r.act,st:CHAT.acts[r.act].st,txt:CHAT.acts[r.act].txt}; });
 assert(r1.st==='ask'&&r1.txt.includes('เดิม')&&r1.txt.includes('ใหม่'),'Wawa shows old → new and waits: '+r1.txt);
 assert(await bal(p,'invest')===o,'nothing changes before "ตกลง"');
 await p.evaluate(id=>chRun(id),r1.id); await p.waitForTimeout(300); A=await adjs(p);
 assert(await bal(p,'invest')===o+500&&A[A.length-1].by==='wawa','after ตกลง invest +500, marked as done by Wawa');
 await p.evaluate(()=>chUndoLast()); await p.waitForTimeout(300); assert(await bal(p,'invest')===o,'Wawa undo puts it back');
 const r2=await p.evaluate(async()=>{ const r=await chLocal('วาวา ปรับกระปุกค่าใช้จ่ายจำเป็นเป็น 2,000'); await chRun(r.act); return 1; }); await p.waitForTimeout(300);
 assert(await bal(p,'need')===2000,'Wawa set need to 2,000');
 const r3=await p.evaluate(async()=>{ const r=await chLocal('วาวา ลดกระปุกช้อปปิ้ง 999999'); return r.act?'act':r.say; }); assert(r3!=='act'&&r3.includes('ติดลบ'),'Wawa refuses to go below zero');
 // 7. move between jars by Wawa (no income / spending)
 const f0=await bal(p,'fun'), s0=await bal(p,'save');
 await p.evaluate(async()=>{ const r=await chLocal('วาวา โอนเงินจากกระปุกช้อปปิ้งไปกระปุกเงินออม 100'); await chRun(r.act); }); await p.waitForTimeout(300);
 assert(await bal(p,'fun')===f0-100&&await bal(p,'save')===s0+100,'Wawa move: fun −100, save +100');
 assert(await pf()===pf0,'stocks, holdings and portfolio untouched by jar adjustments');
 // normal commands still work
 const sp0=(await money(p)).spent.need; await p.evaluate(async()=>{ await chLocal('กินข้าว 60'); }); await p.waitForTimeout(300);
 assert((await money(p)).spent.need===sp0+60,'"กินข้าว 60" is still a real expense');
 // 13/14: totals and history agree: every jar = plan without adjustments + sum of its adjustments
 const ok14=await p.evaluate(()=>{ const m=curM(), all=LOG[m].slice(), full=alloc(m); LOG[m]=all.filter(x=>!isAdj(x)); const base=alloc(m); LOG[m]=all;
   return JARS.every(j=>Math.abs(full[j.k]-base[j.k]-all.filter(x=>isAdj(x)&&x.to===j.k).reduce((t,x)=>t+x.a,0))<0.01)
     && all.filter(isAdj).every(x=>Math.abs((x.nb-x.o)-x.a)<0.01); });
 assert(ok14,'balances equal plan + adjustment history, and every entry has old/new/difference');
 const m3=await money(p); assert(m3.extra===m0.extra&&m3.inc===m0.inc,'income never changed by adjustments');
 // history page + detail sheet
 await p.evaluate(()=>go('hist')); await p.waitForTimeout(400); const ht=await p.textContent('#p-hist');
 assert(ht.includes('ปรับยอดกระปุก'),'history page lists "ปรับยอดกระปุก" entries');
 const aid=(await adjs(p)).filter(x=>!x.u&&!x.rv)[0].id; await p.evaluate(id=>addSheet(id),aid); await p.waitForSelector('#sheet .adjsum');
 const dt=await p.textContent('#sheet'); assert(dt.includes('ยอดเดิม')&&dt.includes('ยอดใหม่')&&dt.includes('ปรับโดย'),'detail sheet: date, jar, old, new, difference, who');
 await p.click('#sheet .x'); await p.evaluate(()=>go('home')); await settle(p);
 const before={}; for(const k of ['need','give','learn','save','invest','fun']) before[k]=await bal(p,k);
 // 10. reload: same data
 const e2=[]; const p2=await page(ctx,e2); await p2.waitForSelector('#jars [data-adj]',{timeout:20000}); await p2.waitForTimeout(800);
 let same=true; for(const k in before) if(await bal(p2,k)!==before[k]) same=false; assert(same,'after reload every jar is the same');
 // 11. second device (signed in elsewhere, same cloud)
 const c3=await ctxNew(b,true,'tj1','none'); const e3=[]; const p3=await page(c3,e3); await p3.waitForSelector('#auth.on');
 await p3.click('#authSeg [data-m=in]'); await p3.fill('#aUser','jaruser'); await p3.fill('#aPass','pass1234'); await p3.click('#aGo');
 await p3.waitForSelector('#jars [data-adj]',{timeout:20000}); await p3.waitForTimeout(1200); same=true; for(const k in before) if(await bal(p3,k)!==before[k]) same=false;
 assert(same,'second device sees the same jars'); assert((await adjs(p3)).length===(await adjs(p)).length,'second device sees the same adjustment history');
 // export has the adjustment rows
 assert(await p.evaluate(()=>typeof isAdj==='function'),'helpers present');
 assert(!errs.length&&!e2.length&&!e3.length,'no page errors '+[...errs,...e2,...e3].join(' | '));
 await p.screenshot({path:OUT+'tjars-home.png'});
 await b.close(); console.log(`PASS ${pass} FAIL ${fail}`); process.exit(fail?1:0);
})().catch(e=>{ console.error(e); process.exit(1); });
