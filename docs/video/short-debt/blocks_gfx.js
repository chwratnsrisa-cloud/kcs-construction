  if(s.g==='dhook'){el.bills.forEach((d,i)=>{const k=lt-0.25-i*0.55;const p=spring(k/0.45);d.style.opacity=k<0?0:1;
      d.style.left=(70+i*200)+'px';d.style.top=(320+i*125-(1-p)*1000)+'px';const sq=k>0.3&&k<0.5?Math.sin((k-0.3)/0.2*Math.PI)*0.04:0;d.style.transform=`rotate(${el.rot[i]}deg) scale(${1+sq},${1-sq})`;});
    const k=lt-2.0;const n=Math.min(12,1+Math.floor(Math.max(0,k)*5));el.cal.innerHTML=`จ่ายขั้นต่ำ เดือนที่ <span style="color:#ef4444">${n}</span>${n>=12?'…':''}`;
    el.cal.style.opacity=k<0?0:1;el.cal.style.transform=`translateX(-50%) rotate(-2deg) scale(${k<0?0:spring(k/0.3)})`;
    const k2=lt-3.9;el.stamp.style.opacity=k2<0?0:1;el.stamp.style.transform=`translate(-50%,-50%) rotate(-9deg) scale(${k2<0?0:1.7-0.7*eo(k2/0.16)})`;}
  if(s.g==='dtitle'){const p=spring(lt/0.45);el.ttl.style.transform=`translateX(-50%) scale(${0.3+0.7*p}) rotate(${(1-p)*-8}deg)`;
    const sb=el.ttl.querySelector('.sub');const k=lt-0.7;sb.style.transform=`scale(${k<0?0:spring(k/0.35)}) rotate(-2deg)`;}
  if(s.g==='dorder'){const k=lt-1.2;el.stk.style.opacity=k<0?0:1;el.stk.style.transform=`translateX(-50%) rotate(-3deg) scale(${k<0?0:spring(k/0.35)})`;}
  if(s.g==='dsum'){const A=[1.55,3.25,4.95];el.tiles.forEach((d,i)=>{const k=lt-A[i];d.style.opacity=k<0?0.15:1;d.style.transform=`scale(${k<0?0.85:0.85+0.15*spring(k/0.35)}) rotate(${i===2&&k>0?Math.sin(t*3)*1.5:0}deg)`;});}
  if(s.g==='dpay'){const q=eio((lt-1.5)/1.0);const m=Math.round(19*q);const nd=el.big.querySelector('.n');
    nd.textContent=m>=19?'1 ปี 7 เดือน':(m>=12?`1 ปี ${m-12} เดือน`:`${m} เดือน`);const pk=lt-2.5;nd.style.transform=pk>0&&pk<0.35?`scale(${1+0.12*Math.sin(pk/0.35*Math.PI)})`:'';
    el.big.style.transform=`translateX(-50%) scale(${0.5+0.5*spring(lt/0.4)})`;el.fill.style.width=(100*q)+'%';}
  if(s.g==='dvs'){el.pan.forEach((d,i)=>{const k=lt-0.2-i*0.3;const p=spring(k/0.4);d.style.opacity=k<0?0:1;d.style.transform=`translateY(${(1-p)*-700}px) rotate(${i?2:-2}deg)`;
      const b=d.querySelector('.bd');const kb=lt-(i?3.3:1.9);b.style.transform=`translateX(-50%) rotate(${i?3:-3}deg) scale(${kb<0?0:spring(kb/0.35)})`;
      const r=d.querySelector('.r2');r.style.background=(i===1&&lt>3.3)?'#fef08a':'';});
    el.pan.forEach(d=>{const pl=d.querySelector('.pl');const kp=lt-1.9;pl.style.opacity=kp<0?0:1;pl.style.transform=`scale(${kp<0?0.5:spring(kp/0.3)})`;});
    el.vs.style.transform=`translate(-50%,-50%) scale(${spring((lt-0.6)/0.35)})`;
    const ko=lt-4.8;el.ok.style.opacity=ko<0?0:1;el.ok.style.transform=`translateX(-50%) rotate(-2deg) scale(${ko<0?0:spring(ko/0.35)})`;}
