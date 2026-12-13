// SPDX-License-Identifier: GPL-3.0-or-later
// Unscripted journeys. The moving trace is session-only. Only deliberate seals persist locally.
import {hoursLabel} from './sundial.js'
import {hours} from './light.js'
const $=id=>document.getElementById(id)
const modes={walk:'步行',fly:'凌空',boat:'泛舟'},ink={walk:'#9b4129',boat:'#216877',fly:'#63553e'}
export function traces(m,stops,context,paint,clear){
 const storage='yuan.favourite.v1',panel=$('traces'),points=[],dist={walk:0,boat:0,fly:0}
 let seals=[],last=null,hover
 try{
   const list=JSON.parse(localStorage.getItem(storage)||'[]')
   seals=list.filter(a=>stops.some(d=>d.id===a.id)&&Array.isArray(a.view)&&a.view.length===7&&a.view.every(Number.isFinite)&&a.mode in modes&&hours[a.light]).slice(0,8)
 }catch{}
 const toggle=$('journals')
 function visit(){
   if(m.crossing){last=null;return}
   const {x,y,z}=m.p
   if(!Number.isFinite(x+y+z))return
   const n=last?Math.hypot(last.x-x,last.y-y,last.z-z):Infinity
   if(n<.72&&last.mode===m.mode)return
   const start=n>11||last?.mode!==m.mode
   if(!start)dist[m.mode]+=n
   last={x,y,z,start,mode:m.mode}
   points.push(last)
   if(points.length>6000){points.splice(0,1000);points[0].start=true}
 }
 function draw(ctx,point){
   if(panel.hidden)return
   ctx.save();ctx.lineJoin='round';ctx.lineCap='round'
   for(const key of Object.keys(modes)){
     ctx.beginPath()
     let px,py
     for(const pt of points){
       if(pt.mode!==key)continue
       const [x,y]=point(pt.x,pt.y)
       if(pt.start||px===undefined)ctx.moveTo(x,y)
       else if(Math.abs(x-px)+Math.abs(y-py)<.9)continue
       else ctx.lineTo(x,y)
       px=x;py=y
     }
     ctx.lineWidth=4;ctx.strokeStyle='#fff4cb';ctx.stroke()
     ctx.lineWidth=2;ctx.strokeStyle=ink[key]
     if(key==='fly')ctx.setLineDash([6,3])
     ctx.stroke();ctx.setLineDash([])
   }
   seals.forEach(({view},i)=>{
     const [x,y]=point(...view)
     ctx.save();ctx.translate(x,y);ctx.rotate(-.092)
     if(i===hover||hover===undefined){
       ctx.fillStyle='#9e4432';ctx.fillRect(-11,-11,22,22)
       ctx.strokeStyle='#fff1c8';ctx.lineWidth=1;ctx.strokeRect(-10,-10,20,20)
       ctx.fillStyle='#fff1c8';ctx.textAlign='center';ctx.font='15px mo,serif';ctx.fillText('一二三四五六七八'[i],0,6)
     }
     ctx.restore()
   })
   ctx.restore()
 }
 function store(){
   try{localStorage.setItem(storage,JSON.stringify(seals))}catch{$('sealHint').textContent='浏览器未允许保存，只保留本次行游'}
   show();paint()
 }
 function show(){
   const host=$('impressions')
   host.replaceChildren()
   $('sealNow').disabled=seals.length>=8
   $('sealNow').textContent=seals.length>=8?'八印已满':'钤印此处'
   $('mileage').replaceChildren()
   for(const [k,v] of Object.entries(dist)){
     const cell=document.createElement('span')
     cell.textContent=modes[k];const n=document.createElement('b')
     n.textContent=Math.round(v)+' 米';cell.append(n);$('mileage').append(cell)
   }
   for(const [i,a] of seals.entries()){
     const row=document.createElement('div')
     const go=document.createElement('button'),remove=document.createElement('button')
     const label=document.createElement('strong'),sub=document.createElement('small')
     label.textContent=a.name
     const light=Number.isFinite(a.solar)?hoursLabel(a.solar):hours[a.light].name
     sub.textContent=light+'　'+(a.mode==='fly'?'俯瞰':modes[a.mode])
     const seal=document.createElement('i');seal.textContent='一二三四五六七八'[i]
     go.append(seal,label,sub)
     go.title='回到此处，恢复视角和天光'
     go.onclick=()=>context.jump(a)
     go.onfocus=go.onpointerenter=()=>{hover=i;paint()}
     go.onblur=go.onpointerleave=()=>{hover=undefined;paint()}
     remove.textContent='撤印';remove.setAttribute('aria-label','撤去第'+(i+1)+'印')
     remove.onclick=()=>{seals.splice(i,1);hover=undefined;store()}
     row.append(go,remove);host.append(row)
   }
 }
 function close(){panel.hidden=true;hover=undefined;toggle.setAttribute('aria-expanded','false')}
 toggle.onclick=()=>{
   if(!panel.hidden){close();paint();return}
   clear();panel.hidden=false;toggle.setAttribute('aria-expanded','true');show();paint()
 }
 $('sealNow').onclick=()=>{
   const {x,y,z}=m.crossing?.start||m.p,u=Math.cos(m.fp)
   const eye=[x,y,z,x+u*Math.sin(m.fa),y+u*Math.cos(m.fa),z+Math.sin(m.fp),m.fov]
   const here={...context.capture(),id:m.id,mode:m.mode,view:eye}
   if(seals.length>=8)return
   const copy=seals.findIndex(a=>a.light===here.light&&a.solar==here.solar&&a.mode===here.mode&&a.view.every((v,j)=>Math.abs(v-eye[j])<.001))
   if(copy>=0)seals.splice(copy,1)
   seals.unshift(here);store()
 }
 return {visit,draw,close,lift(){last=null}}
}
