// Continuous track in the campus model's metre grid. Old tours keep their own controller.
const campusTourIndex=config.routes.length;
const campusTour={active:false,path:null,metres:0,speed:0,hold:0,events:[],stage:'晴天',ready:false};
const isCampusTour=()=>flight.tour===campusTourIndex;
const smooth=(a,b,u)=>T.MathUtils.smoothstep(u,a,b);
function campusFrame(aspect){
 const xs=config.boundary.map(([x])=>x),zs=config.boundary.map(([,z])=>z);
 const west=Math.min(...xs),east=Math.max(...xs),north=Math.min(...zs),south=Math.max(...zs);
 const center=new V((west+east)/2,0,(north+south)/2);
 // Keep the original campus centre and include all three road corners in the last shot.
 const visible=config.externalRoads.flatMap(([,width,path])=>path.map(([x,z])=>[Math.abs(x-center.x)+width/2+4,Math.abs(z-center.z)+width/2+4]));
 const halfWidth=Math.max(...visible.map(v=>v[0])),halfDepth=Math.max(...visible.map(v=>v[1]));
 const fov=clamp(75+(1-aspect)*35,75,96);
 const altitude=Math.max(halfDepth,halfWidth/aspect)*1.12/Math.tan(fov*deg/2)+65;
 center.y=altitude;
 return {center,fov,halfWidth,halfDepth};
}
function buildCampusPath(aspect=camera.aspect){
 const frame=campusFrame(aspect),nodes=[],zones=[],events=[];
 for(const part of campusTourPlan){
  const first=nodes.length;
  for(const [x,y,z,limit,look] of part.points)nodes.push({p:new V(x,y,z),limit,look:look?new V(...look):null});
  zones.push({key:part.key,name:part.name,first,last:nodes.length-1});
  if(part.trigger)events.push({weather:part.trigger.weather,index:first+part.trigger.point,span:part.trigger.span});
 }
 const final=frame.center,climb=nodes.at(-1).p;
 nodes.push({p:new V(final.x-1.2,mix(climb.y,final.y,.48),final.z+.75),limit:32,look:null});
 nodes.push({p:new V(final.x,final.y,final.z),limit:0,look:null});
 const subdivisions=72;
 const curve=new T.CatmullRomCurve3(nodes.map(n=>n.p),false,'centripetal');
 curve.arcLengthDivisions=(nodes.length-1)*subdivisions;
 const lengths=curve.getLengths(curve.arcLengthDivisions),length=lengths.at(-1);
 const marks=nodes.map((_,i)=>lengths[i*subdivisions]);
 for(const zone of zones){zone.from=marks[zone.first];zone.to=marks[zone.last]}
 zones.at(-1).to=length;
 for(const event of events){
  event.at=marks[event.index];event.point=nodes[event.index].p.toArray();
 }
 const levelSpacing=1.4,levels=Math.ceil(length/levelSpacing),step=length/levels;
 const speedLimits=new Float32Array(levels+1);
 let k=0;
 for(let i=0;i<=levels;i++){
  const s=i*step;while(k<marks.length-2&&s>marks[k+1])k++;
  const cap=k===nodes.length-2?nodes[k].limit:mix(nodes[k].limit,nodes[k+1].limit,smooth(marks[k],marks[k+1],s));
  const before=curve.getTangentAt(Math.max(0,(s-3)/length)),after=curve.getTangentAt(Math.min(1,(s+3)/length));
  const turn=before.angleTo(after)/6;
  speedLimits[i]=Math.min(cap,Math.sqrt(8/Math.max(.002,turn)));
 }
 speedLimits[levels]=0;
 // Propagate acceleration and braking along the route before flying it.
 for(let i=1;i<=levels;i++)speedLimits[i]=Math.min(speedLimits[i],Math.sqrt(speedLimits[i-1]**2+2*4.6*step));
 for(let i=levels-1;i>=0;i--)speedLimits[i]=Math.min(speedLimits[i],Math.sqrt(speedLimits[i+1]**2+2*5.2*step));
 return {nodes,curve,marks,length,zones,events,speedLimits,step,frame};
}
function startCampusTour(){
 const path=buildCampusPath();
 Object.assign(campusTour,{active:true,path,metres:0,speed:0,hold:0,events:[],stage:'晴天',ready:false});
 Object.assign(flight,{tour:campusTourIndex,elapsed:0,progress:0,paused:false,boost:false,impact:0,yawRate:0,rollRate:0,pitchRate:0});
 state.weather=0;state.night=false;state.dusk=false;
 if($('dusk'))$('dusk').checked=false;
 keys.clear();document.exitPointerLock?.();
 applyEnvironment();setCampusWeather(path,0,0);
 stepCampusTour(0);campusPose(0,true);
 syncUI();
}
function stepCampusTour(dt){
 if(flight.paused)return;
 const run=campusTour,p=run.path;
 if(run.metres<p.length){
  const pos=run.metres/p.step,i=Math.min(p.speedLimits.length-2,Math.floor(pos));
  const localLimit=mix(p.speedLimits[i],p.speedLimits[i+1],pos-i)*flight.rate;
  const stopLimit=Math.sqrt(2*5.1*(p.length-run.metres));
  const requested=Math.min(localLimit,stopLimit);
  run.speed+=clamp(requested-run.speed,-7.2*dt,6*dt);
  if(!dt&&run.metres===0)run.speed=0;
  run.metres=Math.min(p.length,run.metres+Math.max(.32,run.speed)*dt);
  if(p.length-run.metres<.025)run.metres=p.length;
  for(const marker of p.events){
   if(run.metres>=marker.at&&!run.events.some(e=>e.weather===marker.weather)){
    run.events.push({weather:marker.weather,at:marker.at,actual:run.metres,time:flight.elapsed,position:p.curve.getPointAt(marker.at/p.length).toArray()});
   }
  }
  P.copy(p.curve.getPointAt(run.metres/p.length));
  velocity.copy(p.curve.getTangentAt(run.metres/p.length)).multiplyScalar(run.speed);
 }else{
  run.hold=Math.min(5,run.hold+dt);run.speed=0;velocity.set(0,0,0);P.copy(p.frame.center);
 }
 if(run.metres>=p.length){
  run.speed=0;velocity.set(0,0,0);
 }
 flight.progress=run.metres/p.length;
 if(run.hold>=5){
  run.ready=true;flight.paused=true;syncUI();
 }
}
function campusPose(dt,snap=false){
 const run=campusTour,path=run.path,s=run.metres,length=path.length;
 if(flight.paused&&!snap)dt=0;
 let i=0;while(i<path.marks.length-2&&path.marks[i+1]<s)i++;
 const f=flight,lookAhead=10+run.speed*.74;
 const focus=path.curve.getPointAt(clamp((s+lookAhead)/length,0,1));
 const lookA=path.nodes[i].look,lookB=path.nodes[i+1].look;
 const foci=smooth(path.marks[i],path.marks[i+1],s);
 if(lookA&&lookB)focus.lerp(lookA.clone().lerp(lookB,foci),.86);
 else if(lookA)focus.lerp(lookA,.86*(1-foci));
 else if(lookB)focus.lerp(lookB,.86*foci);
 focus.sub(P);
 const tangent=path.curve.getTangentAt(clamp(s/length,0,1)),out=path.curve.getTangentAt(clamp((s+14)/length,0,1));
 const top=smooth(path.zones.at(-1).from, length-23,s);
 const flatDirection=new V(tangent.x,0,tangent.z),nextDirection=new V(out.x,0,out.z);
 const bank=flatDirection.lengthSq()>.01&&nextDirection.lengthSq()>.01
  ?clamp((tangent.z*out.x-tangent.x*out.z)*.51*(.37+run.speed/40),-.19,.19):0;
 let yaw=Math.atan2(-focus.x,-focus.z);
 const desiredPitch=clamp(Math.atan2(focus.y,Math.hypot(focus.x,focus.z)),-.68,.37);
 // Rise facing the main facade, then ease to north before the vertical hold.
 let pitch=desiredPitch;
 const lift=path.zones.at(-1).from;
 if(s>=lift){
  const anchor=path.nodes[path.zones.at(-1).first];
  const join=smooth(lift,lift+48,s);
  const heading=Math.atan2(anchor.p.x-anchor.look.x,anchor.p.z-anchor.look.z);
  const north=smooth(lift+15,Math.min(length-36,lift+390),s);
  yaw+=angleDiff(heading*(1-north),yaw)*join;
  const down=smooth(lift,Math.min(length-22,lift+485),s);
  pitch=mix(mix(desiredPitch,-.62,join),-Math.PI/2,down);
 }
 const poseBlend=1-Math.exp(-7*dt);
 if(snap||s>=length-7){
  f.yaw=yaw;f.look=pitch;f.roll=bank*(1-top);
 }else{
  f.yaw+=clamp(angleDiff(yaw,f.yaw)*poseBlend,-1.36*dt,1.36*dt);
  f.look+=clamp((pitch-f.look)*poseBlend,-.92*dt,.92*dt);
  f.roll+=clamp((bank*(1-top)-f.roll)*poseBlend,-.86*dt,.86*dt);
 }
 f.pitch=0;
 camera.position.copy(P);camera.rotation.set(f.look,f.yaw,f.roll,'YXZ');
 const needed=2*Math.atan(Math.max(path.frame.halfDepth,path.frame.halfWidth/camera.aspect)*1.12/(path.frame.center.y-65))/deg;
 camera.fov=mix(state.wide+Math.min(5,run.speed*.13),Math.max(path.frame.fov,needed),top);
 camera.far=Math.max(1700,P.y+500);
 camera.near=mix(.21,19,smooth(95,395,P.y));
 camera.updateProjectionMatrix();
 setCampusWeather(path,s,P.y);
}
function endCampusTour(){
 if(!campusTour.active)return;
 campusTour.active=false;
 camera.near=.21;camera.far=Math.max(1700,P.y+500);camera.updateProjectionMatrix();
 setStaticCampusWeather();
}
