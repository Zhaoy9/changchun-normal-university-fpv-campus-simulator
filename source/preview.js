import * as T from 'three';
import { GLTFLoader } from 'gltf';
let r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
r.setSize(960,640);document.body.append(r.domElement);
const loader=new GLTFLoader();
window.show=async(name,side=1)=>{
 const {scene:s}=await loader.parseAsync(await unzip(GLBS[name]),'');
 s.background=new T.Color(0xdbe6eb);
 const groups=new Map();
 s.updateMatrixWorld();s.traverse(m=>{
  if(!m.isMesh)return;
  if(/leaf|pine/.test(m.material.name)){m.material.transparent=false;m.material.depthWrite=true;m.material.alphaTest=.36;m.material.color.set(0x698247);m.material.side=T.DoubleSide}
  if(!groups.has(m.geometry))groups.set(m.geometry,[]);groups.get(m.geometry).push(m);
 });
 for(let [g,list] of groups)if(list.length>1){let batch=new T.InstancedMesh(g,list[0].material,list.length);list.forEach((o,i)=>{batch.setMatrixAt(i,o.matrixWorld);o.removeFromParent()});s.add(batch)}
 let b=new T.Box3().setFromObject(s),center=b.getCenter(new T.Vector3()),size=b.getSize(new T.Vector3());
 let w=Math.max(size.x,size.z,size.y)*(name==='tower'?2.04:1.45), campus=name==='campus';
 if(campus||name==='grounds'){center.set(0,0,-90);w=1310}
 if(name==='perimeter'){w=1740;center.set(0,0,-80)}
 if(name==='grounds'){w=1460;center.set(15,0,-79)}
 let c=new T.OrthographicCamera(-w/2,w/2,w/3,-w/3,.1,7000);
 let k=(['tower','art'].includes(name)?-1:1)*side;
 c.position.copy(center).add(new T.Vector3((name==='art'?-1.36:.56)*k*(name==='art'?-1:1),campus||name==='grounds'?2.12:name==='lake'?.91:.47,k).multiplyScalar(w));
 if(name==='westgate')c.position.copy(center).add(new T.Vector3(-w,.37*w,-w*.23));
 if(name==='dunpin')c.position.copy(center).add(new T.Vector3(-w,.57*w,w));
 if(name==='perimeter'||name==='grounds'||campus)c.position.copy(center).add(new T.Vector3(.02*w,2.5*w,.61*w));
 if(name==='lake')c.position.copy(center).add(new T.Vector3(-w*.37,w*.77,-w));
 c.lookAt(center);
 let light=new T.DirectionalLight(0xffedcd,2.46);light.position.set((name==='westgate'||name==='dunpin'?-.8:.6),1.25,.78*k);
 r.shadowMap.enabled=!campus&&name!=='grounds'&&name!=='perimeter';
 if(r.shadowMap.enabled){
  s.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true}});
  light.position.multiplyScalar(w);light.castShadow=true;light.shadow.mapSize.set(1536,1536);light.shadow.bias=-.00018;light.shadow.normalBias=.023;
  Object.assign(light.shadow.camera,{left:-w*.6,right:w*.6,top:w*.64,bottom:-w*.64,far:w*3});light.shadow.camera.updateProjectionMatrix()
 }
 s.add(light,new T.HemisphereLight(0xe6f4ff,0xb9ada3,1.79));
 if(campus){let fg=new T.Mesh(new T.PlaneGeometry(3800,3800),new T.MeshBasicMaterial({color:0x879d54}));fg.rotation.x=-Math.PI/2;fg.position.y=-.12;s.add(fg)}if(!campus){let floor=new T.Mesh(new T.PlaneGeometry(w*5,w*5),new T.MeshStandardMaterial({color:0xd1dbe0}));floor.receiveShadow=true;floor.rotation.x=-Math.PI/2;floor.position.y=-.05;s.add(floor)}
 r.render(s,c);
 let url=r.domElement.toDataURL();s.traverse(m=>{if(m.isMesh){m.geometry.dispose();m.material.map?.dispose();m.material.dispose();m.dispose?.()}});
 return url;
};window.ready=true;
