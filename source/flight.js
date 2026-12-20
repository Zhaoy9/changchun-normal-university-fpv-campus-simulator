// Y-up point mass with attitude-rate servos, altitude assistance and quadratic drag.
const keys=new Set(),P=new V(),velocity=new V(),body=new T.Euler(0,0,0,'YXZ'),thrust=new V(),tmp=new V();
const flight={yaw:0,pitch:0,roll:0,look:0,yawRate:0,pitchRate:0,rollRate:0,boost:false,tour:-1,paused:false,progress:0,rate:1,elapsed:0,impact:0};
let manualCeiling=235;
const dt0=1/120, radius=.31,colliders=[],grid=new Map();
function addSolid(x,z,w,d,h,a=0,bottom=0,name='设施'){
 const key={x,z,w:w/2,d:d/2,h,bottom,c:Math.cos(deg*a),s:Math.sin(deg*a),name},extent=Math.hypot(w,d)/2+1;
 colliders.push(key);
 for(let i=Math.floor((x-extent)/24);i<=Math.floor((x+extent)/24);i++)
 for(let j=Math.floor((z-extent)/24);j<=Math.floor((z+extent)/24);j++){
  let index=i*1000+j;if(!grid.has(index))grid.set(index,[]);grid.get(index).push(key)
 }
}
for(let [kind,name,x,z,w,d,h,a] of config.buildings){
 const storefront=config.shopFloors.find(r=>r.kind===kind);
 if(storefront){
  const {floor,setback}=storefront,rad=a*deg;
  addSolid(x,z,w,d,h+.24,a,floor,name);
  addSolid(x-setback*.5*Math.sin(rad),z-setback*.5*Math.cos(rad),w,d-setback,floor,a,0,name+'首层');
  continue
 }
 if(kind==='gym'){
  addSolid(x,z,156,26,12.11,a,0,name);
  addSolid(x,z,44.6,26.6,15.84,a,12.11,name);continue
 }
 if(kind==='old'){addSolid(x,z,w*39/43,d*41/44,16.7,a,0,name);continue}
 if(kind==='tower'){addSolid(x,z,53,26,60,a,0,name);for(const sign of [-1,1]){addSolid(x+sign*29,z,6,27,62,a,0,name);addSolid(x+sign*29,z,5.7,21,65.1,a,62,name)}continue}
 if(kind==='hall'){
  for(const [v,W,D,H] of [[0,35.7,36.5,1.02],[-12,35.42,12.28,8.56],[5.76,30.68,24.58,9.365],[13.36,26.24,9.68,12.62]])
   addSolid(x+v*Math.sin(a*deg),z+v*Math.cos(a*deg),W,D,H,a,0,name);
  continue
 }
 if(kind==='library'){
  addSolid(x,z-4.5,w,28,22,a,0,name);for(let t of [-1,1])addSolid(x+t*22.6,z+14,18,9,13.5,a,0,name);
 }else{
  addSolid(x,z,w+.26,d+.26,h+.32,a,0,name)
  // Tower steps, rails and canopy are indexed directly from the GLB.
  if(kind!=='tower'&&kind!=='gym')addSolid(x,z,Math.min(w,8),Math.min(d,8),h+1.5,a,h,'屋面')
 }
}
for(let [x,z,r,h,d] of generated.obstacles)addSolid(x,z,d?r:r*2,d||r*2,h);
for(let [x,z,n,s,h] of generated.trees){
 if(n.startsWith('salix')){addSolid(x,z,.4*s,.4*s,7.6*h,0,0,'柳干');continue}
 addSolid(x,z,.47*s,.47*s,h*9,0,0,'树干');let d=s*(n==='poplar'?3.2:4.1);addSolid(x,z,d,d,(n==='maple'?10.5:13)*h,0,(n==='fir'?3.4:4.6)*h,n==='fir'?'常绿树冠':'树冠')
}
let [gx,gz]=config.gate;
addSolid(gx-11,gz+3,5.15,4.19,3.18,0,0,'南门保安室');
// Pavilion roof, posts, deck and rock silhouettes use exported triangles.
function nearby(p){return grid.get(Math.floor(p.x/24)*1000+Math.floor(p.z/24))||[]}
function contact(p,o){
 if(o.name==='树冠'&&flora.season===3)return;
 if(p.y>=o.h+radius||p.y<=o.bottom-radius)return;
 const dx=p.x-o.x,dz=p.z-o.z,u=dx*o.c-dz*o.s,v=dx*o.s+dz*o.c;
 let a=o.w+radius-Math.abs(u),b=o.d+radius-Math.abs(v);
 if(a<=0||b<=0)return;
 let c=o.h+radius-p.y,d=p.y-o.bottom+radius;
 if(c<Math.min(a,b,d))return [0,1,0,c];
 if(d<Math.min(a,b))return [0,-1,0,d];
 if(a<b)return [o.c*Math.sign(u||1),0,-o.s*Math.sign(u||1),a];
 return [o.s*Math.sign(v||1),0,o.c*Math.sign(v||1),b]
}
function hit(nx,ny,nz,depth){
 let n=tmp.set(nx,ny,nz);P.addScaledVector(n,depth+.0001);let dot=velocity.dot(n);
 if(dot<0){
  velocity.addScaledVector(n,-1.28*dot).multiplyScalar(.83);
  if(dot<-1.6){flight.impact=Math.min(-dot/13,1);flight.rollRate+=clamp((nx+nz)*dot*.06,-1.1,1.1)}
 }
}
// Small solids (railings, pavilion, lamp arms, eaves) are queried against exported triangles.
// Coordinates are baked once, then each physics step touches only the closest 8 m grid cell.
const detailCells=new Map(),probe=new T.Triangle(),closest=new V();
function indexDetail(m){
 const pos=m.geometry.attributes.position,indices=m.geometry.index;if(!indices)return;
 if(/^(maple|poplar|fir|salix\d+|terrain)_/.test(m.name)||/^(TerrainGrass|grass|paving|road|water|leaf|pine|willow|winterTwig|windows|curtain|warm)$/.test(m.material.name))return;
 const vertices=new Float32Array(pos.count*3);
 for(let j=0;j<pos.count;j++)tmp.fromBufferAttribute(pos,j).applyMatrix4(m.matrixWorld).toArray(vertices,j*3);
 for(let j=0;j<indices.count;j+=3){
  let a=indices.getX(j)*3,b=indices.getX(j+1)*3,c=indices.getX(j+2)*3;
  let yh=Math.max(vertices[a+1],vertices[b+1],vertices[c+1]);if(yh<.18)continue;
  let xl=Math.min(vertices[a],vertices[b],vertices[c])-radius,xh=Math.max(vertices[a],vertices[b],vertices[c])+radius;
  let zl=Math.min(vertices[a+2],vertices[b+2],vertices[c+2])-radius,zh=Math.max(vertices[a+2],vertices[b+2],vertices[c+2])+radius;
  let yl=Math.min(vertices[a+1],vertices[b+1],vertices[c+1])-radius;
  let item={a,b,c,vertices,xl,xh,yl,yh:yh+radius,zl,zh};
  for(let i=Math.floor(xl/8);i<=Math.floor(xh/8);i++)for(let k=Math.floor(zl/8);k<=Math.floor(zh/8);k++){
   let idx=i*1000+k;if(!detailCells.has(idx))detailCells.set(idx,[]);detailCells.get(idx).push(item)
  }
 }
}
function detailContact(p,check=false){
 for(let o of detailCells.get(Math.floor(p.x/8)*1000+Math.floor(p.z/8))||[]){
  if(p.y>o.yh||p.y<o.yl||p.x<o.xl||p.x>o.xh||p.z<o.zl||p.z>o.zh)continue;
  probe.a.fromArray(o.vertices,o.a);probe.b.fromArray(o.vertices,o.b);probe.c.fromArray(o.vertices,o.c);
  probe.closestPointToPoint(p,closest);closest.subVectors(p,closest);let d=closest.length();
  if(d>=radius||d<.00001)continue;
  if(check)return true;
  hit(closest.x/d,closest.y/d,closest.z/d,radius-d)
 }
 return false
}



