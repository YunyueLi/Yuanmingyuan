// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'

// Shared in the normal and reflected views. A disabled pass must restore
// authored positions exactly, including the zero-time first exposure.
const air={value:new T.Vector2()}
const moving=new WeakMap()
export function breeze(time,enabled){
 const active=enabled&&Number.isFinite(time)
 air.value.set(active?time:0,active?1:0)
}

// Two bytes per unique vertex: horizontal travel, and the lag of this shoot.
// The model's axes can be rotated and scaled independently in each instance.
// Convert a single garden-space breeze to local space before paint.js reads wp.
const displace=`
 #include <begin_vertex>
 if(gardenAir.y>.5&&flex.x>0.){
   #ifdef USE_INSTANCING
    mat3 basis=mat3(instanceMatrix);
    vec3 root=instanceMatrix[3].xyz;
   #else
    mat3 basis=mat3(modelMatrix);
    vec3 root=modelMatrix[3].xyz;
   #endif
   float t=gardenAir.x;
   float front=dot(root.xy,vec2(.839,.544));
   float wave=t*.994-front*.306;
   float phase=flex.y*2.-1.;
   float sweep=sin(wave+phase*.41);
   float trail=sin(2.37*wave+root.z*.62+phase*2.3);
   float push=(.57+.24*sweep+.14*trail+.15*sin(.34*wave+root.y*.081));
   vec3 wind=vec3(.839*push-.084*trail,.544*push+.13*trail,0.);
   vec3 scale2=vec3(dot(basis[0],basis[0]),dot(basis[1],basis[1]),dot(basis[2],basis[2]));
   transformed+=(wind*basis)*(flex.x*.206)/max(scale2,vec3(.0001));
 }`
function material(original){
 let mat=moving.get(original)
 if(mat)return mat
 mat=original.clone()
 mat.customProgramCacheKey=()=>original.customProgramCacheKey()+'|garden-wind-1'
 mat.onBeforeCompile=(shader,renderer)=>{
  original.onBeforeCompile(shader,renderer)
  shader.uniforms.gardenAir=air
  shader.vertexShader='attribute vec2 flex; uniform vec2 gardenAir;\n'+shader.vertexShader.replace('#include <begin_vertex>',displace)
 }
 moving.set(original,mat)
 return mat
}

// Components are emitted consecutively by flora.Mesh.tube and the leaf
// builders. Use triangle spans instead of assuming a fixed number of leaves.
export function components(geometry){
 const idx=geometry.index.array,N=geometry.attributes.position.count
 const far=new Uint32Array(N)
 for(let i=0;i<idx.length;i+=3){
  const a=idx[i],b=idx[i+1],c=idx[i+2],low=Math.min(a,b,c)
  far[low]=Math.max(far[low],a,b,c)
 }
 const spans=[]
 for(let first=0;first<N;){
  let last=first
  for(let j=first;j<=last;j++)last=Math.max(last,far[j])
  spans.push([first,last-first+1]);first=last+1
 }
 return spans
}

// Anchor at the *first* tube ring, not the lower bound of a hanging branch.
// Every lanceolate leaf translates with its attachment point on the twig.
function willow(geometry,shore,set){
 const pos=geometry.attributes.position,spans=components(geometry)
 const n=shore?3:4,steps=shore?5:12
 let j=0
 for(let h=0;h<spans.length;h++){
  const [first,size]=spans[h]
  if(size!==n*(steps+1))continue
  const line=[]
  for(let k=0;k<=steps;k++){
   const p=new T.Vector3()
   for(let q=0;q<n;q++){
    const i=first+k*n+q
    p.x+=pos.getX(i);p.y+=pos.getY(i);p.z+=pos.getZ(i)
   }
   line.push(p.multiplyScalar(1/n))
  }
  const lag=(++j*.618034)%1
  const travel=Math.min(.192,line[0].distanceTo(line[steps])*.071)
  const amp=k=>travel*(k/steps)**1.56
  for(let k=0;k<=steps;k++)set(first+k*n,n,amp(k),lag)
  const off=new T.Vector3(),seg=new T.Vector3()
  for(let l=h+1;l<spans.length&&spans[l][1]===4;l++){
   // Leaf vertices are in groups of four; look only at this shoot's leaves.
   const i=spans[l][0]
   let d2=Infinity,weight=0
   for(let k=1;k<=steps;k++){
    off.fromBufferAttribute(pos,i).sub(line[k-1])
    seg.subVectors(line[k],line[k-1])
    const t=Math.min(1,Math.max(0,off.dot(seg)/Math.max(1e-9,seg.lengthSq())))
    const dist=off.addScaledVector(seg,-t).lengthSq()
    if(dist<d2){d2=dist;weight=amp(k-1)*(1-t)+amp(k)*t}
   }
   set(i,4,weight,lag)
  }
 }
}

