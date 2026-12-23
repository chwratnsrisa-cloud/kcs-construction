const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});const e=[];p.on('pageerror',x=>e.push(String(x)));
for(const k of process.argv.slice(2)){await p.goto('file://'+__dirname+'/cover_'+k+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:__dirname+'/cover_'+k+'.jpg',type:'jpeg',quality:92});}console.log('errs',e);await b.close();})();