function resolve(){
 detailContact(P);
 for(const o of nearby(P)){const c=contact(P,o);if(c)hit(...c)}
 const floor=.095+radius;
 if(P.y<floor)hit(0,1,0,floor-P.y);
 if(manualCeiling>235)manualCeiling=Math.max(235,Math.min(manualCeiling,P.y+2));
 if(P.y>manualCeiling)hit(0,-1,0,P.y-manualCeiling);
 if(Math.abs(P.x)>476)hit(-Math.sign(P.x),0,0,Math.abs(P.x)-476);
 if(P.z>295)hit(0,0,-1,P.z-295);
 if(P.z< -514)hit(0,0,1,-514-P.z)
}
const trails=config.routes.map(route=>{
 const curve=new T.CatmullRomCurve3(route.points.map(p=>new V(...p)),false,'centripetal');
 curve.arcLengthDivisions=600;return {curve,len:curve.getLength(),focus:new V(...route.look)}
});
function angleDiff(a,b){return Math.atan2(Math.sin(a-b),Math.cos(a-b))}
function key(pos,neg){return Number(keys.has(pos))-Number(keys.has(neg))}
function reset(){
 if(flight.tour===config.routes.length)endCampusTour();
 manualCeiling=235;
 const [x,y,z,a,b,c]=config.home;P.set(x,y,z);velocity.set(0,0,0);
 Object.assign(flight,{yaw:Math.atan2(x-a,z-c),look:Math.atan2(b-y,Math.hypot(x-a,z-c)),pitch:0,roll:0,rollRate:0,pitchRate:0,yawRate:0,impact:0,boost:false,tour:-1,paused:false,progress:0,elapsed:0});
 keys.clear();pose(0,true)
}
function pose(dt,snap=false){
 const f=flight,v=velocity.length();
 const pitch=f.look+f.pitch*.74,bank=f.roll*.8;
 const a=snap?1:1-Math.exp(-dt*19);
 camera.position.copy(P);
 const vibration=f.impact*.037+Math.max(0,v-16)*.00012,t=f.elapsed;
 camera.rotation.set(mix(camera.rotation.x,pitch+Math.sin(t*87)*vibration,a),camera.rotation.y+angleDiff(f.yaw,camera.rotation.y)*a,mix(camera.rotation.z,bank+Math.sin(t*72)*vibration,a),'YXZ');
 camera.fov=mix(camera.fov,state.wide+Math.min(v*.37,10),snap?1:1-Math.exp(-dt*4));
 camera.updateProjectionMatrix()
}
function integrate(dt){
 const f=flight;if(!f.paused)f.elapsed+=dt;f.impact=Math.max(0,f.impact-dt*1.9);
 if(f.tour>=0){if(f.tour===config.routes.length)stepCampusTour(dt);else auto(dt);return}
 const forward=key('KeyW','KeyS'),right=key('KeyD','KeyA'),norm=Math.max(1,Math.hypot(forward,right));
 let up=Number(keys.has('Space'))-Number(keys.has('ControlLeft')||keys.has('ControlRight')||keys.has('KeyC'));
 f.yawRate=mix(f.yawRate,key('KeyQ','KeyE')*1.64,1-Math.exp(-dt*7));f.yaw+=f.yawRate*dt;
 let maxTilt=f.boost?.98:.62;
 let desiredPitch=-forward/norm*maxTilt,desiredRoll=-right/norm*maxTilt+f.yawRate*.19;
 // Critically damped attitude controller. Translate only through the tilted thrust vector.
 f.pitchRate+=((desiredPitch-f.pitch)*89-f.pitchRate*14)*dt;
 f.rollRate+=((desiredRoll-f.roll)*92-f.rollRate*14)*dt;
 f.pitch+=dt*f.pitchRate;f.roll+=dt*f.rollRate;
 body.set(f.pitch,f.yaw,f.roll,'YXZ');thrust.set(0,1,0).applyEuler(body);
 let lift=clamp((9.81+up*(f.boost?22:13)-velocity.y*1.16)/Math.max(.43,thrust.y),0,44);
 const drag=(f.boost?.097:.26)+Math.hypot(velocity.x,velocity.z)*(f.boost?.011:.019);
 velocity.x+=(thrust.x*lift-velocity.x*drag)*dt;
 velocity.z+=(thrust.z*lift-velocity.z*drag)*dt;
 velocity.y+=(thrust.y*lift-9.81-velocity.y*Math.abs(velocity.y)*.018)*dt;
 P.addScaledVector(velocity,dt);resolve()
}
function startRoute(i){
 if(flight.tour===config.routes.length)endCampusTour();
 Object.assign(flight,{tour:i,paused:false,progress:0,impact:0,boost:false,yawRate:0,pitchRate:0,rollRate:0});keys.clear();
 auto(0);pose(0,true)
}
function auto(dt){
 let f=flight,tr=trails[f.tour];if(f.paused)return;
 f.progress=Math.min(1,f.progress+dt*f.rate*13/tr.len);
 const u=f.progress,c=tr.curve,dir=c.getTangentAt(u),ahead=c.getTangentAt(Math.min(.999,u+13/tr.len));
 P.copy(c.getPointAt(u));velocity.copy(dir).multiplyScalar(13*f.rate);
 let q=c.getPointAt(Math.min(1,u+24/tr.len));
 let near=T.MathUtils.smoothstep(u,.73,.98);q.lerp(tr.focus,near);q.sub(P);
 const yaw=Math.atan2(-q.x,-q.z);f.yaw=dt?f.yaw+angleDiff(yaw,f.yaw)*(1-Math.exp(-dt*5)):yaw;
 f.look=clamp(Math.atan2(q.y,Math.hypot(q.x,q.z))*.67,-.68,.53);
 f.pitch=-.10*(1-near);f.roll=clamp((dir.z*ahead.x-dir.x*ahead.z)*.91*f.rate,-.57,.57);
 if(u===1){f.paused=true;velocity.set(0,0,0);f.roll=0;syncUI()}
}
function free(){
 if(flight.tour<0)return;
 if(flight.tour===config.routes.length){
  endCampusTour();manualCeiling=Math.max(235,P.y+2);
  flight.look=clamp(flight.look,-1.28,1.24);
 }
 if(flight.paused)velocity.set(0,0,0);
 Object.assign(flight,{paused:false,tour:-1,yawRate:0,rollRate:0,pitchRate:0});
}
function zone(){
 const [x,y,z]=P.toArray();let nearest='',distance=Infinity;
 for(const [kind,name,X,Z,w,d,h,a] of config.buildings){
  const dx=x-X,dz=z-Z,c=Math.cos(a*deg),s=Math.sin(a*deg);
  const b=Math.hypot(Math.max(0,Math.abs(dx*c-dz*s)-w/2),Math.max(0,Math.abs(dx*s+dz*c)-d/2));
  if(b<distance){nearest=name;distance=b}
 }
 const at=([a,b,w,d],pad=0)=>Math.abs(x-a)<w/2+pad&&Math.abs(z-b)<d/2+pad;
 const byPath=(path,lim)=>path.slice(1).some(([a,b],i)=>{
  let [u,v]=path[i],dx=a-u,dz=b-v;const t=clamp(((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz),0,1);
  return Math.hypot(x-u-t*dx,z-v-t*dz)<lim
 });
 if(y>180)return '长吉校区上空';
 if(z< -113&&z> -157&&x> -89&&x<4&&y>22)return '翠柳湖北岸';
 if(at(config.quest,4))return '求索广场';
 if(at(config.plaza,2))return '尚德广场';
 if(byPath(config.railway,5.6))return '西区铁路专用线';
 if(Math.hypot(x-config.westGate[0],z-config.westGate[1])<28)return '校园西门';
 for(const [n,w,p] of config.externalRoads)if(byPath(p,w/2+4))return n;
 if(byPath(config.roads[5][2],6))return '西门路';
 if(x>370&&x<382&&z>-180&&z<-138)return '五舍 · 石子路';
 if(distance<4)return nearest;
 if(Math.hypot((x-config.lake.center[0])/45,(z-config.lake.center[1])/25)<1)return '翠柳湖';
 if(Math.abs(x-gx)<31&&Math.abs(z-gz)<26)return '校园正门';
 if(Math.abs(x-gx)<12&&z>=-117&&z<gz)return '求索大道';
 if(config.forest.some(([a,b,c,d])=>x>=a&&x<c&&z>=b&&z<d))return '校园树林';
 if(at(config.smallSoccer))return '小足球场';
 const stand=config.gymStand;
 if(Math.abs(x-stand.front[0])<stand.width/2 && z>=stand.front[1]-stand.promenade && z<stand.back)return '操场主席台';
 if(z<-270&&Math.abs(x-44)<92)return '田径场';
 if(at(config.court))return '西篮球场';if(at(config.auxCourts[1]))return '排球场';if(at(config.auxCourts[0]))return '东篮球场';
 if(x>171&&x<243&&z>-370&&z<-244)return '六七舍通道';
 return distance<44?nearest+'附近':'长吉校区'
}
reset();
