// Per-distance weather mixer. Only the campus route drives these ramps.
const tourRainFX=new T.Points(weatherGeo,weatherFX.material.clone());
tourRainFX.material.uniforms.time=uniforms.time;
tourRainFX.material.uniforms.snow.value=0;
tourRainFX.frustumCulled=false;tourRainFX.renderOrder=1001;tourRainFX.visible=false;
scene.add(tourRainFX);
const tourWeather={snow:0,rain:0,wet:0,snowCover:0,cloud:0};
const weatherFog=[0xb4d0e4,0xcddce6,0x9faeb8].map(hex=>new T.Color(hex));
const sunlight=[0xffefda,0xe5edf5,0xdbe5ef].map(hex=>new T.Color(hex));
const crownTint=[new T.Color(0xffffff),new T.Color(0xd8e4eb)];
function precip(flow,amount,snow){
 flow.visible=amount>.006;
 flow.material.uniforms.snow.value=snow;
 flow.material.uniforms.strength.value=amount;
}
function weatherButton(label,w){
 if($('weather').dataset.stage===label)return;
 $('weather').dataset.stage=label;
 $('weather').querySelector('span').textContent=label;
 $('weather').querySelector('i').innerHTML=svg(weatherIcons[w]);
}
function setCampusWeather(path,s,height){
 const [snowEvent,rainEvent]=path.events;
 const snowIn=smooth(snowEvent.at,snowEvent.at+snowEvent.span,s);
 const rainIn=smooth(rainEvent.at,rainEvent.at+rainEvent.span,s);
 const snowCover=smooth(snowEvent.at+4,snowEvent.at+185,s)*(1-.94*smooth(rainEvent.at+10,rainEvent.at+250,s));
 const wet=smooth(rainEvent.at+4,rainEvent.at+125,s);
 const shadeSky=mix(.83,.98,rainIn)*snowIn;
 const snow=snowIn*(1-rainIn),rain=rainIn;
 Object.assign(tourWeather,{snow,rain,wet,snowCover,cloud:shadeSky});
 const label=s< snowEvent.at?'晴天':snowIn<.999?'晴转雪':s<rainEvent.at?'雪天':rainIn<.999?'雪转雨':'雨天';
 campusTour.stage=label;
 state.weather=rainIn>.65?2:snowIn>.65?3:0;
 weatherButton(label,rainIn>0?2:snowIn>0?3:0);
 if(state.night){
  state.night=false;uniforms.dark.value=0;
 }
 uniforms.cover.value=shadeSky;
 uniforms.wet.value=wet;
 sun.intensity=mix(mix(3.43,.82,snowIn),.44,rainIn);
 sun.color.copy(sunlight[0]).lerp(sunlight[1],snowIn).lerp(sunlight[2],rainIn);
 hemi.intensity=mix(1.04,1.88,shadeSky);
 scene.fog.color.copy(weatherFog[0]).lerp(weatherFog[1],snowIn).lerp(weatherFog[2],rainIn);
 const aerial=smooth(85,365,height);
 const haze=mix(mix(.00165,.0042,snowIn),.00355,rainIn);
 scene.fog.density=mix(haze,.00051,aerial);
 uniforms.aerialMist.value=aerial*rainIn;
 for(const [material,original,roughness] of soils){
  const sealed=material.name==='road'||material.name==='tarmac';
  material.color.copy(original).multiplyScalar(1+.08*snowCover-(sealed?.26:.155)*wet);
  material.roughness=mix(roughness,sealed?.27:.67,wet);
 }
 for(const material of canopies)material.color.copy(crownTint[0]).lerp(crownTint[1],snowCover);
 flora.cover=snowCover;flora.snow.value=snowLayer.value=snowCover;
 precip(weatherFX,snow*(1-.7*aerial),1);
 precip(tourRainFX,rain*(1-.78*aerial),0);
}
function setStaticCampusWeather(){
 tourRainFX.visible=false;
 weatherFX.material.uniforms.strength.value=1;
 $('weather').dataset.stage='';
 applyEnvironment();
 weatherButton(labels[state.weather],state.weather);
}
