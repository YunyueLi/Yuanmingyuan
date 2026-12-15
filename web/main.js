// SPDX-License-Identifier: GPL-3.0-or-later
import {shutter} from './capture.js'
import {neighbourhood} from './districts.js'
import {treeCover} from "./underleaf.js"
import {sundial} from './sundial.js'
import {breeze} from './breeze.js'
import {room,adaptation} from './skyroom.js'
import {walks} from './walks.js'
import {openPreferences} from './settings.js'
import {followTraveller} from './traveller.js'
import {lanes,passage} from './guide.js'
import {acousticField} from './acoustics.js'
import {waterclock,turnWheels} from './waterclock.js'
import {takePosition} from './enter.js'
import {dial} from './inlay.js'
import {library} from './library.js'
import {studies} from './objects.js'
import {border,wheel} from './art.js'
import * as T from 'three'
import {surfaces} from './paint.js'
import {hours,skyLight} from './light.js'
import {loader,pack,ranges,store,lockView} from './mesh.js'
import {procession} from './procession.js'
import {destinations,controls,floorAt,wet} from './motion.js'
import {fountains} from './fountains.js'
import {optics} from './optics.js'
import {chart} from './chart.js'
import {heavens,pond} from './water.js'

const $=id=>document.getElementById(id), $$=s=>[...document.querySelectorAll(s)]
const stage=$('stage'),body=document.body,scene=new T.Scene(),cam=new T.PerspectiveCamera(55,1,.03,44800)
cam.up.set(0,0,1)
const tone={value:0}, delay=ms=>new Promise(r=>setTimeout(r,ms))
const find=id=>destinations.find(e=>e.id===id), key=(k,v)=>{try{return v===undefined?localStorage.getItem('yuan.'+k):localStorage.setItem('yuan.'+k,v)}catch{}}
const img=name=>'<svg aria-hidden="true"><use href="#'+name+'"/></svg>'
for(const b of $$('[data-icon]')){b.insertAdjacentHTML('afterbegin',img(b.dataset.icon));if(b.title){
 b.setAttribute('aria-label',b.title)
 if(b.closest('#hud'))b.removeAttribute('title')
}}
let render, atlas, lastArrival, lastTip, quality=key('quality')||'auto', resolution=1, moving=false, dusk=0, dirty=true, current, manual=false, audio=false, ready=false, busy=false
let stats={fps:0}, destination,hour=0,transition=0
const solar=sundial((state,label)=>{
   const night=state.dusk>.76
   const b=document.querySelector('nav [data-act=day]')
   if(b.dataset.label!==label){b.dataset.label=label;b.innerHTML=img(night?'moon':'sun')}
   dusk=state.dusk;dirty=true;transition=0
 })
