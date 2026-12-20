// Deterministic recording from the packaged campus. Only the temporary page gains camera controls.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const os = require('node:os');
const shots = require('./film_route.json');
const [ffmpeg, mode='full'] = process.argv.slice(2);
const preview = mode === 'preview';
const fps = 30, width = 1600, height = 900;
const duration = shots.reduce((sum, shot) => sum + shot.seconds, 0);
const root = path.resolve(__dirname,'..');
const folder = path.join(root,'film');
fs.mkdirSync(folder,{recursive:true});
function controls(){
 return `
 const reel=${JSON.stringify(shots)}.map(shot=>({
  ...shot,
  motion:new T.CatmullRomCurve3(shot.path.map(p=>new V(...p))),
  gaze:new T.CatmullRomCurve3(shot.look.map(p=>new V(...p))),
 }));
 const plate=document.createElement('canvas');
 plate.width=${width};plate.height=${height};
 const ink=plate.getContext('2d',{alpha:false});
 function filmCamera(shot,u){
  const position=shot.motion.getPoint(u);
  camera.position.copy(position);
  camera.lookAt(shot.gaze.getPoint(u));
  const rolls=shot.roll,sw=u*(rolls.length-1),i=Math.min(rolls.length-2,Math.floor(sw)),p=sw-i;
  const roll=T.MathUtils.lerp(rolls[i],rolls[i+1],p*p*(3-2*p));
  camera.rotateZ(deg*roll);camera.fov=shot.fov;camera.updateProjectionMatrix();
  return position;
 }
 function title(y,line,sub,opacity){
  ink.globalAlpha=opacity;
  const bg=ink.createLinearGradient(0,0,0,plate.height);
  bg.addColorStop(0,'#0000');bg.addColorStop(.49,'#0000');bg.addColorStop(1,'#081114cc');
  ink.fillStyle=bg;ink.fillRect(0,0,plate.width,plate.height);
  ink.fillStyle='#fff';ink.textBaseline='top';
  ink.font='600 51px "Microsoft YaHei", sans-serif';ink.fillText(line,78,y);
  ink.font='400 21px "Microsoft YaHei", sans-serif';ink.fillStyle='#e0eae6';ink.fillText(sub,81,y+73);
  ink.globalAlpha=1;
 }
 window.reelProbe=()=>{
  const blocked=[];
  for(const shot of reel){
   for(let i=0;i<=180;i++){
    const p=shot.motion.getPoint(i/180);
    if(nearby(p).some(o=>contact(p,o))||detailContact(p,true))blocked.push([shot.name,i/180,p.toArray()]);
   }
  }
  return blocked;
 };
 window.reelFrame=(time)=>{
  let start=0,shot=reel[0];
  for(const candidate of reel){
   shot=candidate;
   if(time<start+candidate.seconds)break;
   start+=candidate.seconds;
  }
  const u=clamp((time-start)/shot.seconds,0,1);
  filmCamera(shot,u);renderWorld(time);
  ink.drawImage(canvas,0,0,${width},${height});
  if(time<4.3)title(691,'长春师范大学','长吉校区  /  FPV 模拟飞行',Math.min(1,time*2,(4.3-time)*1.6));
  if(time>40.5)title(699,'长吉校区','三维模拟飞行',Math.min(1,(time-40.5)*1.5));
  const fade=Math.min(1,(time+.032)/.46,(${duration}-time)/.68);
  if(fade<1){ink.fillStyle='rgba(8,14,15,'+(1-fade)+')';ink.fillRect(0,0,plate.width,plate.height)}
  return plate.toDataURL('image/jpeg',.93).slice(23);
 };
 state.quality=2;applyEnvironment();renderer.setPixelRatio(1);renderer.setSize(${width},${height},false);
 `;
}
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']});
 const temporary=path.join(os.tmpdir(),'changji-fpv-'+process.pid+'.html');
 let encoder;
 try{
  const page=await browser.newPage({viewport:{width,height},offline:true});
  const errors=[];
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  page.on('pageerror',e=>errors.push(String(e)));
  const entry=fs.readFileSync(path.join(root,'index.html'),'utf8');
  const init="renderWorld(0);$('loading').hidden=true;requestAnimationFrame(tick)";
  if(!entry.includes(init))throw new Error('Offline entry ready hook was not found');
  fs.writeFileSync(temporary,entry.replace(init,controls()+";renderWorld(0);$('loading').hidden=true"));
  await page.goto(pathToFileURL(temporary).href,{timeout:90000});
  await page.waitForFunction(()=>document.querySelector('#loading').hidden,null,{timeout:60000});
  const collisions=await page.evaluate(()=>window.reelProbe());
  if(collisions.length)throw new Error('Film route intersections '+JSON.stringify(collisions.slice(0,35)));
  if(preview){
   const timestamps=[2.5,6,9.5,13.7,16.2,19.4,22.6,26.3,31.4,34.7,38.3,43];
   for(const t of timestamps){
    const jpeg=await page.evaluate(time=>window.reelFrame(time),t);
    fs.writeFileSync(path.join(folder,'check-'+t.toFixed(1)+'.jpg'),Buffer.from(jpeg,'base64'));
   }
  }else{
   const target=path.join(folder,'CCSFU-Changji-FPV-45s.mp4');
   encoder=spawn(ffmpeg,['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
    '-f','lavfi','-i','anoisesrc=c=brown:a=0.22:r=48000','-af','highpass=f=110,lowpass=f=630,volume=0.38,afade=t=in:d=0.65,afade=t=out:st=43.5:d=1.5',
    '-c:v','libx264','-preset','fast','-crf','18','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-t',String(duration),'-movflags','+faststart',target],{stdio:['pipe','ignore','inherit']});
   const terminated=once(encoder,'close');
   encoder.stdin.on('error',e=>errors.push(e.message));
   for(let frame=0;frame<duration*fps;frame+=6){
    const end=Math.min(frame+6,duration*fps);
    const frames=await page.evaluate(([start,end,fps])=>Array.from({length:end-start},(_,i)=>window.reelFrame((start+i)/fps)),[frame,end,fps]);
    for(const jpeg of frames){
     if(errors.length)throw new Error(errors.join('\n'));
     if(!encoder.stdin.write(Buffer.from(jpeg,'base64')))await once(encoder.stdin,'drain');
    }
    if(frame%(fps*5)===0)console.log('Encoded',frame/fps,'/',duration,'seconds');
   }
   encoder.stdin.end();
   const [code]=await terminated;
   if(code!==0)throw new Error('Video encoder exited with status '+code);
   fs.writeFileSync(path.join(folder,'verification.json'),JSON.stringify({duration,fps,width,height,frames:duration*fps,pathIntersections:collisions,rendererErrors:errors},null,2));
  }
  if(errors.length)throw new Error(errors.join('\n'));
 }finally{
  if(encoder&&!encoder.stdin.destroyed)encoder.stdin.end();
  fs.rmSync(temporary,{force:true});await browser.close();
 }
})().catch(e=>{console.error(e);process.exitCode=1});
