const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+__dirname+'/cert.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(1200);
await p.pdf({path:__dirname+'/certificate.pdf',format:'A4',printBackground:true,preferCSSPageSize:true});
await p.setViewportSize({width:794,height:1123});await p.screenshot({path:__dirname+'/certificate_prev.png'});
const p2=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:3.125});await p2.goto('file://'+__dirname+'/cert.html');await p2.evaluate(()=>document.fonts.ready);await p2.waitForTimeout(1200);await p2.screenshot({path:__dirname+'/certificate.png'});
await b.close()})();
