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
// News page (ข่าวหุ้นประจำวัน) and the เกม / ข่าว split
const NOW=Math.floor(Date.now()/1000);
const IT=(id,lv,im,c,t,o)=>Object.assign({id,t,en:/[฀-๿]/.test(t)?0:1,s:'Reuters',u:'https://news.example/'+id,at:NOW-60*(+id.replace(/\D/g,'')||1),c,lv,im,why:['เหตุผล '+id],tk:[],ev:'gen',sc:'co'},o||{});
const FIX={v:1,at:new Date().toISOString(),src:{gn:{n:'Google News (หัวข่าวจากสำนักข่าวต่าง ๆ)',ok:true,at:new Date().toISOString(),err:''},of:{n:'ธนาคารกลางสหรัฐฯ (Fed) และธนาคารกลางยุโรป (ECB) จากเว็บทางการ',ok:true,at:new Date().toISOString(),err:''},ms:{n:'Morningstar',ok:false,wait:1,err:'รอสัญญาการใช้ข้อมูลและกุญแจ API จาก Morningstar'}},
 it:[IT('r1',3,'neg',['macro','us'],'Fed raises interest rates by a quarter point',{ev:'rate',sc:'mkt',why:['เป็นเรื่องอัตราดอกเบี้ย','มาจากสำนักข่าวหลัก (Reuters)']}),
     IT('y2',2,'pos',['th'],'PTT ประกาศลงทุนโรงงานใหม่ <img src=x onerror=window.__XSS=1>',{ev:'expand',tk:['PTT'],s:'กรุงเทพธุรกิจ'}),
     IT('g3',1,'unk',['gold'],'ราคาทองคำวันนี้ทรงตัว',{s:'ข่าวหุ้น'}),
     IT('y4',2,'unk',['tech'],'Nvidia names new chief financial officer',{ev:'mgmt',tk:['NVDA.US']})]};
/* a Yahoo Finance story told by three newsrooms, with the app's Thai AI note */
const AIX=IT('a5',2,'neg',['asia','co','tech'],'Toyota recalls 1 million cars over airbag fault',{via:'yf',s:'Reuters',d:'The automaker said <b>no injuries</b> were reported.',tk:[],cc:['jp'],ind:['ev'],ns:3,ft:NOW-60*5+40*60,up:NOW-60,
  src:[{s:'Reuters',u:'https://news.example/a5',at:NOW-300,t:'Toyota recalls 1 million cars over airbag fault'},{s:'CNBC',u:'https://news.example/a5c',at:NOW-200,t:'Toyota recall'},{s:'Nikkei <i>Asia</i>',u:'https://news.example/a5n',at:NOW-100,t:'x'}],
  ai:{th:'โตโยต้าเรียกคืนรถ 1 ล้านคัน <img src=x onerror=window.__XSS=1>',sum:'โตโยต้าเรียกคืนรถเพราะถุงลมนิรภัยบกพร่อง',what:'เรียกคืนรถ',why:'ต้นทุนการซ่อมอาจกระทบกำไร',stk:'หุ้นโตโยต้าอาจถูกกดดัน',ind:'ผู้ผลิตชิ้นส่วนอาจได้รับผลกระทบ',st:'ราคาอาจผันผวน',lt:'ยังประเมินไม่ได้จากหัวข่าว',kind:'fact',lw:'',co:['Toyota'],at:NOW-60}});
FIX.it.push(AIX);
for(let i=0;i<45;i++) FIX.it.push(IT('m'+(10+i),1,'unk',['us'],'Market note number '+i,{s:'Yahoo Finance',at:NOW-3*86400+3600+i*60}));
async function routeNews(ctx,mode){ await ctx.route('**/raw.githubusercontent.com/**',r=>{ const u=r.request().url();
  if(u.endsWith('/news.json')) (routeNews.seen=routeNews.seen||[]).push(u.replace(/\?.*/,''));
  if(mode==='fallback'&&u.includes('/news/news.json')) return r.fulfill({status:404,body:'no'});
  if(u.endsWith('/news.json')) return mode==='404'?r.fulfill({status:404,body:'no'}):r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(FIX)});
  return r.abort(); }); }
