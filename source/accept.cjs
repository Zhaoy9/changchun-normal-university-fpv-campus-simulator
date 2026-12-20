// Playwright smoke test for the actual self-contained page, plus an isolated collision probe.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('assert/strict');
const out=path.resolve(__dirname,'../comparison'),html=path.resolve(__dirname,'../index.html');
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']});
 let results=[],errors=[],http=[];
 const ok=(name,value)=>{assert(value,name);results.push(name);console.log(name)};
 const tmp=path.resolve(require('os').tmpdir(),'campus-probe-'+process.pid+'.html');
 try{
 let p=await b.newPage({viewport:{width:1280,height:720}});await p.context().setOffline(true);
 p.on('request',r=>{if(/^https?:/.test(r.url()))http.push(r.url())});
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-500))});p.on('pageerror',e=>errors.push(String(e)));
 async function open(f){await p.goto(pathToFileURL(f).href);await p.waitForFunction(()=>document.querySelector('#loading').hidden,null,{timeout:35000})}
 await open(html);
 await p.screenshot({path:path.join(out,'start.png')});
 ok('offline',!http.length);
 await p.keyboard.down('w');await p.waitForFunction(()=>+document.querySelector('#speed').textContent>2);await p.keyboard.up('w');
 ok('thrust',true);await p.keyboard.press('r');await p.waitForTimeout(320);
 ok('home',+await p.innerText('#height')===40 && +await p.innerText('#speed')===0);
 await p.click('#tour');await p.waitForTimeout(600);await p.click('#pause');
 let val=()=>p.inputValue('#progress'),a=+await val();await p.waitForTimeout(340);
 ok('pause',a===+await val()&&a>0);await p.click('#pause');await p.waitForTimeout(440);ok('continue',+await val()>a);
 await p.click('#next');await p.selectOption('#rate','2');ok('next',await p.locator('#routeSelect').evaluate(s=>s.selectedIndex===1));
 await p.click('#manual');await p.keyboard.press('r');
 await p.keyboard.press('m');ok('map',await p.locator('#mapBox').evaluate(b=>b.classList.contains('big')));await p.screenshot({path:path.join(out,'map.png')});await p.keyboard.press('m');
 await p.click('#settings');await p.screenshot({path:path.join(out,'settings.png')});await p.click('#close');
 await p.keyboard.press('t');ok('autumn shortcut',await p.locator('#season').evaluate(s=>s.selectedIndex===2));
 await p.keyboard.press('t');ok('winter shortcut',await p.locator('#season').evaluate(s=>s.selectedIndex===3));
 for(let i of [2,3,1,0]){
  await p.click('#weather');await p.click('#menu button:nth-child('+(i+1)+')');await p.waitForTimeout(430);
  ok(['sun','cloud','rain','snow'][i],(await p.innerText('#weather')).trim()===['晴天','阴天','雨天','雪天'][i]);
  if(i>=2)await p.screenshot({path:path.join(out,(i===2?'rain':'snow')+'.png')})
 }
 for(let i of [0,2,1]){await p.click('#quality');await p.click('#menu button:nth-child('+(i+1)+')');await p.waitForTimeout(420);ok('quality '+i,(await p.innerText('#quality')).trim()===['流畅','高清','超清'][i])}
 await p.keyboard.press('b');ok('dusk',await p.isChecked('#dusk'));await p.keyboard.press('b');await p.click('#day');await p.waitForTimeout(400);await p.screenshot({path:path.join(out,'night.png')});await p.click('#day');
 const injection=`window.probe=()=>{
  reset();P.set(0,31,-22);velocity.set(0,0,24);
  let rebound=false;for(let j=0;j<65;j++){integrate(dt0);if(velocity.z<0&&flight.impact>.2)rebound=true}
  reset();let resetOk=P.distanceTo(new V(...config.home.slice(0,3)))<.001&&velocity.length()===0;
  let routes=[],spawns=[];
  for(const [i,tr] of trails.entries()){
   for(let j=0;j<=2000;j++){let p=tr.curve.getPointAt(j/2000);if(nearby(p).some(o=>contact(p,o))||detailContact(p,true)){routes.push([i,j]);break}}
  }
  for(let j=0;j<config.spawns.length;j++){spawnAt(j);if(detailContact(P,true)||nearby(P).some(o=>contact(P,o)))spawns.push(j)}
  const blocked=p=>!!(nearby(p).some(o=>contact(p,o))||detailContact(p,true));
  const west=[];for(let i=-354;i<=-265;i+=.25)if(blocked(new V(i,1.68,36)))west.push(i);
  const st=config.administration.steps,land=st.backZ-st.platformDepth;
  const [pitchX,pitchZ,pitchW,pitchD]=config.smallSoccer;
  const canopyHit=blocked(new V(0,st.springHeight+st.crownRise+.03,-22.53)),clearBelow=!blocked(new V(13,9.93,-17))&&!blocked(new V(0,6.9,-17));
  const steps=blocked(new V(1,3.73,-16)),oldWall=blocked(new V(206.85,6,-185));
  const failures={};
  for(let j=0;j<st.risers;j++){
    const z=land-(st.risers-j-.5)*st.tread,y=.071+(j+1)*st.riseTotal/st.risers;
    if(!blocked(new V(1,y+.13,z))||blocked(new V(1,y+.73,z)))failures['tread'+j]=true
  }
  function corridor(k,x,z,X,Z,y=1.67){
   const n=Math.ceil(Math.hypot(X-x,Z-z)*6);
   for(let j=0;j<=n;j++){const p=new V(x+(X-x)*j/n,y,z+(Z-z)*j/n);if(blocked(p)){failures[k]=p.toArray();break}}
  }
  const samples={routes:0,metres:0,passes:0};
  for(const [i,[n,width,path]] of [...config.roads,...config.externalRoads,...config.links].entries()){
   samples.routes++;
   for(let j=1;j<path.length;j++){
    const [x,z]=path[j-1],[u,v]=path[j],d=Math.hypot(u-x,v-z);
    samples.metres+=d;samples.passes+=Math.ceil(d*6)+1;
    corridor(n+'_'+i+'_'+j,x,z,u,v)
   }
  }
  for(const y of [.58,1.1,1.68])for(let offset=-2.32;offset<2.41;offset+=.25)
    corridor('removedPlinth'+y,207+offset,-125.11,207+offset,-123.83,y)
  for(const [id,x,z,u,v] of [['floor5',378.9,-177,378.9,-142],['south6',173,-226.08,241,-226.08],['east6',261.12,-299,261.12,-229],['gateToQuest',186,75,186,-140]]){
   corridor(id,x,z,u,v)
  }
  for(const spec of config.shopFloors){
   const [kind,place,x,z,w,d,h,angle]=config.buildings.find(b=>b[0]===spec.kind);
   const c=Math.cos(angle*deg),s=Math.sin(angle*deg);
   const point=(u,depth)=>new V(x+c*u+s*depth,1.65,z-s*u+c*depth);
   if(blocked(point(.6,d/2+.08))||!blocked(point(.6,d/2-spec.setback+.12)))failures['facade-'+kind]=true
  }
  const stand=config.gymStand,[sx,sz]=stand.front;
  corridor('gymStandCentralPassage',sx,sz-2,sx,stand.back-1.1);
  for(let row=0;row<stand.rows;row++){
   const y=stand.walkHeight+(row+1)*stand.rise,z=sz+(row+.5)*stand.tread;
   if(!blocked(new V(sx+13,y+.13,z))||blocked(new V(sx+13,y+.83,z)))failures['grandstandRow'+row]=true;
  }
  corridor('standWalk',sx-stand.width/2+1,sz-3,sx-5,sz-3,stand.walkHeight+1.67);
  corridor('lakesideWalk',-79,-111.51,-44,-111.51,2.21);
  corridor('lakeBridge',-62,-66,-62,-77,2.20);
  if(blocked(new V(-62,6.25,-76))||!blocked(new V(-62,4.56,-76)))failures.pavilion=true;
  corridor('smallPitchLength',pitchX+8,pitchZ-pitchD/2+3,pitchX+8,pitchZ+pitchD/2-3);
  corridor('smallPitchWidth',pitchX-pitchW/2+1,pitchZ-5,pitchX+pitchW/2-1,pitchZ-5);
  corridor('smallPitchBrickEntry',pitchX,pitchZ+pitchD/2+5.8,pitchX,pitchZ+pitchD/2+.15);
  corridor('joinedSportsTurf',pitchX+pitchW/2-1,pitchZ-22,-37.9,pitchZ-22);
  if('gatePaint' in config.surfacePlan || scene.children.some(o=>/^Gate(Blue|Yellow)/.test(o.material?.name)))failures.gatePaintRemoved=false;
  const surfaceNames=new Set(['road','CompactGravel','LooseGravel','BrickSidewalk','GateBlue','GateYellow','ConcreteYard','SoccerApron','SmallTurfA','SmallTurfB','pitch','stripe','track','grass','TerrainGrass']);
  const pavement=scene.children.filter(o=>o.isMesh && surfaceNames.has(o.material.name));
  const ray=new T.Raycaster(new V(),new V(0,-1,0),0,4);
  const [a,b]=generated.sidewalks.find(({path})=>Math.hypot(path[1][0]-path[0][0],path[1][1]-path[0][1])>5).path;
  corridor('leftDeckApproach',186,46,170,45.77);
  corridor('rightBrickPath',193.73,53,193.73,41);
  const namedSurfaces=[
    ['leftBrick',178.27,50.5,'BrickSidewalk'],['rightBrick',193.73,47.8,'BrickSidewalk'],
    ['driveway',186,47,'road'],['walk',-143,-300,'CompactGravel'],['shoulder',-122.42,-299.4,'LooseGravel'],['formerFill',-111,-287,'road'],['fifth',375,-149,'CompactGravel'],['dormitory',208,-305.4,'road'],
    ['brick',(a[0]+b[0])/2,(a[1]+b[1])/2,'BrickSidewalk'],
    ['greenApron',pitchX+11,pitchZ+pitchD/2+3,'SoccerApron'],['joinedSportsTurf',(pitchX+pitchW/2-37.3)/2,pitchZ-22,'SmallTurfB'],['finishedTerrain',-327,192,'TerrainGrass']
  ];
  const [treeWest,treeNorth,treeEast,treeSouth]=config.surfacePlan.sportsTreeClearance;
  if(generated.trees.some(([x,z])=>x>=treeWest&&x<=treeEast&&z>=treeNorth&&z<=treeSouth))failures.sportsTrees=true;
  if(scene.getObjectByName('SportsGrass'))failures.sportsGrassOverlay=true;
  const grassTransform=new T.Matrix4();
  const [bridgeNW,,bridgeSE]=config.surfacePlan.sportsTurfBridge;
  for(const tile of flora.tufts.children){
   for(let i=0;i<tile.count;i++){
    tile.getMatrixAt(i,grassTransform);
    const x=grassTransform.elements[12], z=grassTransform.elements[14];
    const insidePitch=([cx,cz,w,d])=>Math.abs(x-cx)<=w/2&&Math.abs(z-cz)<=d/2;
    const onBridge=x>=bridgeNW[0]&&x<=bridgeSE[0]&&z>=bridgeNW[1]&&z<=bridgeSE[1];
    if(insidePitch(config.field)||insidePitch(config.smallSoccer)||onBridge)failures.sportsGrassOverlay=true;
   }
  }
  if(config.field[0]-config.field[2]/2-(pitchX+pitchW/2)!==0 || pitchZ!==config.field[1] || pitchD!==config.field[3])failures.sportsGap=true;
  if(generated.landscapeTreeCount!==0)failures.reintroducedPlaceholderTrees=true;
  const sampledSurfaces={};
  for(const [name,x,z,expected] of namedSurfaces){
    ray.ray.origin.set(x,3,z);
    const top=ray.intersectObjects(pavement,false)[0]?.object.material.name;
    sampledSurfaces[name]=top;
    if(top!==expected)failures['surface:'+name]=[top,expected];
  }
  if(generated.sidewalks.length<20)failures.treeSidewalks=true;
  for (const side of [-1,1]){
   if(!blocked(new V(pitchX+2.6,.8,pitchZ+side*(pitchD-8)/2)))failures['smallGoalPost'+side]=true;
  }
  corridor('landing',0,-21,0,-16,5.24);corridor('southFoot',180.5,73,180.5,51);corridor('southVehicle',186,84,186,42);
  corridor('westFoot',-352,39.63,-325,39.63);corridor('westVehicle',-354,35,-316,35);
  corridor('sixSevenNS',207,-248,207,-363);const lane=config.roads.find(r=>r[2][0][1]===-307)[2];
  corridor('sixSevenEW',lane[0][0]-2,-307,lane[1][0]+3.5,-307);
  const outsideTree=generated.trees.find(t=>Math.hypot(t[0]-277.77,t[1]+306.85)<.1);
  if(!outsideTree||!blocked(new V(outsideTree[0]-.2,1.67,outsideTree[1])))failures.treeOutsideLane=true;
  for(const [i,[x,z,w,d]] of [config.field,config.court,...config.auxCourts].entries()){
   for(const s of [-1,1]){
    corridor('entrance'+i+'/'+s,x,z+d/2*s-2,x,z+d/2*s+2);
    if(i===0&&s===1){
      corridor('openTrackEdge',x+6,z+d/2-1,x+6,z+d/2+2);
      continue;
    }
    if(!blocked(new V(x+6,1.29,z+s*d/2+.05)))failures['fence'+i+'/'+s]=false
   }
  }
  for(const [i,{path}] of config.boards.entries())for(let j=1;j<path.length;j++)corridor('deck'+i+'/'+j,...path[j-1],...path[j]);
  for(const [name,x,z,t,u,w,v,b,q] of config.access){
   const pos=(U,Y,VV)=>new V(x+U*Math.cos(t*deg)+VV*Math.sin(t*deg),Y,z-U*Math.sin(t*deg)+VV*Math.cos(t*deg));
   for(let s of [-1,1]){
    const d=u+s*(w/2-.46);
    if(!blocked(pos(d,1.61,v+.47))||!blocked(pos(d,name==='南门'?2.89:2.72,v+.47)))failures[name+' canopy'+s]=false
   }
   if(!blocked(pos(b+.2,.86,q)))failures[name+' boom']=false;
  }
  const deckMats=[...new Set(scene.children.filter(o=>o.material?.name==='DeckGlow'||o.material?.name.startsWith('Timber')).map(o=>o.material))];
  state.night=true;applyEnvironment();
  let lit=deckMats.some(m=>m.name==='DeckGlow'&&m.emissiveIntensity>.8)&&deckMats.filter(m=>m.name.startsWith('Timber')).every(m=>m.emissive.getHex()===0);
  state.night=false;applyEnvironment();lit=lit&&deckMats.some(m=>m.name==='DeckGlow'&&m.emissiveIntensity===0);
  if(blocked(new V(205.5,6,-185)))failures['oldForecourt']=true;
  flora.season=3;flora.cover=.88;state.weather=3;applyEnvironment();snowAccumulates(2);const snow=flora.snow.value;
  state.weather=0;applyEnvironment();const remains=flora.snow.value===snow&&snow>.88&&flora.tips.visible&&canopies.every(m=>m.visible===(m.name==='pine'));
  flora.season=2;applyEnvironment();const autumn=flora.fall.visible&&flora.litter.visible&&flora.fall.count>0&&flora.litter.count>0&&flora.snow.value===0;
  flora.season=0;applyEnvironment();const flowers=flora.flower.visible&&flora.flower.count>0;
  toggleMap(true);const pins=targets.map(t=>t[3]);
  return {samples,sampledSurfaces,treadsChecked:st.risers,failures,lit,routes,spawns,rebound,resetOk,grid:detailCells.size,west,canopyHit,clearBelow,steps,oldWall,remains,autumn,flowers,pins}
 };syncUI();`;
 fs.writeFileSync(tmp,fs.readFileSync(html,'utf8').replace('initFountains();syncUI();','initFountains();'+injection));
 await open(tmp);let report=await p.evaluate(()=>window.probe());console.log(report);
 fs.writeFileSync(path.join(out,'probe.json'),JSON.stringify(report,null,2));
 ok('wall hit and reset',report.rebound&&report.resetOk);
 ok('6 tours and all configured locations',!report.routes.length&&!report.spawns.length);
 fs.writeFileSync(path.join(out,'probe.json'),JSON.stringify(report,null,2));
 ok('seasonal displays and winter snow retention',report.remains&&report.autumn&&report.flowers);
 ok('map pins',[2,7,12,13,21,23,25,26,30].every(i=>report.pins.includes(i)));
 ok('west opening, old library and tower steps',!report.west.length&&report.steps&&report.oldWall&&report.canopyHit&&report.clearBelow);
 ok('road centrelines, shop recesses, removed sign, gates, dorms, boards, fences, booms, athletics stands and small soccer field',!Object.keys(report.failures).length);ok('deck edge independent emission',report.lit);
 ok('no WebGL/JS errors',errors.length===0);ok('no web requests',!http.length)
 }finally{
 if(fs.existsSync(tmp))fs.unlinkSync(tmp);console.log(errors);fs.writeFileSync(path.join(out,'tests.json'),JSON.stringify({results,errors,http},null,2));await b.close()
 }
})()
