// SPDX-License-Identifier: GPL-3.0-or-later
// Historical display modes. One seasonal double hour is shortened to eight
// seconds for comparison. The simultaneous noon demonstration is independent.
const stems='子丑寅卯辰巳午未申酉戌亥', beasts='鼠牛虎兔龙蛇马羊猴鸡狗猪'
const phases=12, dwell=8, labels=['正午齐喷','循时轮转','驻看一首']
export function waterclock(){
 const shell=document.createElement('section')
 shell.id='clepsydra';shell.hidden=true;shell.setAttribute('aria-label','海晏堂水力钟')
 shell.innerHTML='<div class="crown"><i></i><strong>海晏堂</strong>　水力钟<i></i></div><div id="branches"></div><div class="hoursbar"><button id="sequence" title="切换展示方式"><kbd>B</kbd><span></span></button><output></output><button id="noon">正午齐喷</button></div>'
 document.querySelector('#hud').appendChild(shell)
 const $=s=>shell.querySelector(s)
 const time=$('output'),cycle=$('#sequence'),all=$('#noon')
 let mode=0,index=0,origin=0,painted=-2,last=-1,open=false,simTime=0
 const buttons=[...stems].map((a,j)=>{
   const b=document.createElement('button')
   b.textContent=a;b.title=a+'时'+beasts[j]+'首喷水';b.setAttribute('aria-label',b.title)
   b.onclick=()=>select(2,j);$('#branches').appendChild(b);return b
 })
 function select(next,j){
   mode=next;index=j;origin=simTime;painted=-2
   cycle.querySelector('span').textContent=mode===1?'驻看此刻':'循时轮转'
   cycle.setAttribute('aria-pressed',String(mode===1));all.setAttribute('aria-pressed',String(mode===0))
   document.querySelector('#stage').focus({preventScroll:true})
 }
 function advance(){select(mode===1?2:1,mode===0?0:last)}
 cycle.onclick=advance;all.onclick=()=>select(0,0)
 select(0,0)
 window.addEventListener('keydown',e=>{
   if(!open||e.repeat||e.code!=='KeyB'||e.altKey||e.metaKey||e.ctrlKey||document.querySelector('dialog[open]')||document.body.matches('.clear,.reading'))return
   e.preventDefault();advance()
 })
 return (seconds,p)=>{
  simTime=seconds
  open=(p.x-1640)**2+(p.y-510)**2<37**2&&p.z<20
  if(shell.hidden===open)shell.hidden=!open
  const tick=(seconds-origin)/dwell
  last=mode===0?-1:(index+(mode===1?Math.max(0,Math.floor(tick)):0))%phases
  if(painted!==last){
   for(let j=0;j<phases;j++)buttons[j].setAttribute('aria-pressed',String(last===j))
   const hour=x=>String((x+24)%24).padStart(2,'0')
   time.textContent=last<0?'十二首齐鸣':stems[last]+beasts[last]+'　'+hour(last*2-1)+' — '+hour(last*2+1)+' 时'
   shell.setAttribute('data-state',labels[mode]);painted=last
  }
  if(mode===1&&open)shell.style.setProperty('--fraction',String(tick%1))
  return last
 }
}
// Mirror the Blender drivers at the same shaft speed, including the nonlinear slider position.
export function turnWheels(layer,t,p){
 if(!layer||Math.abs(p.x-1694)>74||Math.abs(p.y-510)>65)return false
 for(const g of layer.children){
   if(!g.name.startsWith('机汲'))continue
   const part=g.name.slice(2,4),id=g.name.slice(4)
   const x=1694.4+(id[0]==='东'?19.57:-19.57),sign=id[1]==='北'?1:-1
   const a=t*.24,f=a*2*sign,r=.298,h=5.28,l=1.384,dx=r*Math.sin(f),z=h-r*Math.cos(f)
   if(part==='主盘')g.matrix.makeRotationZ(a).setPosition(x,510,4.52)
   if(part==='小轮')g.matrix.makeRotationY(f).setPosition(x,510+1.24*sign,h)
   if(part==='连杆')g.matrix.makeRotationY(-Math.asin(dx/l)).setPosition(x-dx,510+3.85*sign,z)
   if(part==='提杆')g.matrix.makeTranslation(x,510+3.85*sign,z-Math.sqrt(l*l-dx*dx))
   g.matrixWorldNeedsUpdate=true
 }
 return Math.min(Math.abs(p.x-1674.83),Math.abs(p.x-1713.97))<9&&Math.abs(p.y-510)<10&&p.z<8.5
}