(async()=>{ const b=await chromium.launch(); const errs=[];
 const ctx=await ctxNew(b,true,'tn1','none'); await routeNews(ctx); const p=await page(ctx,errs);
 await signup(p,'tnews1','123456','ข่าวดี'); await onboard(p,20000);
 /* 1. menu */
 const nav=await p.$$eval('#nav button',bs=>bs.map(x=>x.dataset.tab||x.id));
 assert(JSON.stringify(nav)===JSON.stringify(['home','goals','stk','fab','news','learn','me']),'menu: หน้าหลัก เป้าหมาย หุ้น ＋ ข่าว เกม ฉัน ('+nav.join(',')+')');
 const lab=await p.$$eval('#nav [data-tab]',bs=>bs.map(x=>x.textContent.trim()));
 assert(lab.includes('ข่าว')&&lab.includes('เกม')&&!lab.includes('เรียนรู้'),'menu says ข่าว and เกม, no เรียนรู้');
 /* red dot for unseen red news while on another tab */
 await p.waitForFunction(()=>!document.getElementById('newsBdg').hidden,null,{timeout:8000}).catch(()=>{});
 assert(await p.isVisible('#newsBdg'),'red dot on ข่าว when new red news arrives');
 /* 2. game page */
 await p.click('[data-tab=learn]'); await p.waitForSelector('#lLife #lpGoB');
 assert((await p.textContent('#p-learn h1')).trim()==='เกม','game page is called เกม');
 for(const id of ['lDaily','lLevels','lEndless','lRank','lbBox','lLife','lSim']) assert(!!await p.$('#p-learn #'+id),'all games are on the game page: '+id);
 assert(!await p.$('#p-learn [data-tool]')&&!await p.$('#p-learn #lMkt'),'no calculators, market or news on the game page');
 assert(!await p.$('#p-news #lLife')&&!await p.$('#p-stk #lLife'),'no games on the news or stock pages');
 await p.click('[data-tab=me]'); assert(await p.$$eval('#p-me [data-tool]',x=>x.length)===5,'5 calculators moved to ฉัน');
 await p.click('#p-me [data-tool=grow]'); await p.waitForSelector('#modal.on'); assert(true,'calculator opens from ฉัน'); await p.click('#modal [data-close]'); await p.waitForTimeout(300);
 /* 3. news page */
 await p.click('[data-tab=news]'); await p.waitForSelector('#nwList .nwc');
 assert((await p.textContent('#p-news h1')).trim()==='ข่าวหุ้นประจำวัน','news page is called ข่าวหุ้นประจำวัน');
 assert(await p.isHidden('#newsBdg'),'red dot clears after opening ข่าว');
 const st=await p.textContent('#nwStat'); assert(st.includes('Morningstar')&&st.includes('รอเชื่อมต่อ')&&st.includes('อัปเดตล่าสุด')&&st.includes('Fed'),'status shows last update and Morningstar waiting');
 const first=await p.$eval('#nwList .nwc',e=>e.className); assert(first.includes('lv3'),'today summary lists red first');
 assert((await p.textContent('#nwSum')).includes('🔴 1')&&(await p.textContent('#nwSum')).includes('🟡 3'),'summary counts each colour');
 assert(await p.evaluate(()=>window.__XSS)===undefined,'headline HTML is shown as text');
 /* filters */
 await p.click('#nwLv [data-nlv="3"]'); assert(await p.$$eval('#nwList .nwc',c=>c.length&&c.every(x=>x.classList.contains('lv3'))),'red filter shows only red');
 await p.click('#nwLv [data-nlv="1"]'); assert(await p.$$eval('#nwList .nwc',c=>c.length===1&&c[0].classList.contains('lv1')),'green filter shows only green');
 await p.click('#nwLv [data-nlv="0"]'); await p.click('#nwCat [data-ncat="gold"]'); assert(await p.$$eval('#nwList .nwt',c=>c.length===1&&c[0].textContent.includes('ทองคำ')),'gold category filter');
 assert(await p.$$eval('#nwCat [data-ncat]',c=>c.length)===14,'13 topics plus all (US, Asia, Europe, Thai, emerging, economy, company, tech, gold, crypto, ETF, energy, industries)');
 await p.click('#nwCat [data-ncat=""]'); await p.click('#nwSes [data-nses="all"]'); assert(await p.$$eval('#nwList .nwc',c=>c.length)===40&&await p.isVisible('#nwMore'),'last 3 days: first 40 stories and a load-more button');
 await p.click('#nwMore'); assert(await p.$$eval('#nwList .nwc',c=>c.length)===50&&!await p.$('#nwMore'),'load more shows the rest');
 await p.click('#nwLv [data-nsort="new"]'); assert(await p.$$eval('#nwList .nwc',c=>c.slice(0,3).map(x=>x.dataset.nid).join())==='r1,y2,g3','sort latest first');
 await p.click('#nwLv [data-nsort="imp"]'); assert(await p.$eval('#nwList .nwc',x=>x.dataset.nid)==='r1','sort most important first');
 /* search: company, ticker, Thai title, country, industry */
 const srch=async q=>{ await p.fill('#nwQ',q); await p.waitForTimeout(450); return p.$$eval('#nwList .nwc',c=>c.map(x=>x.dataset.nid).join()); };
 assert(await srch('nvda')==='y4','search by ticker');
 assert(await srch('โตโยต้า')==='a5','search by Thai title (AI translation)');
 assert(await srch('ญี่ปุ่น')==='a5','search by country');
 assert(await srch('รถยนต์ไฟฟ้า')==='a5','search by industry name');
 assert(await srch('CNBC')==='a5','search by any newsroom that reported it');
 assert((await srch('ไม่มีคำนี้แน่นอน'))===''&&(await p.textContent('#nwList')).includes('ลองคำค้นอื่น'),'search with no match says so');
 await srch('');
 await p.selectOption('#nwCC','jp'); assert(await p.$$eval('#nwList .nwc',c=>c.map(x=>x.dataset.nid).join())==='a5','country filter'); await p.selectOption('#nwCC','');
 await p.click('#nwCat [data-ncat="co"]'); assert(await p.$$eval('#nwList .nwc',c=>c.map(x=>x.dataset.nid).join())==='a5','company news filter'); await p.click('#nwCat [data-ncat=""]');
 /* the AI story */
 const ac=await p.$('.nwc[data-nid="a5"]'); assert((await ac.$eval('.nwt',x=>x.textContent)).startsWith('โตโยต้าเรียกคืนรถ')&&(await ac.$eval('.nworig',x=>x.textContent))==='Toyota recalls 1 million cars over airbag fault','Thai headline first, original English under it');
 assert(await ac.$eval('.nwtop',x=>x.textContent.includes('3 สำนักข่าว')&&x.textContent.includes('มีอัปเดต')&&!x.textContent.includes('ล่าช้า')),'tags: 3 newsrooms, updated (lateness only in the detail)');
 await p.click('.nwc[data-nid="a5"] .nwmore'); await p.waitForSelector('.nwc[data-nid="a5"].open .nwdl');
 const ad=await p.$$eval('.nwc[data-nid="a5"] .nwdl dt',d=>d.map(x=>x.textContent));
 assert(['สรุปข่าว','เกิดอะไรขึ้น','ทำไมข่าวนี้จึงสำคัญ','ข้อเท็จจริงหรือความเห็น','หุ้นหรือบริษัทที่เกี่ยวข้อง','ประเทศและตลาด','อุตสาหกรรมและสินทรัพย์','ผลกระทบต่อตลาด','ผลต่อหุ้นที่เกี่ยวข้อง','ผลต่ออุตสาหกรรม','ผลระยะสั้นและระยะยาว','แหล่งที่มา','วันและเวลาเผยแพร่','แอปได้รับข่าว'].every(x=>ad.includes(x)),'AI story has every field ('+ad.length+')');
 const at=await p.textContent('.nwc[data-nid="a5"] .nwd');
 assert(at.includes('ต้นฉบับจาก Reuters ผ่าน Yahoo Finance')&&at.includes('The automaker said <b>no injuries</b> were reported.')&&at.includes('ไม่ดัดแปลง'),'Yahoo blurb shown word for word (as text) with credit');
 assert(at.includes('บทวิเคราะห์ของแอป')&&at.includes('ไม่ใช่เนื้อหาของสำนักข่าว'),'AI part is labelled as the app\'s analysis');
 assert(at.includes('ญี่ปุ่น')&&at.includes('รถยนต์ไฟฟ้า')&&at.includes('ยังประเมินไม่ได้จากหัวข่าว')&&at.includes('ข้อเท็จจริง'),'country, industry, unknowns and fact/opinion shown');
 assert(await p.$$eval('.nwc[data-nid="a5"] .nwsrc a',a=>a.map(x=>x.href+'|'+x.target+'|'+x.rel).join())==='https://news.example/a5|_blank|noopener noreferrer,https://news.example/a5c|_blank|noopener noreferrer,https://news.example/a5n|_blank|noopener noreferrer','every newsroom is linked, safely');
 assert(at.includes('Nikkei <i>Asia</i>')&&await p.evaluate(()=>window.__XSS)===undefined,'AI text, sources and blurb are shown as text, never HTML');
 assert(at.includes('แอปได้รับข่าว')&&at.includes('อัปเดตล่าสุด')&&at.includes('ล่าช้า')&&at.includes('ช้ากว่าเวลาเผยแพร่ 40 นาที'),'received, late by how much, and updated times');
 /* time zone */
 await p.selectOption('#nwTz','America/New_York'); await p.waitForTimeout(200);
 assert((await p.textContent('.nwc[data-nid="a5"] .nwmeta')).includes('เวลานิวยอร์ก')&&await p.evaluate(()=>S.news.tz)==='America/New_York','time zone: New York time shown and remembered');
 await p.selectOption('#nwTz','Asia/Bangkok'); await p.waitForTimeout(200); assert((await p.textContent('.nwc[data-nid="a5"] .nwmeta')).includes(' น.'),'time zone: back to Thai time');
 { const h=await p.evaluate(()=>{ const x={id:'g1',t:'Hang Seng jumps as tech rally lifts <b>Hong Kong</b> stocks',s:'South China Morning Post',u:'https://www.scmp.com/x',at:Math.floor(Date.now()/1000)-600,lv:2,im:'pos',c:['asia'],en:1,via:'gd',why:[],tk:[],src:[]};
     const o0=nwOpen; nwOpen='g1'; const d=document.createElement('div'); d.innerHTML=newsCard(x); nwOpen=o0; return {txt:d.textContent,html:d.innerHTML,a:[...d.querySelectorAll('.nworg a')].map(a=>a.href+'|'+a.target+'|'+a.rel).join(),b:!!d.querySelector('b b, .nworg p b')}; });
   assert(h.txt.includes('South China Morning Post พบผ่าน GDELT')&&h.a==='https://www.gdeltproject.org/|_blank|noopener noreferrer'&&h.txt.includes('บทความเป็นของ South China Morning Post'),'GDELT story: newsroom named, found-through credit with a link to GDELT');
   assert(!h.b&&h.html.includes('&lt;b&gt;Hong Kong'),'GDELT story: headline escaped');
   const o=await p.evaluate(()=>{ const o0=nwOpen; nwOpen='o1'; const d=document.createElement('div'); d.innerHTML=newsCard({id:'o1',t:'Bank Rate maintained at 3.75%',s:'Bank of England',u:'https://www.bankofengland.co.uk/x',at:Math.floor(Date.now()/1000)-600,lv:3,im:'unk',c:['macro'],en:1,of:1,why:[],tk:[],src:[]}); nwOpen=o0; return d.textContent; });
   assert(o.includes('Bank of England จากเว็บไซต์ทางการ'),'official story from a new central bank says it came from the official site');
   await p.evaluate(()=>{ NWD.src.gd={n:'GDELT (ดัชนีข่าวออนไลน์ทั่วโลก ข้อมูลเปิด)',ok:false,at:null,err:'OSError: timed out',rot:3}; renderNews(); });
   const st=await p.textContent('#nwStat');
   assert(st.includes('⚠️ GDELT (ดัชนีข่าวออนไลน์ทั่วโลก ข้อมูลเปิด)')&&st.includes('ขัดข้อง · OSError: timed out')&&st.includes('ธนาคารกลางสหรัฐฯ'),'source status lists GDELT and shows its fault honestly');
   await p.evaluate(()=>{ delete NWD.src.gd; renderNews(); }); }
 /* daily brief */
 const sm=await p.textContent('#nwSum');
 assert(sm.includes('ข่าวเด่น 5 อันดับวันนี้')&&sm.includes('ภาพรวมตลาดโลก')&&sm.includes('เรื่องที่ควรจับตาต่อจากนี้')&&/ตลาดหุ้นไทย(เปิด|ปิด)/.test(sm),'daily brief: top 5, world markets, to watch, session');
 assert(await p.$$eval('#nwSum ol.nwtopl li',l=>l.length)===4,'top stories are red and yellow only');
 /* source status */
 const ss=await p.textContent('#nwStat .nwsrcs'); assert(ss.includes('Google News')&&ss.includes('Morningstar')&&ss.includes('AI แปลและวิเคราะห์ข่าว')&&ss.includes('รอเชื่อมต่อ'),'every source has a status, AI waiting when not set up');
 /* card */
 await p.click('#nwList .nwc[data-nid="r1"] .nwmore'); await p.waitForSelector('.nwc.open .nwdl');
 const dts=await p.$$eval('.nwc.open .nwdl dt',d=>d.map(x=>x.textContent));
 assert(['สรุปข่าว','เกิดอะไรขึ้น','ทำไมข่าวนี้จึงสำคัญ','หุ้นหรือบริษัทที่เกี่ยวข้อง','ผลกระทบต่อตลาด','ผลระยะสั้นและระยะยาว','แหล่งที่มา','วันและเวลาเผยแพร่'].every(x=>dts.includes(x)),'card has every part');
 const a=await p.$eval('.nwc.open a.btn',x=>({h:x.href,t:x.target,r:x.rel}));
 assert(a.h==='https://news.example/r1'&&a.t==='_blank'&&a.r.includes('noopener'),'link to the original opens safely in a new tab');
 assert(await p.$eval('.nwc.open',x=>x.textContent.includes('ไม่ใช่สัญญาณซื้อหรือขาย')&&x.textContent.includes('ผลเชิงลบ')&&x.textContent.includes('น.')),'colour is not a trade signal; impact separate; Thai time');
 assert(await p.$eval('.nwc[data-nid="r1"] .nwen',x=>x.textContent==='EN'),'English headline is marked EN');
 await p.click('.nwc[data-nid="y4"] .nwmore'); assert(await p.$eval('.nwc.open [data-ntk]',x=>x.textContent==='NVDA'),'related stock shown by ticker');
 /* sessions in Thai time */
 const ses=await p.evaluate(()=>{ const m=Math.floor(Date.UTC(2026,11,14,0,0)/1000)-7*3600; return [nwSes(m+9*3600+59*60),nwSes(m+10*3600),nwSes(m+16*3600+29*60),nwSes(m+16*3600+30*60)]; });
 assert(JSON.stringify(ses)==='["pre","open","open","post"]','sessions: before 10:00, 10:00–16:29, from 16:30 (Thai time)');
 /* alerts */
 assert(await p.$$eval('#nwSet [data-nset]',x=>x.map(y=>y.dataset.nset+':'+(y.checked?1:0)).join(','))==='red:1,yel:0,grn:0','alerts: red on, yellow and green off by default');
 await p.click('#nwSet [data-nset=yel]'); await p.waitForSelector('#nwSet [data-nfc]');
 assert(await p.$$eval('#nwSet [data-nfc]',x=>x.length)>=10&&!!await p.$('#nwSet [data-nset=mine]'),'yellow on: topic choices and my-stocks switch appear');
 await p.click('#nwSet [data-nfc="gold"]'); assert(await p.evaluate(()=>JSON.stringify(S.news.fc))==='["gold"]','topic choice saved');
 assert(await p.evaluate(()=>{ const st=nwSt(), F=id=>NWD.it.find(x=>x.id===id); return [nwWant(F('r1'),st),nwWant(F('y2'),st),nwWant(F('y4'),st),nwWant(F('g3'),st)].join(); })==='true,false,false,false','alerts: red always; yellow only in chosen topics; green off');
 await p.evaluate(()=>{ S.stk.my=[{s:'NVDA.US',b:0,n:0,g:[],a:''}]; S.news.mine=1; });
 assert(await p.evaluate(()=>nwWant(NWD.it.find(x=>x.id==='y4'),nwSt())),'alerts: yellow story about a stock I hold');
 await p.click('#nwSet [data-nfc="gold"]'); await p.evaluate(()=>{ S.news.mine=0; S.stk.my=[]; }); await p.click('#nwSet [data-nset=yel]');
 await p.evaluate(()=>{ S.news.push=1; S.stk=S.stk||{al:{}}; }); assert(await p.evaluate(()=>{ const l=ladList(); return l.length&&l[0].s==='#news'; }),'phone push asks for red news when turned on');
 await p.click('[data-tab=home]'); await p.evaluate(()=>stkGoTo('#news')); await p.waitForTimeout(400); assert(await p.evaluate(()=>tab)==='news','tapping a news push opens ข่าว');
 /* 320 px wide phone */
 await p.setViewportSize({width:320,height:700}); await p.waitForTimeout(200);
 const ov=await p.$$eval('#nav [data-tab]',bs=>bs.filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.dataset.tab));
 assert(!ov.length,'7 menu items fit on a 320 px phone '+ov.join(','));
 const wrap=await p.$$eval('#nav [data-tab]',bs=>bs.filter(x=>{ const t=[...x.childNodes].find(n=>n.nodeType===3&&n.textContent.trim()); if(!t) return false; const r=document.createRange(); r.selectNodeContents(t); return r.getClientRects().length>1; }).map(x=>x.dataset.tab));
 assert(!wrap.length,'menu labels stay on one line at 320 px '+wrap.join(','));
 await p.screenshot({path:OUT+'news_320.png'}); await p.setViewportSize({width:400,height:860});
 await p.screenshot({path:OUT+'news_400.png',fullPage:false});
 assert(!errs.length,'no page errors '+errs.join(' | '));
 await ctx.close();
 /* 4. news file missing, nothing cached */
 const e2=[]; const c2=await ctxNew(b,true,'tn2','none'); await routeNews(c2,'404'); const p2=await page(c2,e2);
 await signup(p2,'tnews2','123456','ไม่มีข่าว'); await onboard(p2,20000);
 await p2.click('[data-tab=news]'); await p2.waitForFunction(()=>/ยังโหลดข่าวไม่ได้/.test(document.getElementById('nwList').textContent),null,{timeout:15000}).catch(()=>{});
 assert((await p2.textContent('#nwList')).includes('ยังโหลดข่าวไม่ได้')&&!!await p2.$('#nwRetry'),'no news file: clear message and a retry button');
 assert(!e2.length,'no page errors without news '+e2.join(' | '));
 /* 5. the news job's branch is down: the copy on the data branch is used */
 routeNews.seen=[]; const e3=[]; const c3=await ctxNew(b,true,'tn3','none'); await routeNews(c3,'fallback'); const p3=await page(c3,e3);
 await signup(p3,'tnews3','123456','สำรอง'); await onboard(p3,20000);
 await p3.click('[data-tab=news]'); await p3.waitForSelector('#nwList .nwc',{timeout:15000}).catch(()=>{});
 assert(await p3.$$eval('#nwList .nwc',x=>x.length)===5,'news branch down: the data-branch copy is shown');
 assert(routeNews.seen.some(u=>u.includes('/news/news.json'))&&routeNews.seen.some(u=>u.includes('/data/news.json')),'reads the news branch first, then the fallback');
 assert(await p3.evaluate(()=>{ const t0=tab; tab='news'; const a=nwEvery(); tab='home'; const z=nwEvery(); tab=t0; return a<=3*60e3&&z<=10*60e3&&z>a; }),'refresh: every 3 minutes on the news tab, 10 elsewhere');
 assert(!e3.length,'no page errors on fallback '+e3.join(' | '));
 await b.close(); console.log(`PASS ${pass} FAIL ${fail}`); process.exit(fail?1:0);
})().catch(e=>{ console.error(e); process.exit(1); });
