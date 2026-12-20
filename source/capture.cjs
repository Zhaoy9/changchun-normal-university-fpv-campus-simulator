// Run with Node + Playwright on the same machine before and after building.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const cams=require('./cameras.json'), out=path.resolve(__dirname,'../comparison');
const [tag='new',mode='full']=process.argv.slice(2), file=path.resolve(__dirname,tag=='old'?'../previous/index.html':'../index.html');
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']});
 try{
 const p=await b.newPage({viewport:{width:1440,height:810}}),errors=[];
 p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(-900));console.log(errors.at(-1))}});
 p.on('pageerror',m=>{errors.push(String(m));console.log(m)});
 const tmp=path.join(require('os').tmpdir(),'fpv-qa-'+process.pid+'.html'),url=pathToFileURL(tmp).href;
 fs.writeFileSync(tmp,fs.readFileSync(file,'utf8').replace("await loadScene();initFountains();","window.testReceiver=(n,off)=>{if(off){window.saveStrength=localLights[n].value;localLights[n].value=0}else localLights[n].value=window.saveStrength};window.qaCamera=v=>{config.spawns[0]=['QA',...v];spawnAt(0)};await loadScene();initFountains();"));
 process.on('exit',()=>fs.unlinkSync(tmp));
 const start=Date.now();await p.goto(url,{timeout:90000});
 await p.waitForFunction(()=>document.querySelector('#loading').hidden,null,{timeout:90000});
 const stats={file:path.basename(file),bytes:fs.statSync(file).size,load_ms:Date.now()-start,edge:b.version(),errors,
 device:await p.evaluate(()=>{let gl=document.querySelector('#world').getContext('webgl2');return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)})};
 console.log(stats);
 const shot=async name=>{await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))));await p.screenshot({path:path.join(out,tag+'-'+name+'.png'),timeout:60000})};
 if(mode!=='bench'){
 await p.keyboard.press('h');
 if(mode!=='decks')for(const [name,c] of Object.entries(cams)){
  if(process.argv[4]&&!(process.argv[4]==='stairs'?name.startsWith('main'):process.argv[4].split(',').includes(name)))continue;
  if(tag==='pilot'&&!['quest','approach'].includes(name))continue;
  await p.evaluate(([x,y,z,tx,ty,tz])=>{
    const el=document.querySelector('#spawn');el.selectedIndex=0;el.dispatchEvent(new Event('change'));
    document.querySelector('#view').value=55;document.querySelector('#view').dispatchEvent(new Event('input'))
  },c);
  // Camera hook is only installed via the local Playwright route during QA.
  await p.evaluate(v=>window.qaCamera(v),c);await shot(name);
 }
 if(!process.argv[4]){
 await p.evaluate(()=>{const el=document.querySelector('#view');el.value=55;el.dispatchEvent(new Event('input'));document.querySelector('#day').click()});await p.waitForTimeout(2350);
 for(let k of ["avenue","curb","leftDeck","rightDeck","leftEdge","sixEast","questWalk","southGate","dormCross"]){
  await p.evaluate(v=>window.qaCamera(v),cams[k]);await p.waitForTimeout(700);await shot(k+'Night');
  if(tag==='new'&&['leftDeck','rightDeck','curb'].includes(k)){
   const what=k==='curb'?'lamps':'edge';
   await p.evaluate(n=>window.testReceiver(n,true),what);await shot(k+'NoSpill');
   await p.evaluate(n=>window.testReceiver(n,false),what)
  }
 }
 await p.evaluate(()=>document.querySelector('#day').click())
 }
 await p.keyboard.press('h');
 }
 if(mode!=='shots'&&mode!=='decks'){
 await p.evaluate(()=>{const v=document.querySelector('#view');v.value=65;v.dispatchEvent(new Event('input'))});
 for(let quality of [1,2]){
 const result=await p.evaluate(async q=>{
 const frame=()=>new Promise(r=>requestAnimationFrame(r));
 document.querySelector('#quality').click();document.querySelectorAll('#menu button')[q].click();
 const el=document.querySelector('#routeSelect');el.selectedIndex=3;el.dispatchEvent(new Event('change'));
 document.querySelector('#pause').click();
 const bar=document.querySelector('#progress'),seek=i=>{bar.value=Math.round(i*995/119);bar.dispatchEvent(new Event('input'))};
 for(let i=0;i<18;i++){seek(i*6);await frame()}
 let ts=[],t=await frame();
 for(let i=0;i<120;i++){seek(i);let n=await frame();ts.push(n-t);t=n}
 const canvas=document.querySelector('#world'),mean=ts.reduce((a,b)=>a+b)/ts.length;
 return {size:[canvas.width,canvas.height],mean,fps:1000/mean,p95:[...ts].sort((a,b)=>a-b)[113],ts}
 },quality);
 stats[quality]=result;console.log(quality,result.fps,result.mean,result.p95);
 fs.writeFileSync(path.join(out,tag+'.json'),JSON.stringify(stats,null,2))
 }
 }
 if(errors.length)process.exitCode=1
 }finally{await b.close()}
})()
