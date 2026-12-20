// The 80-second recording advances the complete live path monotonically.
// Presentation seconds, arc metres, unwrapped yaw, pitch, bank (degrees).
const take=[
 [0,0,0,-3,0],[2.35,38,0,0,0],[3.42,93,-1,-6,0],[4.95,222,-19,-7,-4],
 [5.83,265,-55,-13,-6],[6.86,355,-86,-13,2],[7.86,439,-54,-7,5],
 [8.95,477,-48,-3,3],[10.1,568,-16,-18,4],[11.46,700,-52,-20,-7],
 [12.66,777,-134,-18,-6],[13.5,830,-178,-16,-4],[14.65,910,-231,-12,-5],
 [15.66,972,-272,-21,-5],[16.8,1084,-307,-13,0],[17.86,1180,-279,-8,5],
 [19.42,1324,-264,-11,3],[20.69,1416,-205,-22,7],[22.05,1556,-157,-19,4],
 [23.18,1643,-120,-15,4],[24.6,1700,-119,-5,-3],[26.11,1766,-177,12,-5],
 [27.42,1799,-158,13,3],[28.72,1824,-149,12,2],[30.2,1868,-138,-4,0],
 [31.62,1974,-181,-18,-6],[32.98,2114,-256,-19,-6],[34.23,2220,-328,-16,-4],
 [35.41,2324,-299,-13,5],[36.52,2383,-284,-8,-3],[37.48,2420,-338,-17,-6],
 [38.65,2502,-391,-18,1],[39.93,2555,-361,-3,3],[41.09,2571,-353,0,0],
 [42.04,2586,-340,-2,3],[42.98,2614,-378,-12,-6],[44,2675,-443,-16,-6],
 [45.04,2756,-488,-6,-4],[46.45,2795,-522,11,-3],[47.74,2834,-568,3,-3],
 [48.85,2890,-586,-24,-2],[49.85,2960,-600,-49,-1],[52.5,campusTour.path.length-407,-698,-81,0],
 [54.3,campusTour.path.length-53,-719,-89,0],[55,campusTour.path.length,-720,-90,0],[60,campusTour.path.length,-720,-90,0]
];
// Keep all original poses. Stretch the moving portion only, then hold for five seconds.
const motionSeconds=75, holdSeconds=5;
for(const key of take) key[0]=key[0]<=55 ? key[0]*motionSeconds/55 : motionSeconds+holdSeconds;
function sweep(t,k) {
 let i=0;
 while(i<take.length-2&&take[i+1][0]<t)i++;
 const a=take[i],b=take[i+1],span=b[0]-a[0],u=(t-a[0])/span;
 function slope(j){
  if(j===0||j===take.length-1)return 0;
  const [p,q,r]=take.slice(j-1,j+2);
  const l=(q[k]-p[k])/(q[0]-p[0]),v=(r[k]-q[k])/(r[0]-q[0]);
  return l*v<=0?0:2*l*v/(l+v);
 }
 return mix(a[k],b[k],u*u*(3-2*u))+span*u*(1-u)*((1-u)*slope(i)-u*slope(i+1));
}
const hidden=[], gateInscriptions=[];
scene.traverse(o=>{
 if(!o.isMesh)return;
 // The lettering on the entrance stone is geometry, not an overlay.
 if(o.material?.name==='RaisedInk' && o.name.startsWith('gate_')){
  o.visible=true;gateInscriptions.push(o.name);return;
 }
 if(/^(RaisedInk|UniversityRed|BuildingNumber|DunpinRed|ArtInk|LibraryLetters|lakeSign|sign|motto|oldlib|shangde|gate|art)$/.test(o.material?.name)||/^HongyiName|^DunpinName/.test(o.name)){
  o.visible=false;hidden.push(o.name);
 }
});
if(!gateInscriptions.length)throw Error('Missing south entrance lettering');
let frameIndex=0;
window.takeFrames=(n,fps)=>{
 const result=[],samples=[];
 for(let j=0;j<n;j++){
  const time=frameIndex/fps;
  const target=time>=motionSeconds?campusTour.path.length:sweep(time,1);
  let sub=0;
  while(campusTour.metres<target-1e-7 && !campusTour.ready){
   integrate(dt0);if(++sub>1500)throw Error('Unexpected take speed');
  }
  if(time>motionSeconds)for(let k=0;k<120/fps;k++)integrate(dt0);
  tourTime=time;
  campusPose(sub*dt0);
  // Interpolate between physics steps at the requested travel distance.
  P.copy(campusTour.path.curve.getPointAt(Math.min(1,target/campusTour.path.length)));
  camera.position.copy(P);
  const angles=[sweep(time,3),sweep(time,2),sweep(time,4)];
  camera.rotation.set(...angles.map(a=>a*deg),'YXZ');
  camera.fov=mix(76,campusTour.path.frame.fov,smooth(48,54,time*55/motionSeconds));
  camera.updateProjectionMatrix();
  renderWorld(time);
  result.push(canvas.toDataURL('image/jpeg',.94).split(',')[1]);
  samples.push({frame:frameIndex++,metres:target,stage:campusTour.stage,xyz:P.toArray(),angles});
 }
 return {frames:result,samples};
};
window.finishTake=()=>{
 for(let k=0;k<6&&!campusTour.ready;k++)integrate(dt0);
 tourTime=motionSeconds+holdSeconds;
 return {state:captureInfo(),hidden,gateInscriptions};
};
