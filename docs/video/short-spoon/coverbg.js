const {chromium}=require('playwright');const fs=require('fs');const tl=JSON.parse(fs.readFileSync(__dirname+'/tl4.json','utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/stage4.html');await p.evaluate(async tl=>{await init(tl);await document.fonts.ready},tl);
await p.evaluate(()=>{R(198);document.querySelector('.cap').style.display='none';});await p.screenshot({path:__dirname+'/img/cover_bg.jpg',type:'jpeg',quality:93});await b.close();})();
