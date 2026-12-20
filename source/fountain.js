// Three GPU-driven fountain plumes sharing the lake's world coordinates.
// Geometry for the plinths, rocks and pavilion is part of the Blender export.
const {initFountains,updateFountains}=(()=>{
 const root=new T.Group(), evening=new T.Group(), tau=2*Math.PI;
 const clock={value:0}, darkness={value:0}, pixelScale={value:1};
 const parameters={seconds:clock,nightMix:darkness,scalePixels:pixelScale};
 let mist=null, lamp=null, count=0, rng=192677;
 function next(){rng=(Math.imul(1664525,rng)+1013904223)>>>0;return rng/4294967296}
 const common=`
 uniform float seconds,nightMix,scalePixels;
 float pressure(float t,float id){return 1.+.06*sin(t*1.63+id*3.8)+.035*sin(t*3.13+id);}
 vec3 sprayColor(float light){
   return mix(vec3(.69,.902,1.),vec3(.14,.57,.87),nightMix)*light;
 }
 `;
 // A ballistic arc with a small height offset so its tip meets the lake exactly.
 const path=`
 vec3 trajectory(vec3 center,vec4 nozzle,vec4 stream,float age){
   float az=nozzle.x;
   vec2 dir=vec2(cos(az),sin(az));
   float reach=nozzle.y, h=nozzle.z;
   float elapsed=age*nozzle.w;
   float launched=seconds-elapsed;
   float y=4.*age*(1.-age)*h*pressure(launched,stream.x);
   vec2 p=dir*(stream.y+reach*age);
   float spread=age*age*stream.z;
   p+=spread*vec2(sin(launched*9.+stream.w),cos(launched*7.5+stream.w));
   return center+vec3(p.x,mix(.20,.098,age)+y,p.y);
 }
 `;
 function attr(geo,key,values,n){geo.setAttribute(key,new T.Float32BufferAttribute(values,n))}
 function particleScale(r,s,c){
   const height=r.getRenderTarget()?.height||r.domElement.height;
   pixelScale.value=height*.5*c.projectionMatrix.elements[5]
 }
 function streams(centers){
   const jets=[],xyz=[],noz=[],props=[],params=[],indices=[];
   const segments=32;
   centers.forEach(([x,z],i)=>{
     function add(angle,reach,h,offset,radius,spread){
       const nozzle=[angle,reach,h,Math.sqrt(8*h/9.81)];
       const stream=[i,offset,spread,next()*tau];
       const base=xyz.length/3;
       jets.push({x,z,nozzle,stream});
       for(let j=0;j<=segments;j++){
         for(const side of [-1,1]){
           xyz.push(x,0,z);noz.push(...nozzle);props.push(...stream);
           params.push(j/segments,side,radius)
         }
         const k=base+j*2;
         if(j)indices.push(k-2,k-1,k,k,k-1,k+1)
       }
     }
     const height=i===1?6.45:4.55;
     for(let j=0;j<5;j++)add(j*tau/5,1.05+next()*.47,height*(.89+.11*next()),.035,.088,.29);
     for(let j=0;j<10;j++)add(j*tau/10+i*.32,2.9+(i===1?.28:0),height*.43,.42,.047,.115)
   });
   const g=new T.BufferGeometry();g.setIndex(indices);
   attr(g,'position',xyz,3);attr(g,'nozzle',noz,4);attr(g,'stream',props,4);attr(g,'jet',params,3);
   const material=new T.ShaderMaterial({
     uniforms:parameters,transparent:true,side:T.DoubleSide,forceSinglePass:true,depthWrite:false,
     vertexShader:common+path+`
       attribute vec4 nozzle,stream;
       attribute vec3 jet;
       varying vec3 vJet;
       void main(){
         float age=jet.x;
         vec3 p=trajectory(position,nozzle,stream,age);
         vec3 tangent=trajectory(position,nozzle,stream,age+.002)-p;
         vec3 axis=normalize(cross(cameraPosition-p,tangent)+vec3(.00001));
         p+=axis*jet.y*jet.z*(.82+age*1.55);
         vJet=vec3(age,jet.y,stream.w);
         gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
       }
     `,
     fragmentShader:common+`
       varying vec3 vJet;
       void main(){
         float a=vJet.x;
         float streak=sin(a*78.-seconds*31.+vJet.z+vJet.y*2.);
         float edge=1.-smoothstep(.21,1.,abs(vJet.y));
         float strength=edge*(.77+.14*streak)*(1.-smoothstep(.19,.83,a));
         gl_FragColor=vec4(sprayColor(1.03+streak*.14),strength);
         #include <colorspace_fragment>
       }
     `
   });
   const ribbons=new T.Mesh(g,material);ribbons.frustumCulled=false;root.add(ribbons);
   return jets
 }
 function droplets(jets){
   const xyz=[],noz=[],props=[],drops=[];
   // Interleave jets so reducing the draw range preserves the silhouette.
   for(let row=0;row<193;row++){
     for(const {x,z,nozzle,stream} of jets){
       xyz.push(x,0,z);
       const angle=nozzle[0]+(next()-.5)*.19;
       const h=nozzle[2]*(.87+next()*.21);
       noz.push(angle,nozzle[1]*(.83+.34*next()),h,Math.sqrt(8*h/9.81));
       props.push(stream[0],stream[1],stream[2]+next()*.28,next()*tau);
       drops.push(next(),next(),next(),row%5===0?1:0)
     }
   }
   count=xyz.length/3;
   const g=new T.BufferGeometry();
   attr(g,'position',xyz,3);attr(g,'nozzle',noz,4);attr(g,'stream',props,4);attr(g,'drop',drops,4);
   const m=new T.ShaderMaterial({
     transparent:true,depthWrite:false,uniforms:parameters,
     vertexShader:common+path+`
       attribute vec4 nozzle,stream,drop;
       varying vec2 vDroplet;
       void main(){
         float a=fract(seconds/nozzle.w+drop.x);
         vec3 p=trajectory(position,nozzle,stream,a);
         float diameter=.038+.094*drop.y+.074*a;
         float alpha=.38+.38*drop.z;
         if(drop.w>.5){
           // Small rebounds originate at the jet's contact with the water.
           a=fract(seconds*(1.85+drop.y)+drop.x);
           p=trajectory(position,nozzle,stream,1.);
           p.y+=a*(1.-a)*(.4+1.2*drop.z);
           p.xz+=vec2(cos(stream.w),sin(stream.w))*a*.83;
           diameter*=1.45;
           alpha*=1.-a;
         }else{
           p.xz+=a*.47*drop.y*vec2(cos(drop.x*91.),sin(drop.x*91.));
           alpha*=smoothstep(.015,.21,a);
         }
         vec4 mv=viewMatrix*vec4(p,1.);
         gl_PointSize=clamp(diameter*scalePixels/max(.16,-mv.z),1.22,22.);
         gl_Position=projectionMatrix*mv;
         vDroplet=vec2(alpha,.84+.4*drop.x);
       }
     `,
     fragmentShader:common+`
       varying vec2 vDroplet;
       void main(){
         float r=2.*length(gl_PointCoord-.5);
         if(r>=1.)discard;
         gl_FragColor=vec4(sprayColor(vDroplet.y),vDroplet.x*(1.-smoothstep(.06,1.,r)));
         #include <colorspace_fragment>
       }
     `
   });
   mist=new T.Points(g,m);mist.onBeforeRender=particleScale;mist.frustumCulled=false;
   root.add(mist)
 }
 function rippleSurfaces(centers){
   const m=new T.ShaderMaterial({
     transparent:true,depthWrite:false,uniforms:parameters,
     vertexShader:`
       varying vec2 lakeUV;
       void main(){
         lakeUV=position.xy;
         gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
       }
     `,
     fragmentShader:common+`
       varying vec2 lakeUV;
       void main(){
         float d=length(lakeUV);
         if(d>6.)discard;
         float t=seconds;
         float f=sin(lakeUV.x*5.+t*2.4)*cos(lakeUV.y*7.-t*2.);
         float jitter=.073*f+.044*sin(lakeUV.y*16.+lakeUV.x*15.+2.9*t);
         float ripple=.5+.5*sin(12.*d+3.9*jitter-10.5*t);
         float foam=exp(-3.8*pow(abs(d+jitter-1.39),2.))+.72*exp(-3.*pow(abs(d+jitter-3.45),2.));
         float strength=(1.-smoothstep(3.8,6.,d))*(.26*pow(ripple,6.)+(.37+.19*f)*foam);
         gl_FragColor=vec4(sprayColor(.95),strength);
         #include <colorspace_fragment>
       }
     `
   });
   const mesh=new T.InstancedMesh(new T.PlaneGeometry(12,12),m,centers.length);
   const matrix=new T.Matrix4().makeRotationX(-Math.PI/2);
   centers.forEach(([x,z],i)=>mesh.setMatrixAt(i,matrix.setPosition(x,.112,z)));
   root.add(mesh)
 }
 function lighting(){
   const {center:[cx,cz],radii:[rx,rz],pavilion:[px,pz]}=config.lake;
   // Same 96 vertices and shoreline function as the Blender embankment.
   const shore=[];
   for(let j=0;j<96;j++){
     const [x,z]=config.lake.rim[j];shore.push(new T.Vector3(x,.512,z))
   }
   const ring=new T.TubeGeometry(new T.CatmullRomCurve3(shore,true),192,.071,5,true);
   evening.add(new T.Mesh(ring,new T.MeshBasicMaterial({color:0xffcc75})));
   const lights=new T.InstancedMesh(new T.SphereGeometry(.155,10,6),new T.MeshBasicMaterial({color:0xf6fbff}),8);
   const mt=new T.Matrix4();
   for(let i=0;i<8;i++){
     const a=(i+.5)*tau/8;
     lights.setMatrixAt(i,mt.setPosition(px+3.37*Math.cos(a),4.57,pz+3.37*Math.sin(a)))
   }
   evening.add(lights);
   // Single local light illuminates beams and paving without shadow passes.
   lamp=new T.PointLight(0xefF7ff,0,11,2);
   lamp.position.set(px,4.24,pz);scene.add(lamp);
   const glowMat=new T.ShaderMaterial({
     uniforms:parameters,transparent:true,depthWrite:false,blending:T.AdditiveBlending,
     vertexShader:common+`
       void main(){
        vec4 mv=modelViewMatrix*vec4(position,1.);
        gl_PointSize=clamp(1.14*scalePixels/max(.25,-mv.z),2.,68.);
        gl_Position=projectionMatrix*mv;
       }
     `,
     fragmentShader:`
       void main(){
         vec2 p=gl_PointCoord-.5;
         gl_FragColor=vec4(1.,.55,.12,.32*exp(-dot(p,p)*24.));
         #include <colorspace_fragment>
       }
     `
   });
   const glow=new T.Points(new T.BufferGeometry().setFromPoints(shore),glowMat);
   glow.onBeforeRender=particleScale;evening.add(glow);root.add(evening)
 }
 function initFountains(){
   const arr=config.lake.fountains;
   if(mist||!arr?.length)return;
   droplets(streams(arr));rippleSurfaces(arr);lighting();
   root.name='CuiLiuLakeFX';scene.add(root);updateFountains(0)
 }
 function updateFountains(t){
   if(!mist)return;
   clock.value=t;darkness.value=+state.night;
   const [x,z]=config.lake.center;
   const d=Math.hypot(camera.position.x-x,camera.position.z-z,camera.position.y);
   root.visible=d<365;
   evening.visible=state.night;
   lamp.intensity=state.night?25:0;
   const fraction=[.41,.75,1][state.quality]*(d>145?.52:1);
   mist.geometry.setDrawRange(0,Math.floor(count*fraction))
 }
 return {initFountains,updateFountains}
})();
