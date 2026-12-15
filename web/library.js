// SPDX-License-Identifier: GPL-3.0-or-later
import notes from '../.work/web/catalog.json'
export function library(){
 const get=id=>document.getElementById(id)
 const reader=get('library'),select=get('volume'),paper=get('leaflet'),back=get('bookmark')
 const list=get('volumes'),history=[]
 let selected
 const chapters=Object.entries(notes).map(([path,[title]])=>{
   const btn=document.createElement('button')
   btn.textContent=title
   btn.dataset.path=path
   btn.onclick=()=>read(path)
   list.append(btn)
   return btn
 })
 function index(show,returnFocus=false){
   list.hidden=!show
   select.setAttribute('aria-expanded',String(show))
   if(show)chapters.find(b=>b.dataset.path===selected)?.focus()
   else if(returnFocus)select.focus({preventScroll:true})
 }
 function read(href,remember=true,scroll=0){
   if(!notes[href])return
   if(remember&&reader.open&&selected&&selected!==href)history.push([selected,paper.scrollTop])
   back.disabled=history.length===0
   selected=select.value=href
   select.textContent=notes[href][0]
   select.setAttribute('aria-label','选择篇目，当前为'+select.textContent)
   for(const btn of chapters)btn.setAttribute('aria-pressed',String(btn.dataset.path===selected))
   index(false)
   paper.innerHTML=notes[href][1]
   for(const b of paper.querySelectorAll('[data-doc]'))b.onclick=()=>read(b.dataset.doc)
   if(!reader.open)reader.showModal()
   paper.focus({preventScroll:true});paper.scrollTop=scroll
 }
 back.onclick=()=>{if(history.length){let [href,y]=history.pop();read(href,false,y)}}
 select.onclick=()=>index(list.hidden)
 list.onkeydown=e=>{
   const n=chapters.indexOf(e.target)
   const ix={ArrowDown:n+1,ArrowUp:n-1,Home:0,End:chapters.length-1}
   if(Object.hasOwn(ix,e.key)){e.preventDefault();chapters[(ix[e.key]+chapters.length)%chapters.length].focus()}
 }
 reader.addEventListener('cancel',e=>{if(!list.hidden){e.preventDefault();index(false,true)}})
 reader.addEventListener('focusin',e=>{if(e.target!==select&&!list.contains(e.target))index(false)})
 get('shutBook').onclick=()=>reader.close()
 reader.addEventListener('click',e=>{
   if(e.target===reader&&e.clientX<reader.getBoundingClientRect().left)reader.close()
   else if(e.target!==select&&!list.contains(e.target))index(false)
 })
 reader.addEventListener('close',()=>{selected=undefined;history.length=0;index(false)})
 document.addEventListener('click',e=>{
   const a=e.target.closest('a')
   if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return
   const href=a.getAttribute('href')
   if(Object.hasOwn(notes,href)){e.preventDefault();read(href)}
 })
}