let projectedLight=null,entryFocus=null,frameSource=null
function timeOfDay(index){
 solar.set(null)
 projectedLight=typeof index==='object'?index:null
 if(projectedLight)index=projectedLight.amber>.6?0:3
 hour=index%hours.length;dusk=hours[hour].dusk||0;transition=1
 const btn=document.querySelector('[data-act=day]')
 btn.innerHTML=img(dusk?'moon':'sun');btn.dataset.label=projectedLight?'片中光影':hours[hour].label+hours[hour].name
 for(let b of $$('[data-season]'))b.setAttribute('aria-pressed',Number(b.dataset.season)===hour)
 dirty=true
}
timeOfDay(0);dial()
const mobile=matchMedia('(pointer:coarse)').matches, touch=$('stick')
const m=controls(cam,stage,changed,tell)
const updateRoute=procession(m)
const study=studies(cam,stage,m,()=>{dirty=true},()=>{dirty=true;stage.focus()})
m.active=false;m.pace=Number(key('pace'))||1;m.look=Number(key('look'))||m.look
const acoustics=acousticField(m,wet,tell)
function tell(s){$('tip').textContent=s;$('tip').classList.add('on');clearTimeout(lastTip);lastTip=setTimeout(()=>$('tip').classList.remove('on'),2200)}
function nearby(){
 const {x,y,z}=m.p
 if(z>125&&(x< -652||x>2590||y>941||y< -1990))return find('west')
 if(z>520)return find('sky')
 let best=Infinity,place
 for(let d of destinations){
  if(d.id==='sky'||d.id==='roof'&&z<26||d.id==='lotus'&&z>2)continue
  const r=Math.hypot(x-d.view[0],y-d.view[1],z-d.view[2])
  if(r>7&&['pond','lotus','throne','hallway','bridge','east'].includes(d.id))continue
  if(r<best){best=r;place=d}
 }
 if(z<38&&Math.max(Math.abs(x),Math.abs(y))<32&&best>8)return find('shore')
 if(best>110){
  let min=Infinity,land
  for(let [n,[u,v]] of Object.entries(YMY.landmarks)){let r=Math.hypot(x-u,y-v);if(r<min){min=r;land=n}}
  const region=x>1400&&y>=-300?'长春园':x>675&&y< -360?'绮春园':'圆明园'
  return {name:min<150?land:region,region:'圆明三园',sub:region+'地形',text:'此处可循水系与山形继续行游。舆图标注地名，建筑仍待图档校订。'}
 }
 return place
}
function hideArrival(){
 $('local').classList.remove('arriving');$('arrival').classList.remove('show')
}
function locationText(d){
 if(current?.name!==d.name)hideArrival()
 current=d;$('localName').textContent=d.name;$('region').textContent=d.region
}
function changed(d){
 dirty=true
 for(let b of $$('.ways button'))b.setAttribute('aria-pressed',b.dataset.act===m.mode)
 $('lift').hidden=m.mode!=='fly'
 $('walkHint').hidden=m.mode!=='walk'
 $('studyHint').hidden=m.mode==='walk'
 if(!d)return
 // A successful jump ends the imported lens treatment, but never severs
 // the return link. Keep any subsequent manual choice of solar time.
 if(entryFocus){
  entryFocus=null
  $('ev').value=0
  if(projectedLight&&!solar.state){timeOfDay(hour);transition=0}
  projectedLight=null
 }
 locationText(d)
 atlas?.arrive(d)
 if(!ready||manual)return
 const a=$('arrival'),local=$('local')
 local.dataset.arrival=d.sub||d.region
 local.classList.add('arriving')
 // Short landscape screens have no permanent location label.
 a.querySelector('h1').textContent=d.name
 a.classList.add('show');clearTimeout(lastArrival);lastArrival=setTimeout(hideArrival,1650)
}
function free(){document.exitPointerLock?.();m.active=false;m.stop()}
function close(){for(let d of $$('dialog[open]'))d.close();m.active=true;stage.focus({preventScroll:true})}
function readBookmark(){
 try{
  const saved=JSON.parse(sessionStorage.getItem('yuan.bookmark'))
  if(!saved)return null
  const {id,xyz,yaw,pitch,fov,mode}=saved
  if(find(id)&&Array.isArray(xyz)&&xyz.length===3&&[...xyz,yaw,pitch,fov].every(Number.isFinite)&&fov>0&&fov<180&&['walk','fly','boat'].includes(mode))return saved
 }catch{}
 return null
}
let district
const curtain=$('shutter')
async function arrive(view,label){
 const status=setTimeout(()=>{curtain.textContent='正在载入'+label},450)
 try{
  await Promise.all([delay(370),district.visit(view)])
  return true
 }catch(e){
  console.warn(e);tell('载入未完成，请再次选择景点')
  m.active=true;busy=false;curtain.style.opacity=0
  return false
 }finally{clearTimeout(status);curtain.textContent=''}
}
async function openStudy(){
 if(district.needs()){
   busy=true;free();curtain.style.opacity=1
   if(!await arrive(null,'格物'))return
   m.active=true;busy=false;curtain.style.opacity=0
 }
 study.open()
}
async function go(d,run){
 if(busy)return
 if(study.active)study.restore()
 if(typeof d==='string')d=find(d)
 if(!d)return
 if(manual){action('hide')}
 busy=true;close();free();$('shutter').style.opacity=1
 if(!await arrive(d.view,d.name))return false
 m.jump(d);if(run)run()
 history.replaceState(frameSource?{frameSource,away:true}:null,'',location.pathname+'#'+m.id);dirty=true
 await delay(105);$('shutter').style.opacity=0;busy=false;return true
}
function note(){
 free();$('sheet').removeAttribute('aria-labelledby')
 const d=current,doc=Object.entries({
  '扇子湖':'fan westLake stele','扇湖草木':'eastLake','正觉寺':'temple wisdom','西山地形':'west','近邻':'xing','大宫门':'gate inner','正大光明':'hall throne','东岸':'east','蓬岛瑶台':'fuhai isles isleBridge','九洲清晏':'cross three ferry nine','西洋楼':'fountain cascade upper','机汲与锡海':'cistern pump','绮春园新景':'qGate yinghui','海岳开襟':'moon moonBoat peak westStair changchun','方壶胜境':'heaven haven spring heavenUp havenBoat','鉴碧亭':'qichun jade','万方安和':'shore roof hallway bridge pond lotus'
 }).find(([k,v])=>v.split(' ').includes(d.id))?.[0]
 $('read').innerHTML='<div class="kicker">'+d.sub+'</div><h2>'+d.name+'</h2><p>'+d.text+'</p><p><a href="'+(doc?'research/'+doc+'.md':'atlas/README.md')+'" target="_blank">查阅园志</a>　<a href="gallery.html">影像志　↗</a></p><button class="solid" id="tomap">展开舆图</button>'
 $('tomap').onclick=()=>{close();action('map')}
 $('sheet').showModal()
}
function options(){
 free()
 const guide=m.mode==='walk'&&m.resumePath?.rejoin?m.resumePath:null
 const routeAction=m.trip?'停下引路':guide?'续行　'+guide.label:(lanes[m.id]||lanes.gate)[0]
 openPreferences({
  m,hours,hour,quality,routeAction,custom:!!(solar.state||projectedLight),
  save:key,selectLight:timeOfDay,invoke:action,close,
  setQuality(value){quality=value;key('quality',quality);resolution=1;resize()}
 })
}
async function excursion(id='gate',offset=0){
 if(m.trip){m.takeOver();tell('自由行走　回到原路按 J 续行');return}
 let route
 try{route=passage(id,floorAt,offset)}catch(e){console.error(e);tell('本段路面未能衔接');return}
 const d=find(id)
 if(!await go({...d,mode:'walk',view:route.view},()=>{m.trip=route}))return
 tell(route.label+'　拖动环顾　WASD 接手　J 续行')
}
$('walkLane').onclick=()=>{const id=$('dispatch').dataset.place;m.trip=null;excursion(id)}
library()
const openWalks=walks(m,free,close,excursion)
const menu=$('pause'),entries=$$('#actions>*')
border($('mountains'));wheel($('ticks'))
function pause(){
 free();$('pName').textContent=current.name;$('pRegion').textContent=current.region
 menu.showModal();entries[0].focus({preventScroll:true})
}
for(const b of entries)if(b.dataset.page)b.onclick=()=>{
 const id=b.dataset.page;close()
 if(id==='context')note()
 else if(id!=='return')action(id)
}
menu.addEventListener('keydown',e=>{
 if(['ArrowUp','ArrowDown','KeyW','KeyS'].includes(e.code)){
   const i=entries.indexOf(document.activeElement)
   e.preventDefault();entries[(i+entries.length+(['KeyW','ArrowUp'].includes(e.code)?-1:1))%entries.length].focus()
 }
})
function photo(){
 const enter=$('photo').hidden
 $('photo').hidden=!enter;body.classList.toggle('clear',enter);manual=enter;$('hud').inert=enter
 $('angle').value=m.fy;stage.focus()
 if(enter){
   const d=find(m.id)
   if(document.pointerLockElement)document.exitPointerLock()
   let focus=entryFocus&&entryFocus.eye.distanceTo(m.p)<.4?entryFocus.distance:m.p.distanceTo(new T.Vector3(...d.view.slice(3,6)))
   $('distance').value=Math.log(Math.min(focus,180));focusMeters()
 }
 dirty=true
}
function action(id){
 if(!ready||busy)return
 if(m.crossing&&!['pause','hide','sound','full'].includes(id)){tell(m.mode==='boat'?'正在登岸':'正在登舟');return}
 if(id==='object'){if(manual)action('hide');return openStudy()}
 if(id==='pause')return pause()
 if(id==='camera')return photo()
 if(id==='hide'){
  if(!$('photo').hidden)return photo()
  body.classList.toggle('clear');manual=body.classList.contains('clear')
  document.getElementById('restore').hidden=!(manual&&mobile);return
 }
 if(['fly','walk','boat'].includes(id)){m.modeTo(id);return}
 if(id==='solar'){if(manual)action('hide');free();solar.show(hour);return}
 if(id==='day'){timeOfDay(hour+1);tell(hours[hour].label+'　'+hours[hour].name);return}
 if(id==='sound'){
  audio=!audio
  acoustics.enable(audio)
  document.querySelector('[data-act=sound]').setAttribute('aria-pressed',String(audio))
  document.querySelector('[data-act=sound]').innerHTML=img(audio?'sound':'mute')
 }
 if(id==='full'){if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen?.().catch(()=>tell('浏览器暂不支持全屏'))}
 if(id==='options')options()
 if(id==='map'){if(manual)action('hide');free();atlas.open()}
 if(id==='context'){if(m.exchange())m.modeTo(m.mode==='walk'?'boat':'walk');else note()}
 if(id==='reset')go(m.id)
 if(id==='walks'){if(manual)action('hide');openWalks()}
 if(id==='tour'){
   if(!m.trip&&m.mode==='walk'&&m.resumePath?.rejoin){
     const route=m.resumePath,warning=route.rejoin(m.p)
     if(warning){tell(warning);return}
     m.stop();m.resumePath=null;m.trip=route;dirty=true
     tell('接续引路　'+route.label);return
   }
   excursion(Object.hasOwn(lanes,m.id)?m.id:'gate')
 }
}
for(const b of $$('[data-act]'))b.onclick=()=>action(b.dataset.act==='day'?'solar':b.dataset.act)
$('angle').oninput=e=>m.fy=+e.target.value
$('ev').oninput=()=>dirty=true
$('lines').onclick=()=>{
 $('grid').hidden=!$('grid').hidden
 $('lines').setAttribute('aria-pressed',String(!$('grid').hidden))
}
let capture=null
function focusMeters(){
 const r=Math.exp(+$('distance').value)
 $('focusvalue').textContent=(r<10?r.toFixed(1):Math.round(r))+' m'
 $('distance').setAttribute('aria-valuetext',$('focusvalue').textContent)
 return r
}
$('distance').oninput=()=>{focusMeters();dirty=true}
$('snap').onclick=()=>capture?.()
$('local').onclick=note;$('interact').onclick=()=>action('context')
for(const d of $$('dialog:not(#library)')){
 d.querySelector('.x').onclick=close;d.oncancel=e=>{e.preventDefault();close()}
 d.onclick=e=>{if(e.target===d){if(d===$('sheet')&&$('prefTitle')){close();return}const r=d.getBoundingClientRect();if(e.clientX<r.x||e.clientY<r.y||e.clientX>r.right||e.clientY>r.bottom)close()}}
}
const noLock=()=>tell('浏览器未能锁定鼠标，按住拖动可环顾')
stage.ondblclick=()=>{
 if(!m.active||mobile||!$('photo').hidden)return
 if(!stage.requestPointerLock)return noLock()
 try{stage.requestPointerLock()?.catch?.(noLock)}catch{noLock()}
}
document.addEventListener('pointerlockerror',noLock)
document.addEventListener('pointerlockchange',()=>{
 const captured=document.pointerLockElement===stage
 body.classList.toggle('captured',captured)
 if(captured)tell('移动鼠标环顾　Esc 释放')
 else if(m.active)m.stop()
})
window.addEventListener('keydown',e=>{
 if(e.repeat||e.metaKey||e.ctrlKey||e.altKey||!ready||$('splash')?.classList.contains('admit'))return
 if($('library').open)return
 if(solar.open()&&e.code==='KeyL'){e.preventDefault();close();return}
 if(menu.open&&['KeyV','KeyM','KeyN','KeyJ','KeyG','KeyF','KeyP'].includes(e.code)){close()}
 if(document.querySelector('dialog[open]')){if(e.code==='KeyM'&&$('map').open||e.code==='KeyG'&&$('sheet').open)close();return}
 if(e.code==='Escape'&&manual){action('hide');return}
 if(e.code==='Escape'&&document.pointerLockElement)return
 const act={Escape:'pause',KeyV:'object',KeyM:'map',KeyL:'solar',KeyT:'day',KeyG:'options',KeyH:'hide',KeyP:'camera',Digit1:'walk',Digit2:'boat',Digit3:'fly',KeyR:'reset',KeyF:'context',KeyN:'walks',KeyJ:'tour'}[e.code]
 if(act){e.preventDefault();action(act)}
})
touch.onpointerdown=e=>{touch.setPointerCapture(e.pointerId);m.takeOver();touch.onpointermove(e)}
touch.onpointermove=e=>{if(!touch.hasPointerCapture(e.pointerId))return;let r=touch.getBoundingClientRect(),x=(e.clientX-r.x-r.width/2)/34,y=(e.clientY-r.y-r.height/2)/34,h=Math.max(1,Math.hypot(x,y));m.tx=x/h;m.ty=-y/h;touch.firstChild.style.transform='translate('+34*m.tx+'px,'+(-34*m.ty)+'px)'}
touch.onlostpointercapture=()=>{m.tx=m.ty=0;touch.firstChild.style.transform='none'}
$$('#lift button').forEach((b,i)=>{b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);m.tz=i?-1:1};b.onlostpointercapture=()=>m.tz=0})
function context(){
 const next=m.exchange()?.id
 if(next===destination)return
 destination=next;$('interact').innerHTML=next?(m.mode==='walk'?'登舟':'登岸')+'　<kbd>F</kbd>':''
}
// Only the offline camera requests this path. Live framerate adaptation
// and the user's quality preferences remain independent.
const filmWidth=window.__gardenFilm?.width
const production=filmWidth===3840||filmWidth===1920
let idleSharp=true, lastTravel=-Infinity, wasTravelling=false, appliedScale=1, scaledAt=-Infinity
function fitBuffer(scale){
 const cap=quality==='high'?4400000:quality==='low'?940000:2210000
 // In precise mode resolve narrow leaves and lattice edges above CSS
 // resolution on 1x monitors too. Retain the existing 4.4 MP ceiling.
 const density=quality==='high'?Math.max(1.5,devicePixelRatio):devicePixelRatio
 const ratio=production?filmWidth/innerWidth:Math.min(density,Math.sqrt(cap/(innerWidth*innerHeight)))*scale
 render.setDrawingBufferSize(innerWidth,innerHeight,ratio)
 appliedScale=scale
}
function resize(){
 fitBuffer(quality==='auto'&&!idleSharp?resolution:1)
 cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()
 dirty=true
}
function motionQuality(now,travel){
 // Ignore single-frame jumps and brief pauses. Keep the learned walking
 // resolution separate from the still view and only resize before drawing.
 const continuous=travel&&wasTravelling
 if(continuous)idleSharp=false
 if(travel)lastTravel=now
 else if(now-lastTravel>=450)idleSharp=true
 wasTravelling=travel
 const scale=quality==='auto'&&!idleSharp?resolution:1
 if(scale!==appliedScale){fitBuffer(scale);scaledAt=now}
 return continuous&&now-scaledAt>140
}
async function boot(){
 render=new T.WebGLRenderer({canvas:stage,antialias:true,powerPreference:'high-performance',alpha:false})
 render.shadowMap.enabled=true;render.shadowMap.autoUpdate=false;render.shadowMap.type=T.PCFShadowMap
 render.toneMapping=T.ACESFilmicToneMapping
 const sun=new T.DirectionalLight(0xffe1b5,2.63),ambient=new T.HemisphereLight(0xd8e8ff,0xffd9ad,1.37)
 ambient.position.set(0,0,1);scene.add(sun,sun.target,ambient);sun.castShadow=true
 sun.shadow.mapSize.setScalar(production?4096:2048);sun.shadow.bias=-.00032;sun.shadow.normalBias=.035
 const sc=sun.shadow.camera;Object.assign(sc,{left:-43,right:43,bottom:-43,top:43,near:.5,far:260});sc.updateProjectionMatrix()
 const zodiac=waterclock(),spray=fountains(scene,tone,render),sky=heavens(scene,tone),water=pond(scene,tone,quality,store.grids),fog=scene.fog=new T.FogExp2(0xc5d6db,.0025)
 const illuminate=skyLight(sun,ambient,fog,tone);await surfaces()
 const lightRay=new T.Vector3(),shadowX=new T.Vector3(),shadowY=new T.Vector3()
 // Align both light-plane coordinates to texels. Translate both endpoints
 // equally to preserve the solar direction and propagation distance.
 function alignSun(){
   const target=sun.target.position,step=2*sc.right/sun.shadow.mapSize.x
   lightRay.subVectors(sun.position,target).normalize()
   shadowX.crossVectors(sc.up,lightRay).normalize()
   shadowY.crossVectors(lightRay,shadowX).normalize()
   for(const axis of [shadowX,shadowY]){
     const v=target.dot(axis),delta=Math.round(v/step)*step-v
     target.addScaledVector(axis,delta)
     sun.position.addScaledVector(axis,delta)
   }
 }
 loader(scene,tone);resize();window.addEventListener('resize',resize)
 const params=new URLSearchParams(location.search)
 const prior=!location.search&&history.state?.frameSource
 const titleVisit=!prior&&!location.hash&&(!location.search||params.has('title'))
 const source=prior?new URLSearchParams(prior):params
 const mediaEntry=takePosition(source)
 const saved=!mediaEntry&&params.has('resume')&&readBookmark()
 const entry=prior&&history.state.away?null:mediaEntry,guided=params.get('walk')
 const origin=saved?.xyz||entry?.stop.view||(find(guided)||find(location.hash.slice(1))||find('shore')).view
 const stream=!production&&body.hasAttribute('data-stream')&&!params.has('negative')&&!params.has('study')
 const keys=['beds','walk','axis',...['walk_isle','walk_nine','walk_west','walk_jade'].filter((_,i)=>YMY.packs.includes('region'+(i+15))),...(YMY.packs.includes('region20')?['walk_fanghu']:[]),...(YMY.packs.includes('region21')?['walk_moon']:[]),...(YMY.packs.includes('region26')?['walk_qichun']:[]),...(YMY.packs.includes('region30')?['walk_xing']:[]),...(YMY.packs.includes('region35')?['walk_fan']:[]),...(YMY.packs.includes('region36')?['walk_temple']:[]),...YMY.packs.filter(k=>k!=='base')]
 district=neighbourhood(keys,pack,m.p,(k,complete)=>{
   if(!ready)return
   if(complete)treeCover(store.lists)
   dirty=true
 })
 let shown=-1
 await district.visit(stream?origin:null,(a,count)=>{
   if(!document.getElementById('splash')?.classList.contains('failed')){
     const pct=Math.floor(95*a/count)
     if(shown===pct)return
     shown=pct
     $('bar').style.width=(3+93*a/count)+'%'
     $('loading').textContent=(pct>=95?'安放镜头　':'载入园景　')+pct+'%'
   }
 })
 treeCover(store.lists)
 const places={fan:'斜堤',eastLake:'扇湖风荷',westLake:'扇面湖',stele:'西岸',temple:'正觉寺',wisdom:'文殊亭',sky:'三园',west:'京西山水',xing:'春雨轩',qGate:'绮春园宫门',yinghui:'迎晖殿',cistern:'锡海',pump:'水车房',shore:'27',hallway:'4',east:'47',bridge:'41',pond:'12',lotus:'6',roof:'2',gate:'大宫门',inner:'出入贤良',hall:'正大光明',throne:'殿内宝座',nine:'奉三无私',ferry:'奉三无私',cross:'奉三无私',three:'奉三无私',fuhai:'蓬岛瑶台',isles:'蓬岛瑶台',isleBridge:'蓬岛瑶台',heaven:'方壶胜境',haven:'引桥',spring:'方壶胜境',heavenUp:'引桥',havenBoat:'方壶胜境',changchun:'海岳开襟',moonBoat:'海岳湖面',moon:'海岳湖面',peak:'海岳开襟',westStair:'海岳开襟',jade:'汀芷',qichun:'鉴碧亭',fountain:'海晏堂',cascade:'大水法',upper:'大水法'}
 const image=new Image();image.alt='';image.className='atlasView';$('dispatch').prepend(image)
 $('dispatch').addEventListener('atlaspick',({detail:d})=>{
  $('walkLane').hidden=!lanes[d.id]
  if(lanes[d.id]){
   const [label,road]=lanes[d.id]
   const length=road.slice(1).reduce((v,p,i)=>v+Math.hypot(p[0]-road[i][0],p[1]-road[i][1]),0)
   $('walkLane').textContent=label+'　'+Math.round(length)+' 米　›'
  }
  const id=places[d.id];image.hidden=true
  if(!id||!Object.hasOwn(window.photographs,id))return
  image.onload=()=>{image.hidden=false;image.animate([{opacity:.36},{opacity:1}],{duration:450})}
  image.src='web/plates/'+id+'.jpg'
 })
 atlas=chart(m,go,{
    capture:()=>({name:nearby().name,light:hour,solar:solar.minute,ev:Number($('ev').value)}),
    jump:async a=>{
      const d=find(a.id)
      if(!d)return
      if(!await go({...d,name:a.name,view:a.view,mode:a.mode},()=>{timeOfDay(a.light);if(Number.isFinite(a.solar))solar.set(a.solar);locationText(nearby())}))return
      $('ev').value=Number.isFinite(a.ev)?a.ev:0;dirty=true
    }
 })
 let epoch
 // Keep only the validated media reference on this history entry.
 if(mediaEntry){
  const back=$('backToFrame'),screening=menu.querySelector('.screening')
  frameSource=new URLSearchParams([...source].filter(([k])=>['reel','still','t'].includes(k))).toString()
  screening.href=back.href
  const title=screening.querySelector('span'),detail=document.createElement('small')
  detail.textContent=source.has('reel')?'回看入画时的镜头':'在影像志中鉴赏'
  title.replaceChildren(back.textContent,detail)
 }
 const route=!mediaEntry&&Object.hasOwn(lanes,guided)?passage(guided,floorAt):null
 const start=route?{...find(guided),mode:'walk',view:route.view}:entry?.stop||find(location.hash.slice(1))||find('shore')
 m.jump(start)
 if(route){
   m.trip=route
   timeOfDay(3)
   history.replaceState(null,'',location.pathname+'#'+guided)
 }
 if(params.has('time')&&!entry){
   const v=Number(params.get('time'));if(v>=0&&v<1440)solar.set(v,params.has('flow'))
 }
 if(entry){
    timeOfDay(entry.mode);$('ev').value=entry.ev
    const eye=m.p.clone()
    entryFocus={eye,pivot:new T.Vector3(...start.view.slice(3,6)),distance:eye.distanceTo(new T.Vector3(...start.view.slice(3,6)))}
 }
 if(saved){
  const {id,xyz,yaw,pitch,fov,mode,light,solarAt,ev,traveller}=saved
  const [x,y,z]=xyz,u=Math.cos(pitch)
  m.jump({...find(id),mode,view:[x,y,z,x+u*Math.sin(yaw),y+u*Math.cos(yaw),z+Math.sin(pitch),fov]})
  timeOfDay(Number.isInteger(light)&&hours[light]?light:0)
  if(Number.isFinite(solarAt))solar.set(solarAt)
  if(Number.isFinite(ev))$('ev').value=ev
  if(traveller===true&&!params.has('traveller'))params.set('traveller','1')
  changed();locationText(nearby())
 }
 const follow=followTraveller(scene,cam,m,floorAt,tell,params)
 // A direct gallery visit has no garden to return to. Until the visitor
 // leaves the garden for the gallery, resume the most recent such visit.
 let gardenOrigin=!mediaEntry&&saved?.gardenOrigin!==false
 document.addEventListener('click',e=>{
  if(!mediaEntry&&e.button===0&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.shiftKey&&e.target.closest?.('a[href^="gallery.html"]'))gardenOrigin=true
 })
 window.addEventListener('pagehide',()=>{
   study.restore()
   const home=mediaEntry&&readBookmark()
   const slot=home&&home.gardenOrigin!==false?'yuan.frameBookmark':'yuan.bookmark'
   const data={id:m.id,xyz:(m.crossing?.start||m.p).toArray(),yaw:m.fa,pitch:m.fp,fov:m.fov,mode:m.mode,light:hour,solarAt:solar.minute,ev:Number($('ev').value),traveller:follow.enabled,gardenOrigin}
   try{sessionStorage.setItem(slot,JSON.stringify(data))}catch{}
 })
 if(params.has('resume')||params.has('menu')||params.has('study')||entry)history.replaceState(frameSource?{frameSource}:null,'',location.pathname+'#'+m.id)
 m.tick(0);atlas.hud()
 window.addEventListener('hashchange',()=>{const d=find(location.hash.slice(1));if(d)go(d)})
 if(params.has('study'))setTimeout(()=>{if(m.active&&!manual&&!document.querySelector('dialog[open]'))study.open()},1430)
 if(params.has('walks'))setTimeout(()=>{if(m.active&&!manual&&!m.crossing&&!document.querySelector('dialog[open]'))openWalks()},1420)
 if(params.has('menu'))setTimeout(()=>{if(m.active&&!manual&&!document.querySelector('dialog[open]'))pause()},1420)
 const eyeLight=adaptation()
 const center=new T.Vector3(9000,9000,9000)
 const lastEye=new T.Vector3(Infinity,0,0)
 let recording=false
 let last=0,dt=0,measure=0,count=0,lastHud=0,lastPlace=0,first=true,shadowFrame=false
 function frame(now){
  requestAnimationFrame(frame)
  if(recording)return
  const drift=solar.running&&!document.hidden&&(m.active||solar.open())&&$('photo').hidden&&!study.active
  if(drift)dirty=true
  if($('library').open||document.hidden||!m.active&&!dirty&&!study.active||!dirty&&now-last<(moving?0:31))return
  const raw=(now-last)*.001
  dt=Math.min(.07,raw);last=now
  if(drift)solar.step(dt)
  if(epoch===undefined)epoch=now*.001-(entry?.seconds||0)
  let diff=study.active?true:m.tick(dt),time=now*.001-epoch
  const sampleMotion=motionQuality(now,diff&&!study.active)
  updateRoute()
  if(study.active)study.step(dt)
  diff=follow.begin(dt,!study.active&&$('photo').hidden)||diff
  const fade=transition>0
  if(fade){transition=Math.max(0,transition-dt);diff=true}
  moving=diff||dirty||m.vel.lengthSq()>0
  const rotateInPlace=moving&&quality==='auto'&&!study.active&&$('photo').hidden&&!dirty&&!fade&&lastEye.equals(cam.position)
  lastEye.copy(cam.position)
  const wheelShadow=turnWheels(store.layers.region28,time,m.p)
  if(moving||shadowFrame||wheelShadow){
   const z=m.p.z,q=quality==='high'?1:quality==='low'?.44:.76
   // Keep a sub-millimetre footprint on close studies. The water, object
   // and its shadow caster stay in the same world as the free camera.
   const macro=study.active?(study.focus<1.43?study.pivot:null):entryFocus?.distance<1.43&&entryFocus.eye.distanceToSquared(m.p)<.19?entryFocus.pivot:null
   const span=macro?(study.active?study.focus:entryFocus.distance)*.82+.22:43
   const shadow=wheelShadow||center.distanceToSquared(m.p)>210||dirty||fade||sc.right!==span
   if(sc.right!==span){
     Object.assign(sc,{left:-span,right:span,bottom:-span,top:span})
     sun.shadow.normalBias=span*(production?.00051:.00081);sun.shadow.bias=-span*(production?.0000043:.00000744)
     sc.updateProjectionMatrix()
   }
   if(shadow){
    center.copy(m.p);let target=sun.target.position
    if(macro)target.copy(macro);else target.set(center.x,center.y,3);if(!macro&&z<20){target.x+=Math.sin(m.fa)*14;target.y+=Math.cos(m.fa)*14}
    render.shadowMap.needsUpdate=true
   }
   illuminate(solar.state||projectedLight||hour,z,first||!transition?1:1-Math.exp(-5.*dt))
   if(shadow)alignSun()
   sky.position.copy(m.p)
   // A shadow pass needs geometry behind us. Drop it from the next beauty pass.
   ranges(cam,q,shadow&&z<68,null,rotateInPlace);shadowFrame=shadow&&z<68
   if(!study.active&&(!manual&&now-lastHud>34||dirty)){atlas.hud();lastHud=now}
   if(!study.active&&(now-lastPlace>210||dirty)){lastPlace=now;if(!m.crossing)locationText(m.p.distanceTo(new T.Vector3(...find(m.id).view))<3.4?find(m.id):nearby());context()}
   if(!$('photo').hidden)$('angle').value=m.fy
  }
  const correction=eyeLight(m.p,dt,!$('photo').hidden||study.active,dusk)
  render.toneMappingExposure=1.03*2**(Number($('ev').value)+(study.active?.22:correction))
  const branch=zodiac(time,m.p)
  if(audio)acoustics.update(time,branch,dusk)
  breeze(time,!study.active&&$('photo').hidden&&!recording&&quality!=='low')
  spray(time,m.p,branch);water(time,m.p,moving,quality==='low',quality,m,store.boats,study.active,rotateInPlace)
  if(production&&optical&&window.__gardenFilm.rolling){
    const photo=!$('photo').hidden
    const focus=study.active?study.focus:photo?Math.exp(+$('distance').value):m.id==='gate'?23:m.id==='pond'?16:m.id==='heaven'?64:24
    const stop=study.active?(study.focus<1.4?9:4):photo?2.8:5.6
    const sunVolume=study.active?.10:(projectedLight?.dust??.22)*(1-dusk)
    const exposure=study.active?.04:m.id==='heaven'?-.60:m.id==='fountain'?-.44:m.id==='gate'?-.18:-.16
    render.toneMappingExposure*=2**(exposure*(1-.88*dusk))
    const count=8
    stats.filmSamples=filmExpose(stage.width,stage.height,focus,stop,sunVolume,count)
  }
  else if(study.active&&optical)opticsPass(stage.width,stage.height,study.focus,18/(cam.aspect*Math.tan(Math.PI*cam.fov/360)),study.focus<1.4?9:3.8)
  else if(!$('photo').hidden&&optical)opticsPass(stage.width,stage.height,Math.exp(+$('distance').value),18/(cam.aspect*Math.tan(Math.PI*cam.fov/360)),2.8)
  else if(optical&&entryFocus?.distance<1.43&&entryFocus.eye.distanceToSquared(m.p)<.19){
    const axis=cam.getWorldDirection(new T.Vector3())
    const d=axis.dot(new T.Vector3().subVectors(entryFocus.pivot,m.p))
    const weight=T.MathUtils.smoothstep(d,.05,.15)*(1.-T.MathUtils.smoothstep(entryFocus.eye.distanceTo(m.p),.16,.435))
    opticsPass(stage.width,stage.height,Math.max(.1,d),18/(cam.aspect*Math.tan(Math.PI*cam.fov/360)),12/Math.max(.001,weight))
  }
  else if(optical&&quality!=="low")opticsPass(stage.width,stage.height,20,22,9,true)
  else render.render(scene,cam)
  follow.restore()
  if(first){
   // First exposure already set the final light. No duplicate transition or
   // per-frame shadow regeneration while the opening screen leaves.
   transition=0
   first=false;ready=true;$('loading').textContent='入园';$('bar').style.width='100%'
   const splash=$('splash'),enter=$('enterGarden')
   function begin(){
    if(splash.inert)return
    splash.classList.add('fade');splash.inert=true
    $('hud').inert=false;stage.inert=false;m.active=true;stage.focus()
    setTimeout(()=>{splash.remove();district.begin()},880)
    setTimeout(()=>$('clue').classList.add('quiet'),4450)
   }
   if(titleVisit){
    // A direct visit reveals the title. Deep links enter their exact view immediately.
    free();$('hud').inert=true;stage.inert=true
    splash.classList.add('admit');enter.hidden=false
    enter.onclick=begin
    enter.focus({preventScroll:true})
    const delayStart=params.has('title')?null:setTimeout(begin,4200)
    splash.addEventListener('keydown',()=>clearTimeout(delayStart),{once:true})
    splash.addEventListener('pointerdown',()=>clearTimeout(delayStart),{once:true})
   }else setTimeout(begin,140)
  }
  if(sampleMotion&&raw<.26&&now*.001-epoch>1.25){measure+=raw;count++}
  if(measure>.95){
   stats.fps=Math.round(count/measure);count=measure=0
   if(quality==='auto'&&stats.fps<40&&resolution>.66)resolution*=.86
   else if(quality==='auto'&&stats.fps>54&&resolution<1)resolution=Math.min(1,resolution*1.03)
  }
  dirty=false
 }
 const optical=render.extensions.has('EXT_color_buffer_float')
 const opticsPass=optics(render,scene,cam,sun)
 const filmExpose=production&&shutter(cam,opticsPass)
 if(production)room.useRoom.value=.74
 let begin,blink
 $('aimHint').hidden=!optical
 stage.addEventListener('pointerdown',e=>{begin=[e.clientX,e.clientY]})
 stage.addEventListener('pointerup',e=>{
   if(!optical||!m.active||!begin||$('photo').hidden||e.button!==0||Math.hypot(e.clientX-begin[0],e.clientY-begin[1])>4)return
   const rect=stage.getBoundingClientRect(),x=(e.clientX-rect.left)/rect.width,y=(e.clientY-rect.top)/rect.height
   $('distance').value=opticsPass.meter(x,1-y)
   const mark=$('rangeMark')
   focusMeters();dirty=true
   mark.style.left=e.clientX+'px';mark.style.top=e.clientY+'px'
   mark.textContent=$('focusvalue').textContent
   blink?.cancel()
   blink=mark.animate([{opacity:0,transform:'scale(1.35)'},{opacity:1,transform:'scale(1)',offset:.15},{opacity:1,offset:.68},{opacity:0}],{duration:1280})
 })
 capture=()=>{
  if(recording||busy)return
  recording=true;$('snap').disabled=true
  try{
   const w=3840,h=Math.round(3840/Math.max(cam.aspect,16/9))
   cam.aspect=w/h;cam.updateProjectionMatrix()
   render.setDrawingBufferSize(w,h,1)
   ranges(cam,1,true);render.shadowMap.needsUpdate=true
   if(optical)opticsPass(w,h,focusMeters(),18/(cam.aspect*Math.tan(Math.PI*cam.fov/360)),2.8)
   else render.render(scene,cam)
   stage.toBlob(blob=>{
     if(!blob){tell('画面未能保存');return}
     const a=document.createElement('a');a.href=URL.createObjectURL(blob)
     a.download=current.name+'.png';a.click()
     setTimeout(()=>URL.revokeObjectURL(a.href),9000);tell('留影　'+w+' × '+h)
   })
  }finally{
   resize();recording=false;$('snap').disabled=false
  }
 }
 function drawPlate({poses,premiere,lens,ev,night,time,width,height,first,a,b,mode,stop,near,indirect=0,rack,lossless=false}){
  recording=true;room.useRoom.value=indirect;breeze(0,false)
  const n=poses.length
  if(first){
   render.setDrawingBufferSize(width,height,1);cam.aspect=width/height
   cam.fov=2*Math.atan(18/(lens*cam.aspect))*180/Math.PI
   const d=Math.hypot(a[3]-a[0],a[4]-a[1],a[5]-a[2])
   cam.near=near||(d<1.9?.046:d<8?.175:d<20?.32:d>80?1.7:.68)
   cam.far=46000;cam.updateProjectionMatrix()
   render.toneMappingExposure=1.06*2**ev
   sun.target.position.set((a[0]+a[3]+b[0]+b[3])*.25,(a[1]+a[4]+b[1]+b[4])*.25,4)
   const w=d>93?94:d<5?9:d<12?20:d<44?36:51
   if(premiere){
    sun.target.position.z=(a[5]+b[5])*.5
    sun.shadow.bias=-w*.0000043;sun.shadow.normalBias=w*.00051
    if(sun.shadow.mapSize.x!==4096){sun.shadow.map?.dispose();sun.shadow.map=null;sun.shadow.mapSize.setScalar(4096)}
   }
   Object.assign(sc,{left:-w,right:w,bottom:-w,top:w});sc.updateProjectionMatrix()
   illuminate(night?1:mode||0,a[2]);render.shadowMap.needsUpdate=true
   for(let boat of store.boats){boat.position.set(8.96,-28.6,0);boat.rotation.set(0,0,0);boat.visible=!!night}
   lockView(cam,a,b)
  }
  for(let j=0;j<n;j++){
    const [xyz,seconds,jx,jy]=poses[j]
    cam.position.set(...xyz);cam.lookAt(...xyz.slice(3));sky.position.copy(cam.position)
    cam.projectionMatrix.elements[8]=2*jx/width;cam.projectionMatrix.elements[9]=2*jy/height
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
    if(turnWheels(store.layers.region28,seconds,cam.position))render.shadowMap.needsUpdate=true
    spray(seconds,cam.position);water(seconds*(night?.54:1),cam.position,true,false)
    const focus=Math.hypot(xyz[3]-xyz[0],xyz[4]-xyz[1],xyz[5]-xyz[2])
    opticsPass(width,height,rack||focus,lens,stop||(focus<1.7?13:focus<8?3.4:4),false,j,n,premiere?(mode.dust??.25):0)
  }
  return lossless?stage.toDataURL('image/png'):stage.toDataURL('image/jpeg',premiere?.99:.961)
 }
 window.garden={m,go,drawPlate,stats,store,render,cam,scene,floorAt,wet,stops:destinations,action,ready:()=>ready}
 requestAnimationFrame(frame)
}
$('retryGarden')?.addEventListener('click',e=>{e.preventDefault();location.reload()})
boot().catch(e=>{
 console.error(e)
 $('splash').classList.add('failed')
 $('loading').textContent=/WebGL/i.test(e.message)?'此浏览器无法开启三维画面':'载入中断，请检查网络后重试'
})
