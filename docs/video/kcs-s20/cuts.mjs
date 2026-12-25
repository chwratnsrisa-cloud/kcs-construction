// node cuts.mjs N : frame ranges to render, always starting at a new picture so every part matches the next one
import fs from 'fs';const j=JSON.parse(fs.readFileSync(`tl/${process.argv[2]}.shots.json`)),N=Math.round(j.end*30),S=j.shots;let a=0;const o=[];
for(let i=1;i<S.length;i++){const f=Math.ceil(S[i].a*30-1e-6);if(f-a>=300&&S[i].pa===S[i].a||f-a>=300&&S[i].k!='w'){o.push([a,f]);a=f}}o.push([a,N]);console.log(o.map(q=>q.join('-')).join('\n'))
