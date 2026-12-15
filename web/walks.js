// SPDX-License-Identifier: GPL-3.0-or-later
// The walking index shares the measured turns and station marks of the controller.
import {lanes,stationsFor} from './guide.js'
const chapters=[
 ['gate','宫门深处','大宫门','正大光明','穿宫门，过御河，从寿山西口绕到九洲清晏。',[0,2,4,5,7,9]],
 ['fan','两湖一堤','斜堤','扇面湖','左右皆水，远处只见檐头。沿木栅折入广场，再向北走。',[0,1,4,7,10,13]],
 ['xing','杏花溪路','春雨轩','杏岛木桥','沿水殿东岸行，翻过一座木梁桥，循溪入村。',[0,2,4,5,7]],
 ['heaven','海上仙山','方壶胜境','引桥','由迎薰亭起步，登三券桥，穿过两进殿宇到琼华楼。',[0,1,2,3,4,5]],
 ['qGate','月河初见','月牙河','绮春园宫门','从宫门望向迎晖殿。过月牙河，转入中和堂前的小院。',[0,1,2,3,4,5]],
 ['temple','梵宇重檐','文殊亭','正觉寺','从寺前横路入山门，穿过天王殿，到正殿背后看八角亭。',[0,1,2,3,4,5]]
]
const numerals='一二三四五六'
export function walks(m,freeze,restore,excursion){
 const el=document.createElement('dialog')
 el.id='walks';el.setAttribute('aria-labelledby','walksTitle')
 el.innerHTML=`<div class="walkPhoto" aria-hidden="true"></div>
 <button class="x" type="button" aria-label="返回行游"><svg><use href="#close"/></svg></button>
 <aside><div class="walkName"><svg><use href="#wind"/></svg>圆明三园</div><h2 id="walksTitle">行游录</h2>
 <div class="walkRows" role="group" aria-label="行游路线"></div>
 <div class="walkHint"><kbd>↑</kbd> <kbd>↓</kbd> 选线　 <kbd>←</kbd> <kbd>→</kbd> 选起点</div></aside>
 <div class="walkPoem"><small></small><h3></h3></div>
 <section class="walkSection">
 <div class="walkTag"><svg><use href="#stroll"/></svg><span></span><i></i><span class="walkCaption"></span></div>
 <p class="walkWords"></p>
 <div class="walkNodes" role="group" aria-label="选取出发位置"></div>
 <footer><output aria-live="polite"></output><button class="depart"><svg><use href="#wind"/></svg>从此起行<kbd>↵</kbd></button></footer></section>`
 document.body.appendChild(el)
 const $=s=>el.querySelector(s)
 let i=0,j=0,ticket=0,buttons=[]
 const rows=chapters.map(([id,name],index)=>{
  const b=document.createElement('button')
  b.innerHTML='<em>'+String(index+1).padStart(2,'0')+'</em><span>'+name+'</span><small>'+Math.round(stationsFor(id).total)+' 米</small>'
  b.onclick=()=>choose(index);$('.walkRows').appendChild(b);return b
 })
 function where(next){
  j=(next+buttons.length)%buttons.length
  buttons.forEach((b,k)=>b.setAttribute('aria-pressed',k===j))
  const [id,,,,,ids]=chapters[i],{total,marks,end}=stationsFor(id)
  const [d,name]=marks[ids[j]]
  const metres=total-d
  const seconds=Math.round(metres/(1.87*m.pace))
  const time=seconds<60?'约 '+seconds+' 秒':'约 '+Math.round(seconds/6)/10+' 分钟'
  $('output').innerHTML='<b>'+name+'　至　'+end+'</b><span>'+Math.round(metres)+' 米，'+time+'</span>'
 }
 function choose(index){
  i=(index+chapters.length)%chapters.length
  const [id,name,pic,alt,body,items]=chapters[i],{marks}=stationsFor(id)
  rows.forEach((b,k)=>b.setAttribute('aria-pressed',k===i))
  $('.walkPoem small').textContent='第'+numerals[i]+'程'
  $('.walkPoem h3').textContent=name
  $('.walkTag span').textContent=lanes[id][0]
  $('.walkWords').textContent=body
  const image=new Image(),n=++ticket
  image.alt='';image.decoding='async'
  const caption=Object.hasOwn(window.photographs,pic)?pic:Object.hasOwn(window.photographs,alt)?alt:'三园'
  image.onload=async()=>{
   // Decoding can take several frames after load. Retain the old plate
   // until its replacement has pixels, including when visitors skip rows.
   try{await image.decode()}catch{if(!image.naturalWidth)return}
   if(ticket!==n||!el.open)return
   const wall=$('.walkPhoto'),last=wall.lastElementChild
   if(last){
    if(last.src===image.src)return
    while(wall.firstElementChild!==last)wall.firstElementChild.remove()
    const clear=()=>{if(wall.lastElementChild===image)last.remove()}
    image.addEventListener('animationend',clear,{once:true})
    image.addEventListener('animationcancel',clear,{once:true})
   }
   wall.appendChild(image)
   if(last&&matchMedia('(prefers-reduced-motion:reduce)').matches)last.remove()
   $('.walkCaption').textContent='图　'+caption
  }
  image.src=(document.body.hasAttribute('data-stream')?'preview/'+caption+'.webp':'gallery/'+caption+'.png')+'?v='+(window.gardenEdition?.revision||'garden19')
  buttons=items.map((mark,k)=>{
   const el=document.createElement('button')
   el.innerHTML='<i></i><span>'+marks[mark][1]+'</span>'
   el.onclick=()=>where(k);return el
  })
  $('.walkNodes').replaceChildren(...buttons);where(0)
 }
 function start(){
  const [id,,,,,items]=chapters[i],offset=stationsFor(id).marks[items[j]][0]
  m.takeOver();restore();excursion(id,offset)
 }
 $('.depart').onclick=start
 el.onclose=()=>{ticket++;$('.walkPhoto').replaceChildren()}
 el.addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey)return
  let code=e.code
  if(!['ArrowUp','ArrowDown','ArrowRight','ArrowLeft','KeyW','KeyS','KeyA','KeyD','KeyN','Enter'].includes(code))return
  if(code==='Enter'&&e.target===$('.x'))return
  e.preventDefault();e.stopPropagation()
  if(code==='KeyN'){if(!e.repeat)restore();return}
  if(code==='Enter'){if(!e.repeat)start();return}
  if(['ArrowLeft','ArrowRight','KeyA','KeyD'].includes(code)){
    where(j+(['ArrowLeft','KeyA'].includes(code)?-1:1));buttons[j].focus()
  }else{
    choose(i+(['ArrowUp','KeyW'].includes(code)?-1:1));rows[i].focus()
  }
 })
 return ()=>{
   freeze()
   const preferred=chapters.findIndex(([id])=>id===(m.trip?.id||m.id))
   choose(preferred>=0?preferred:i)
   el.showModal();$('h2').tabIndex=-1;$('h2').focus({preventScroll:true})
 }
}
