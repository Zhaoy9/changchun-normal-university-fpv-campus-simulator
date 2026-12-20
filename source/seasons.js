// Seasonal vegetation is visual only. All sites and hit tests stay in layout.json.
const flora={season:1,cover:0,woods:[],leaves:[],grass:[],herbs:[],snow:{value:0},phase:{value:1},fall:null,litter:null,flower:null,tips:null};
// Wind moves blade tips. Sharing the weather clock keeps gusts continuous during flight.
function grassWind(material){
 material.customProgramCacheKey=()=> 'meadow-grass-wind';
 material.onBeforeCompile=shader=>{
  shader.uniforms.grassClock=uniforms.time;
  shader.vertexShader='uniform float grassClock;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vec4 root=modelMatrix*instanceMatrix[3];
   float t=grassClock;
   float breeze=.54*sin(dot(root.xz,vec2(.31,.17))-t*1.48)
               +.31*sin(dot(root.xz,vec2(-.87,.66))-t*2.62);
   float flex=pow(clamp(position.y/.19,0.,1.),2.);
   transformed.x+=flex*(.007+.029*breeze);
   transformed.z+=flex*(.004+.014*breeze);
  `);
 };
}
function vegetationShader(m){
 const wood=m.name==='bark'||m.name==='winterTwig',ever=m.name==='pine';
 m.customProgramCacheKey=()=> 'season-'+m.name;
 m.onBeforeCompile=s=>{
  s.uniforms.snowCap=flora.snow;s.uniforms.season=flora.phase;
  s.vertexShader='varying vec3 treePoint;varying float faceUp;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
  treePoint=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
  faceUp=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*normal).y;`);
  s.fragmentShader='varying vec3 treePoint;varying float faceUp;uniform float snowCap,season;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   ${!wood&&!ever?'if(season==2.)diffuseColor.rgb*=vec3(1.65,.82,.61);':''}
   float exposure=clamp(faceUp*.63+.5,.0,1.);
   float fleck=sin(treePoint.x*4.7+treePoint.z*3.2)*sin(treePoint.y*8.1-treePoint.x*1.47);
   float c=smoothstep(${wood?'.50,.87':ever?'.60,1.03':'.58,1.07'},exposure+fleck*.26);
   ${wood?'c=smoothstep(.10,.59,faceUp+.10*fleck)*smoothstep(.6,2.,treePoint.y);':'diffuseColor.rgb*=.64+.4*smoothstep(.0,10.,treePoint.y);'}
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.79,.864,.96),snowCap*c);`);
 }
}
function plantColour(color,x,z,pine){
 if(pine)return color;
 let k=Math.abs(Math.sin(x*66.39+z*4.7));
 if(flora.season===2)return new T.Color().setHSL(.012+.101*k,.68+.22*k,.41+.15*k);
 if(flora.season===0)return new T.Color().setHSL(.151+.068*k,.63,.448+k*.14);
 return color
}
function seasonInit(){
 let seed=2631;const R=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const list=generated.trees.filter(v=>v[2]!=='fir'),obj=new T.Object3D();
 // Narrow, bent, two-sided lamina. Fallen leaves follow the same trees as the canopy.
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute([-.063,0,0,0,.012,-.041,.087,.003,0,0,.012,.041],3));
 geo.setIndex([0,1,2,2,3,0]);geo.computeVertexNormals();
 const debris=[],p=geo.attributes.position;
 for(let j=0;j<6;j++){
  const a=j*2.4,d=j*.083,c=Math.cos(2*a),s=Math.sin(2*a);
  for(const i of geo.index.array)debris.push(d*Math.cos(a)+p.getX(i)*c-p.getZ(i)*s,p.getY(i)+j*.0007,d*Math.sin(a)+p.getZ(i)*c+p.getX(i)*s)
 }
 const pile=new T.BufferGeometry();pile.setAttribute('position',new T.Float32BufferAttribute(debris,3));pile.computeVertexNormals();
 const litter=new T.InstancedMesh(pile,new T.MeshLambertMaterial({side:T.DoubleSide}),list.length*16);
 const fall=new T.InstancedMesh(geo,new T.MeshBasicMaterial({side:T.DoubleSide}),list.length*3);
  // A clump has tapered blades, a stem and five petals. All dimensions are metres.
 const blades=[],petals=[];
 for(let i=0;i<10;i++){
  let a=i*2.4,u=Math.sin(a),v=Math.cos(a),d=.04+.077*(i%4),l=d+.06;
  blades.push(d*u-v*.012,0,d*v+u*.012,d*u+v*.012,0,d*v-u*.012,l*u,.12+.055*(i%3),l*v)
 }
 blades.push(-.005,0,0,.005,0,0,0,.21,0,0,0,-.005,0,0,.005,0,.21,0);
 for(let i=0;i<5;i++){
  let a=i*1.256637,u=.048*Math.sin(a),v=.048*Math.cos(a);
  petals.push(0,.20,0,u-.45*v,.227,v+.45*u,u+.45*v,.227,v-.45*u)
 }
 function patch(data){
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(data,3));geo.computeVertexNormals();
  const mesh=new T.InstancedMesh(geo,new T.MeshLambertMaterial({side:T.DoubleSide}),8200);mesh.receiveShadow=true;return mesh
 }
 const stems=patch(blades),seedling=patch(petals);
 grassWind(stems.material);
 let ni=0,nj=0,nf=0;
 // Five forks plus fine secondary shoots, one connected instanced mesh per bough.
 const twigs=[],side=new V(),up=new V(0,1,0);
 function stem(a,b,r,t){
  const axis=b.clone().sub(a).normalize();
  side.crossVectors(axis,Math.abs(axis.y)>.97?new V(1,0,0):up).normalize();
  const around=side.clone().cross(axis),ring=(p,R,i)=>p.clone().addScaledVector(side,R*Math.cos(i*PI/2)).addScaledVector(around,R*Math.sin(i*PI/2)).toArray();
  for(let j=0;j<4;j++){
   const u=ring(a,r,j),v=ring(a,r,j+1),x=ring(b,t,j),y=ring(b,t,j+1);
   twigs.push(...u,...x,...v,...x,...y,...v)
  }
 }
 const base=new V(0,-.5,0),end=new V(.08,.54,.026);
 stem(base,end,.048,.009);
 for(let j=0;j<6;j++){
  const a=j*2.4,f=.28+j*.114,u=base.clone().lerp(end,f),v=u.clone().add(new V(.55*Math.cos(a),.19+.052*Math.sin(a),.49*Math.sin(a)));
  stem(u,v,.024,.008);
  stem(u.clone().lerp(v,.47),v.clone().add(new V(-.17*Math.sin(a),.09,.17*Math.cos(a))),.013,.004)
 }
 const twigGeo=new T.BufferGeometry();twigGeo.setAttribute('position',new T.Float32BufferAttribute(twigs,3));twigGeo.computeVertexNormals();
 const timber=new T.MeshLambertMaterial({color:0x746456,side:T.DoubleSide});timber.name='winterTwig';vegetationShader(timber);
 const tips=new T.InstancedMesh(twigGeo,timber,list.length*8);
 tips.castShadow=true;
 let nt=0;
 const inside=(x,z,p)=>p.reduce((res,[a,b],j)=>{const [c,d]=p[(j+1)%p.length];return res!==((b>z)!=(d>z)&&x<(c-a)*(z-b)/(d-b)+a)},false);
 const sportsPitches=[config.field,config.smallSoccer];
 const onSportsSurface=(x,z)=>sportsPitches.some(([cx,cz,width,depth])=>
  Math.abs(x-cx)<=width/2+.35&&Math.abs(z-cz)<=depth/2+.35
 )||inside(x,z,config.surfacePlan.sportsTurfBridge);
 const onGrass=(x,z)=>!onSportsSurface(x,z)&&config.greenAreas.some(poly=>inside(x,z,poly))
  &&!config.hardscape.some(([,poly])=>inside(x,z,poly));
 const roads=config.roads.flatMap(([,width,ps],k)=>ps.slice(1).map(([x,z],j)=>[x,z,...ps[j],width/2,.059-k*.00075-j*.00012]));
 function bank(x,z){
  let [a,b]=config.lake.center,u=x-a,v=z-b,[rx,rz]=config.lake.radii;
  let s=((Math.atan2(v/rz,u/rx)/(2*PI)+1)%1)*96,i=Math.floor(s);
  let p=config.lake.rim[i],q=config.lake.rim[(i+1)%96],f=s-i;
  let d=Math.hypot(u,v)-Math.hypot(p[0]*(1-f)+q[0]*f-a,p[1]*(1-f)+q[1]*f-b)+.7;
  return .009+(d<1?.51:d<3.45?.51-(d-1)*.4/2.45:Math.max(0,.11-(d-3.45)*.2))
 }
 for(const [x,z,name,w,h] of list){
  for(let j=0;j<16;j++){
   let a=R()*PI*2,d=.42+3.72*R(),X=x+Math.cos(a)*d,Z=z+Math.sin(a)*d;
   if(Math.abs(X+49)<49&&Math.abs(Z+89)<32&&inside(X,Z,config.lake.shore))continue;
   let colour=new T.Color().setHSL(.024+R()*.099,.56+R()*.36,.29+R()*.27);
   let height=.018;
   for(const [u,v,b,c,r,y] of roads){if(X<Math.min(b,u)-r||X>Math.max(b,u)+r||Z<Math.min(c,v)-r||Z>Math.max(c,v)+r)continue;
    const dx=u-b,dz=v-c,t=clamp(((X-b)*dx+(Z-c)*dz)/(dx*dx+dz*dz),0,1);
    if(Math.hypot(X-b-t*dx,Z-c-t*dz)<r){height=y;break}
   }
   if(name.startsWith('salix'))height=Math.max(height,bank(X,Z));
   obj.position.set(X,height,Z);obj.rotation.set(.04,a,0);obj.scale.setScalar(.61+R()*.89);obj.updateMatrix();litter.setMatrixAt(ni,obj.matrix);litter.setColorAt(ni++,colour);
   if(j<3){
    obj.position.set(X,2+6*R(),Z);obj.scale.setScalar(.8+R()*.79);obj.updateMatrix();
    fall.setMatrixAt(nj,obj.matrix);fall.setColorAt(nj++,colour)
   }
  }
  if(!name.startsWith('salix'))for(let j=0;j<8;j++){
   let a=j*2.399+Math.sin(x),k=.39+j*.048,H=name==='poplar'?14:10,r=(name==='poplar'?.68:.86)*w*(1.37-k);
   obj.position.set(x+Math.cos(a)*r,k*H*h+1.21*h,z+Math.sin(a)*r);obj.rotation.set(0,-a,-Math.atan2(r,1.21*h),'YXZ');obj.scale.set(1,2*Math.hypot(r,1.21*h),1);
   obj.updateMatrix();tips.setMatrixAt(nt++,obj.matrix)
  }
  if(!onGrass(x,z))continue;
  for(let j=0;j<20&&nf<8200;j++){
   let a=R()*PI*2,d=1.7+R()*.89,X=x+Math.sin(a)*d,Z=z+Math.cos(a)*d;if(!onGrass(X,Z))continue;
   obj.position.set(X,.004,Z);obj.scale.set(.72+R(),.75+R()*.72,.89);obj.rotation.set(0,a,0);obj.updateMatrix();
   seedling.setMatrixAt(nf,obj.matrix);stems.setMatrixAt(nf,obj.matrix);seedling.setColorAt(nf++,new T.Color().setHSL(.084*R(),.66,.68+.28*R()))
  }
 }
 litter.count=ni;fall.count=nj;seedling.count=stems.count=nf;tips.count=nt;litter.receiveShadow=seedling.receiveShadow=tips.receiveShadow=true;
 fall.material.onBeforeCompile=s=>{
  s.uniforms.leafClock=uniforms.time;
  s.vertexShader='uniform float leafClock;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   float cycle=leafClock*(.68+fract(instanceMatrix[3].x)*.44);
   float a=instanceMatrix[3].z+cycle*3.5;
   transformed.y+=transformed.z*sin(a)*1.17;
   transformed.z*=cos(a);`).replace('#include <project_vertex>',`
   vec4 p=instanceMatrix*vec4(transformed,1.);
   p.x+=sin(cycle*1.7+p.z)*.8;p.z+=cos(cycle*.92+p.x)*.58;
   p.y=mod(p.y-cycle,7.5);
   vec4 mvPosition=modelViewMatrix*p;gl_Position=projectionMatrix*mvPosition;`)
 };
 // Keep small details in coarse cells. Reuse the same instances on every season change.
 const tiles=new Map();
 function divide(mesh,radius){
  const m=new T.Matrix4(),c=new T.Color(),groups=new Map();
  for(let i=0;i<mesh.count;i++){
   mesh.getMatrixAt(i,m);let cell=Math.floor(m.elements[12]/44)+Math.floor(m.elements[14]/44)*128;
   if(!groups.has(cell))groups.set(cell,[]);groups.get(cell).push(i)
  }
  const group=new T.Group();scene.add(group);
  for(const ids of groups.values()){
   const a=new T.InstancedMesh(mesh.geometry,mesh.material,ids.length);
   ids.forEach((id,i)=>{mesh.getMatrixAt(id,m);a.setMatrixAt(i,m);if(mesh.instanceColor){mesh.getColorAt(id,c);a.setColorAt(i,c)}});
   a.receiveShadow=mesh.receiveShadow;a.castShadow=mesh.castShadow;a.computeBoundingSphere();group.add(a);
   tiles.set(a,radius+a.boundingSphere.radius)
  }
  group.material=mesh.material;group.count=mesh.count;return group
 }
 flora.cull=()=>{for(const [a,d] of tiles)a.visible=a.parent.visible&&camera.position.distanceToSquared(a.boundingSphere.center)<d*d};
 Object.assign(flora,{litter:divide(litter,38),fall:divide(fall,55),flower:divide(seedling,36),tips:divide(tips,82),tufts:divide(stems,39)});
 $('season').onchange=e=>{
  flora.season=e.target.selectedIndex;flora.cover=flora.season===3?.88:0;
  applyEnvironment();toast(['春 · 新叶与花','夏 · 浓荫','秋 · 飘叶','冬 · 枝上积雪'][flora.season])
 };
 document.addEventListener('keydown',e=>{
  if(!e.repeat&&e.code==='KeyT'&&!e.ctrlKey&&!e.metaKey&&!e.altKey){$('season').selectedIndex=(flora.season+1)%4;$('season').dispatchEvent(new Event('change'))}
 })
}
function changeSeason(){
 const k=flora.season,winter=k===3;
 if(state.weather===3)flora.cover=Math.max(.71,flora.cover);
 else if(!winter)flora.cover=0;
 flora.phase.value=k;flora.snow.value=flora.cover;
 snowLayer.value=flora.cover;
 for(const m of canopies){
  m.visible=!winter||m.name==='pine';m.color.set(m.name==='willow'?[0xb5e67d,0x77944b,0xf1ad41,0x657244][k]:0xffffff)
 }
 for(const [m,c] of flora.herbs){
  if(m.name.startsWith('Climber')||m.name.startsWith('BedPetal')||m.name==='BedPollen')m.visible=!winter&&state.weather!==3;
  m.color.copy(c).multiply(new T.Color([0xe4ff98,0xffffff,0xe6af72,0x958b82][k]));
  if(winter&&m.name!=='grass')m.color.lerp(new T.Color(0xe8eff6),flora.cover*.87)
 }
 for(const o of flora.leaves){o.visible=!winter||o.material.name==='pine';o.castShadow=o.visible}
 flora.fall.visible=flora.litter.visible=k===2&&state.weather!==3;
 flora.flower.visible=k<2&&state.weather!==3;flora.flower.material.color.set(k===0?0xfff3ff:0xffcf62);
 flora.tufts.visible=!winter&&state.weather!==3;flora.tufts.material.color.set([0x96b84b,0x719143,0xba903f,0xcabebb][k]);
 flora.tips.visible=winter;flora.tips.material.color.set(winter?0x65554a:0x65594b);
}
function snowAccumulates(dt){
 if(state.weather===3&&flora.cover<1){
  flora.cover=Math.min(1,flora.cover+dt*.046);snowLayer.value=flora.snow.value=flora.cover
 }
}
