const paths={
 drone:'M9 9 6 6m9 3 3-3m-3 9 3 3m-9-3-3 3M9 8h6l1 4-1 4H9l-1-4z M6 2a4 4 0 1 1-.01 0 M18 2a4 4 0 1 1-.01 0 M6 14a4 4 0 1 1-.01 0 M18 14a4 4 0 1 1-.01 0',
 fly:'M3 10 21 3l-7 18-3-8zM11 13 21 3',route:'M5 15a3 3 0 1 0 .01 0M19 3a3 3 0 1 0 .01 0M8 18h9a3 3 0 1 0 0-6H7a3 3 0 1 1 0-6h9',
 sliders:'M3 6h9m4 0h5M3 12h3m4 0h11M3 18h10m4 0h4M14 4a2 2 0 1 1-.01 0M8 10a2 2 0 1 1-.01 0M15 16a2 2 0 1 1-.01 0',
 home:'M3 10 12 3l9 7v10h-6v-7H9v7H3z',sun:'M12 7a5 5 0 1 0 .01 0 M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
 down:'m5 9 7 7 7-7',moon:'M20 14.5A9 9 0 0 1 9.5 3 9.1 9.1 0 1 0 20 14.5Z',monitor:'M2 4H22V17H2ZM12 17v4M8 21h8',full:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
 signal:'M4 18v-2m5 2v-6m5 6V8m5 10V4',speed:'M4 19a10 10 0 1 1 16 0M12 15l5-6M5 13h1m12 0h1M12 6v1M8 19h8',alt:'M12 18V3m-6 6 6-6 6 6M4 21h16',pin:'M12 22s8-8 8-13A8 8 0 1 0 4 9c0 5 8 13 8 13Zm0-16a3 3 0 1 0 .01 0',
 keyboard:'M2 5H22V19H2zM5 9h.1m3.4 0h.1M12 9h.1m3.4 0h.1M19 9h.1M5 12h.1m3.4 0h.1M12 12h.1m3.4 0h.1M19 12h.1M8 15h8',
 mouse:'M5 9a7 7 0 1 1 14 0v6a7 7 0 0 1-14 0zM12 6v4',map:'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zM9 3v16m6-14v16',
 expand:'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5M5 5l5 5m4 4 5 5',close:'M5 5l14 14M19 5 5 19',
 cloud:'M7 18h11a4.4 4.4 0 1 0-.8-8.7A6.7 6.7 0 0 0 4 10a4.3 4.3 0 0 0 3 8Z',
 rain:'M6 14a4 4 0 0 1-1-7 7 7 0 0 1 13 0 4 4 0 0 1 0 8M10 14l-2 5m7-4-2 6',snow:'M12 2v20M3 7l18 10M3 17 21 7M9 4l3 3 3-3M9 20l3-3 3 3M4 10l3-1-1-4M18 19l-1-4 3-1M4 14l3 1-1 4M18 5l-1 4 3 1',
 play:'M6 3v18l14-9Z',pause:'M6 4h3v16H6zm9 0h3v16h-3z'
};
function svg(n){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="'+(n==='signal'?2.8:1.82)+'" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[n]+'"/></svg>'}
document.querySelectorAll('[data-i]').forEach(i=>i.innerHTML=svg(i.dataset.i));
let toastTimer,lastRoute=0;
function toast(msg){$('toast').textContent=msg;$('toast').style.opacity=1;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').style.opacity=0,1850)}
function closeMenus(){$('menu').style.display=$('panel').style.display='none';$('settings').classList.remove('on')}
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#panel,#menu,#weather,#quality,#settings'))closeMenus()});
$('settings').onclick=()=>{let open=$('panel').style.display!=='block';closeMenus();if(open){$('panel').style.display='block';$('settings').classList.add('on')}};
$('close').onclick=closeMenus;
let audio,volume,tone;
$('sound').onchange=e=>{
 if(!audio){audio=new AudioContext();tone=audio.createOscillator();tone.type='triangle';volume=audio.createGain();volume.gain.value=0;tone.connect(volume);volume.connect(audio.destination);tone.start()}
 audio.resume();state.sound=e.target.checked
};
const labels=['晴天','阴天','雨天','雪天'],weatherIcons=['sun','cloud','rain','snow'],qualities=['流畅','高清','超清'];
function menuFor(id,opts,icons){
 $(id).onclick=()=>{
  if(id==='weather'&&isCampusTour())return;
  const m=$('menu'),open=m.style.display!=='block'||m.dataset.for!==id;closeMenus();if(!open)return;
  m.dataset.for=id;m.replaceChildren();m.style.display='block';m.style.right=Math.max(12,innerWidth-$(id).getBoundingClientRect().right-15)+'px';
  opts.forEach((label,i)=>{
   const b=document.createElement('button');b.innerHTML='<i>'+svg(icons[i])+'</i>'+label;b.classList.toggle('on',i===state[id]);
   b.onclick=()=>{state[id]=i;$(id).querySelector('span').textContent=label;$(id).querySelector('i').innerHTML=svg(icons[i]);applyEnvironment();closeMenus()};m.appendChild(b)
  })
 }
}
menuFor('weather',labels,weatherIcons);menuFor('quality',qualities,['monitor','monitor','monitor']);
$('day').onclick=()=>{if(isCampusTour())return;state.night=!state.night;$('day').innerHTML='<i>'+svg(state.night?'sun':'moon')+'</i>';applyEnvironment();toast(state.night?'夜间飞行':'日间飞行')};
$('full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('可使用 F11 切换全屏')}};
$('collapse').onclick=()=>$('controls').classList.toggle('fold');
let targets=[];
function toggleMap(force){
 const b=$('mapBox'),large=force??!b.classList.contains('big');
 b.classList.toggle('big',large);$('enlarge').title=large?'收起地图':'展开地图 · M';
 if(large)document.exitPointerLock?.();
 drawMap()
}
$('mapBox').onclick=e=>{
 if(e.target===$('map')&&$('mapBox').classList.contains('big')){
  const b=$('map').getBoundingClientRect(),x=(e.clientX-b.left)*$('map').clientWidth/b.width,y=(e.clientY-b.top)*$('map').clientHeight/b.height;
  let pin=targets.find(t=>Math.abs(x-t[0])<=t[2]&&Math.abs(y-t[1])<15);
  if(pin){spawnAt(pin[3]);return}
 }
 toggleMap()
};
$('view').oninput=()=>{$('viewVal').value=$('view').value+'°';state.wide=+$('view').value};
$('sensitivity').oninput=()=>{$('sensitivityVal').value=$('sensitivity').value+'%';state.sensitivity=$('sensitivity').value/100};
$('view').oninput();$('sensitivity').oninput();$('labels').onchange=e=>state.markers=e.target.checked;
function syncUI(){
 let f=flight,t=f.tour>=0,full=isCampusTour();
 $('mode').textContent=full?(campusTour.ready?'巡游完成':f.paused?'巡游暂停':'全校巡游'):t?(f.paused?'观光暂停':'自动观光'):'自由飞行';
 $('campusStart').classList.toggle('on',full);$('tour').classList.toggle('on',t&&!full);
 $('tourTitle').textContent=full?'全校自动巡游':'观光路线';
 document.querySelector('#tours .routeLine').style.display=full?'none':'';
 $('progress').disabled=full;
 $('day').disabled=$('weather').disabled=full;
 if(full)$('day').innerHTML='<i>'+svg('moon')+'</i>';$('manual').classList.toggle('on',!t);
 $('tours').style.display=t?'block':'none';$('hint').hidden=t||document.pointerLockElement===canvas||f.elapsed>12;
 $('boost').style.display=f.boost&&!t?'inline':'none';$('pause').innerHTML='<i>'+svg(f.paused?'play':'pause')+'</i>'+((full?campusTour.ready:f.progress===1)?'重播':f.paused?'继续':'暂停');
 if(t&&!full)$('routeSelect').selectedIndex=f.tour;
}
function choose(i){lastRoute=(i+trails.length)%trails.length;startRoute(lastRoute);document.exitPointerLock?.();syncUI()}
function pause(){if(flight.tour<0)return;if(isCampusTour()){if(campusTour.ready)startCampusTour();else flight.paused=!flight.paused;syncUI();return}if(flight.progress>=1)startRoute(flight.tour);else flight.paused=!flight.paused;syncUI()}
$('manual').onclick=$('exitTour').onclick=()=>{free();syncUI()};
$('campusStart').onclick=()=>{if(!isCampusTour()||campusTour.ready)startCampusTour();else pause()};
$('tour').onclick=()=>{if(flight.tour<0||isCampusTour())choose(lastRoute);else pause()};
$('home').onclick=()=>{reset();$('spawn').selectedIndex=0;$('mapBox').classList.remove('big');document.exitPointerLock?.();syncUI()};
config.routes.forEach((r,i)=>$('routeSelect').add(new Option('0'+(i+1)+'  '+r.name)));
$('routeSelect').onchange=e=>choose(e.target.selectedIndex);
$('prev').onclick=()=>choose(flight.tour-1);$('next').onclick=()=>choose(flight.tour+1);
$('pause').onclick=pause;$('rate').onchange=e=>flight.rate=+e.target.value;
$('progress').oninput=e=>{if(isCampusTour())return;let p=flight.paused;flight.progress=e.target.value/1000;flight.paused=false;auto(0);flight.paused=p||flight.progress===1;pose(0,true);syncUI()};
$('spawn').replaceChildren();
config.spawns.forEach(([name])=>$('spawn').add(new Option(name)));
function spawnAt(i){
 const [name,x,y,z,tx,ty,tz]=config.spawns[i];
 reset();P.set(x,y,z);flight.yaw=Math.atan2(x-tx,z-tz);
 flight.look=Math.atan2(ty-y,Math.hypot(x-tx,z-tz));pose(0,true);
 $('spawn').selectedIndex=i;closeMenus();toggleMap(false);syncUI();keys.clear()
}
$('spawn').onchange=e=>spawnAt(e.target.selectedIndex);
const mapped=['KeyM','KeyW','KeyS','KeyA','KeyD','KeyC','KeyQ','KeyE','ControlLeft','ControlRight','Space','ShiftLeft','ShiftRight','KeyR','KeyH'];
window.addEventListener('keydown',e=>{
 if(!mapped.includes(e.code))return;
 if(e.target.matches('select,input')&&e.code==='Space'){e.target.blur()}
 e.preventDefault();if(e.repeat)return;
 if(e.code==='KeyM'){document.body.classList.remove('clean');toggleMap();return}
 if(e.code==='KeyH'){document.body.classList.toggle('clean');closeMenus();return}
 if(e.code==='KeyR'){$('home').click();return}
 if(flight.tour!==-1&&e.code==='Space'){pause();return}
 if(flight.tour!==-1){free();syncUI()}
 if(e.code.startsWith('Shift')){flight.boost=!flight.boost;syncUI();return}
 keys.add(e.code);$('hint').hidden=true
});
window.addEventListener('keyup',e=>keys.delete(e.code));
window.addEventListener('blur',()=>{keys.clear();if(flight.tour>=0&&!flight.paused)pause()});
$('restore').onclick=()=>document.body.classList.remove('clean');
let drag=false,moved=0,prevXY;
canvas.onpointerdown=e=>{if(flight.tour>=0||document.pointerLockElement===canvas)return;drag=true;moved=0;prevXY=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
document.addEventListener('pointermove',e=>{
 let lock=document.pointerLockElement===canvas;if(!(lock||drag)||flight.tour>=0)return;
 let dx=lock?e.movementX:e.clientX-prevXY[0],dy=lock?e.movementY:e.clientY-prevXY[1];prevXY=[e.clientX,e.clientY];moved+=Math.abs(dx)+Math.abs(dy);
 flight.yaw-=dx*.00235*state.sensitivity;flight.look=clamp(flight.look-dy*.00235*state.sensitivity,-1.28,1.24);flight.rollRate=clamp(flight.rollRate-dx*.007,-1.5,1.5)
});
canvas.onpointercancel=()=>drag=false;
canvas.onpointerup=e=>{if(drag&&moved<6&&e.pointerType!=='touch'&&!document.pointerLockElement&&canvas.requestPointerLock)try{canvas.requestPointerLock()?.catch(()=>toast('按住鼠标拖动可环顾四周'))}catch{}drag=false};
document.addEventListener('pointerlockchange',()=>{drag=false;keys.clear();syncUI();if(document.pointerLockElement)toast('按 Esc 释放鼠标')});
const marks=[
 ['教学综合楼',0,64,0],['翠柳湖',-48,.6,-79],['体育馆',40,17,-243],['尚德广场',1,.5,-42],['校园正门',config.gate[0],7,config.gate[1]],
 ['学生公寓',-207,20,47],['美术学院',4,21,140],['体育学院',92,21,-137],['新图书馆',0,23,44],
 ['求索广场',config.quest[0],.6,config.quest[1]],['旧图书馆',205,6,-184],['长师会堂',4,10,88],['弘毅堂',-227,17,-71],['敦品阁',337,15,-325],
 ['五舍',381,7,-159],['六舍',210,18,-227],['七舍',208,18,-370],['排球场',310,2,-171],['西门 · 门面待核',-339,3,36],['西区铁轨',-273,.42,34],
].map(([name,x,y,z])=>{let node=document.createElement('div');node.className='pin';node.innerHTML='<span>'+name+'</span><b></b>';$('pins').append(node);return {name,node,pos:new V(x,y,z)}});
function landmarks(){
 camera.updateMatrixWorld();let taken=[];
 for(let {name,node,pos} of marks){
  let p=pos.clone().project(camera),x=(p.x+1)*innerWidth/2,y=(1-p.y)*innerHeight/2,d=pos.distanceTo(P);
  let show=state.markers&&!$('mapBox').classList.contains('big')&&p.z<1&&p.z>0&&y>160&&y<innerHeight-62&&x>82&&x<innerWidth-82&&d>13&&d<276&&taken.length<4;
  if(show&&(x<285||x>innerWidth-270)&&(y<340||y>innerHeight-202))show=false;
  if(show&&(Math.abs(x-innerWidth/2)<190&&y<230||Math.abs(x-innerWidth/2)<63&&Math.abs(y-innerHeight/2)<60))show=false;
  if(show&&taken.some(([a,b])=>Math.abs(x-a)<120&&Math.abs(y-b)<78))show=false;
  if(show)for(let [,n,X,Z,w,h,H,angle] of config.buildings){
   if(n===name)continue;
   const c=Math.cos(angle*deg),s=Math.sin(angle*deg);for(let t=.06;t<.98;t+=.055){let u=mix(P.x,pos.x,t)-X,v=mix(P.z,pos.z,t)-Z;if(mix(P.y,pos.y,t)<H&&Math.abs(u*c-v*s)<w/2&&Math.abs(u*s+v*c)<h/2)show=false}
  }
  node.hidden=!show;if(show){taken.push([x,y]);node.style.left=x+'px';node.style.top=y+'px'}
 }
}
function ctx(el){
 let w=el.clientWidth,h=el.clientHeight;if(el.width!==w*2||el.height!==h*2){el.width=w*2;el.height=h*2}
 let g=el.getContext('2d');g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,w,h);return [g,w,h]
}
function drawCompass(){
 let [g,w,h]=ctx($('compass'));let a=((-camera.rotation.y/deg+config.northOffset)%360+360)%360;
 $('bearing').textContent=String(Math.round(a)%360).padStart(3,'0')+'°';
 g.textAlign='center';g.font='bold 12px Arial';g.fillStyle='white';
 for(let i=Math.floor(a/5)*5-65;i<a+65;i+=5){
  let x=w/2+(i-a)*3.7,l=(i+360)%360;g.globalAlpha=clamp((w/2-Math.abs(x-w/2))*.019,0,1);
  if(l%15===0)g.fillText(l%45===0?['N','NE','E','SE','S','SW','W','NW'][l/45]:l,x,12);
  g.fillRect(x,19,1.5,l%15?5:10)
 }
}
function drawMap(){
 let [g,w,h]=ctx($('map'));if(!w||!h)return;
 const big=$('mapBox').classList.contains('big'),scale=Math.min((w-18)/1430,(h-(big?69:28))/1165);
 const ox=w/2-202*scale,oy=h/2+(big?-6:0)-57*scale;targets=[];
 g.save();g.translate(ox,oy);g.scale(scale,scale);
 function line(path,color,width,fill=false){
  g.beginPath();for(let p of path)g.lineTo(...p);
  if(fill){g.fillStyle=fill;g.fill()}g.lineWidth=width;g.strokeStyle=color;g.stroke()
 }
 for(let [name,width,path] of config.externalRoads){
  line(path,'#354f5e',width+3);line(path,'#67818b',width-3);line(path,'#263f4d',2)
 }
 line(config.boundary,'#78908a',3,'#485861');
 for(const park of config.greenAreas)line(park,'#405e49',.2,'#405e49');
 for(const [kind,p] of config.hardscape)line(p,'#52616a',.5,kind==='bare'?'#8d7e69':'#52616a');
 for(let [x,z] of generated.trees){g.fillStyle='#3e6550';g.beginPath();g.arc(x,z,6,0,PI*2);g.fill()}
 for(let [name,s,p] of [...config.roads,...config.links])line(p,name.startsWith('木栈道')?'#d2ac77':name==='步道'||config.links.some(([n])=>n===name)&&!name.includes('六舍')?'#ad9a7f':'#899497',s*.7+1.4);
 for(const {path,width} of generated.sidewalks)line(path,'#a97260',width);
 line(config.surfacePlan.fifthGravel,'#ad9a7f',.2,'#ad9a7f');
 line([...config.surfacePlan.asphaltYard,config.surfacePlan.asphaltYard[0]],'#5d6c73',.2,'#5d6c73');
 line(config.railway,'#192830',big?8:10);line(config.railway,'#ffc883',big?3:4);
 if(big){g.setLineDash([2,6]);line(config.railway,'#ffbf72',8);g.setLineDash([])}
 for(const apron of config.surfacePlan.videoAprons)line(apron,'#647077',.2,'#647077');
 line(config.surfacePlan.sportsTurfBridge,'#63835d',.2,'#63835d');
 for(let [key,color] of [['quest','#d8c8ab'],['field','#547b5d'],['smallSoccer','#63835d'],['court','#577577'],['plaza','#687775'],['parking','#54686a']]){
  let [x,z,W,H]=config[key];g.fillStyle=color;g.fillRect(x-W/2,z-H/2,W,H)
 }
 const stand=config.gymStand, sx=stand.front[0], sz=stand.front[1]-stand.promenade, depth=stand.back-sz, bank=(stand.width-stand.centralAisle)/2;
 g.fillStyle='#aec0bf';
 g.fillRect(sx-stand.width/2,sz,bank,depth);
 g.fillRect(sx+stand.centralAisle/2,sz,bank,depth);
 line(config.lake.shore,'#51b5da',1,'#51b5da');
 for(let [X,Z,W,H] of config.auxCourts){g.fillStyle='#5a716b';g.fillRect(X-W/2,Z-H/2,W,H)}
 for(let [kind,n,x,z,W,H,_,a] of config.buildings){
  g.save();g.translate(x,z);g.rotate(-a*deg);g.fillStyle=(kind==='hongyi'||kind==='dunpin')?'#f1bc76':(kind==='tower'||kind==='library')?'#e6e5cd':'#a8b6b6';g.fillRect(-W/2,-H/2,W,H);g.restore()
 }
 if(flight.tour>=0){
  let trail=isCampusTour()?campusTour.path:trails[flight.tour];
  if(!trail.mapPoints)trail.mapPoints=trail.curve.getSpacedPoints(240).map(p=>[p.x,p.z]);
  const points=trail.mapPoints;
  line(points,'#122629',13);line(points,'#c1fb65',7);line(points.slice(0,Math.round(flight.progress*240)+1),'#fafff4',5);
  if(isCampusTour())for(const marker of trail.events){
   const [x,,z]=marker.point;g.beginPath();g.arc(x,z,6.8,0,PI*2);
   g.fillStyle=marker.weather==='snow'?'#e9f8ff':'#55c5ff';g.fill();
  }
 }
 if(big){
  g.save();g.font='bold 14px Microsoft YaHei';g.textAlign='center';g.lineWidth=4;g.strokeStyle='#12232c';g.fillStyle='#dee7e7';
  for(let [n,x,z,a] of [['东环城路',-390,-247,-1.51],['东荣大路',24,-427,.015],['长吉北线',169,131,-.68],['求索大道',187,-30,1.57],['学生公寓',-199,96,0],['运动场',45,-313,0],['教学综合楼',10,7,0],['美术学院',2,151,0]]){
   g.save();g.translate(x,z);g.rotate(a);g.scale(.85/scale,.85/scale);g.strokeText(n,0,0);g.fillText(n,0,0);g.restore()
  }
  g.restore()
 }
 g.translate(P.x,P.z);g.rotate(-camera.rotation.y);g.scale(1/scale,1/scale);
 g.beginPath();g.arc(0,0,15,0,2*PI);g.fillStyle='#baf95633';g.fill();line([[0,-10],[7,8],[0,5],[-7,8],[0,-10]],'#133335',1.4,'#c1fb65');g.restore();
 if(big){
  g.save();g.font='bold 12px Microsoft YaHei';g.textAlign='center';g.lineWidth=1;
  for(const [n,x,z,i,offsetX=0,offsetY=0] of [['五舍',403,-163,21],['六舍南街',204,-231,23],['六七舍',205,-307,25],['小足球场',...config.smallSoccer.slice(0,2),config.spawns.findIndex(([name])=>name==='小足球场')],['排球场',312,-169,26,4,0],['旧图书馆',225,-185,12],['长师会堂',15,103,13],['西门',-339,36,7,-14,1],['西区铁轨',-279,110,8,4,0],['弘毅堂',-227,-71,9],['敦品阁',337,-325,10],['求索广场',194,-138,2],['翠柳湖',-49,-89,3,-21,-5],['尚德广场',2,-42,6,17,-2],['正门',186,62,1],['新图书馆',0,43,4,6,5],['体育馆',40,-243,5]]){
   const X=x*scale+ox+offsetX,Y=z*scale+oy+offsetY,r=g.measureText(n).width/2+9;
   g.fillStyle='#0a171fef';g.strokeStyle='#b7ed80b0';g.beginPath();g.roundRect(X-r,Y-11,2*r,22,6);g.fill();g.stroke();g.fillStyle='#d7ff9e';g.fillText(n,X,Y+4);
   targets.push([X,Y,r,i])
  }
  g.fillStyle='#f2d4a5';g.fillText(config.baths.map(b=>b.name).join('、')+' · 入口待核',w/2,h-33);g.fillStyle='#deebe7';g.fillText(w>500?'点击绿色地名起飞   ·   吉林省红领巾学院楼址待核':'点击绿色地名起飞',w/2,h-14);
  g.restore()
 }
 g.fillStyle='#fff';g.font='bold 11px Arial';g.textAlign='center';g.fillText('N',w-22,h-34);
 g.translate(w-22,h-21);g.rotate(-config.northOffset*deg);line([[0,-9],[4,6],[0,3],[-4,6],[0,-9]],'#fff',1,'#fff')
}
function ui(t){
 $('speed').textContent=(flight.paused?0:velocity.length()).toFixed(1);$('height').textContent=P.y.toFixed(1);$('area').textContent=zone();
 $('timer').textContent=[Math.floor(flight.elapsed/60),Math.floor(flight.elapsed)%60].map(i=>String(i).padStart(2,'0')).join(':');
 if(flight.elapsed>12)$('hint').hidden=true;
 if(flight.tour>=0){
  $('progress').value=flight.progress*1000;
  if(isCampusTour()){
   const run=campusTour,zone=run.path.zones.findLast(item=>item.from<=run.metres);
   $('distance').textContent=run.hold>0?'校园俯瞰':zone?.name||'全校巡游';
  }else{
   const len=trails[flight.tour].len;
   $('distance').textContent=Math.round(len*flight.progress)+' / '+Math.round(len)+' m';
  }
 }
 $('flash').style.opacity=flight.impact*.83;
 if(!document.body.classList.contains('clean')){drawCompass();if(isCampusTour())$('pins').style.visibility='hidden';else{$('pins').style.visibility='';landmarks()}drawMap()}
 if(audio){tone.frequency.setTargetAtTime(104+velocity.length()*4,audio.currentTime,.08);volume.gain.setTargetAtTime(state.sound&&!document.hidden&&!flight.paused?.023:0,audio.currentTime,.09)}
}
let accum=0,elapsed=0,lastUI=-1;
function tick(){
 const dt=Math.min(.125,clock.getDelta());elapsed+=dt;accum+=dt;
 while(accum>=dt0){integrate(dt0);accum-=dt0}
 if(isCampusTour())campusPose(dt);else{pose(dt);snowAccumulates(dt)}
 if(elapsed-lastUI>=.032){ui(elapsed);lastUI=elapsed}
 renderWorld(elapsed);requestAnimationFrame(tick)
}
document.addEventListener('visibilitychange',()=>{clock.getDelta();if(audio&&document.hidden)volume.gain.value=0});
try{
 await loadScene();initFountains();syncUI();ui(0);renderWorld(0);$('loading').hidden=true;requestAnimationFrame(tick)
}catch(e){console.error(e);$('loadText').textContent='加载失败 · '+e.message}

