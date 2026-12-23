const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
const D=__dirname, tl=JSON.parse(fs.readFileSync(D+'/'+process.env.TL,'utf8'));
const mode=process.argv[2]; // "prev f1,f2,..." or "full out.mp4"
(async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 const errs=[];p.on('pageerror',e=>errs.push(String(e)));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('file://'+D+'/stage7.html');await p.evaluate(async tl=>{await init(tl);await document.fonts.ready},tl);
 await p.evaluate(()=>document.fonts.load('700 70px Anuphan'));
 if(mode==='prev'){ for(const f of process.argv[3].split(',').map(Number)){await p.evaluate(f=>R(f),f);await p.screenshot({path:D+`/prev/${process.env.TL.split('_')[0]}${f}.jpg`,type:'jpeg',quality:80});} }
 else { const n=Math.round(tl.total*tl.fps);
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(tl.fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',D+'/'+process.argv[3]],{stdio:['pipe','inherit','inherit']});
  for(let f=0;f<n;f++){await p.evaluate(f=>R(f),f);const buf=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(f%300===0)console.log('frame',f,'/',n);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r)); }
 console.log('errors',errs.length,errs.slice(0,5));await b.close();
})();
