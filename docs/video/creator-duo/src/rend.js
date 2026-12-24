const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
const D=__dirname,tl=JSON.parse(fs.readFileSync(D+'/tl.json','utf8'));
const [mode,a,b,out]=process.argv.slice(2);
(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
 const errs=[];p.on('pageerror',e=>errs.push(String(e)));
 await p.goto('file://'+D+'/stage.html');await p.evaluate(async tl=>{await init(tl);for(const w of [500,600,700,800,900])await document.fonts.load(w+' 60px K');await document.fonts.ready},tl);
 const wait=()=>p.evaluate(()=>Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r}))).then(()=>window.__pre||0).then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))));
 if(mode==='prev'){fs.mkdirSync(D+'/prev',{recursive:true});for(const t of a.split(',').map(Number)){await p.evaluate(t=>S(t),t);await wait();
   await p.screenshot({path:`${D}/prev/p${t}.jpg`,type:'jpeg',quality:80});}}
 else{const f0=+a,f1=+b;
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-r','30',out],{stdio:['pipe','inherit','inherit']});
  for(let f=f0;f<f1;f++){await p.evaluate(f=>Rf(f),f);await wait();const buf=await p.screenshot({type:'jpeg',quality:93});
   if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if((f-f0)%300===0)console.log(out,f-f0,'/',f1-f0);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));}
 console.log('errors',errs.length,errs.slice(0,3));await br.close();})();
