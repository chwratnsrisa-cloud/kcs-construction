// node lines.mjs : pulls the spoken text and cue positions out of eps.js -> lines.json (cues keep their character position in the line)
import E from './eps.js';import fs from 'fs';const o={};
for(const n in E){o[n]=E[n].L.map(s=>{let tag='';s=s.replace(/^\[(\w+)\] /,(m,a)=>{tag=a;return''});const c=[];let x='',i=0;s.replace(/\{\{(.*?)\}\}|([^{]+)/g,(m,q,t)=>{if(q!==undefined)c.push([x.length,q]);else x+=t});return{tag,x:x.trim(),c}})}
fs.writeFileSync('lines.json',JSON.stringify(o));for(const n in o){const L=o[n].map(l=>(l.tag?`[${l.tag}] `:'')+l.x);console.log(n,o[n].length,'lines',L.join('').length,'chars',o[n].reduce((a,l)=>a+l.c.length,0),'cues')}
if(process.argv[2])console.log(JSON.stringify(o[process.argv[2]].map(l=>(l.tag?`[${l.tag}] `:'')+l.x)))
