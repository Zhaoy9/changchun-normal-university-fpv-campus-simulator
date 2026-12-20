import * as T from 'three';
import { GLTFLoader } from 'gltf';
const $=id=>document.getElementById(id), V=T.Vector3, PI=Math.PI,deg=PI/180,clamp=T.MathUtils.clamp, mix=T.MathUtils.lerp;
const canvas=$('world'), renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance'});
const scene=new T.Scene(),camera=new T.PerspectiveCamera(65,1,.21,1700),clock=new T.Clock();
camera.rotation.order='YXZ';scene.background=new T.Color(0xc8dfef);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
const hemi=new T.HemisphereLight(0xe5f2ff,0xe1c1a1,1.58), sun=new T.DirectionalLight(0xffe3b5,2.35);
scene.add(hemi,sun,sun.target);
sun.position.set(-467,405,-323);sun.castShadow=true;sun.target.position.set(0,0,-50);
Object.assign(sun.shadow.camera,{left:-547,right:547,top:475,bottom:-475,near:.5,far:1250});
sun.shadow.camera.updateProjectionMatrix();sun.shadow.mapSize.set(4096,4096);sun.shadow.bias=-.000022;sun.shadow.normalBias=.036;sun.shadow.radius=1.2;
scene.fog=new T.FogExp2(0xcee2f2,.00235);
const state={dusk:false,night:false,weather:0,quality:1,markers:true,sound:false,sensitivity:1,wide:65};
const uniforms={dusk:{value:0},time:{value:0},cover:{value:0},wet:{value:0},aerialMist:{value:0},dark:{value:0},lightDir:{value:sun.position.clone().sub(sun.target.position).normalize()}};
const noiseGLSL=`
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);}
float fbm(vec2 p){float r=0.,f=.54;for(int i=0;i<5;i++){r+=noise2(p)*f;p=mat2(1.68,1.16,-1.16,1.68)*p+21.;f*=.495;}return r;}`;
const sky=new T.Mesh(new T.SphereGeometry(1320,40,24),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,fog:false,uniforms,
 vertexShader:`varying vec3 ray;void main(){
  ray=position;vec4 clip=projectionMatrix*modelViewMatrix*vec4(position,1.);
  gl_Position=vec4(clip.xy,clip.w*.999999,clip.w);
 }`,
 fragmentShader:`varying vec3 ray;uniform float time,cover,dark,dusk;uniform vec3 lightDir;
 ${noiseGLSL}
 void main(){
 vec3 d=normalize(ray);float h=max(0.,d.y);float sun=max(0.,dot(d,lightDir));
 // Clear northern sky: a cool horizon, brighter near the sun, with two cloud layers.
 vec3 base=mix(vec3(.55,.746,.915),vec3(.034,.205,.527),1.-exp(-3.6*h));
 base=mix(base,mix(vec3(.565,.635,.69),vec3(.205,.26,.325),h),cover);
 vec2 q=d.xz/(h+.05)*1.58+time*vec2(.008,.002);
 float f=fbm(q)+.036*noise2(q*48.);
 float c=smoothstep(.525-cover*.31,.63-cover*.16,f)*smoothstep(.018,.155,h);
 float shaping=clamp((f-.49)*2.+.38*noise2(q*3.-lightDir.xz*.6)+.27*sun,.0,1.);
 vec3 cloud=mix(vec3(.42,.557,.715),vec3(1.08,1.046,.966),shaping)-cover*.31;
 float veil=smoothstep(.59,.91,noise2(q*vec2(.74,4.)+1.4))*min(h,.44)*.24;
 base=mix(base,vec3(.86,.92,.975),veil);
 base=mix(base,cloud,c*.89);
 base=mix(base,vec3(dot(base,vec3(.23,.64,.13)))*vec3(.84,.91,.97),cover*cover*.87);
 vec3 afterglow=mix(vec3(.68,.34,.176),vec3(.039,.097,.22),smoothstep(.0,.68,h));
 afterglow=mix(afterglow,vec3(.51,.275,.21),c*.66)*(1.-cover*.4);
 base=mix(base,afterglow,dusk);base=mix(base,vec3(.009,.023,.066)*(1.+c*.86+h*.3),dark);
 base+=(1.-cover)*vec3(1.,.877,.701)*(pow(sun,10.)*.17+pow(sun,140.)*.51+smoothstep(.99958,.99987,sun)*3.);
 base+=dark*(1.-cover)*step(.9986,hash(floor(d.xz/(.16+h)*680.)))*smoothstep(.08,.37,h);
 gl_FragColor=vec4(base,1.);
 #include <colorspace_fragment>
 }`
}));sky.renderOrder=999;sky.frustumCulled=false;scene.add(sky);
let seed=176;function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function occlusion(){
 let c=document.createElement('canvas');c.width=c.height=2048;
 const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,2048,2048);g.translate(1024,1024);g.scale(1.75,1.75);
 for(let [x,z,n,s] of generated.trees){
  const r=(n==='poplar'?4.3:5.4)*s;let grad=g.createRadialGradient(x,z,0,x,z,r);grad.addColorStop(0,'#000e');grad.addColorStop(.14,'#000b');grad.addColorStop(.52,'#0005');grad.addColorStop(1,'#0000');g.fillStyle=grad;g.fillRect(x-r,z-r,2*r,2*r)
 }
 for(let [_,n,x,z,w,d,h,a] of config.buildings){
  g.save();g.translate(x,z);g.rotate(-a*deg);g.fillStyle='#0008';g.shadowBlur=21;g.shadowColor='#000d';g.fillRect(-w/2,-d/2,w,d);
  g.shadowBlur=5;g.shadowColor='#000a';g.fillRect(-w/2,-d/2,w,d);g.restore()
 }
 for(let [x,z,r,h,d] of generated.obstacles){
  const w=d?r:r*2,l=d||w;
  g.fillStyle='#0008';g.shadowBlur=3;g.shadowColor='#000b';g.fillRect(x-w*.5,z-l*.5,w,l)
 }
 let tex=new T.CanvasTexture(c);tex.flipY=false;return tex
}
const ao=occlusion(),snowLayer={value:0};
// Sky visibility proxy for glazing: a metre-scale height field from the actual
// footprints and crowns. Independent of sunlight. No scene capture per window.
function buildHeights(){
 const c=document.createElement('canvas');c.width=c.height=1024;const g=c.getContext('2d');
 g.translate(512,580);g.fillStyle='black';g.fillRect(-512,-580,1024,1024);
 for(const [x,z,type,s,h] of generated.trees){
  g.fillStyle='rgb('+Math.round(h*36)+',255,0)';g.beginPath();g.arc(x,z,3.2*s,0,2*PI);g.fill()
 }
 for(const [k,n,x,z,w,d,h,a] of config.buildings){
  g.save();g.translate(x,z);g.rotate(-a*deg);g.fillStyle='rgb('+Math.round(h*3.8)+',0,0)';g.fillRect(-w/2,-d/2,w,d);g.restore()
 }
 const t=new T.CanvasTexture(c);t.flipY=false;t.minFilter=T.LinearFilter;t.generateMipmaps=false;return t
}
const silhouettes=buildHeights();
function glassLight(m){
 m.onBeforeCompile=s=>{
  s.uniforms.dark=uniforms.dark;s.uniforms.dusk=uniforms.dusk;s.uniforms.skyCover=uniforms.cover;s.uniforms.blockHeights={value:silhouettes};s.uniforms.sunAxis=uniforms.lightDir;
  s.vertexShader='varying vec3 pane;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\npane=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='varying vec3 pane;uniform sampler2D blockHeights;uniform float dark,dusk,skyCover;uniform vec3 sunAxis;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   vec3 room=floor((pane+vec3(.1,0.,.14))/vec3(3.9,3.91,4.1));
   float id=fract(sin(dot(room,vec3(27.,57.,39.)))*4321.43);
   vec3 ray=normalize(pane-cameraPosition);
   vec3 norm=normalize(vec3(vec4(normal,0.)*viewMatrix));
   vec3 reflection=reflect(ray,norm);
   float fresnel=pow(1.-abs(dot(ray,norm)),3.);
   float skyView=smoothstep(-.128,.42,reflection.y+pane.y*.002);
   float glint=pow(max(0.,dot(reflection,sunAxis)),75.);
   vec3 env=mix(vec3(.019,.048,.046),vec3(.285,.536,.76),skyView);
   env+=glint*vec3(.92,.78,.54);
   float blinds=.8+.2*smoothstep(.1,.15,fract(pane.y*5.));
   float warm=step(.84,id)*blinds;
   totalEmissiveRadiance=vec3(1.,.534,.202)*warm*(.66*dark+.53*dusk);
   env=mix(env,vec3(.36,.41,.45)*(.32+.68*skyView),skyCover*.85);
   env=mix(env,mix(vec3(.075,.052,.048),vec3(.38,.257,.196),skyView),dusk);
      vec3 skyline=vec3(.0);
   // Use short fixed steps only on glazing. The green channel marks vegetation.
   float seen=0.;
   for(int i=1;i<=11;i++){
    float stride=float(i);
    vec3 q=pane+reflection*(stride*stride*.83+2.8);
    vec2 ht=texture2D(blockHeights,(q.xz+vec2(512.,580.))/1024.).rg;
    float hit=smoothstep(.2,1.6,ht.r*67.-q.y)*smoothstep(0.,.9,q.y)*(1.-seen);
    vec3 structure=mix(vec3(.134,.161,.165),vec3(.064,.118,.061),ht.g);
    skyline+=hit*structure*(.74+.32*step(.43,fract(q.y*.29)));
    seen+=hit;
   }
   env=env*(1.-seen)+skyline;
   float slat=.5+.5*cos(58.*pane.y);
   float shade=step(.61,id)*smoothstep(.32,.4,fract(pane.y*.25+.029));
   diffuseColor.rgb*=.66+.34*id;
   totalEmissiveRadiance+=vec3(.055,.049,.037)*shade*(.86+.12*slat)*(1.-dark);

   totalEmissiveRadiance+=env*(.218+fresnel*.37)*(.61+.39*id)*(1.-dark);
   totalEmissiveRadiance+=vec3(.006,.019,.024)*(1.-dark)*(1.+id);

  `)
 }
}
// A periodic octave field breaks the repeating albedo at campus scale.
function lawnNoise(){
 const n=256, data=new Uint8Array(n*n),octaves=[4,8,16,32,64,128].map(s=>[s,Float32Array.from({length:s*s},rand)]);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  let amp=.45,value=0;
  for(const [s,grid] of octaves){
   const u=x*s/n,v=y*s/n,i=u|0,j=v|0,at=(a,b)=>grid[((j+b)%s)*s+(i+a)%s];
   value+=amp*mix(mix(at(0,0),at(1,0),u-i),mix(at(0,1),at(1,1),u-i),v-j);amp*=.58
  }
  data[y*n+x]=clamp(value*237,0,255)
 }
 const tex=new T.DataTexture(data,n,n,T.RedFormat);
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.magFilter=tex.minFilter=T.LinearFilter;tex.needsUpdate=true;return tex
}
const lawn=lawnNoise();
function shadeGround(m){
 const asphalt=m.name==='road'||m.name==='tarmac';
 m.customProgramCacheKey=()=>asphalt?'ground-asphalt':m.name==='TerrainGrass'?'meadow':'ground';
 m.onBeforeCompile=s=>{
  s.uniforms.aoField={value:ao};s.uniforms.snowLayer=snowLayer;s.uniforms.lawnAtlas={value:lawn};s.uniforms.roadWetness=uniforms.wet;
  s.vertexShader='varying vec3 worldPoint;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nworldPoint=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='varying vec3 worldPoint;uniform sampler2D aoField,lawnAtlas;uniform float snowLayer,roadWetness;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat large=texture2D(lawnAtlas,worldPoint.xz*.008).r;float small=texture2D(lawnAtlas,worldPoint.zx*.065).r;float shade=texture2D(aoField,worldPoint.xz*(1.75/2048.)+.5).r;shade=mix(shade,1.,smoothstep(574.,583.,max(abs(worldPoint.x),abs(worldPoint.z))));float ink=clamp((diffuseColor.g-diffuseColor.b)*7.,0.,1.);vec3 base=diffuseColor.rgb*mix(.89+large*.19,.65+large*.49+small*.27,ink);base.r+=ink*.043*(.9-large);diffuseColor.rgb=mix(base,vec3(.83,.87,.91),snowLayer*(.59+.41*large))*shade;')
  if(m.name==='TerrainGrass'){
   // Two non-aligned scales reduce distant repetition on the grass outside the campus.
   s.fragmentShader=s.fragmentShader.replace('float ink=clamp(',`vec2 g=worldPoint.xz;
   float detail=texture2D(lawnAtlas,mat2(.00078,.00041,-.00041,.00078)*g).r;
   float tint=texture2D(lawnAtlas,mat2(.00237,-.00131,.00131,.00237)*g+vec2(0.07,0.23)).r;
   vec3 meadowColor=vec3(.173,.264,.099)*(.54+.51*detail+.45*tint);
   diffuseColor.rgb=mix(diffuseColor.rgb,meadowColor,.8*smoothstep(115.,450.,length(cameraPosition-worldPoint)));
   float ink=clamp(`);
  }
  if(asphalt){
   s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    float drain=texture2D(lawnAtlas,worldPoint.xz*vec2(.081,.127)).r;
    float pool=roadWetness*smoothstep(.37,.52,drain)*(1.-snowLayer);
    roughnessFactor=mix(roughnessFactor,.16,pool*.9);
   `).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    vec3 upRay=normalize(cameraPosition-worldPoint);
    float sheen=pow(1.-clamp(upRay.y,.0,1.),3.);
    totalEmissiveRadiance+=vec3(.156,.195,.221)*pool*(.07+.54*sheen)*shade;
   `);
  }
 }
}
const mirror=new T.PerspectiveCamera(),ref=new T.WebGLRenderTarget(640,400),matrix=new T.Matrix4();
const waterMat=new T.ShaderMaterial({uniforms:{...uniforms,mirrorVP:{value:matrix},map:{value:ref.texture}},
 vertexShader:`varying float rim;varying vec3 wp;void main(){wp=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;rim=step(2.,length(wp.xz-vec2(-49.,-89.)));gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
 fragmentShader:`uniform float time,cover,dark,aerialMist;uniform mat4 mirrorVP;uniform sampler2D map;varying float rim;varying vec3 wp;
 ${noiseGLSL}
 void main(){
 vec3 eye=normalize(cameraPosition-wp);vec4 q=mirrorVP*vec4(wp,1.);
 vec2 p=wp.xz*vec2(1.2,3.4);float n=.58*(noise2(p+time*.59)+noise2(p*1.82-time*.49)-1.)+.42*(noise2(p*.55+time*.34)+noise2(p*4.53-time*.5)-1.);
 vec2 uv=q.xy/q.w*.5+.5+vec2(n*.007,n*.018);
 float front=smoothstep(0.,.075,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y)));
 vec3 tint=mix(vec3(.026,.146,.145),vec3(.008,.038,.062),dark)*(1.-cover*.28);
 float shallow=smoothstep(.81,1.,rim);
 tint=mix(tint*vec3(.58,.74,.78),vec3(.133,.218,.169)*(1.-dark*.88),shallow);
 vec3 refl=mix(tint,texture2D(map,uv).rgb,front);
 vec3 col=mix(tint,refl,(.34+.55*pow(1.-abs(eye.y),2.))*(1.-.34*shallow))+(.018*n+.19*smoothstep(.39,.7,n))*(1.-dark*.9);
 col=mix(col,vec3(.363,.426,.484),aerialMist*(1.-exp(-pow(distance(wp,cameraPosition)*.00060,2.))));
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`});
let water,worldReady=false,glass=[],lamps=[],soils=[],canopies=[],lastReflect=-50,lastShadow=0;
const clip=[new T.Plane(new V(0,1,0),-.093)],lakePoint=new V(config.lake.center[0],0,config.lake.center[1]);
// Keep near vegetation detailed. Distant crowns use fewer sprigs and the trunks
// keep only their main stem. All reuse the Blender buffers and instance colours.
const lodPairs=[],lodOrigin=new V(1e5,0,0);
function makeLod(obj,leaf){
 const src=obj.geometry,low=new T.BufferGeometry();
 for(const [key,attr] of Object.entries(src.attributes))low.setAttribute(key,attr);
 if(leaf){
  const idx=src.index.array,out=[];
  for(let i=0;i<idx.length;i+=24)for(let k=0;k<12;k++)out.push(idx[i+k]);
  low.setIndex(out)
 }else{low.setIndex(src.index);low.setDrawRange(0,72)}
 const far=new T.InstancedMesh(low,obj.material,obj.count);
 far.castShadow=obj.castShadow;far.receiveShadow=obj.receiveShadow;scene.add(far);
 const items=[];
 for(let i=0;i<obj.count;i++){
  const matrix=new T.Matrix4(),color=new T.Color();obj.getMatrixAt(i,matrix);
  if(leaf)obj.getColorAt(i,color);items.push({matrix,color,x:matrix.elements[12],z:matrix.elements[14]})
 }
 lodPairs.push({obj,far,items,leaf})
}
function manageLod(){
 if(lodOrigin.distanceToSquared(camera.position)<64)return;
 lodOrigin.copy(camera.position);flora.cull();
 let max=[72,135,230][state.quality]**2;
 for(const {obj,far,items,leaf} of lodPairs){
  obj.count=far.count=0;
  for(const item of items){
   const dist2=(item.x-lodOrigin.x)**2+(item.z-lodOrigin.z)**2;
   if(dist2>[405,620,740][state.quality]**2)continue;
   const o=dist2<max?obj:far;
   o.setMatrixAt(o.count,item.matrix);if(leaf)o.setColorAt(o.count,plantColour(item.color,item.x,item.z,obj.material.name==='pine'));o.count++
  }
  for(const o of [obj,far]){
   o.visible=o.count>0;o.instanceMatrix.needsUpdate=true;if(o.instanceColor)o.instanceColor.needsUpdate=true;
   if(o.visible)o.computeBoundingSphere()
  }
 }
}
// Follow the camera in short snapped steps. Reuse a static solar map until
// the view moves to another area or the weather/lighting changes.
let shadowAnchor=new V(1e4,1e4,1e4);
const sunDir=new V(-.78,.89,.53).normalize(),microSets=[];
function aimSun(){
 if(!sun.castShadow || shadowAnchor.distanceToSquared(camera.position)<31*31)return;
 const normalExtent=state.quality===2?146:135;
 const w=normalExtent+T.MathUtils.smoothstep(camera.position.y,95,365)*295;
 shadowAnchor.copy(camera.position);
 const mid=camera.getWorldDirection(new V()).multiplyScalar(52).add(camera.position);
 mid.y=13;
 const step=2*w/sun.shadow.mapSize.x;
 mid.x=Math.round(mid.x/step)*step;mid.z=Math.round(mid.z/step)*step;
 sun.target.position.copy(mid);sun.position.copy(mid).addScaledVector(uniforms.lightDir.value,455);
 const cam=sun.shadow.camera;
 Object.assign(cam,{left:-w,right:w,top:w,bottom:-w,near:20,far:910});
 cam.updateProjectionMatrix();renderer.shadowMap.needsUpdate=true
}
function installDusk(){
 const el=$('dusk');
 el.onchange=()=>{
  if(flight.tour===config.routes.length){el.checked=false;return}
  if(state.night)$('day').click();
  state.dusk=el.checked;applyEnvironment();toast(state.dusk?'傍晚光照':'日间光照')
 };
 document.addEventListener('keydown',e=>{if(!e.repeat&&e.code==='KeyB'&&!e.ctrlKey&&!e.metaKey)el.click()});
 $('day').addEventListener('click',()=>{if(state.night&&state.dusk){state.dusk=false;el.checked=false;applyEnvironment()}})
}
function renderWorld(t){
 aimSun();
 for(const group of microSets){
  const d=[46,94,146][state.quality]+group.radius;
  group.obj.visible=group.center.distanceToSquared(camera.position)<d*d
 }
 updateFountains(t);
 manageLod();
 uniforms.time.value=t;camera.updateMatrixWorld();
 if((camera.position.x-mirror.position.x)**2+(camera.position.z-mirror.position.z)**2>100)lastReflect=-5;
 const dist=lakePoint.distanceTo(camera.position),vis=lakePoint.clone().project(camera);
 if(water&&dist<390&&(dist<65||vis.z<1&&Math.abs(vis.x)<1.55&&Math.abs(vis.y)<1.6)&&t-lastReflect>[.32,.082,.043][state.quality]){
  lastReflect=t;water.visible=false;mirror.copy(camera);
  mirror.position.y=.172-camera.position.y;
  const dir=camera.getWorldDirection(new V());dir.y*=-1;
  mirror.up.set(0,1,0).applyQuaternion(camera.quaternion);mirror.up.y*=-1;mirror.lookAt(dir.add(mirror.position));
  mirror.updateMatrixWorld();matrix.multiplyMatrices(mirror.projectionMatrix,mirror.matrixWorldInverse);
  sky.position.copy(mirror.position);renderer.clippingPlanes=clip;renderer.setRenderTarget(ref);renderer.render(scene,mirror);
  renderer.setRenderTarget(null);renderer.clippingPlanes=[];water.visible=true;
 }
 sky.position.copy(camera.position);renderer.render(scene,camera)
}
function surroundings(){
 const terrain=scene.children.find(o=>o.material?.name==='TerrainGrass');
 if(!terrain)return;
 const geometry=new T.PlaneGeometry(5200,5200);
 geometry.rotateX(-PI/2);
 const points=geometry.attributes.position,uv=geometry.attributes.uv;
 for(let i=0;i<points.count;i++)uv.setXY(i,points.getX(i)/28,-points.getZ(i)/28);
 const ground=new T.InstancedMesh(geometry,terrain.material,1);
 ground.setMatrixAt(0,new T.Matrix4().makeTranslation(0,-.34,0));
 scene.add(ground);
}
const schoolLetters = new Set();
const schoolLetterLights = [-14, 0, 14].map(offset => {
 const [x,y,z] = config.roofLettering.center;
 const light = new T.PointLight(0xff251d, 4.6, 6, 2);
 light.position.set(x+offset, y, z-1.72);
 light.visible = false;
 scene.add(light);
 return light;
});
async function loadScene(){
 const glb=await new GLTFLoader().parseAsync(await unzip(data),'');
 glb.scene.updateMatrixWorld(true);const groups=new Map(),materials=new Set();
 glb.scene.traverse(o=>{if(!o.isMesh)return;if(!/^Micro_|^Craft_|^Sign_/.test(o.name))indexDetail(o);let g=o.geometry;if(!groups.has(g))groups.set(g,[]);groups.get(g).push(o)});
 for(const [g,objects] of groups){
  let m=objects[0].material,n=m.name,leaf=/^leaf$|^pine$/.test(n),tree=leaf||n==='bark';
  if(!materials.has(m)){
   materials.add(m);if(m.map)m.map.anisotropy=4;
   if(m.normalMap){m.normalMap.colorSpace=T.NoColorSpace;m.normalMap.anisotropy=2}
   if(m.map)m.map.colorSpace=T.SRGBColorSpace;
   const off=({line:-3,gold:-3,road:-1,paving:-.3,shangde:-3,lakeSign:-3,hongyi:-3,dunpin:-3,windows:-2,curtain:-2,warm:-2,gate:-3,art:-3})[n];
   if(off){m.polygonOffset=true;m.polygonOffsetFactor=off*.11;m.polygonOffsetUnits=off}
   if(n==='limestone')m.color.setRGB(.98,1.,1.035);
   if(n==='cream')m.color.setRGB(1.015,1.06,1.125);
   if(n==='grass'||n==='TerrainGrass')m.color.setRGB(.79,.91,1.03);
   if(n==='TerrainGrass' && m.map){m.map.wrapS=m.map.wrapT=T.MirroredRepeatWrapping;m.map.needsUpdate=true}
   if(leaf||n==='willow'){m.alphaToCoverage=true;m.depthWrite=true;m.transparent=false;m.alphaTest=.29;m.side=T.DoubleSide;m.shadowSide=T.DoubleSide;canopies.push(m)}
   if(leaf||n==='willow'||n==='bark'||n==='winterTwig')vegetationShader(m);
   if(/^(TerrainGrass|grass|shrub|HedgeGreen|green|olive)$/.test(n))flora.herbs.push([m,m.color.clone()]);
   if(/windows|curtain|warm|panelglass|shopglass/.test(n)){glass.push(m);glassLight(m);m.color.set(0xe4efef)}
   if(n==='GlassLobby'||n==='WingGlass'){glass.push(m);glassLight(m)}
   if(n==='lamp'||n==='DeckGlow')lamps.push(m);
    if(n==='UniversityRed') schoolLetters.add(m);
    if(n==='AutoGlass')glassLight(m);
   if(n==='Net26'||n==='PitchMesh'||n==='ArtInk'||n==='LibraryLetters'){m.side=T.DoubleSide;m.shadowSide=T.DoubleSide;m.transparent=false;m.alphaTest=.32;m.alphaToCoverage=true;m.depthWrite=true}
   if(n.startsWith('BedLeaf')||n.startsWith('BedPetal')||n==='BedPollen'){
    m.side=T.DoubleSide;m.shadowSide=T.DoubleSide;flora.herbs.push([m,m.color.clone()])
   }
   if(n.startsWith('Climber')){m.side=T.DoubleSide;flora.herbs.push([m,m.color.clone()])}
   // Short-range ambient falloff at the masonry foundation. It has no sun direction.
   if(/^(limestone|cream|brickred|brick|stone|Plinth|Soffit|ClayBand|Reveal|ivory|HedgeGreen)$/.test(n)){
    m.onBeforeCompile=shader=>{
     shader.vertexShader='varying float baseAO;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbaseAO=(modelMatrix*instanceMatrix*vec4(transformed,1.)).y;');
     shader.fragmentShader='varying float baseAO;\n'+shader.fragmentShader.replace('#include <aomap_fragment>','#include <aomap_fragment>\nreflectedLight.indirectDiffuse*=mix(.44,1.,smoothstep(.0,1.64,baseAO));')
    }
   }
   if(/BedFoot|BedStone|BedCap|BedSoil|CompactGravel|LooseGravel|QuestSlab|StepTop|StepFace|PaleGranite|RailCap|BayLine|BayBlue|BayRose|eastGround|eastInlay|SmallTurf|StandTread|StandStone|LakeDeck|BrickSidewalk|SoccerApron|ConcreteYard|ConcreteJoint|Timber|TerrainGrass|grass|road|paving|tarmac|shrub|pitch|stripe|track|granite|bluestone|asphalt|ballast|brickpath|Pavers|Curbs|curbs/.test(n)){soils.push([m,m.color.clone(),m.roughness]);shadeGround(m);receiveLamp(m)}
   if(/^(bark|metal|ledge|wood)$/.test(n))receiveLamp(m);
  }
  const obj=new T.InstancedMesh(g,n==='water'?waterMat:m,objects.length);
  for(let i=0;i<objects.length;i++){
   obj.setMatrixAt(i,objects[i].matrixWorld);
   if(leaf){
    let hue=n==='pine'?.236+rand()*.060:rand()<.095?.075+rand()*.037:.182+rand()*.055;
    obj.setColorAt(i,new T.Color().setHSL(hue,.39+rand()*.39,(n==='pine'?.175:.203)+rand()*.17))
   }
  }
  obj.name=objects[0].name;obj.castShadow=!['water','grass','TerrainGrass','CompactGravel','LooseGravel','line','road','paving','pitch','court','stripe','track','tarmac'].includes(n);
  obj.receiveShadow=n!=='water';if(n==='water')water=obj;
  if(leaf){
   const a=g.attributes.normal,p=g.attributes.position;
   for(let i=0;i<a.count;i++){let v=new V(p.getX(i)*.15,1,p.getZ(i)*.15).normalize();a.setXYZ(i,v.x,v.y,v.z)}
  }
  if(/^Micro_|^Craft_|^Sign_stock_|^Craft_colour_/.test(obj.name)){
   g.computeBoundingSphere();obj.castShadow=false;
   const areas=new Map();
   for(const o of objects){
    let e=o.matrixWorld.elements,cell=Math.floor(e[12]/96)+32*Math.floor(e[14]/96);
    if(!areas.has(cell))areas.set(cell,[]);areas.get(cell).push(o)
   }
   for(const list of areas.values()){
    const part=new T.InstancedMesh(g,m,list.length);
    list.forEach((o,i)=>part.setMatrixAt(i,o.matrixWorld));part.receiveShadow=true;part.castShadow=/Craft_stock_/.test(obj.name);part.computeBoundingSphere();
    microSets.push({obj:part,center:part.boundingSphere.center,radius:part.boundingSphere.radius});scene.add(part)
   }
  }else{if(n==='willow')flora.leaves.push(obj);scene.add(obj);if(tree)makeLod(obj,leaf)}
 }
 surroundings();installDusk();seasonInit();worldReady=true;applyEnvironment()
}
const weatherGeo=new T.BufferGeometry(),drops=new Float32Array(3800*3);
for(let i=0;i<drops.length;i++)drops[i]=rand();
weatherGeo.setAttribute('position',new T.BufferAttribute(drops,3));
const weatherFX=new T.Points(weatherGeo,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{time:uniforms.time,snow:{value:0},strength:{value:1}},
 vertexShader:`uniform float snow,time;varying float particleSeed;void main(){
 particleSeed=fract(dot(position,vec3(7.662,55.72,12.85)));
 vec3 pos=position*vec3(52.,38.,52.);pos.y-=time*mix(21.,2.4,snow);pos.x+=time*1.6+snow*sin(time+position.z*60.);
 pos=mod(pos-cameraPosition,vec3(52,38,52))-vec3(26,19,26);
 vec4 mv=viewMatrix*vec4(cameraPosition+pos,1.);gl_Position=projectionMatrix*mv;gl_PointSize=clamp((snow>.5?42.:150.)/max(.6,-mv.z),2.,26.);}`,
 fragmentShader:`uniform float snow,strength;varying float particleSeed;void main(){vec2 p=gl_PointCoord-.5;p.x+=.18*p.y;float d=length(p*vec2(mix(10.,1.,snow),1.));if(d>.5)discard;gl_FragColor=vec4(.9,.95,1.,(1.-smoothstep(.16,.5,d))*mix(.46,.87,snow)*smoothstep(particleSeed-.14,particleSeed+.03,strength));}`}));
