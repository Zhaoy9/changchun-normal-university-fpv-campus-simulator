// Drive the production tour controller in a local Edge tab at exact video frame intervals.
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {spawn}=require('node:child_process');
const {once}=require('node:events');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const [ffmpeg,mode='test',outputName='CCSFU-Full-Campus-Tour.mp4',skipSeconds='0']=process.argv.slice(2);
const framesPerSecond=24;
const directory=path.resolve(__dirname,'..'),comparison=path.join(directory,'comparison');
const temporary=path.join(os.tmpdir(),'changji-full-tour-'+process.pid+'.html');
const width=mode==='short'?1920:1280,height=mode==='short'?1080:720;
const driver=`
let tourTime=0,tourRemainder=0;
const captureInfo=()=>{
 const run=campusTour,track=run.path;
 camera.updateMatrixWorld();
 const view=[...config.boundary,...config.externalRoads.flatMap(r=>r[2])].map(([x,z])=>new V(x,0,z).project(camera).toArray());
 const skyline=config.buildings.map(([,name,x,z,w,d,h,a])=>{
  const sine=Math.sin(a*deg),cosine=Math.cos(a*deg);
  const bounds=[];
  for(const dx of [-w/2,w/2])for(const dz of [-d/2,d/2]){
   bounds.push(new V(x+dx*cosine+dz*sine,h,z-dx*sine+dz*cosine).project(camera).toArray())
  }
  return {name,extent:bounds.map(p=>Math.max(Math.abs(p[0]),Math.abs(p[1])))}
 });
 const focusClearance=nearby(P).some(o=>contact(P,o))||detailContact(P,true);
 return {s:run.metres,stage:run.stage,time:tourTime,velocity:velocity.toArray(),p:P.toArray(),
  camera:[camera.rotation.x,camera.rotation.y,camera.rotation.z,camera.fov],events:run.events,
  hold:run.hold,done:run.ready,paused:flight.paused,active:isCampusTour(),sector:track?.zones.findLast(s=>s.from<=run.metres)?.key,
  sky:{...tourWeather},roofMargin:1-Math.max(...skyline.flatMap(p=>p.extent)),
  margin:1-Math.max(...view.map(([x,z])=>Math.max(Math.abs(x),Math.abs(z)))),focusClearance};
};
window.tourCapture={
 advance:(dt,draw)=>{
  tourTime+=dt;tourRemainder+=dt;
  while(tourRemainder+1e-8>=dt0){integrate(dt0);tourRemainder-=dt0}
  if(isCampusTour())campusPose(dt);else pose(dt);
  if(draw)renderWorld(tourTime);
 },
 info:captureInfo,
 resetClock:()=>{tourTime=0;tourRemainder=0;},
 fit:(width,height)=>{renderer.setPixelRatio(1);renderer.setSize(width,height,false);camera.aspect=width/height;camera.updateProjectionMatrix();},
 image:()=>canvas.toDataURL('image/jpeg',.88).split(',')[1],
 tip:(x,z,h)=>{
  camera.position.set(x,h,z);camera.rotation.set(-Math.PI/2,0,0,'YXZ');
  camera.near=5;camera.fov=55;camera.updateProjectionMatrix();renderWorld(0);
  return canvas.toDataURL('image/png').split(',')[1];
 },
 pixels:()=>{
  const square=config.plaza;
  const ray=new T.Raycaster(new V(),new V(0,-1,0));
  const potential=scene.children.filter(c=>c.isMesh&&!Array.isArray(c.material)&&!['line','gold','StepFace','StepTop','RailCap','Pier','PaleGranite'].includes(c.material?.name));
  const samples=[];
  for(const dx of [-38.5,-33,-30,-14,0,14,30,33,38.5])for(const dz of [-20,-17,-9,0,9,14,16,19.9]){
   ray.ray.origin.set(square[0]+dx,1.7,square[1]+dz);
   const below=ray.intersectObjects(potential,false).find(hit=>hit.point.y<1.6);
   samples.push([dx,dz,below?.object.material.name])
  }
  return samples;
 },
 frames:(count,dt)=>{
  const result=[];
  for(let i=0;i<count;i++){
   window.tourCapture.advance(dt,true);
   result.push(window.tourCapture.image());
   if(campusTour.ready)break;
  }
  return {frames:result,state:captureInfo()};
 }
};
`;
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']});
 let encoder;
 try{
  const page=await browser.newPage({viewport:{width,height},offline:true}),errors=[];
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  page.on('pageerror',e=>errors.push(String(e)));
  const text=fs.readFileSync(path.join(directory,'index.html'),'utf8');
  const ready="renderWorld(0);$('loading').hidden=true;requestAnimationFrame(tick)";
  assert(text.includes(ready));
  const extra=mode==='short'?'window.installTake=()=>{\n'+fs.readFileSync(path.join(__dirname,'short_take.js'),'utf8')+'\n};':'';
  fs.writeFileSync(temporary,text.replace(ready,()=>driver+extra+";renderWorld(0);$('loading').hidden=true"));
  await page.goto(pathToFileURL(temporary).href);
  await page.waitForFunction(()=>document.querySelector('#loading').hidden,null,{timeout:60000});
  async function start(rate){
   await page.locator('#campusStart').click();
   await page.locator('#rate').selectOption(String(rate));
   await page.evaluate(()=>{window.tourCapture.resetClock();window.tourCapture.fit(innerWidth,innerHeight)});
  }
  const info=()=>page.evaluate(()=>window.tourCapture.info());
  const advance=(dt,draw=true)=>page.evaluate(([dt,draw])=>window.tourCapture.advance(dt,draw),[dt,draw]);
  const save=async name=>{
   const image=await page.evaluate(()=>{window.tourCapture.advance(0,true);return window.tourCapture.image()});
   fs.writeFileSync(path.join(comparison,name+'.jpg'),Buffer.from(image,'base64'));
  };
  const log=[];
  if(mode==='test'){
   for(const [label,x,z,h] of [['NE',755,-380,162],['SW',-343,495,241],['NW',-335,-410,149]]){
    const shot=await page.evaluate(args=>window.tourCapture.tip(...args),[x,z,h]);
    fs.writeFileSync(path.join(comparison,'new-loop'+label+'.png'),Buffer.from(shot,'base64'));
   }
   const asphalt=await page.evaluate(()=>window.tourCapture.pixels());
   assert(asphalt.every(p=>p[2]==='road'),JSON.stringify(asphalt));
   for(const [run,rate,size] of [[1,1,{width:1440,height:810}],[2,1.5,{width:393,height:852}]]){
    await page.setViewportSize(size);await start(rate);
    assert.equal((await info()).stage,'晴天');
    if(run===1){
     await advance(2);
     await page.locator('#pause').click();const held=await info();
     await advance(1.25);
     assert.equal((await info()).s,held.s);
     await page.locator('#pause').click();
    }
    const zones=new Set(),weather=new Set(),weatherSamples=[],checkpoints=[];
    let state;
    for(let i=0;i<1300;i++){
     await advance(.40,run===1?i%4===0:i%10===0);
     state=await info();
     assert.equal(state.focusClearance,false,JSON.stringify(state.p));
     zones.add(state.sector);weather.add(state.stage);
     const tag=state.stage==='晴转雪'?'snow':state.stage==='雪转雨'?'rain':null;
     if(state.sector==='return'&&Math.abs(state.p[0])<6){
      assert(state.stage==='雨天'&&state.sky.wet>.99&&state.p[1]<13);
      if(!checkpoints.includes('back')){
       checkpoints.push('back');if(run===1)await save('return-tower');
      }
     }
     if(tag){
      weatherSamples.push({stage:state.stage,s:state.s,sky:state.sky});
      if(run===1&&!checkpoints.includes(tag)){
       checkpoints.push(tag);await advance(.1,true);await save('transition-'+tag);
      }
     }
     if(state.done)break;
    }
    assert(state.done);assert(checkpoints.includes('back'));
    assert.deepEqual(state.events.map(e=>e.weather),['snow','rain']);
    assert(zones.size===12,JSON.stringify([...zones]));
    assert.deepEqual([...weather],['晴天','晴转雪','雪天','雪转雨','雨天']);
    assert.deepEqual(state.velocity,[0,0,0]);
    assert.equal(state.hold,5);
    assert(Math.abs(state.camera[0]+Math.PI/2)<.0001);
    assert(state.margin>.07&&state.roofMargin>.06,JSON.stringify(state));
    assert(weatherSamples.some(e=>e.stage==='晴转雪'&&e.sky.snow>.08&&e.sky.snow<.95));
    assert(weatherSamples.some(e=>e.stage==='雪转雨'&&e.sky.rain>.08&&e.sky.rain<.95&&e.sky.snow>.03));
    await advance(0,true);await save(run===1?'final-nadir':'final-nadir-mobile');
    log.push({rate,size,zones:[...zones],weather:[...weather],weatherSamples,state});
    await page.locator('#exitTour').click();
    assert.equal((await info()).active,false);
    const manual=(await info()).p;
    await page.keyboard.down('KeyW');await advance(.65);await page.keyboard.up('KeyW');
    const moved=(await info()).p;
    assert(Math.hypot(moved[0]-manual[0],moved[2]-manual[2])>.3,'manual W after exit');
    assert(Math.abs(moved[1]-manual[1])<6,'high exit stays at current altitude');
   }
   for(let k=0;k<2;k++){
    const a=log[0].state.events[k],b=log[1].state.events[k];
    assert(Math.hypot(...a.position.map((v,i)=>v-b.position[i]))<1e-6);
    for(const e of [a,b])assert(e.actual>=e.at && e.actual-e.at<.3);
    assert(Math.abs(log[0].state.events[k].time-log[1].state.events[k].time)>5);
   }
   await start(1);
   const replay=await info();
   assert.equal(replay.stage,'晴天');
   assert.equal(replay.events.length,0);
   assert.equal(replay.s,0);
   await page.locator('#exitTour').click();
   assert.deepEqual(errors,[]);
   fs.writeFileSync(path.join(comparison,'full-tour-tests.json'),JSON.stringify({asphalt,log,errors},null,2));
   console.log(log.map(({rate,state})=>({rate,time:state.time,events:state.events,hold:state.hold,margin:state.margin,position:state.p})));
  }else if(mode==='short'){
   await start(1);
   await page.evaluate(()=>document.body.classList.add('clean'));
   await page.evaluate(()=>window.installTake());
   const fps=30,frames=80*fps,track=[];
   const movie=path.join(directory,'film','Changji-FPV-80s.mp4');
   encoder=spawn(ffmpeg,['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
    '-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','17','-movflags','+faststart',movie],{stdio:['pipe','ignore','inherit']});
   const close=once(encoder,'close');encoder.stdin.on('error',err=>errors.push(err.message));
   for(let i=0;i<frames;i+=6){
    const batch=await page.evaluate(fps=>window.takeFrames(6,fps),fps);
    track.push(...batch.samples);
    for(const jpg of batch.frames){
     if(errors.length)throw Error(errors.join('; '));
     if(!encoder.stdin.write(Buffer.from(jpg,'base64')))await once(encoder.stdin,'drain');
    }
    if(i%90===0)console.log(i/fps,track.at(-1).stage,track.at(-1).xyz);
   }
   encoder.stdin.end();
   assert.equal((await close)[0],0);
   const {state,hidden,gateInscriptions}=await page.evaluate(()=>window.finishTake());
   fs.writeFileSync(path.join(directory,'film','trace.json'),JSON.stringify(track));
   fs.writeFileSync(path.join(directory,'film','verification.json'),JSON.stringify({frames,fps,width,height,seconds:80,state,hidden,gateInscriptions,errors},null,2));
   assert(state.done&&state.hold===5&&state.margin>.07);
   assert.deepEqual(state.events.map(m=>m.weather),['snow','rain']);assert.deepEqual(errors,[]);
  }else{
   assert(ffmpeg);
   await start(1.5);
   await page.evaluate(()=>document.body.classList.add('clean'));
   const skipped=Math.round(Number(skipSeconds)*framesPerSecond);
   assert(Number.isFinite(skipped)&&skipped>=0);
   if(skipped)await page.evaluate(([frames,fps])=>{
    for(let frame=0;frame<frames;frame++)window.tourCapture.advance(1/fps,false);
   },[skipped,framesPerSecond]);
   const movie=path.join(directory,'film',path.basename(outputName));
   encoder=spawn(ffmpeg,['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',String(framesPerSecond),'-vcodec','mjpeg','-i','pipe:0',
     '-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','20','-movflags','+faststart',movie],
     {stdio:['pipe','ignore','inherit']});
   const close=once(encoder,'close');encoder.stdin.on('error',err=>errors.push(err.message));
   let count=0,state,seen=new Set();
   do{
    const batch=await page.evaluate(fps=>window.tourCapture.frames(8,1/fps),framesPerSecond);
    state=batch.state;
    for(const jpeg of batch.frames){
     if(errors.length)throw new Error(errors.join('; '));
     if(!encoder.stdin.write(Buffer.from(jpeg,'base64')))await once(encoder.stdin,'drain');
     count++;
    }
    if(!seen.has(state.sector)){seen.add(state.sector);console.log(Math.round(count/framesPerSecond),'seconds',state.sector,state.stage)}
    if(count>framesPerSecond*400)throw new Error('Tour did not finish');
   }while(!state.done);
   encoder.stdin.end();
   const [exit]=await close;assert.equal(exit,0);
   assert.deepEqual(errors,[]);
   fs.writeFileSync(path.join(directory,'film','verification.json'),JSON.stringify({count,skipped,fps:framesPerSecond,width,height,seconds:count/framesPerSecond,rate:1.5,state,errors},null,2));
  }
 }finally{
  if(encoder&&!encoder.stdin.destroyed)encoder.stdin.end();
  fs.rmSync(temporary,{force:true});await browser.close()
 }
})().catch(e=>{console.error(e);process.exitCode=1});