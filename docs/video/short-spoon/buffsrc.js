function eyeOne(x,y){ return `<ellipse cx="${x}" cy="${y}" rx="5" ry="6.4" fill="#3b2314"/><ellipse cx="${x}" cy="${y+2.2}" rx="3.6" ry="3.4" fill="#8a5a33"/><circle cx="${x+1.7}" cy="${y-2.3}" r="2.3" fill="#fff"/><circle cx="${x-1.6}" cy="${y+2.6}" r="1.05" fill="#fff"/>`; }
function eyesSvg(mood,y,l,r){
  if(mood==="cheer"||mood==="party") return `<path d="M${l-6} ${y}q6-7 12 0M${r-6} ${y}q6-7 12 0" stroke="#0a0a0a" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
  if(mood==="sad") return eyeOne(l,y+1)+eyeOne(r,y+1)+`<path d="M${l-7} ${y-8}l9 3M${r+7} ${y-8}l-9 3" stroke="#0a0a0a" stroke-width="2.5" stroke-linecap="round"/>`;
  if(mood==="think") return eyeOne(l,y)+`<path d="M${r-5} ${y}h10" stroke="#0a0a0a" stroke-width="3.5" stroke-linecap="round"/>`;
  if(mood==="sleep") return `<path d="M${l-6} ${y-1}q6 6 12 0M${r-6} ${y-1}q6 6 12 0" stroke="#0a0a0a" stroke-width="3" fill="none" stroke-linecap="round"/>`;
  if(mood==="hi") return eyeOne(l,y)+`<path d="M${r-6} ${y+1}q6-7 12 0" stroke="#0a0a0a" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
  const br=mood==="warn"?`<path d="M${l-6} ${y-10}l9-2M${r+6} ${y-10}l-9-2" stroke="#0a0a0a" stroke-width="2.4" stroke-linecap="round"/>`:mood==="wow"?`<path d="M${l-5} ${y-11}q5-3 10 0M${r-5} ${y-11}q5-3 10 0" stroke="#0a0a0a" stroke-width="2.2" fill="none" stroke-linecap="round"/>`:"";
  return eyeOne(l,y)+eyeOne(r,y)+br;
}
