// SPDX-License-Identifier: GPL-3.0-or-later
// Coarse envelopes in the same metre grid as the exported geometry. Keep
// contiguous complexes together, including their interiors and machinery.
// Unlisted packs (terrain, routes, collision, woodland) are always resident.
const districts=[
 [-75,-165,126,46,'palace inside life region30 region31 region32 region33'],
 [180,-856,377,-233,'gate hall region16 region19 region24 region29'],
 [-96,-1218,777,-833,'region35 region37'],
 [944,125,1077,209,'region15'],
 [1166,502,1291,615,'region20'],
 [1480,145,1575,249,'region21 region25'],
 [1633,487,1792,562,'region17 region27 region28'],
 [1298,-957,1716,-720,'region18 region26 region36']
]
const envelopes=new Map()
for(const [left,bottom,right,top,ids] of districts){
 const dist=([x,y])=>Math.hypot(Math.max(left-x,0,x-right),Math.max(bottom-y,0,y-top))
 for(const key of ids.split(' '))envelopes.set(key,dist)
}
function distance(key,view){return envelopes.get(key)?.(view)??0}
export function neighbourhood(keys,load,eye,refresh){
 const missing=new Set(keys),pending=new Map(),deferred=new Set()
 const required=view=>[...missing].filter(k=>!view||view[2]>95||distance(k,view)<214+Math.max(view[2],0)*3)
 function request(key,priority,onBytes){
   if(pending.has(key))return pending.get(key)
   const work=load(key,priority,onBytes).then(()=>{
     missing.delete(key)
     refresh(key,missing.size===0)
   }).finally(()=>pending.delete(key))
   pending.set(key,work)
   return work
 }
 async function visit(view,progress){
   const batch=required(view)
   let done=0
   const weights=window.gardenEdition?.weights||JSON.parse(document.body.dataset.weights||"{}")
   const total=batch.reduce((t,k)=>t+(weights[k]||1),0)
   async function loadOne(k){
     const size=weights[k]||1
     let sent=0
     function advance(bytes){
       const next=Math.min(size,bytes)
       if(!progress||next<=sent)return
       done+=next-sent;sent=next
       progress(done,total)
     }
     return request(k,'high',progress?n=>advance(n*.975):null).then(()=>advance(size))
   }
   // Local high-resolution captures request every district. Do not keep a
   // network buffer and a decompressed mesh alive for every pack at once.
   let next=0
   const lane=async()=>{while(next<batch.length)await loadOne(batch[next++])}
   await Promise.all(Array.from({length:Math.min(batch.length,3)},lane))
 }
 async function worker(){
   // Re-evaluate the next destination each time. A map jump bypasses these two
   // low-priority lanes instead of queuing behind the remaining downloads.
   while(missing.size){
     const view=[eye.x,eye.y]
     const key=[...missing].filter(k=>!pending.has(k)&&!deferred.has(k))
       .sort((a,b)=>distance(a,view)-distance(b,view))[0]
     if(!key)break
     try{await request(key,'low')}catch(e){deferred.add(key);console.warn(e)}
     await new Promise(r=>setTimeout(r,25))
   }
 }
 return {visit,needs:view=>required(view).length>0,begin:()=>{worker();worker()}}
}
