const {chromium}=require('playwright'),path=require('path'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
(async()=>{
const b=await chromium.launch({channel:'msedge',headless:true});
try{
 const p=await b.newPage({viewport:{width:1600,height:900}}),errs=[];
 p.on('pageerror',e=>errs.push(String(e)));
 p.on('request',r=>{if(/^https?:/.test(r.url()))errs.push(r.url())});
 await p.goto(pathToFileURL(path.resolve(__dirname,'../index.html')).href);
 await p.locator('#loading').waitFor({state:'hidden',timeout:90000});
 await p.locator('#settings').click();
 await p.locator('#spawn').selectOption({label:'主楼 · 正阶'});
 await p.waitForTimeout(980);
 assert.equal(await p.locator('#spawn option:checked').textContent(),'主楼 · 正阶');
 await p.mouse.move(35,160);
 await p.screenshot({path:path.resolve(__dirname,'../comparison/main-play.png')});
 assert.deepEqual(errs,[]);
 console.log('Uninstrumented offline entry ok');
}finally{await b.close()}
})()
