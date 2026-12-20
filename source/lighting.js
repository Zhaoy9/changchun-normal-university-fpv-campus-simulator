// Two independent light fields, built from the model's luminaire centres, in metres.
// These are linear incident-light factors, independent of exposure and albedo.
const localLights={lamps:{value:0},edge:{value:0}};
function lightTexture(sizeX,sizeY,x0,z0,width,depth,segments,R,soft){
 const bytes=new Uint8Array(sizeX*sizeY),sx=sizeX/width,sz=sizeY/depth;
 for(const [x,z,u,v] of segments){
  const dx=u-x,dz=v-z,l=Math.max(dx*dx+dz*dz,1e-8);
  const endX=Math.min(sizeX,Math.ceil((Math.max(x,u)+R-x0)*sx)),endZ=Math.min(sizeY,Math.ceil((Math.max(z,v)+R-z0)*sz));
  for(let j=Math.max(0,Math.floor((Math.min(z,v)-R-z0)*sz));j<endZ;j++){
   const Z=z0+(j+.5)/sz-z;
   for(let i=Math.max(0,Math.floor((Math.min(x,u)-R-x0)*sx));i<endX;i++){
    const X=x0+(i+.5)/sx-x,t=clamp((X*dx+Z*dz)/l,0,1);
    const d2=(X-t*dx)**2+(Z-t*dz)**2;
    if(d2>=R*R)continue;
    const a=(1-d2/(R*R))**2/(1+d2/(soft*soft)),k=j*sizeX+i;
    bytes[k]=Math.min(255,Math.round(bytes[k]+a*241))
   }
  }
 }
 const m=new T.DataTexture(bytes,sizeX,sizeY,T.RedFormat);
 m.minFilter=T.LinearMipmapLinearFilter;m.magFilter=T.LinearFilter;m.generateMipmaps=true;m.needsUpdate=true;return {value:m}
}
localLights.street=lightTexture(1536,1536,-512,-544,1024,1024,generated.lights.map(([x,z])=>[x,z,x,z]),11.4,5.4);
localLights.board=lightTexture(768,1536,110,-102,78,156,generated.deckStrip.map(([[x,,z],[u,,v]])=>[x,z,u,v]),2.38,.73);
function receiveLamp(m){
 const prev=m.onBeforeCompile,deck=m.name.startsWith('Timber'),wood=m.name==='bark',post=m.name==='metal';
 const key=m.customProgramCacheKey();
 m.customProgramCacheKey=()=>key+'-local-'+[deck,wood,post].join('-');
 m.onBeforeCompile=(s,r)=>{
  prev.call(m,s,r);
  Object.assign(s.uniforms,{lampField:localLights.street,deckField:localLights.board,streetStrength:localLights.lamps,edgeStrength:localLights.edge});
  s.vertexShader='varying vec3 fixtureP;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   fixtureP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;`);
  s.fragmentShader='uniform sampler2D lampField,deckField;uniform float streetStrength,edgeStrength;varying vec3 fixtureP;\n'+s.fragmentShader.replace('#include <aomap_fragment>',`#include <aomap_fragment>
   if(streetStrength>0.0){
    vec2 uvLamp=(fixtureP.xz+vec2(512.,544.))/1024.;
    float beam=texture2D(lampField,uvLamp).r;
    float facing=clamp(dot(inverseTransformDirection(normal,viewMatrix),vec3(0.,1.,0.)),0.,1.);
    float falloff=${wood||post?'(1.-smoothstep(.5,6.7,fixtureP.y))*.45':'(1.-smoothstep(.3,2.8,fixtureP.y))*(.51+.49*facing)'};
    vec3 irradiance27=vec3(1.,.708,.407)*beam*falloff*streetStrength;
    ${deck?`vec2 boardUV=(fixtureP.xz-vec2(110.,-102.))/vec2(78.,156.);
    float nearEdge=texture2D(deckField,clamp(boardUV,vec2(0.),vec2(1.))).r;
    irradiance27+=vec3(1.,.57,.25)*nearEdge*edgeStrength*(.43+.57*facing)*step(fixtureP.x,181.);`:''}
    reflectedLight.indirectDiffuse+=diffuseColor.rgb*irradiance27;
   }`)
 }
}

