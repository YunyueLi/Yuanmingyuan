// SPDX-License-Identifier: GPL-3.0-or-later
// Guided walks share the application's render loop. All distances come from
// passage(). No clock, camera tween or second requestAnimationFrame runs here.
import {annotations} from './annotations.js'

const css=`
#hud[data-guided] #clue{visibility:hidden}
#hud[data-guided] #interact{bottom:max(14%,calc(var(--edge) + 104px))}
#hud[data-guided] ~ #tip{bottom:max(23%,calc(var(--edge) + 152px))}
#hud[data-reading] #interact,#hud[data-reading] ~ #tip{visibility:hidden}
#procession{
 position:absolute;bottom:var(--edge);left:50%;transform:translateX(-50%);
 width:clamp(494px,42vw,730px);font:clamp(14px,1.02vw,18px)/1.3 var(--serif);
 --g:#f1d498;--p:#fff6df;--night:#102525;isolation:isolate;
 color:var(--p);text-shadow:0 1px 4px #031214;white-space:nowrap
}
#procession:not([hidden]){animation:lineIn .38s ease-out}
#procession :is([hidden]){display:none}
#procession::before,#procession::after{
 content:"";position:absolute;z-index:-1;inset:-16px -12% -17px;
 background:linear-gradient(90deg,transparent,#0b1f20de 10%,#102729eb 45%,#0a1d20df 90%,transparent);
 mask-image:linear-gradient(0deg,transparent,#000 14%,#000 86%,transparent)
}
#procession::after{inset:-26px -16% -22px;mask:var(--wash);background:#07191885;z-index:-2}
#procession .rowLine{display:flex;align-items:center;gap:.76em;min-height:2.05em}
#procession .routeName{display:flex;align-items:center;gap:.46em;font:1.35em/1.2 mo,var(--serif);letter-spacing:.08em;flex:1}
#procession .routeName svg{color:var(--g);width:1.05em;height:1.05em;stroke-width:3.2}
#procession .distance{font-size:.93em;letter-spacing:.09em;color:#f2e5cb;font-variant-numeric:tabular-nums}
#procession .distance b{font:1.14em/1 Georgia,serif;font-variant-numeric:lining-nums tabular-nums;color:var(--g)}
#procession button,#procession a{transition:color .22s,background .22s;letter-spacing:.08em}
#procession button{display:inline-flex;align-items:center;justify-content:center;gap:.36em;min-height:2em;position:relative}
#procession button::before{content:"";position:absolute;inset:-3px -5px}
#procession :is(button,a):hover{color:#ffe0a1;text-shadow:0 0 11px #d7af65a8}
#procession :is(button,a):focus-visible{outline:1px solid var(--g);outline-offset:3px}
#procession kbd{font:11px/1.18 system-ui;letter-spacing:0;padding:1px .34em;background:#12211f77;color:#ffebc2;border:1px solid #dfc99366}
#procession .freeze svg{color:var(--g);width:.96em;height:.96em;stroke-width:2.8}
#procession .freeze .play,#procession[data-still] .freeze .hold{display:none}
#procession[data-still] .freeze .play{display:block}
#procession[data-still] .freeze{color:var(--g)}
#procession .thread{height:14px;position:relative;margin:0 6px;--along:0%}
#procession .thread::before,#procession .thread::after{content:"";position:absolute;top:50%;left:0;right:0;height:1px;background:#d8c6986b}
#procession .thread::after{width:var(--along);background:linear-gradient(90deg,#ae8d56,#ffe2a6);box-shadow:0 0 6px #fada8470}
#procession .knots span{position:absolute;top:50%;transform:translate(-50%,-50%) rotate(45deg);z-index:1;height:6px;width:6px;background:var(--night);border:1px solid #deb977}
#procession .knots span.lit{background:#f9d583;border-color:#fbe9b9}
#procession .knots span:last-child,#procession .knots span:first-child{height:8px;width:8px;outline:1px solid #dec07d85;outline-offset:2px}
#procession .cursor{position:absolute;top:50%;left:var(--along);transform:translate(-50%,-50%);width:15px;height:15px;z-index:2;overflow:visible;filter:drop-shadow(0 0 4px #edb95299)}
#procession .road{font-size:.98em;color:#fbf4dc;flex:1;letter-spacing:.08em;display:flex;align-items:center;gap:.62em}
#procession .road svg{color:var(--g);width:1.35em;height:1.35em}
#procession .road .bend,#procession .road[data-turn] .ahead{display:none}
#procession .road[data-turn] .bend{display:block}
#procession .road[data-turn=left] svg{transform:scaleX(-1)}
#procession .road[data-turn] .nextStep{color:var(--g)}
#procession .noteKey{font-size:.96em;color:var(--g);padding:0 .15em}
#procession .noteKey svg{width:1.4em;height:1.4em;stroke-width:2.4}
#procession .noteKey::after{content:"";position:absolute;background:linear-gradient(90deg,transparent,#d6b475,transparent);height:1px;left:0;right:0;bottom:0}
#procession .leaflet{
 position:absolute;bottom:calc(100% + 1.4em);left:50%;transform:translateX(-50%);width:min(100%,26em);
 background:linear-gradient(118deg,#1d3533f5,#0b1c1ef5);border-block:1px solid #d6b67494;
 box-shadow:0 10px 36px #04111142;white-space:normal;padding:1.12em 1.55em 1em;
 pointer-events:auto;animation:lineIn .28s ease-out
}
#procession .leaflet::after{content:"";position:absolute;bottom:-5px;left:50%;width:8px;height:8px;transform:rotate(45deg);background:#1b3030;border:1px solid #d8b878;border-width:0 1px 1px 0}
#procession .leaflet header,#procession .leaflet footer{display:flex;align-items:center;justify-content:space-between}
#procession .leaflet header{font:1.55em/1.2 mo,var(--serif);letter-spacing:.12em;color:var(--g)}
#procession .leaflet header svg{width:1.25em;height:1.25em;stroke-width:2.6}
#procession .leaflet p{margin:.62em 0 .64em;line-height:1.85;letter-spacing:.085em;font-size:1.07em;text-align:justify}
#procession .leaflet footer{font-size:.95em;color:var(--g);border-top:1px solid #d6b67445;padding-top:.54em}
#procession .leaflet footer button{color:#fff4d7}
@keyframes lineIn{from{opacity:0;translate:0 6px}to{opacity:1;translate:0 0}}
@media(max-width:1050px){
 #procession{width:46vw;font-size:13px}
 #procession kbd{display:none}
 #procession .rowLine{gap:.6em}
 #procession .routeName{font-size:1.22em}
}
@media(max-width:885px),(max-height:520px){
 #procession{width:min(52vw,calc(100vw - 365px));font-size:13px;bottom:17px}
 #procession .rowLine{gap:.52em}
 #procession .routeName{font-size:1.15em;letter-spacing:.02em}
 #procession .routeName svg,#procession kbd{display:none}
 #procession .road{gap:.35em;letter-spacing:.025em}
 #procession .leaflet{font-size:13px}
}
@media(max-width:715px){
 #procession{width:min(86vw,400px);bottom:125px}
 #procession .distance{display:none}
 #procession .leaflet{padding:.6em 1em}
 #procession .leaflet p{line-height:1.5}
}
@media(prefers-reduced-motion:reduce){
 #procession:not([hidden]),#procession .leaflet{animation:none}
}
`

