/* ================== LANGUAGE ==================
   Thai is the app's own language. English is a layer over what is on screen: text nodes, labels, dialogs and drawn
   cards are swapped phrase by phrase from en.json, loaded only when English is chosen. Nothing stored and no logic
   value is ever translated, so a saved plan, a category or a choice in the game means the same in both languages. */
const LANG=(()=>{ try{ return JSON.parse(localStorage.getItem("aomt:lang")||'"th"')==="en"?"en":"th"; }catch(e){ return "th"; } })();
const EN=LANG==="en";
const I18N={map:null,re:null,one:null,cache:new Map(),ok:false,err:""};
const TRX=/[฀-๿]/, THL=/[ก-ฺเ-๎]/, WD=/[\p{L}\p{N}]/u;
function langSet(l){ try{ localStorage.setItem("aomt:lang",JSON.stringify(l==="en"?"en":"th")); }catch(e){} location.reload(); }
/* one string: known phrases are replaced; a phrase glued to Thai that is not itself known is left alone,
   so a news headline, a stock's Thai name or the user's own words are never chopped into half-English */
function trS(s){
  if(!EN||!I18N.map||typeof s!=="string"||!TRX.test(s)) return s;
  const c=I18N.cache.get(s); if(c!==undefined) return c;
  let out=s; const t=s.trim(), w=I18N.map[t];
  if(w!=null) out=s.replace(t,w);
  else {
    const M=[]; I18N.re.lastIndex=0; let m;
    while((m=I18N.re.exec(s))){ M.push([m.index,m.index+m[0].length,m[0]]); if(!m[0].length) I18N.re.lastIndex++; }
    if(M.length){
      const ok=M.map(()=>true); let ch=true;
      while(ch){ ch=false;
        for(let i=0;i<M.length;i++){ if(!ok[i]) continue; const [a,b]=M[i];
          const L=a===0||!THL.test(s[a-1])||(i>0&&ok[i-1]&&M[i-1][1]===a), R=b===s.length||!THL.test(s[b])||(i<M.length-1&&ok[i+1]&&M[i+1][0]===b);
          if(!L||!R){ ok[i]=false; ch=true; } } }
      let o="", at=0;
      for(let i=0;i<M.length;i++){ if(!ok[i]) continue; const [a,b,k]=M[i]; let e=I18N.map[k];
        o+=s.slice(at,a); const l=o.slice(-1), r=s[b]||"";
        if(l&&WD.test(l)&&WD.test(e[0]||"")) e=" "+e;
        if(r&&WD.test(r)&&WD.test(e.slice(-1))) e=e+" ";
        o+=e; at=b; }
      out=o+s.slice(at);
    }
  }
  if(I18N.cache.size>20000) I18N.cache.clear(); I18N.cache.set(s,out); return out;
}
const TRA=["placeholder","aria-label","title","alt"];
function trNode(n){
  if(n.nodeType===3){ const p=n.parentNode; if(!p||/^(SCRIPT|STYLE|TEXTAREA)$/.test(p.nodeName)||p.closest&&p.closest("[translate=no],.notr")) return;
    const v=n.data; if(TRX.test(v)){ const e=trS(v); if(e!==v) n.data=e; } return; }
  if(n.nodeType!==1||/^(SCRIPT|STYLE|TEXTAREA)$/.test(n.nodeName)) return;
  if(n.closest("[translate=no],.notr")) return;
  for(const a of TRA){ const v=n.getAttribute(a); if(v&&TRX.test(v)){ const e=trS(v); if(e!==v) n.setAttribute(a,e); } }
  if(n.nodeName==="INPUT"&&/^(button|submit)$/.test(n.type)&&TRX.test(n.value)) n.value=trS(n.value);
  const w=document.createTreeWalker(n,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT,{acceptNode:x=>x.nodeType===1&&(/^(SCRIPT|STYLE|TEXTAREA)$/.test(x.nodeName)||x.getAttribute("translate")==="no"||x.classList.contains("notr"))?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  let x; while((x=w.nextNode())){
    if(x.nodeType===3){ const v=x.data; if(TRX.test(v)){ const e=trS(v); if(e!==v) x.data=e; } }
    else for(const a of TRA){ const v=x.getAttribute(a); if(v&&TRX.test(v)){ const e=trS(v); if(e!==v) x.setAttribute(a,e); } } }
}
function i18nStart(dict){
  const map={}, keys=[];
  for(const k in dict){ const v=dict[k]; if(typeof v!=="string"||!v.trim()) continue; map[k]=v; if(k.length>=2) keys.push(k); }
  keys.sort((a,b)=>b.length-a.length);
  I18N.map=map; I18N.re=new RegExp(keys.map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")).join("|"),"g"); I18N.ok=true;
  document.documentElement.lang="en";
  trNode(document.body);
  new MutationObserver(R=>{ for(const r of R){
      if(r.type==="characterData") trNode(r.target);
      else if(r.type==="attributes"){ const t=r.target, v=t.getAttribute(r.attributeName); if(v&&TRX.test(v)&&!t.closest("[translate=no],.notr")){ const e=trS(v); if(e!==v) t.setAttribute(r.attributeName,e); } }
      else r.addedNodes.forEach(trNode); } })
    .observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:TRA});
}
if(EN){
  /* dialogs, drawn cards and notifications say the same thing in English */
  for(const f of ["alert","confirm","prompt"]){ const o=window[f]; if(typeof o==="function") window[f]=function(m,...a){ return o.call(window,trS(String(m==null?"":m)),...a); }; }
  const C=window.CanvasRenderingContext2D&&CanvasRenderingContext2D.prototype;
  if(C) for(const f of ["fillText","strokeText","measureText"]){ const o=C[f]; C[f]=function(t,...a){ return o.call(this,trS(String(t==null?"":t)),...a); }; }
  const SR=window.ServiceWorkerRegistration&&ServiceWorkerRegistration.prototype;
  if(SR&&SR.showNotification){ const o=SR.showNotification; SR.showNotification=function(t,op){ return o.call(this,trS(t),op&&Object.assign({},op,{body:trS(op.body)})); }; }
  if(window.Notification){ const N=window.Notification; const W=function(t,op){ return new N(trS(t),op&&Object.assign({},op,{body:trS(op.body)})); }; W.prototype=N.prototype; Object.defineProperty(W,"permission",{get:()=>N.permission}); W.requestPermission=N.requestPermission.bind(N); window.Notification=W; }
  /* dates the browser writes: English months and the Western year */
  for(const f of ["toLocaleDateString","toLocaleString","toLocaleTimeString"]){ const o=Date.prototype[f]; Date.prototype[f]=function(l,...a){ return o.call(this,l==="th-TH"?"en-GB":l,...a); }; }
  const done=()=>document.documentElement.classList.remove("i18n-wait");
  setTimeout(done,5000);
  (async()=>{ try{
      const r=await fetch("en.json",{cache:"no-cache"}); if(!r.ok) throw new Error("HTTP "+r.status);
      const d=await r.json(); const go=()=>{ i18nStart(d); done(); };
      if(document.body) go(); else document.addEventListener("DOMContentLoaded",go);
    }catch(e){ I18N.err=String(e&&e.message||e); done(); } })();
}
const YOFF=EN?0:543;   /* Buddhist-era years in Thai, Western years in English */
