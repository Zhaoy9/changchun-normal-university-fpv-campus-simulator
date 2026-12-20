// Unmodified offline entry, using the browser's normal animation loop and visible controls.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:720},offline:true});
  const errors=[];
  page.on('pageerror',error=>errors.push(String(error)));
  page.on('console',message=>{if(message.type()==='error')errors.push(message.text())});
  await page.goto(pathToFileURL(path.resolve(__dirname,'../index.html')).href);
  await page.waitForFunction(()=>document.querySelector('#loading').hidden,null,{timeout:70000});
  await page.locator('#quality').click();
  await page.getByRole('button',{name:'流畅'}).click();
  await page.locator('#campusStart').click();
  await page.locator('#rate').selectOption('2');
  const log=await page.evaluate(()=>new Promise((resolve,reject)=>{
   const start=performance.now(), rows=[];
   let lastStage='',last=0,active=true,returned=false;const stats={};
   function measure(now){
    const key=document.querySelector('#weather span').textContent;
    if(last)(stats[key]??=[]).push(now-last);last=now;
    if(active)requestAnimationFrame(measure);
   }
   requestAnimationFrame(measure);
   const tick=()=>{
    const time=(performance.now()-start)/1000;
    const stage=document.querySelector('#weather span').textContent;
    if(lastStage!==stage){
     rows.push({stage,time,area:document.querySelector('#distance').textContent,progress:+document.querySelector('#progress').value});
     lastStage=stage;
    }
    if(document.querySelector('#distance').textContent.includes('雨中返航')&&stage==='雨天')returned=true;
    if(document.querySelector('#mode').textContent==='巡游完成'){
     active=false;const frames={};
     for(const [k,d] of Object.entries(stats)){
      d.sort((a,b)=>a-b);frames[k]={n:d.length,p50:d[Math.floor(d.length*.5)],p95:d[Math.floor(d.length*.95)],max:d.at(-1)};
     }
     resolve({time,rows,returned,frames});return
    }
    if(time>385){reject(new Error('Normal browser playback exceeded expected duration'));return}
    setTimeout(tick,95);
   };
   tick()
  }));
  assert.deepEqual(log.rows.map(row=>row.stage),['晴天','晴转雪','雪天','雪转雨','雨天']);
  assert(log.rows[1].area.includes('主楼')&&log.rows[3].area.includes('弘毅堂'));
  assert(log.returned);assert.deepEqual(errors,[]);
  assert.equal(await page.locator('#speed').textContent(),'0.0');
  fs.writeFileSync(path.resolve(__dirname,'../comparison/browser-live.json'),JSON.stringify({...log,errors},null,2));
  console.log(log);
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
