// SPDX-License-Identifier: GPL-3.0-or-later
import notes from '../.work/web/catalog.json'
export function library(){
 const get=id=>document.getElementById(id)
 const reader=get('library'),select=get('volume'),paper=get('leaflet'),back=get('bookmark')
 const history=[]
 let selected
 for(const [path,[title]] of Object.entries(notes))select.add(new Option(title,path))
 function read(href,remember=true,scroll=0){
   if(!notes[href])return
   if(remember&&reader.open&&selected&&selected!==href)history.push([selected,paper.scrollTop])
   back.disabled=history.length===0
   selected=select.value=href
   paper.innerHTML=notes[href][1]
   for(const b of paper.querySelectorAll('[data-doc]'))b.onclick=()=>read(b.dataset.doc)
   if(!reader.open)reader.showModal()
   paper.focus({preventScroll:true});paper.scrollTop=scroll
 }
 back.onclick=()=>{if(history.length){let [href,y]=history.pop();read(href,false,y)}}
 select.onchange=()=>read(select.value)
 get('shutBook').onclick=()=>reader.close()
 reader.addEventListener('click',e=>{if(e.target===reader&&e.clientX<reader.getBoundingClientRect().left)reader.close()})
 reader.addEventListener('close',()=>{selected=undefined;history.length=0})
 document.addEventListener('click',e=>{
   const a=e.target.closest('a')
   if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return
   const href=a.getAttribute('href')
   if(Object.hasOwn(notes,href)){e.preventDefault();read(href)}
 })
}
