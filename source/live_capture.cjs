// Production offline entry and normal animation loop, hiding only lettering for canvas capture.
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
  const tmp=path.join(require('os').tmpdir(),'capture-'+process.pid+'.html');
  const mask=fs.readFileSync(path.join(__dirname,'short_take.js'),'utf8').split('const hidden=[];')[1].split('let frameIndex')[0];
  const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  fs.writeFileSync(tmp,html.replace('await loadScene();',()=> 'await loadScene(); const hidden=[];'+mask));
  try{await page.goto(pathToFileURL(tmp).href)}finally{fs.unlinkSync(tmp)}
  await page.waitForFunction(()=>document.querySelector('#loading').hidden,null,{timeout:70000});
  await page.locator('#quality').click();
  await page.locator('#menu').getByRole('button',{name:'高清',exact:true}).click();
  const out=path.resolve(__dirname,'../film/Live.webm');
  fs.writeFileSync(out,Buffer.alloc(0));
  await page.exposeFunction('segment',data=>fs.appendFileSync(out,Buffer.from(data,'base64')));
  await page.evaluate(()=>{
   const recorder=new MediaRecorder(document.querySelector('#world').captureStream(30),{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:8700000});
   let chain=Promise.resolve();
   recorder.ondataavailable=e=>chain=chain.then(async()=>{
    if(!e.data.size)return;
    const reader=new FileReader();
    const b64=await new Promise(done=>{reader.onload=()=>done(reader.result.split(',')[1]);reader.readAsDataURL(e.data)});
    await window.segment(b64);
   });
   window.stopMovie=()=>new Promise(done=>{recorder.onstop=()=>chain.then(done);recorder.stop()});
   document.querySelector('#campusStart').addEventListener('click',()=>recorder.start(800),{once:true});
  });
  await page.locator('#campusStart').click();
  await page.locator('#rate').selectOption('1');await page.keyboard.press('h');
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
  await page.evaluate(()=>window.stopMovie());
  assert.deepEqual(log.rows.map(row=>row.stage),['晴天','晴转雪','雪天','雪转雨','雨天']);
  assert(log.rows[1].area.includes('主楼')&&log.rows[3].area.includes('弘毅堂'));
  assert(log.returned);assert.deepEqual(errors,[]);
  assert.equal(await page.locator('#speed').textContent(),'0.0');
  fs.writeFileSync(path.resolve(__dirname,'../comparison/browser-recording.json'),JSON.stringify({...log,errors},null,2));
  console.log(log);
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