export function plantMotion(g,key,lo,hi){
 const name=g.name,life=key==='life'||key==='region37'||key==='region15'||key==='region19',shore=key==='region31'||key==='region37'||key==='region23'
 if(!(life||shore))return
 const willowTwig=life&&name.startsWith('Salix.tuft.')||shore&&name.startsWith('Shore.Salix.')
 const flower=life&&name.startsWith('Nelumbo.'),pad=life&&name.startsWith('Peltate.')
 const bamboo=life&&name.startsWith('Phyllostachys.')
 const sedge=life&&name.startsWith('Sedge.')||shore&&name.startsWith('Bank.sedge.')
 const reed=shore&&name.startsWith('Bank.reed.')
 const wildRice=key==='region37'&&name.startsWith('Fan.reed.')
 if(!(willowTwig||flower||pad||bamboo||sedge||reed||wildRice))return
 const geo=g.geometry,v=geo.attributes.position
 if(geo.attributes.flex)return
 const bytes=new Uint8Array(2*v.count)
 let max=0
 function set(first,n,w,lag){
  max=Math.max(max,w)
  const weight=Math.round(Math.min(1,w/.206)*255),phase=Math.round(lag*255)
  for(let j=first;j<first+n;j++){bytes[j*2]=weight;bytes[j*2+1]=phase}
 }
 if(willowTwig)willow(geo,shore,set)
 else if(flower||pad){
  // Wanfang stems start at the submerged root, Fan Lake stems at the
  // blade. Sample actual ring height rather than presuming an order.
  if(v.count<108||lo[2]>-.21)return
  const height=k=>.5*(v.getZ(9*k)+v.getZ(9*k+4))
  const head=Math.max(height(0),height(11))
  const w=flower ? .021 : head<.09 ? .0038 : .014
  for(let k=0;k<12;k++)set(k*9,9,w*Math.min(1,Math.max(0,(height(k)+.15)/(head+.15)))**1.7,.49)
  set(108,v.count-108,w,.49)
 }else if(wildRice){
  // Each arching leaf starts on the straight upper segment of its own
  // culm. The submerged ring pair is immobile. Only the tip flexes freely.
  const tall=v.count===14*61
  if(!tall&&v.count!==21*61)return
  for(let i=0;i<v.count;i+=61){
   const lag=(i/61*.381966)%1,w=.051*Math.max(.38,v.getZ(i+8))
   set(i+8,4,w,lag)
   for(let k=0;k<7;k++){
    const a=i+12+7*k,t=tall?.15+.107*k:.19+.037*k
    for(let j=0;j<4;j++)set(a+2*j,j===3?1:2,w*t+.019*(j/3)**2,lag)
   }
  }
 }else if(reed){
  if(v.count!==1106)return
  // Fourteen stems with six folded leaves each; the brown spikes are a
  // continuation of the stems. Keep each spike and terminal ring together.
  let i=0
  for(let j=0;j<14;j++){
   const reach=Math.max(.4,v.getZ(i+10)),w=.058*reach,lag=(.382*j)%1
   set(i,5,0,lag);set(i+5,5,w*.29,lag);set(i+10,5,w,lag);i+=15
   for(let k=0;k<6;k++){
    const t=.177+k*.123
    const start=t<.54 ? .29*t/.54 : .29+.71*(t-.54)/.46
    for(let p=0;p<=4;p++){
     set(i,p===4?1:2,w*start+.017*(p/4)**2,lag);i+=p===4?1:2
    }
   }
   if(j%3===1){set(i,28,w,lag);i+=28}
  }
 }else{
  // A stable phase for the patch keeps attached bamboo leaves and nodes
  // together. The small-angle displacement vanishes at soil and below it.
  const reach=Math.max(.1,hi[2])
  for(let i=0;i<v.count;i++){
   const h=Math.max(0,v.getZ(i))
   const phase=bamboo ? .5 : .5+.21*v.getX(i)+.17*v.getY(i)
   set(i,1,(bamboo ? .119 : .041)*(h/reach)**1.67,Math.max(0,Math.min(1,phase)))
  }
 }
 if(!max)return
 geo.setAttribute('flex',new T.BufferAttribute(bytes,2,true))
 geo.boundingSphere.radius+=max*1.52
 g.material=material(g.material)
}