export function procession(m){
 const hud=document.getElementById('hud'),stage=document.getElementById('stage')
 const style=document.createElement('style');style.textContent=css;document.head.append(style)
 const bar=document.createElement('section')
 bar.id='procession';bar.hidden=true;bar.setAttribute('aria-label','引路行游')
 bar.innerHTML=`
 <div class="rowLine">
  <div class="routeName"><svg aria-hidden="true"><use href="#wind"/></svg><span></span></div>
  <span class="distance">余 <b></b> 米</span>
  <button class="freeze" type="button" aria-keyshortcuts="Space" title="暂停或继续行游　空格"><svg aria-hidden="true" viewBox="0 0 20 20"><path class="hold" d="M6 4v12M14 4v12"/><path class="play" fill="currentColor" stroke="none" d="M4 2L18 10L4 18Z"/></svg><span></span><kbd>空格</kbd></button>
  <button class="take" type="button" aria-keyshortcuts="J" title="在此处结束引导，自由行走">接管<kbd>J</kbd></button>
 </div>
 <div class="thread" role="progressbar" aria-valuemin="0">
   <div class="knots" aria-hidden="true"></div>
   <svg class="cursor" viewBox="-10 -10 20 20" aria-hidden="true"><path fill="#1d3732" stroke="#ffe5a1" d="M0-9 8 0 0 9-8 0Z"/><path fill="#ffeab0" stroke="none" d="M0-6 4 0 0 6-4 0Z"/></svg>
 </div>
 <div class="rowLine">
  <div class="road"><span class="here"></span><svg viewBox="0 0 24 22" aria-hidden="true"><path class="ahead" d="M2 11H22M16 6l6 5-6 5"/><path class="bend" d="M5 19v-7Q5 7 10 7H21M16 2l5 5-5 5"/></svg><span class="nextStep"></span></div>
  <button type="button" class="noteKey" hidden aria-expanded="false" aria-controls="routeLeaf"><svg aria-hidden="true"><use href="#scroll"/></svg><span></span></button>
 </div>
 <article class="leaflet" id="routeLeaf" hidden aria-labelledby="routeLeafName">
  <header><span id="routeLeafName"></span><svg aria-hidden="true"><use href="#leaf"/></svg></header>
  <p></p><footer><a target="_blank" rel="noopener">查阅考据</a><button type="button">收起景记</button></footer>
 </article>`
 hud.append(bar)
 const $=s=>bar.querySelector(s)
 const thread=$('.thread'),knots=$('.knots'),road=$('.road'),name=$('.routeName span'),left=$('.distance b')
 const here=$('.here'),next=$('.nextStep'),key=$('.noteKey'),noteTitle=$('.noteKey span')
 const leaflet=$('.leaflet'),freeze=$('.freeze'),pauseText=$('.freeze span')
 let route=null,marks=[],near=null,reading=false,previousPause=false,lastMeter=-1,lastPoint=-1,lastState
 const active=()=>route&&m.active&&route===m.trip
 function read(open){
  if(open&&!near)return
  if(open){
   previousPause=route.paused
   route.paused=true
   $('#routeLeafName').textContent=near.title
   $('.leaflet p').textContent=near.body
   $('.leaflet a').href='research/'+near.doc+'.md'
   $('.leaflet button').textContent=previousPause?'收起景记':'收起并继续'
  }else if(reading&&route)route.paused=previousPause
  leaflet.hidden=!open;reading=open
  key.setAttribute('aria-expanded',String(open));hud.toggleAttribute('data-reading',open)
 }
 function toggle(){
  if(!active())return
  if(reading){read(false);route.paused=false}
  else route.paused=!route.paused
  update();stage.focus({preventScroll:true})
 }
 freeze.onclick=toggle
 $('.take').onclick=()=>{
  if(!active())return
  m.stop();m.takeOver();update();stage.focus({preventScroll:true})
 }
 key.onclick=()=>{
  if(!active())return
  read(!reading);update()
  if(reading)$('.leaflet button').focus({preventScroll:true})
 }
 $('.leaflet button').onclick=()=>{read(false);update();stage.focus({preventScroll:true})}
 function hotkey(e){
  if(!active()||e.altKey||e.metaKey||e.ctrlKey||e.isComposing||document.querySelector('dialog[open]'))return
  if(reading&&e.code==='Escape'){
   e.preventDefault();e.stopImmediatePropagation();read(false);update();key.focus({preventScroll:true})
  }else if(e.code==='Space'&&!e.target.closest?.('input,textarea,select,button,a,[contenteditable]')){
   e.preventDefault()
   if(!e.repeat)toggle()
  }
 }
 window.addEventListener('keydown',hotkey,true)
 function bind(path){
  if(reading)read(false)
  route=path
  bar.hidden=!route;hud.toggleAttribute('data-guided',!!route)
  if(!route)return
  near=lastState=null;lastMeter=lastPoint=-1;key.hidden=true
  name.textContent=route.label
  thread.setAttribute('aria-label',route.label)
  thread.setAttribute('aria-valuemax',String(Math.ceil(route.total)))
  marks=route.stations.map(({at,name})=>{
   const mark=document.createElement('span')
   mark.style.left=100*at/route.total+'%';mark.title=name
   return mark
  })
  knots.replaceChildren(...marks)
 }
 function update(){
  const path=m.trip?.stations?m.trip:null
  if(path!==route)bind(path)
  if(!path)return
  const {total,distance,paused,stations,junctions}=path
  if(paused!==lastState){
   bar.toggleAttribute('data-still',paused);pauseText.textContent=paused?'继续':'暂停'
   freeze.setAttribute('aria-label',paused?'继续行游':'暂停行游');lastState=paused
  }
  if(lastPoint===distance)return
  lastPoint=distance
  thread.style.setProperty('--along',(100*distance/total).toFixed(3)+'%')
  let i=0
  while(i+1<stations.length&&stations[i+1].at<=distance)i++
  const point=stations[i],dest=stations[i+1]
  if(here.textContent!==point.name){
   here.textContent=point.name
   marks.forEach((el,n)=>el.classList.toggle('lit',n<=i))
  }
  const turn=junctions.find(j=>j.at>=distance&&j.at-distance<11)
  const hint=turn?(turn.at-distance>1.8?Math.ceil(turn.at-distance)+' 米后':'前方')+turn.text:
   dest?dest.name+'　'+Math.ceil(dest.at-distance)+' 米':'已抵达'
  if(next.textContent!==hint){
   if(turn)road.dataset.turn=turn.side
   else delete road.dataset.turn
   next.textContent=hint
  }
  const meter=Math.ceil(total-distance)
  if(meter!==lastMeter){
   left.textContent=String(meter);lastMeter=meter
   thread.setAttribute('aria-valuenow',String(Math.floor(distance)))
   thread.setAttribute('aria-valuetext',point.name+'，余 '+meter+' 米')
  }
  let note=null,r=Math.min(18,Math.max(11,total*.07))*Math.min(1.5,Math.max(1,m.pace||1))
  for(const item of annotations[path.id]||[]){
   const dx=Math.abs(item.at-distance)
   if(dx<r){note=item;r=dx}
  }
  if(note!==near){
   near=note;key.hidden=!note
   if(note){
    noteTitle.textContent=note.title
    key.title='暂停，阅读《'+note.title+'》'
    key.setAttribute('aria-label','阅读景记 '+note.title)
   }
  }
 }
 update.dispose=()=>{window.removeEventListener('keydown',hotkey,true);bind(null);bar.remove();style.remove()}
 return update
}
