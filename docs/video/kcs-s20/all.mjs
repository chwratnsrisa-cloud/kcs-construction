// node all.mjs N [frac] : frame numbers, one per camera segment
import fs from 'fs';const s=JSON.parse(fs.readFileSync(`tl/${process.argv[2]}.shots.json`)).shots,k=+(process.argv[3]||.62);const f=s.flatMap(o=>o.seg.map((q,i)=>{const e=o.seg[i+1]?.[0]??o.b;return Math.round((q[0]+(e-q[0])*(o.m||o.s?.85:k))*30)}));console.log(f.join(' '))
