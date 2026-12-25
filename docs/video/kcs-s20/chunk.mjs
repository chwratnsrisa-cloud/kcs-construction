// node chunk.mjs : lines.json -> chunks.json : subtitle pieces of whole Thai words (character ranges in each spoken line)
import fs from 'fs';const L=JSON.parse(fs.readFileSync('lines.json')),S=new Intl.Segmenter('th',{granularity:'word'}),o={};const vis=s=>s.replace(/[\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]/g,'').length;
const FIX=['เค ซี เอส','เหล็กคาน','ตารางเมตร','งบบาน','เสาเอ็น','ทับหลัง','รางน้ำฝน','กันซึม','หน้างาน','มุ้งลวด','สายดิน','เมทัลชีท','เบอร์','รีโนเวท','ต่อเติม','เจ้าของบ้าน','ทีมงาน','ห้องน้ำ','ไหลย้อน','ชายคา','ผ้าม่าน','ตู้เย็น','ไม้เท้าสี่ขา','เคาะแบบ','ห้องนอนพอดี','พ่อแม่','ในแชต','เข้าแชต','พิมพ์','สี่โมงเย็น','ตู้เชื่อม','ราวจับ','อย่าเพิ่ง'];
for(const n in L)o[n]=L[n].map(({x})=>{let W=[];for(const q of S.segment(x))W.push([q.index,q.index+q.segment.length,q.segment]);
 for(const f of FIX){let i=-1;while((i=x.indexOf(f,i+1))>=0){const e=i+f.length,a=W.findIndex(w=>w[1]>i),b=W.findIndex(w=>w[1]>=e);if(a<0||b<0)continue;const s0=W[a][0],e0=W[b][1],N=[];if(s0<i)N.push([s0,i,x.slice(s0,i)]);N.push([i,e,f]);if(e<e0)N.push([e,e0,x.slice(e,e0)]);W.splice(a,b-a+1,...N)}}
 // each phrase (between spaces) is cut into pieces of similar length at word edges; very short phrases join their neighbour
 const P=[];let cur=[];for(const w of W){if(w[2]===' '){if(cur.length)P.push(cur);cur=[]}else cur.push(w)}if(cur.length)P.push(cur);
 for(let i=0;i<P.length;i++)if(P[i].length===1&&/^[ๆ!?.]+$/.test(P[i][0][2])&&i)P[i-1].push(...P.splice(i--,1)[0]);
 const c=[];for(const p of P){const w=p.map(q=>vis(q[2])),T=w.reduce((a,b)=>a+b),N=Math.max(1,Math.ceil(T/12.5));let best=[1e9];
  const go=(i,n,cost,cut)=>{if(n===1){const l=w.slice(i).reduce((a,b)=>a+b,0);const k=cost+(l-T/N)**2+(l>14?60:0)+(l<3?60:0);if(k<best[0])best=[k,cut];return}let l=0;for(let j=i;j<=w.length-n;j++){l+=w[j];go(j+1,n-1,cost+(l-T/N)**2+(l>14?60:0)+(l<3?60:0),[...cut,j+1])}};go(0,Math.min(N,p.length),0,[]);
  let a=0;for(const b of [...best[1],p.length]){c.push([p[a][0],p[b-1][1]]);a=b}}
 const len=q=>vis(x.slice(...q));for(let i=0;i<c.length;i++)if(len(c[i])<5){const l=i&&len(c[i-1]),r=i<c.length-1&&len(c[i+1]);const L=i&&l+len(c[i])<=12,R=i<c.length-1&&r+len(c[i])<=12;if(R&&(!L||r<l)){c[i+1][0]=c[i][0];c.splice(i--,1)}else if(L){c[i-1][1]=c[i][1];c.splice(i--,1)}}
 return c.map(q=>[q[0],q[1],x.slice(...q)])});
fs.writeFileSync('chunks.json',JSON.stringify(o));if(process.argv[2])console.log(o[process.argv[2]].map(l=>l.map(q=>q[2]).join(' | ')).join('\n'))
