// SPDX-License-Identifier: GPL-3.0-or-later
const $=id=>document.getElementById(id)
const mark=(d,extra='')=>'<svg aria-hidden="true" viewBox="0 0 48 40"><path d="'+d+'"/>'+extra+'</svg>'
const skies={
  4:mark('M9 23a15 15 0 0 1 30 0M3 22h26m4 0h10M9 27h32M4 32h14m5 0h10m-19 4h12','<path d="M14 18a10 10 0 0 1 20 0" opacity=".46"/>'),
  2:mark('M3 24h5a6 6 0 0 1 6-6 9 9 0 0 1 17 2q10-1 10 4H25M20 24h-7M23 9a9 9 0 1 1 15 8M15 29l-3 5m11-5-3 5m11-5-3 5'),
  3:mark('M24 3v4m0 26v4M7 20h4m26 0h4M12 8l3 3m18 18 3 3m0-24-3 3M15 29l-3 3','<circle cx="24" cy="20" r="10"/><circle cx="24" cy="20" r="7" fill="currentColor" stroke="none" opacity=".35"/>'),
  5:mark('M2 26h18q9 0 6-5t-7-1M9 26q-2-10 7-10a10 10 0 0 1 19 2c9-2 13 8 6 9H31M14 31h19m-10 4h15'),
  0:mark('M4 24h40M13 24a11 11 0 0 1 22 0M24 4v4m-13 2 3 3m23-3-3 3M7 29h21m4 0h8M15 34h19','<path d="M17 23a7 7 0 0 1 14 0" fill="currentColor" stroke="none" opacity=".6"/>'),
  1:mark('M24 3v5M15 8h18M15 10q-11 8 0 18h18q11-10 0-18ZM18 11q-5 8 0 16m12-16q5 8 0 16M16 31h16m-8 0v6m-3-2v3m6-3v3','<path d="M24 15q-6 10 0 10t0-10Z" fill="currentColor" stroke="none"/>')
}
const defaultMotion={pace:1,look:.00265}
const commandRows=[
 ['WASD','移动'],['Shift','加速'],['拖动','环顾'],['滚轮','变焦'],
 ['1 2 3','步行、泛舟、飞行'],['Q E','下降、升高'],['F','交互'],['C','切换视角'],
 ['M','三园舆图'],['N','行游录'],['J','引路或续行'],['空格','停步或继续'],
 ['L','观日影'],['T','切换天光'],['P','取景留影'],['V','格物赏鉴'],
 ['H','显隐界面'],['R','回到起点'],['G','游览设置'],['Esc','返回或打开菜单']
]
const qualityChoices=[['auto','自适应'],['high','精细'],['low','轻量']]
const sections=[['common','常用'],['keys','快捷键'],['help','行游指引']]
function slider(id,label,min,max,step){
 return `<div class="settingRow"><span id="${id}Name">${label}</span>
  <div class="adjust"><div class="groove">
   <span id="${id}" role="slider" aria-labelledby="${id}Name" aria-orientation="horizontal" tabindex="0" aria-valuemin="${min}" aria-valuemax="${max}" data-step="${step}"></span>
   <i aria-hidden="true"><b></b></i>
  </div><output id="${id}Read" for="${id}"></output></div>
 </div>`
}
export function openPreferences({m,hours,hour,custom,quality,routeAction,save,selectLight,setQuality,invoke,close}){
 const sheet=$('sheet'),read=$('read')
 const climates=[4,2,3,5,0,1].map(i=>{
   const {label,name}=hours[i]
   return `<button type="button" data-season="${i}" aria-pressed="${!custom&&i===hour}" aria-label="${label}，${name}">${skies[i]}<span>${name}</span><small>${label}</small></button>`
 }).join('')
 read.innerHTML=`
 <section class="preferences" aria-labelledby="prefTitle">
  <header class="prefHead"><h2 id="prefTitle">游览设置</h2></header>
  <div class="bindings" role="tablist" aria-label="游览设置">
    ${sections.map(([key,title],i)=>`<h3 role="presentation"><button role="tab" id="show-${key}" aria-controls="pref-${key}" tabindex="${i===0?0:-1}" aria-selected="${i===0}">${title}</button></h3>`).join('')}
  </div>
  <section class="prefBody" id="pref-common" role="tabpanel" aria-labelledby="show-common">
   <div class="lightHead"><h3 id="climateHeading">天光</h3><button id="dayFlow">观日影<kbd>L</kbd></button></div>
   <div id="seasons" role="group" aria-labelledby="climateHeading">${climates}</div>
   <div class="settingRow qualityRow"><span id="qLabel">画质</span>
    <div id="quality" class="grades" role="group" aria-labelledby="qLabel">
     ${qualityChoices.map(([key,title])=>`<button type="button" data-grade="${key}" aria-pressed="${key===quality}">${title}</button>`).join('')}
    </div>
   </div>
   ${slider('pace','行进速度',.65,3,.05)}
   ${slider('look','转向灵敏度',.001,.007,.00005)}
   <button id="baseline" aria-label="恢复默认速度与转向"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11a8 8 0 1 1 2 7M4 4v7h7"/></svg>恢复默认速度与转向</button>
   <footer class="prefTail"><button id="wide"><svg aria-hidden="true"><use href="#fullscreen"/></svg>切换全屏</button><button id="hide">隐去界面<kbd>H</kbd></button></footer>
  </section>
  <section class="prefBody" id="pref-keys" role="tabpanel" tabindex="0" aria-labelledby="show-keys" hidden>
    <dl>${commandRows.map(([key,name])=>`<div><dt>${name}</dt><dd><kbd>${key}</kbd></dd></div>`).join('')}</dl>
  </section>
  <section class="prefBody" id="pref-help" role="tabpanel" tabindex="0" aria-labelledby="show-help" hidden>
   <h3>环顾与移动</h3><p>按住鼠标拖动可环顾，滚轮调节视角。双击园景可让视线跟随鼠标，按 Esc 释放。使用手柄时，左摇杆移动，右摇杆环顾，按住 RB 加速，按 A 交互。</p>
   <h3>循路与登舟</h3><p>从行游录选择路线与起点。引路途中按空格停步，再按继续。按 WASD 自由行走，回到原路后按 J 续行。走近码头时，按 F 登舟或登岸。</p>
   <h3>天光与取景</h3><p>在常用页选择天光，或按 L 拨动日影。按 P 进入取景，轻点画面对焦，还能微调曝光与视角。</p>
  </section>
  <button id="route"><svg aria-hidden="true"><use href="#wind"/></svg><span></span><kbd>J</kbd></button>
 </section>`
 sheet.setAttribute('aria-labelledby','prefTitle')
 $('route').querySelector('span').textContent=routeAction
 const tabs=[...read.querySelectorAll('[role=tab]')]
 function activate(index){
   tabs.forEach((t,i)=>{
     t.setAttribute('aria-selected',String(index===i))
     t.tabIndex=index===i?0:-1
     $(t.getAttribute('aria-controls')).hidden=index!==i
   })
   tabs[index].focus({preventScroll:true})
 }
 tabs.forEach((tab,i)=>{
   tab.onclick=()=>activate(i)
   tab.onkeydown=e=>{
     const next={ArrowLeft:(i+tabs.length-1)%tabs.length,ArrowRight:(i+1)%tabs.length,Home:0,End:tabs.length-1}[e.key]
     if(next!==undefined){e.preventDefault();activate(next)}
   }
 })
 for(const b of read.querySelectorAll('[data-season]'))b.onclick=()=>{selectLight(+b.dataset.season);close()}
 const grades=[...read.querySelectorAll('[data-grade]')]
 grades.forEach((b,i)=>{
   b.onclick=()=>{
     for(const item of grades)item.setAttribute('aria-pressed',String(item===b))
     setQuality(b.dataset.grade)
   }
   b.onkeydown=e=>{
     if(!['ArrowLeft','ArrowRight'].includes(e.key))return
     e.preventDefault()
     const next=grades[(i+(e.key==='ArrowLeft'?-1:1)+grades.length)%grades.length]
     next.focus();next.click()
   }
 })
 const sliders={}
 for(const id of Object.keys(defaultMotion)){
   const track=$(id)
   const low=+track.getAttribute('aria-valuemin'),high=+track.getAttribute('aria-valuemax'),step=+track.dataset.step
   function apply(raw,commit=true){
     const v=Math.min(high,Math.max(low,+(low+Math.round((raw-low)/step)*step).toFixed(7)))
     if(commit){m[id]=v;save(id,v)}
     const label=(v/defaultMotion[id]).toFixed(2)+'×'
     $(id+'Read').value=label
     track.setAttribute('aria-valuenow',String(v));track.setAttribute('aria-valuetext',label)
     track.parentElement.style.setProperty('--level',100*(v-low)/(high-low)+'%')
   }
   const drag=e=>{
     const bounds=track.getBoundingClientRect()
     apply(low+(high-low)*(e.clientX-bounds.left-5.5)/Math.max(1,bounds.width-11))
   }
   track.onpointerdown=e=>{
     if(!e.isPrimary||e.button!==0)return
     e.stopPropagation();track.focus({preventScroll:true})
     track.setPointerCapture(e.pointerId);drag(e)
   }
   track.onpointermove=e=>{if(track.hasPointerCapture(e.pointerId))drag(e)}
   track.onpointerup=e=>{
     if(track.hasPointerCapture(e.pointerId)){drag(e);track.releasePointerCapture(e.pointerId)}
   }
   track.onkeydown=e=>{
     const val=+track.getAttribute('aria-valuenow')
     const keys={ArrowLeft:val-step,ArrowRight:val+step,ArrowDown:val-step,ArrowUp:val+step,
                 Home:low,End:high,PageDown:val-10*step,PageUp:val+10*step}
     if(!Object.hasOwn(keys,e.key))return
     e.preventDefault();e.stopPropagation();apply(keys[e.key])
   }
   sliders[id]=apply;apply(m[id],false)
 }
 $('baseline').onclick=()=>{for(const [id,v] of Object.entries(defaultMotion))sliders[id](v)}
 for(const [id,action] of Object.entries({wide:'full',hide:'hide',route:'tour',dayFlow:'solar'})){
   $(id).onclick=()=>{close();invoke(action)}
 }
 sheet.showModal()
 $('prefTitle').tabIndex=-1
 $('prefTitle').focus({preventScroll:true})
}