weatherFX.frustumCulled=false;weatherFX.renderOrder=1000;scene.add(weatherFX);
function resize(){
 let w=innerWidth,h=innerHeight;
 renderer.setPixelRatio([.72,Math.min(devicePixelRatio,1.15),Math.min(1.7,Math.max(1.3,devicePixelRatio))][state.quality]);
 renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()
}
window.addEventListener('resize',resize);
function applyEnvironment(){
 const {night,weather:w,quality:q}=state,cloud=[0,.79,1,.69][w];
 uniforms.cover.value=cloud;uniforms.wet.value=w===2?1:0;uniforms.aerialMist.value=0;uniforms.dark.value=+night;
 const late=state.dusk&&!night;uniforms.dusk.value=+late;
 uniforms.lightDir.value.copy(late?new V(-.86,.245,-.51).normalize():sunDir);
 shadowAnchor.set(1e4,1e4,1e4);
 localLights.lamps.value=night?1.32:late?.36:0;localLights.edge.value=night?1.27:0;
 scene.fog.color.set(night?0x233851:w===0?0xb4d0e4:w===2?0x8799a5:0xc5d0d6);
 scene.fog.density=[.00165,.003,.0046,.0053][w]*(night?1.18:1);
 hemi.intensity=night?.38:1.04+cloud*.91;hemi.color.set(night?0x86b0eb:0xdeedff);
 hemi.groundColor.set(night?0x7b86a8:0xe6c8a1);
 sun.intensity=night?.39:3.43-cloud*3.09;sun.color.set(night?0xadcfff:w?0xfaf8ee:0xffefda);
 if(late){hemi.intensity=.78;hemi.color.set(0xb4c8ff);hemi.groundColor.set(0xb69c92);sun.color.set(0xffb174);sun.intensity=1.79*(1.-cloud*.93);scene.fog.color.set(0xad9190)}
 for(let m of lamps){m.emissive.set(night||late?0xffcc7e:0x201e1a);m.emissiveIntensity=m.name==='DeckGlow'?(night?1.78:0):night||late?2.12:1}
 for(const m of schoolLetters){
  m.emissive.set(night ? 0xff2517 : 0x000000);
  m.emissiveIntensity = night ? 2.12 : 0;
 }
 for(const light of schoolLetterLights) light.visible = night;
 for(let m of glass){m.emissive.set(night?0xffac4e:0x113245);m.emissiveIntensity=night?3.5:.22}
 for(let [m,c,r] of soils){m.color.copy(c);if(w===3)m.color.multiplyScalar(1.1);if(w===2)m.color.multiplyScalar(.64);m.roughness=w===2?.29:r}
 for(let m of canopies)m.color.set(w===3?0xbcc8d7:0xffffff);
 changeSeason();weatherFX.visible=w>1;weatherFX.material.uniforms.snow.value=+(w===3);weatherGeo.setDrawRange(0,q===0?1500:3800);
 lodOrigin.set(1e5,0,0);const size=[320,640,960][q];ref.setSize(size,size*.625);
 const sm=q===2?4096:2048;
 if(sun.shadow.mapSize.x!==sm){sun.shadow.map?.dispose();sun.shadow.map=null;sun.shadow.mapSize.set(sm,sm)}
 sun.castShadow=q!==0;renderer.shadowMap.needsUpdate=true;lastReflect=-5;resize();
}
resize();
