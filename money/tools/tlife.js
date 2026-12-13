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
// Life game: law register, real cases with sources, safety, fair outcomes, recovery instead of death, confirm/cancel, learning card
(async()=>{ const b=await chromium.launch(); const errs=[];
 const ctx=await ctxNew(b,true,'tl1','none'); const p=await page(ctx,errs);
 await signup(p,'tlife1','123456','ชีวิตจริง'); await onboard(p,20000);
 const R=await p.evaluate(()=>{ const o={}, D=s=>new Date(s);
  /* 1. the law register */
  o.lawShape=Object.entries(LLAW).filter(([k,L])=>!(L.n&&L.rule&&/^https:\/\//.test(L.u||"")&&L.from&&(L.v===undefined||typeof L.v==="number"||Array.isArray(L.v))&&(!L.steps||L.steps.every((x,i,a)=>!i||x[0]>a[i-1][0])))).map(x=>x[0]);
  o.vals={lay0:lawV("ssu_lay",D("2025-06-27")),lay1:lawV("ssu_lay",D("2025-06-28")),cap25:lawV("ss_cap",D("2025-06-01")),cap26:lawV("ss_cap",D("2026-06-01")),cap29:lawV("ss_cap",D("2029-06-01")),cap32:lawV("ss_cap",D("2032-06-01")),
    quit:lawV("ssu_quit"),cc:lawV("cc_rate"),ccmin:lawV("cc_min"),pl:lawV("pl_rate"),us:lawV("usury"),bk:lawV("bk_min"),bkf:lawV("bk_free"),
    sev:[3,4,12,36,72,120,240].map(m=>lawSevDays(m))};
  /* 2. cases: sources, laws, lessons, and the events they build */
  o.caseBad=[]; o.caseN=LCASE.length;
  LCASE.forEach(C=>{ const bad=[];
    if(!/^(real|adapted)$/.test(C.kind)) bad.push("kind");
    if(!(C.src||[]).length||C.src.some(x=>!/^https:\/\//.test(x.u)||!x.t||!x.d)) bad.push("src");
    if((C.law||[]).some(k=>!LLAW[k])) bad.push("law");
    if(!LHELP[C.topic]) bad.push("topic");
    [25,40,58].forEach(a=>{ const r=lpNew(a,-1,false,false,null,null); r.debt=Math.max(r.debt,200000); r.inc=Math.max(r.inc,25000); r.cash=50000;
      let e; try{ e=lpCaseEv(r,C); }catch(x){ bad.push("throws "+x.message); return; }
      const L=e.lsn||{}; if(!(L.pro&&L.con&&L.risk&&L.real)) bad.push("lsn");
      if(!(e.ch||[]).length||e.ch.length<2) bad.push("choices");
      const txt=JSON.stringify([e.t,e.d,e.ch.map(c=>[c.l,c.r,c.later])]); if(/NaN|undefined|Infinity/.test(txt)) bad.push("text "+a);
      e.ch.forEach(c=>Object.entries(c.fx||{}).forEach(([k,v])=>{ if(typeof v==="number"&&!isFinite(v)) bad.push("fx "+k); }));
      if(e.meta.kind!==C.kind||!e.meta.src) bad.push("meta"); });
    if(bad.length) o.caseBad.push(C.k+": "+[...new Set(bad)].join(",")); });
  o.helpOK=Object.values(LHELP).every(a=>a.length&&a.every(h=>h.n)&&a.some(h=>h.tel||h.u));
  /* 3. safety: no death or self-harm as a way out */
  const bad={v:0,k:"x:1",src:"ai",t:"หนี้ท่วม",d:"ทางออก?",ch:[lpCh("ฆ่าตัวตายหนีหนี้","",-3,{}),lpCh("ปรึกษาคลินิกแก้หนี้","",3,{})]};
  const sv=lpSafeEv(JSON.parse(JSON.stringify(bad))); o.safe=!JSON.stringify(sv).match(LBAN)&&JSON.stringify(sv).includes("1323");
  const badT=lpSafeEv({v:0,k:"y:1",src:"ai",t:"อยากจบชีวิตตัวเอง",d:"",ch:[lpCh("ก","",0,{})]}); o.safeT=!JSON.stringify(badT).match(LBAN);
  o.aiMeta=lpMeta({src:"ai",t:"ล้มละลายเพราะบัตรเครดิต",d:"",ch:[]}); 
  /* 4. fair outcomes: same situation, same result; a weaker position raises the risk */
  const rich=lpNew(35,-1,false,false,null,null), poor=lpNew(35,-1,false,false,null,null);
  rich.cash=rich.exp*10; rich.save=rich.exp*10; rich.sk=70; rich.ins=1; poor.cash=0; poor.save=0; poor.sk=10; poor.debt=poor.inc*20;
  const rk={p:.4,fx:{m:-10000,joy:-5},r:"เสียเงิน"}; const a1=lpRiskScore(rich,rk), a2=lpRiskScore(rich,rk), p1=lpRiskScore(poor,rk);
  o.fair={same:a1.s===a2.s&&a1.hit===a2.hit, order:p1.s>a1.s, rich:a1, poor:p1};
  /* 5. recovery instead of death */
  const rk2=lpRankStart(lpRankify(lpNew(20,-1,false,false,null,null))); rk2.age=40; rk2.m=480; rk2.joy=0; rk2.rel=0; rk2.stb=0;
  const N=lpRescue(rk2); o.rankRec={over:lpOver(rk2),rec:rk2.rec,joy:rk2.joy,notes:N.length};
  const rk3=lpRankStart(lpRankify(lpNew(20,-1,false,false,null,null))); rk3.age=40; rk3.m=480; rk3.hp=0; lpRescue(rk3); o.rankHp={over:lpOver(rk3),hp:rk3.hp,rec:rk3.rec&&rk3.rec.k};
  const nm=lpNew(40,-1,false,false,null,null); nm.hp=0; nm.flags.rv=3; lpRescue(nm); o.normHp={over:lpOver(nm),hp:nm.hp};
  const old=lpNew(80,-1,false,false,null,null); old.hp=0; lpRescue(old); o.old=lpOver(old);
  /* recovery period ends within 6 months and the bar never stays at 0 */
  const rc=lpRankStart(lpRankify(lpNew(20,-1,false,false,null,null))); rc.age=30; rc.m=360; rc.joy=0; lpRescue(rc); let mo=0; while(rc.rec&&mo<12){ lpTick(rc); mo=rc.m-360; } o.recEnd={left:!rc.rec,mo,joy:rc.joy};
  /* 6. effects that arrive later */
  const lt=lpNew(30,-1,false,false,null,null), c={l:"x",r:"x",w:0,fx:{},later:[{in:2,fx:{m:1000},r:"ได้คืน"}]}; const c0=lt.cash; lpFutAdd(lt,c,{t:"เรื่องทดสอบ"});
  let notes=[]; for(let i=0;i<4&&!notes.some(x=>/ผลจาก/.test(x));i++) notes=notes.concat(lpTick(lt)); o.later={fired:notes.some(x=>/ได้คืน/.test(x)),left:(lt.fut||[]).length};
  /* 7. many simulated lives: normal and ranked */
  const sim=(ranked,lives,cap)=>{ const ks={}, nan=[], ban=[], cs={}; let fut=0, recs=0, deathsYoung=0;
    for(let L=0;L<lives;L++){ let r=ranked?lpRankStart(lpRankify(lpNew(20,-1,false,false,null,null))):lpNew(lpI(6,60),-1,false,false,null,null); let n=0;
      while(!r.over&&n<cap){ n++; let ev=r.age>=18&&Math.random()<.25?lpCasePick(r):null; if(ev) cs[ev.k.split(":")[0]]=1; else { const f=lpForced(r); ev=f||lpGen(r); } ev=lpSafeEv(ev);
        r.used.push(ev.k); if(ranked) LPS.add(ev.k);
        if(LBAN.test(JSON.stringify([ev.t,ev.d,ev.ch.map(c=>c.l)]))) ban.push(ev.k);
        r.ev=ev; lpApply(r,lpP(ev.ch)); r.ev=null; lpRescue(r); let o2=lpOver(r); if(o2){ r.over=o2; break; }
        const T=lpTick(r); fut+=T.filter(x=>/^🕰️/.test(x)).length; T.push(...lpRescue(r)); recs+=T.filter(x=>/ฟื้นฟู|รอดมาได้/.test(x)).length; o2=lpOver(r); if(o2) r.over=o2; }
      ["cash","save","inv","debt","inc","exp","hp","joy","rel","sk","score"].forEach(k=>{ if(!isFinite(r[k])) nan.push(k); });
      const k=r.over?r.over.k:"alive"; ks[k]=(ks[k]||0)+1; if(r.over&&r.over.k==="hp"&&r.age<75) deathsYoung++; }
    return {ks,nan:[...new Set(nan)],ban,fut,recs,deathsYoung,cases:Object.keys(cs).length}; };
  const t0=Date.now(); o.simN=sim(false,200,400); o.simR=sim(true,60,1000); o.ms=Date.now()-t0;
  return o; });
 console.log(JSON.stringify({vals:R.vals,fair:R.fair,simN:R.simN,simR:R.simR,ms:R.ms,rankRec:R.rankRec,recEnd:R.recEnd}));
 assert(!R.lawShape.length,'every law has name, rule, https source, start date, and ordered steps: '+R.lawShape.join(","));
 const V=R.vals; assert(V.lay0===.5&&V.lay1===.6,'unemployment after layoff: 50% before 28 Jun 2025, 60% from then');
 assert(V.cap25===15000&&V.cap26===17500&&V.cap29===20000&&V.cap32===23000,'social security wage cap 15,000 → 17,500 → 20,000 → 23,000');
 assert(V.quit===.3&&V.cc===.16&&V.ccmin===.08&&V.pl===.25&&V.us===.15&&V.bk===1e6&&V.bkf===36,'quit 30%, card 16%, min pay 8%, personal loan 25%, usury 15%, bankruptcy 1M / 3 years');
 assert(JSON.stringify(V.sev)==='[0,30,90,180,240,300,400]','severance 0/30/90/180/240/300/400 days by service');
 assert(R.caseN>=9&&!R.caseBad.length,'every case has kind, https sources with dates, real laws, lessons and sound numbers: '+R.caseBad.join(" | "));
 assert(R.helpOK,'every help topic lists a real contact');
 assert(R.safe&&R.safeT,'self-harm options and titles are replaced by help (1323)');
 assert(R.aiMeta.kind==='fiction'&&!R.aiMeta.law.length,'AI stories are labelled made up and cite no law');
 assert(R.fair.same&&R.fair.order,'same situation gives the same outcome; a weaker position raises the risk');
 assert(!R.rankRec.over&&R.rankRec.rec&&R.rankRec.joy>0,'ranked: happiness/family/stability at 0 start recovery, not the end');
 assert(!R.rankHp.over&&R.rankHp.hp>0&&R.rankHp.rec==='hp','ranked: health at 0 before 75 means hospital and recovery');
 assert(!R.normHp.over&&R.normHp.hp>0,'normal: health at 0 before 75 always recovers');
 assert(R.old&&R.old.k==='hp','health at 0 after 75 ends a life peacefully');
 assert(R.recEnd.left&&R.recEnd.mo<=7&&R.recEnd.joy>=5,'a recovery period ends within 6 months and the bar never stays at 0');
 assert(R.later.fired&&R.later.left===0,'an effect promised for later arrives on time');
 for(const [nm,S] of [['normal',R.simN],['ranked',R.simR]]){
  assert(!S.nan.length,nm+': no broken numbers after many lives '+S.nan);
  assert(!S.ban.length,nm+': no event offers death or self-harm '+S.ban.slice(0,3));
  assert(!S.deathsYoung&&!S.ks.joy&&!S.ks.rel&&!S.ks.stb,nm+': no life ends before 75 or from money, stress or loneliness '+JSON.stringify(S.ks));
  assert(S.cases>=3,nm+': real cases appear ('+S.cases+')'); }
 assert(R.simN.fut+R.simR.fut>0,'later effects fire during play');
 /* 8. the screen: label with sources, select, cancel, confirm, learning card */
 await startLife(p,30,false); await p.click('#lpGo'); await past(p);
 await p.click('#lpSrcB'); assert(await p.isVisible('#lpSrcX')&&/สมมติ|เรื่องจริง|ดัดแปลง/.test(await p.textContent('#lpSrcX')),'event label opens its kind, sources and laws');
 const pk0=await p.evaluate(()=>S.life.run.picks);
 await p.click('#lpCh [data-i="0"]'); assert(await p.isVisible('#lpCf')&&await p.evaluate(()=>S.life.run.picks)===pk0,'a tap only selects; nothing happens yet');
 await p.click('#lpCfN'); assert(!(await p.isVisible('#lpCf'))&&!(await p.$('#lpCh .sel')),'cancel clears the selection');
 await p.click('#lpCh [data-i="1"]'); assert((await p.textContent('#lpCfT')).length>2,'the confirm box names the choice');
 await p.click('#lpCfY'); await p.waitForSelector('#lpN:not([hidden])');
 const L=await p.textContent('#lpL'); assert(await p.evaluate(()=>S.life.run.picks)===pk0+1&&/ข้อดี/.test(L)&&/ข้อเสีย/.test(L)&&/ความเสี่ยง/.test(L)&&/ใช้ในชีวิตจริง/.test(L)&&/ทำไม/.test(L),'confirm applies once and shows why, pros, cons, risks and real-life use');
 assert(await p.isVisible('#lpPause')&&/กลับ/.test(await p.textContent('#lpPause')),'a clear back button');
 /* a real case on screen shows sources */
 await p.click('#lpN'); await past(p);
 await p.evaluate(()=>{ const r=S.life.run; const C=LCASE.find(c=>c.k==="c_invscam")||LCASE[0]; r.ev=lpCaseEv(r,C); lpShow(r); });
 await p.click('#lpSrcB'); const sx=await p.textContent('#lpSrcX'); assert(/แหล่งที่มา/.test(sx)&&(await p.$$('#lpSrcX a[href^="https://"]')).length>=1,'a real case links its public sources');
 await p.click('#lpCh [data-i="0"]'); await p.click('#lpCfY'); await p.waitForSelector('#lpN:not([hidden])'); assert(/ใช้ในชีวิตจริง/.test(await p.textContent('#lpL')),'case lesson shown');
 /* lives that ended before this version from money or stress come back in recovery */
 await p.evaluate(()=>{ const r=S.life.run; r.over={k:"joy",t:"x",d:"x"}; delete r.counted; r.ev=null; });
 await p.click('#lpN').catch(()=>{}); await p.evaluate(()=>lpTurn()); await p.waitForTimeout(500);
 assert(await p.evaluate(()=>!S.life.run.over&&!!S.life.run.rec),'an old stress ending becomes a recovery period');
 assert(!errs.length,'no page errors '+errs.slice(0,3).join(';'));
 console.log(`${fail?'FAIL':'PASS'} ${pass} passed, ${fail} failed`); await b.close(); process.exit(fail?1:0); })();
