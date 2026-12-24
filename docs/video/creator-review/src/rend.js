const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
const D=__dirname,tl=JSON.parse(fs.readFileSync(D+'/tl.json','utf8'));
const [mode,a,b,out]=process.argv.slice(2);
(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
 const errs=[];p.on('pageerror',e=>errs.push(String(e)));
 await p.goto('file://'+D+'/ov.html');await p.evaluate(async tl=>{await init(tl);await document.fonts.load('800 60px Anuphan');await document.fonts.load('900 100px Anuphan');await document.fonts.ready},tl);
 const wait=()=>p.evaluate(()=>Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r}))));
 if(mode==='prev'){for(const t of a.split(',').map(Number)){await p.evaluate(t=>S(t),t);await wait();
   await p.screenshot({path:`${D}/prev/o${t}.png`,omitBackground:true});}}
 else{const f0=+a,f1=+b;
  const ff=spawn('ffmpeg',['-y','-v','error','-ss',String(f0/30),'-t',String((f1-f0)/30),'-i',D+'/base2.mp4','-f','image2pipe','-framerate','30','-c:v','png','-i','-',
   '-filter_complex','[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p','-c:v','libx264','-preset','medium','-crf','19','-r','30',out],{stdio:['pipe','inherit','inherit']});
  for(let f=f0;f<f1;f++){await p.evaluate(f=>Rf(f),f);await wait();const buf=await p.screenshot({omitBackground:true,type:'png'});
   if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if((f-f0)%300===0)console.log(out,f-f0,'/',f1-f0);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));}
 console.log('errors',errs.length,errs.slice(0,3));await br.close();})();
