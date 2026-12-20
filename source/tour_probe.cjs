const {chromium}=require('playwright'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const entry=path.resolve(__dirname,'../index.html'), out=path.resolve(__dirname,'../comparison');
const temp=path.join(os.tmpdir(),'changji-tour-probe-'+process.pid+'.html');
const hook=`
window.scanCampus=(aspect)=>{
 const stats=[];
 for(const rate of [1,1.5,2]){
  flight.rate=rate;startCampusTour();
  const q=camera.quaternion.clone();let max=0,count=0,back=false;
  while(!campusTour.ready && count<20000){
   for(let i=0;i<4;i++)integrate(dt0);campusPose(1/30);
   const turn=q.angleTo(camera.quaternion)/deg;
   if(turn>max)max=turn;
   q.copy(camera.quaternion);count++;
   if(campusTour.stage==='雨天'&&Math.abs(P.x)<3&&P.y<11&&P.z<-40){
    const entry=new V(0,6,-14);
    const aim=camera.getWorldDirection(new V()).angleTo(entry.sub(P))/deg;
    if(aim<camera.fov/2)back=true;
   }
  }
  stats.push({rate,count,maxAngleDegreesPerFrame:max,mainEntranceInRain:back,done:campusTour.ready})
 }
 const path=buildCampusPath(aspect),bad=[];
 for(let distance=0;distance<=path.length;distance+=.5){
  const point=path.curve.getPointAt(distance/path.length);
  const hit=nearby(point).filter(o=>contact(point,o));
  const detail=detailContact(point,true);
  if(hit.length||detail){
   let node=0;
   while(node<path.marks.length-2&&path.marks[node+1]<distance)node++;
   bad.push({distance:+distance.toFixed(1),node,zone:path.zones.findLast(z=>z.first<=node).key,
    names:hit.map(o=>o.name).concat(detail?['mesh']:[]),p:point.toArray()});
  }
 }
 return {stats,length:path.length,events:path.events,zones:path.zones,bad,
  frame:[...path.frame.center,path.frame.fov],points:path.curve.getSpacedPoints(920).map(p=>p.toArray()),maxSpeed:Math.max(...path.speedLimits)};
};`;
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:810},offline:true}),errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  const source=fs.readFileSync(entry,'utf8');
  fs.writeFileSync(temp,source.replace('await loadScene();',hook+'await loadScene();'));
  await page.goto(pathToFileURL(temp).href);
  await page.waitForFunction(()=>document.querySelector('#loading').hidden,null,{timeout:60000});
  await page.locator('#campusStart').click();
  await page.waitForTimeout(500);
  const report=await page.evaluate(()=>window.scanCampus(16/9));
  fs.writeFileSync(path.join(out,'route-probe.json'),JSON.stringify({...report,errors},null,2));
  const sections=Object.fromEntries(report.zones.map(z=>[z.key,[]]));
  for(const row of report.bad)if(!sections[row.zone].some(r=>r.node===row.node))sections[row.zone].push(row);
  console.log(JSON.stringify({stats:report.stats,length:report.length,events:report.events,frame:report.frame,hits:report.bad.length,sections,errors},null,2));
 }finally{fs.rmSync(temp,{force:true});await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
