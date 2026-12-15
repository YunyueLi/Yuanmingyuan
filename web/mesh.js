// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'
import {pigment,liquid} from './paint.js'
import {plantMotion} from './breeze.js'
import {woodland,copse,spray,willow as willowCrown} from './crowns.js'
const libs={},waits={}
export const store={outskirts:[],grids:{},lists:[],boats:[],layers:{}}
// The online tour and the offline archive share the same data files. Parse
// the wrapper as data, validate the published digest before use, and retain
// only the current revision of each pack. A denied cache must not block entry.
const hashes=window.gardenEdition?.hashes||JSON.parse(document.body.dataset.hashes||'{}')
const sizes=window.gardenEdition?.weights||JSON.parse(document.body.dataset.weights||'{}')
const storage=async()=>{
 try{return await caches.open('yuanmingyuan-geometry-v1')}catch{return null}
}
const memory=document.body.hasAttribute('data-stream')&&Object.keys(hashes).length?storage():null
async function receive(key,priority,onBytes){
 const file='web/data/'+key+'.js',prefix='window.loadGarden("'+key+'","'
 const limit=sizes[key],store=await memory
 let saved
 try{saved=await store?.match(file)}catch{}
 for(const pass of [0,1]){
   const reuse=!pass&&saved?.headers.get('X-Garden-Digest')===hashes[key]
   const abort=new AbortController()
   let clock,started=0
   function guard(){
     const now=performance.now()
     if(started&&now-started<2000)return
     clearTimeout(clock);started=now
     clock=setTimeout(()=>abort.abort(),75000)
   }
   let data,n=0
   try{
    guard()
    const response=reuse?saved:await fetch(file+'?v='+hashes[key],{cache:pass?'reload':'force-cache',priority,signal:abort.signal})
    if(!response.ok||!response.body)throw Error('无法读取分区 '+key)
    const reader=response.body.getReader()
    data=new Uint8Array(limit)
    try{
     while(true){
       const {done,value}=await reader.read()
       if(done)break
       if(n+value.byteLength>limit){await reader.cancel();n=-1;break}
       data.set(value,n);n+=value.byteLength
       onBytes?.(n);guard()
     }
    }finally{reader.releaseLock()}
   }catch(error){
     if(!pass&&(abort.signal.aborted||n>0))continue
     throw error
   }finally{clearTimeout(clock)}
   if(n!==limit)continue
   const hash=await crypto.subtle.digest('SHA-256',data)
   const hex=Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')
   if(hex!==hashes[key])continue
   const text=new TextDecoder().decode(data)
   if(text.startsWith(prefix)&&text.endsWith('");')){
    if(store&&!reuse){
      const verified=new Response(data,{headers:{'X-Garden-Digest':hex}})
      store.put(file,verified).catch(()=>{})
    }
    await window.loadGarden(key,text.slice(prefix.length,-3))
    return
   }
 }
 throw Error('分区校验未通过 '+key)
}
export function pack(key,priority='auto',onBytes){
 if(libs[key])return libs[key]
 return libs[key]=new Promise((resolve,reject)=>{
  waits[key]=[resolve,reject]
  if(hashes[key]&&globalThis.crypto?.subtle&&location.protocol!=='file:'){
    receive(key,priority,onBytes).catch(error=>{delete libs[key];delete waits[key];reject(error)})
    return
  }
  const s=document.createElement('script')
  s.src='web/data/'+key+'.js'+(hashes[key]?'?v='+hashes[key]:'');s.async=true;s.fetchPriority=priority
  s.onerror=()=>{
    s.remove();delete libs[key];delete waits[key]
    reject(Error('缺少场景分区 '+key))
  }
  s.onload=()=>s.remove()
  document.head.appendChild(s)
 })
}
const yieldFrame=()=>new Promise(done=>setTimeout(done,0))
// The exporter merges the closed beads. Recover each bead from connectivity
// and measure its own diameter, independent of triangle or vertex ordering.
function dropWidths(geom){
 const v=geom.attributes.position,idx=geom.index.array
 const parent=Int32Array.from({length:v.count},(_,i)=>i)
 const root=i=>{while(parent[i]!==i){parent[i]=parent[parent[i]];i=parent[i]}return i}
 for(let j=0;j<idx.length;j+=3){
   const k=root(idx[j]);parent[root(idx[j+1])]=k;parent[root(idx[j+2])]=k
 }
 const groups=new Map(),pt=new T.Vector3(),d=new Float32Array(v.count)
 for(let i=0;i<v.count;i++){
   const k=root(i)
   if(!groups.has(k))groups.set(k,new T.Box3())
   groups.get(k).expandByPoint(pt.fromBufferAttribute(v,i))
 }
 for(const [k,box] of groups)groups.set(k,box.getSize(pt).length()/Math.sqrt(3))
 for(let i=0;i<v.count;i++)d[i]=groups.get(root(i))
 geom.setAttribute('dropWidth',new T.BufferAttribute(d,1))
}
// Draw the existing survey triangles through separate windows on one index
// buffer. No coordinates, normals or pigments are re-sampled along a seam.
const terrainCells=[]
function districtMesh(layer,g,spacing){
 const src=g.geometry,v=src.attributes.position.array,ix=src.index.array
 const n=ix.length,parts=new Map(),labels=new Uint16Array(n/3),cells=[]
 for(let k=0;k<n;k+=3){
   const p=ix[k]*3
   const label=Math.floor(v[p]/spacing)+Math.floor(v[p+1]/spacing)*4096
   let c=parts.get(label)
   if(!c){
     c={id:cells.length,size:0,box:new T.Box3()}
     parts.set(label,c);cells.push(c)
   }
   labels[k/3]=c.id;c.size+=3
 }
 let offset=0
 for(const c of cells){c.start=c.next=offset;offset+=c.size}
 const indices=new ix.constructor(n),point=new T.Vector3()
 for(let k=0;k<n;k+=3){
   const c=cells[labels[k/3]]
   for(let j=k;j<k+3;j++){
     indices[c.next++]=ix[j]
     c.box.expandByPoint(point.fromArray(v,3*ix[j]))
   }
 }
 const root=new T.Group(),index=new T.BufferAttribute(indices,1)
 root.name=g.name;root.matrixAutoUpdate=false;root.matrix.copy(g.matrix)
 layer.add(root)
 if(root.name.startsWith('京西'))store.outskirts.push(root)
 for(const c of cells){
   const geom=new T.BufferGeometry()
   for(const name in src.attributes)geom.setAttribute(name,src.attributes[name])
   geom.setIndex(index);geom.setDrawRange(c.start,c.size)
   geom.boundingBox=c.box;geom.boundingSphere=c.box.getBoundingSphere(new T.Sphere())
   const tile=new T.Mesh(geom,g.material)
   tile.name=g.name+' '+c.id;tile.receiveShadow=true
   tile.matrixAutoUpdate=false;tile.frustumCulled=false;root.add(tile)
   terrainCells.push({tile,box:c.box.clone().applyMatrix4(g.matrix).expandByScalar(.15)})
 }
}
export function loader(scene,tone){
 const frustum=new T.Frustum(),vp=new T.Matrix4()
 // Before each pass, including the reflected camera with its own clip plane.
 // The land receives shadows but is never itself in the shadow caster set.
 scene.onBeforeRender=(_renderer,_scene,camera)=>{
   frustum.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
   for(const cell of terrainCells)cell.tile.visible=frustum.intersectsBox(cell.box)
 }
 const flat=pigment(tone,true,false),smooth=pigment(tone,false,false),turf=pigment(tone,false,true)
 window.loadGarden=async (key,blob)=>{
  try{
   let raw
   if(Uint8Array.fromBase64)raw=Uint8Array.fromBase64(blob)
   else {const s=atob(blob);raw=new Uint8Array(s.length);for(let i=0;i<s.length;i++)raw[i]=s.charCodeAt(i)}
   const dec=new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))
   let buf=await new Response(dec).arrayBuffer()
   const n=new DataView(buf).getUint32(0,true)
   const entries=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,n)))
   let i=n+4,t=performance.now()
   const take=(type,count)=>{let a=new type(buf,i,count);i=(i+a.byteLength+3)&~3;return a}
   const layer=new T.Group();layer.name=key
   const crowns=new Map()
   for(const [name,N,indexCount,count,lo,hi,norm] of entries){
    if(['walk','beds','axis'].includes(key)||key.startsWith('walk_')){
     store.grids[name]={rows:N,cols:indexCount,data:take(Int16Array,N*indexCount),x:count,y:lo,step:hi};continue
    }
    let geom=new T.BufferGeometry()
    let v
    if(key==='land')v=take(Float32Array,N*3)
    else{
      const u=take(Uint16Array,N*3);v=new Float32Array(N*3)
      for(let h=0;h<3;h++){const s=(hi[h]-lo[h])/65535;for(let j=h;j<v.length;j+=3)v[j]=lo[h]+u[j]*s}
    }
    geom.setAttribute('position',new T.BufferAttribute(v,3))
    const pigments=take(Uint8Array,4*N)
    // The chime uses the same five bronze pigments as the Cycles casting.
    if(key==='region25')for(let j=3;j<pigments.length;j+=4)pigments[j]=14
    if(key==='region27'&&name.startsWith('铜兽首'))for(let j=3;j<pigments.length;j+=4)pigments[j]=14
    // Only the metal in each casting gets the bronze response. These
    // meshes include the stone plinth, in the same vertex colour stream.
    if(key==='gate'&&name.startsWith('烧古铜狮'))for(let j=3;j<pigments.length;j+=4)if(pigments[j]===2)pigments[j]=14
    if(key==='region27'&&name.startsWith('石衣'))for(let j=3;j<pigments.length;j+=4)if(pigments[j]===6)pigments[j]=21
    const dew=key==='region32'&&name.endsWith('叶上凝珠')
    const wash=key==='region33'&&name.endsWith('洗水与弯月面')
    if(key==='region32'&&!dew||key==='region37'&&/^(Peltate|Nelumbo)\.fan\./.test(name))for(let j=3;j<pigments.length;j+=4)pigments[j]=17
    geom.setAttribute('powder',new T.BufferAttribute(pigments,4,true))
    if(norm)geom.setAttribute('normal',new T.BufferAttribute(take(Int8Array,3*N),3,true))
    geom.setIndex(new T.BufferAttribute(take(N<=65535?Uint16Array:Uint32Array,indexCount),1))
    const matrices=take(Float32Array,count*12)
    geom.computeBoundingSphere()
    if(key==='forest'&&name.startsWith('Crown.')){
      crowns.set(name.slice(6),geom)
      continue
    }
    const original=crowns.get(name)
    const wood=original?woodland(name,original):spray(name,geom)
    const tree=!wood&&copse(name,geom)
    if(wood){
      crowns.delete(name)
      geom=wood.far
    }else if(tree)geom=tree.near
    const hunt=key==='region17'&&/逐鹿与八道角泉|水猎  铜犬/.test(name)
    if(hunt)for(let j=3;j<pigments.length;j+=4)if(pigments[j]===2)pigments[j]=14
    const turned=hunt||/双耳铜熏炉|青釉长颈瓶|白釉茶盏|素提梁壶/.test(name)
    if(turned&&!norm)geom.computeVertexNormals()
    let mat=key==='land'&&name.startsWith('三园')?turf:norm||turned?smooth:flat
    const g=count>1?new T.InstancedMesh(geom,mat,count):new T.Mesh(geom,mat)
    g.name=name;g.matrixAutoUpdate=false;plantMotion(g,key,lo,hi)
    const instances=[]
    for(let j=0;j<count;j++){
      const m=new T.Matrix4().set(...matrices.subarray(j*12,j*12+12),0,0,0,1)
      if(count===1)g.matrix.copy(m)
      else g.setMatrixAt(j,m)
      const sphere=geom.boundingSphere.clone().applyMatrix4(m)
      if(key==="region28"&&name.startsWith("机汲"))sphere.radius+=1.21
      instances.push({sphere,m,j})
    }
    g.castShadow=!['base','land'].includes(key)&&!/(莲|Pigment|Sedge|Peltate|刻字|筒瓦与板瓦|勾头|井口|退晕)/.test(name)
    if(key==='region37'&&name.startsWith('Fan.lotus.'))g.castShadow=false
    if(dew)dropWidths(geom)
    if(dew||wash){
      g.userData.clearWater=liquid(tone,dew);g.userData.distant=mat
      g.castShadow=false
    }else if(key==='region32')g.castShadow=true
    if(key==='land'&&count===1&&indexCount>300000&&!name.includes('西山')){
      districtMesh(layer,g,name.startsWith('三园')?384:1600)
      if(performance.now()-t>10){await yieldFrame();t=performance.now()}
      continue
    }
    g.receiveShadow=true;layer.add(g)
    if(key==='land'&&name.startsWith('京西'))store.outskirts.push(g)
    if(key==='boat'){store.boats.push(g);g.visible=false;g.matrixAutoUpdate=true}
    else if(key!=='land'){
      // The broad pass below keeps objects for either eye and for shadows.
      // Three may reject an individual static mesh in just one eye.
      g.frustumCulled=count===1&&key!=='region28'
      const plant=/^(Fan\.|Shore\.|Bank\.|Grove|Salix|Sedge|Phyllostachys|Peltate|Nelumbo|Woodland|修剪|花畦)/.test(name)
      const detail=/宝座|隔扇|家具|门扇|室内|楹联|陈设|榻|栏杆|朱扉|兽首|斗栱|喷泉|狮|斗拱|花罩|小木|套兽|玻璃|雕饰|灯/.test(name)
      const bound=new T.Sphere()
      const forest=key==='forest'
      let alt=null,mid=null
      if(tree||forest||wood||name.startsWith('Salix.tuft.')){
        const variant=(cg,label)=>{
          const obj=new T.InstancedMesh(cg,cg.attributes.flex?g.material:smooth,count);obj.name=name+label
          obj.visible=false;obj.matrixAutoUpdate=false;obj.frustumCulled=false
          obj.castShadow=g.castShadow;obj.receiveShadow=true;layer.add(obj)
          return obj
        }
        const cg=tree?.far||wood?.near||original||(name.startsWith('Salix.tuft.')&&willowCrown(geom,name))
        if(cg)alt=variant(cg,'.alt')
        if(wood)mid=variant(wood.mid,'.mid')
      }
      const cover=mid?geom.boundingSphere.clone().union(wood.near.boundingSphere).union(wood.mid.boundingSphere):
        tree?geom.boundingSphere.clone().union(tree.far.boundingSphere):null
      for(const inst of instances){
        if(alt){
          if(cover)inst.sphere.copy(cover).applyMatrix4(inst.m)
          else inst.sphere.radius+=forest?1.76:.52
          inst.band=(Math.imul(inst.j+271,2654435761)>>>0)/4294967296
        }
        bound.union(inst.sphere)
      }
      const front=count>1?Int32Array.from({length:count},(_,j)=>j):null
      const back=alt?new Int32Array(count).fill(-1):null
      const middle=mid?new Int32Array(count).fill(-1):null
      store.lists.push({key,g,alt,mid,name,instances,n:indexCount/3,count,plant,detail,bound,front,back,middle})
    }
    if(performance.now()-t>10){await yieldFrame();t=performance.now()}
   }
   store.layers[key]=layer;scene.add(layer)
   waits[key][0](layer);delete waits[key]
  }catch(err){console.error(err);waits[key][1](err)}
 }
}
const reflected=new T.Sphere(),lane=new T.Vector3(264,-387,2),fl=new T.Frustum(),matrix=new T.Matrix4()
// Freeze a conservative union of views for a whole take. Reflecting a sphere in z=0
// tests the same geometry for the water camera. No instance enters or leaves mid-take.
export function lockView(camera,a,b){
 const lens=camera.clone(),frusta=[],mirror=new T.Sphere()
 lens.fov+=5;lens.updateProjectionMatrix()
 for(let t of [0,.25,.5,.75,1]){
   const p=a.map((c,i)=>c+t*(b[i]-c))
   lens.position.set(...p);lens.lookAt(...p.slice(3));lens.updateMatrixWorld()
   frusta.push(new T.Frustum().setFromProjectionMatrix(matrix.multiplyMatrices(lens.projectionMatrix,lens.matrixWorldInverse)))
 }
 const mid= lens.position.fromArray(a).lerp(new T.Vector3().fromArray(b),.5)
 const padding=mid.distanceTo(new T.Vector3().fromArray(a))
 ranges(lens,1,true,{padding,test(s){mirror.copy(s);mirror.center.z*=-1;return frusta.some(f=>f.intersectsSphere(s)||f.intersectsSphere(mirror))}})
}
const mirrorView=new T.Frustum()
export function ranges(cam,q,shadow,take=null,guard=false){
 cam.updateMatrixWorld()
 fl.setFromProjectionMatrix(matrix.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
 const p=cam.position
 // Projected detail matters when the visitor takes a long-lens photograph.
 // Keep the same lens for the whole locked pass and its reflected view.
 const focal=Math.min(2.6,Math.max(.86,.41421356*Math.abs(cam.projectionMatrix.elements[5])))
 // A real-time water view may contain eaves or branches above the top
 // edge of the primary view. Cull only if they also miss the reflected view.
 const mirrors=p.z>.005&&p.z<154
 if(guard&&mirrors){
   matrix.copy(cam.projectionMatrix)
   matrix.elements[0]/=1.16;matrix.elements[5]/=1.16
   mirrorView.setFromProjectionMatrix(matrix.multiply(cam.matrixWorldInverse))
 }
 const visible=s=>{
   if(fl.intersectsSphere(s))return true
   if(!mirrors||s.center.z+s.radius<0)return false
   reflected.copy(s);reflected.center.z*=-1
   if((guard?mirrorView:fl).intersectsSphere(reflected))return true
   if(Math.abs(p.y-510)<92&&Math.abs(p.x-1708)<167){
     for(const basin of YMY.basins){
       const z=basin[0][0][2]+.005
       if(p.z<z||s.center.z+s.radius<z)continue
       reflected.center.z=2*z-s.center.z
       if(fl.intersectsSphere(reflected))return true
     }
   }
   return false
 }
 const edge=Math.min(2490-p.x,p.x+460,798-p.y,p.y+1210)
 for(const g of store.outskirts)g.visible=g.name.includes('西山')?p.z>124||edge< -840:p.z>39||edge<410
 for(let rec of store.lists){
   const {key,g,alt,mid,name,count,instances,n,plant,detail,bound}=rec
   if(alt)alt.visible=false
   if(mid)mid.visible=false
   if(key==='region34'&&p.z<44&&edge>370){g.visible=false;continue}
   if(key==='region28'&&name.includes('分水铜管')&&p.z>1.73){g.visible=false;continue}
   if(key==='region19'&&p.distanceTo(lane)>238){g.visible=false;continue}if(key==='base'){g.visible=p.z<.05;continue}
   const end=name.startsWith('Fan.tree.')?396:name.startsWith('Fan.lotus.')?248:name.startsWith('Fan.reed.')?188:
    key==='region37'&&/^(Peltate|Nelumbo)/.test(name)?108:name.startsWith('Shore.')?220:
    key==='region33'?19:key==='region32'?31:/云龙勾头|如意滴水|椽头栀花/.test(name)?16:/^Bank\.(rock|scrub)/.test(name)?170:/^Bank\.(reed|lotus)/.test(name)?100:name.startsWith("Bank.")?61:/^(修剪|花畦)/.test(name)?132:name.startsWith('Sedge')?37:name.startsWith('Phyll')?47:name.startsWith('Grove.shrub')?38:
    name.startsWith('Salix.')?126:name.startsWith('Grove')?246:key==='forest'?1000:
    key==='inside'?48:key==='life'?84:/刻字|皓月|流水是|退晕|团花|举架/.test(name)?54:355
   const limit=end*(plant?q:1)+(end>100?Math.max(0,p.z)*1.2:0)
   if(!shadow&&!visible(bound)||bound.distanceToPoint(p)>limit+(take?.padding||0)&&!(p.z>390&&(!plant||key==='forest'))){g.visible=false;continue}
   if(g.userData.clearWater){
     // Avoid a transmission pass at the other end of the garden.
     g.material=!take&&bound.distanceToPoint(p)<1.45?g.userData.clearWater:g.userData.distant
   }
   let num=0,simplified=0,medium=0,primaryChanged=false,lodChanged=false,middleChanged=false
   const isForest=key==='forest',willow=name.startsWith('Salix.tuft.'),shoot=name.startsWith('Grove.spray.')
   const radius=alt?(isForest?99:willow?23:n>18000?28:n>8500?52:84)*q*focal:0
   for(let inst of instances){
    const {sphere,m,j}=inst
    const d=sphere.center.distanceTo(p)-sphere.radius-(take?.padding||0)
    if(key==='region34'){
      const fraction=Math.min(1,Math.max(0,(p.z-62)/280)*.078+115/(30+Math.max(0,d)))
      if((Math.imul(j+1,2654435761)>>>0)/4294967296>fraction)continue
    }
    if(d>limit&&!(p.z>390&&d<11000&&(!plant||key==='forest')))continue
    if(d>92&&key==='palace'&&n>37000&&!/布瓦|筒瓦|筒板|山花|檐柱/.test(name))continue
    if(d>16&&/云龙勾头|如意滴水|椽头栀花/.test(name))continue
    if(d>142&&detail)continue
    if(!(shadow&&g.castShadow&&d<(take?74:54))&&!(take?take.test(sphere):visible(sphere)))continue
    if(alt){
      // A single stable transition for each plant, across the normal and
      // mirrored views. A locked take uses its full fixed visibility set.
      const split=(mid?(shoot?16*Math.sqrt(q):53*q)*focal:radius)*(.77+.43*inst.band)
      // Only the interactive camera has memory of the previous band. A
      // locked film take stays deterministic irrespective of preview order.
      const margin=take||!inst.lod?0:.085
      const near=d<=split*(1+(inst.lod===1?margin:-margin))
      const middle=mid&&!near&&d<(shoot?(41+19*inst.band)*Math.sqrt(q):q*(154+89*inst.band))*focal*(1+(inst.lod===3?-margin:margin))
      if(!take)inst.lod=near?1:middle?2:3
      if(middle){
        if(rec.middle[medium]!==j){
          mid.setMatrixAt(medium,m);rec.middle[medium]=j;middleChanged=true
        }
        medium++
        continue
      }
      if((isForest||mid)?near:!near){
        if(!willow&&!isForest&&d>(98+134*inst.band)*q+Math.max(0,p.z)*.71)continue
        if(rec.back[simplified]!==j){
          alt.setMatrixAt(simplified,m);rec.back[simplified]=j;lodChanged=true
        }
        simplified++
        continue
      }
    }
    if(plant&&d>16*q){
     let skip=1
     if(name.startsWith('Grove.shrub'))skip=Math.max(1,Math.ceil(d/(38*q)))
     if(name.startsWith('Sedge'))skip=3
     if(name.startsWith('Phyll'))skip=2
     if(key==='forest'&&d>252){
       const rank=inst.band??.5
       const altitude=Math.min(1,Math.max(0,(p.z-95)/113))
       const distance=Math.min(1,(d-252)/174)
       const far=Math.min(1,1680*q/d)
       if(rank>1-distance*((1-altitude)*.66+altitude*(1-far)))continue
     }
     if(name.startsWith('Bank.')&&!name.startsWith('Bank.rock')&&d>32)skip=d>74?4:2
     // Stable identity thresholds avoid replacing half a crown at every tier.
     if(skip>1){
        const rank=((Math.imul(j+271,2654435761)>>>0)/4294967296)
        const keep=name.startsWith('Grove')?Math.min(1,(n>18000?21:45)*q/Math.max(1,d)):1/skip
        if(rank>keep)continue
     }
    }
    if(count>1&&rec.front[num]!==j){
      g.setMatrixAt(num,m);rec.front[num]=j;primaryChanged=true
    }
    num++
   }
   if(alt&&simplified){
     alt.visible=true;alt.count=simplified
     if(lodChanged)commitSlots(alt,simplified)
   }
   if(mid&&medium){
     mid.visible=true;mid.count=medium
     if(middleChanged)commitSlots(mid,medium)
   }
   g.visible=num>0
   if(count>1){g.count=num;if(primaryChanged)commitSlots(g,num)}
 }
}
// A culled draw can leave a pending GPU update. Keep its widest extent.
function commitSlots(g,n){
 const attr=g.instanceMatrix
 const length=Math.max(n*16,attr.updateRanges[0]?.count||0)
 attr.clearUpdateRanges();attr.addUpdateRange(0,length);attr.needsUpdate=true
}
