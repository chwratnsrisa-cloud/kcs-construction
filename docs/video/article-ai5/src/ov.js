const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
for(const k of process.argv.slice(2)){await p.goto('file://'+__dirname+'/ov_'+k+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
await p.screenshot({path:__dirname+'/ov_'+k+'.png',omitBackground:true});}await b.close();})();