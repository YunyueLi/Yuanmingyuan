// SPDX-License-Identifier: GPL-3.0-or-later
// Bind space and geometry come directly from source/traveller.py.
import * as T from 'three'
import {joints,sizes,points,triangles} from './traveller/figure.js'
const {sin,cos,PI,acos,atan2}=Math, tau=2*PI
const clamp=(a,lo=0,hi=1)=>Math.max(lo,Math.min(a,hi))
function smooth(t){t=clamp(t);return t*t*(3-2*t)}
const bytes=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0))
function body(){
 const buf=new DataView(bytes(points).buffer), n=buf.byteLength/12
 const pos=new Float32Array(3*n),rgb=new Float32Array(3*n),skin=new Uint16Array(4*n),weight=new Float32Array(4*n)
 const lut=Float32Array.from({length:256},(_,i)=>T.ColorManagement.colorSpaceToWorking(new T.Color(i/255,0,0),T.SRGBColorSpace).r)
 for(let i=0,o=0;i<n;i++,o+=12){
  for(let k=0;k<3;k++){
   pos[i*3+k]=buf.getInt16(o+2*k,true)*.0001
   rgb[i*3+k]=lut[buf.getUint8(o+6+k)]
  }
  skin[i*4]=buf.getUint8(o+9);skin[i*4+1]=buf.getUint8(o+10)
  weight[i*4+1]=buf.getUint8(o+11)/255;weight[i*4]=1-weight[i*4+1]
 }
 const g=new T.BufferGeometry(),index=bytes(triangles).buffer
 g.setIndex(new T.BufferAttribute(n<=65535?new Uint16Array(index):new Uint32Array(index),1))
 for(const [name,v,dim] of [['position',pos,3],['color',rgb,3],['skinIndex',skin,4],['skinWeight',weight,4]])g.setAttribute(name,new T.BufferAttribute(v,dim))
 let offset=0
 sizes.forEach((size,i)=>{g.addGroup(offset,size,i);offset+=size})
 g.computeVertexNormals()
 const mats=[['靛染衣料',.84,0],['肤色',.66,0],['旧黄铜',.42,.68],['发辫',.55,0]].map(([name,roughness,metalness])=>new T.MeshStandardMaterial({name,roughness,metalness,vertexColors:true,side:T.DoubleSide}))
 const mesh=new T.SkinnedMesh(g,mats)
 mesh.name='园中值役'
 // The landscape's shadow atlas updates only periodically. Casting into it
 // would freeze silhouettes on paths. Foot occlusion updates each frame.
 mesh.receiveShadow=true
 mesh.frustumCulled=false
 const bones={},origin={},rig=[]
 for(const [label,parent,p] of joints){
  const bone=new T.Bone()
  bone.name=label
  origin[label]=new T.Vector3(...p);bone.position.copy(origin[label])
  if(parent)bone.position.sub(origin[parent])
  ;(parent?bones[parent]:mesh).add(bone)
  bones[label]=bone;rig.push(bone)
 }
 mesh.bind(new T.Skeleton(rig))
 return {mesh,bones}
}
function contact(){
 // Four concentric falloffs under each sole. Depth testing remains enabled.
 const p=[],c=[],ids=[],rings=[[0,.42],[.33,.31],[.64,.14],[1,0]],N=16
 rings.forEach(([r,a],k)=>{
  for(let i=0;i<N;i++){
   p.push(.16*r*cos(tau*i/N),.26*r*sin(tau*i/N),0);c.push(.009,.007,.006,a)
   const j=N*k+i,l=N*k+(i+1)%N
   if(k)ids.push(j-N,j,l,l,l-N,j-N)
  }
 })
 const g=new T.BufferGeometry();g.setIndex(ids)
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,4))
 const mat=new T.MeshBasicMaterial({transparent:true,vertexColors:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1})
 const m=new T.Mesh(g,mat);m.name='足下遮蔽';return m
}
export function traveller(scene){
 const root=new T.Group(),{mesh,bones:b}=body()
 root.name='随行人';root.visible=false;root.add(mesh);scene.add(root)
 const legs=['右','左'].map((name,i)=>{
  const shadow=contact()
  root.add(shadow)
  return {name,side:i?-1:1,shadow,step:0,level:0}
 })
 let phase=0,velocity=0,clock=0,turn=0
 function update(dt,x,y,z,yaw,speed,visible=true,ground=null){
  if(!visible){root.visible=false;return}
  dt=clamp(dt,0,.085)
  const distance=(x-root.position.x)**2+(y-root.position.y)**2
  const reset=!root.visible||distance>1||Math.abs(z-root.position.z)>.62
  const delta=yaw+root.rotation.z
  root.visible=true;root.position.set(x,y,z);root.rotation.z=-yaw
  turn=reset?0:turn+(clamp(atan2(sin(delta),cos(delta))/Math.max(.01,dt),-3.2,3.2)-turn)*(1-Math.exp(-9*dt))
  const target=clamp(Math.abs(speed),0,6.4)
  velocity=reset?target:velocity+(target-velocity)*(1-Math.exp(-dt*(target<.05?17:11)))
  const run=smooth((velocity-1.71)/1.98),motion=smooth(velocity/.94)
  const length=.46+.289*smooth(velocity/1.64)+.478*run+.21*smooth((velocity-3.69)/2)
  const duty=.58-.22*run
  phase=(phase+dt*velocity/(2*length))%1;clock+=dt
  const swing=cos(tau*phase),wave=sin(tau*phase)
  const breath=sin(2.35*clock)
  let support=0
  for(const leg of legs){
   const {side,shadow}=leg
   const t=(phase+(side===1?0:.5))%1,u=clamp((t-duty)/(1-duty))
   const lift=sin(PI*u)**2
   const reach=length*duty
   const footY=motion*(t<=duty?reach-2*length*t:reach*(2*smooth(u)-1)-2*length*(1-duty)*u*(1-u)*(1-2*u))
   const footX=side*.092,sy=footY+.046
   const floor=ground?ground(x+cos(yaw)*footX+sin(yaw)*sy,y-sin(yaw)*footX+cos(yaw)*sy,z):z
   const level=Math.abs(floor-z)<.325?floor-z:0
   leg.level=reset?level:leg.level+(level-leg.level)*(1-Math.exp(-24*dt))
   const toe=motion*(.126*cos(tau*t)-(.36+.4*run)*sin(PI*u)**2*(1.2-1.54*u)-.11*smooth((t-duty+.14)/.14)*(1-u))
   const rise=motion*(.098+.108*run)*lift+Math.max(.05*toe,-.117*toe,0)
   Object.assign(leg,{footY,lift,rise,toe})
   support+=(1-lift)*leg.level
   shadow.position.set(footX,sy,leg.level+.007)
   shadow.material.opacity=clamp(1-4.5*rise)
  }
  const bob=motion*(.026-.057*run)*cos(tau*(phase*2-.5+run*.25))
  let hipZ=.916+.002*breath-motion*(.062+.023*run)+bob+clamp(support*.43,-.092,.092)
  for(const leg of legs)hipZ=Math.min(hipZ,.083+leg.rise+leg.level+Math.sqrt(Math.max(0,.8417**2-leg.footY**2)))
  b.腰.position.set(motion*.018*wave,0,hipZ)
  b.腰.rotation.set(0,-.018*motion*wave,0)
  b.脊.rotation.set(-.027-.133*run-.006*breath,-.009*turn*motion,.059*wave*motion)
  b.胸.rotation.set(.018-.017*run+.004*breath,-.009*turn*motion,.064*wave*motion)
  b.颈.rotation.set(.018+.043*run,0,-.069*wave*motion)
  b.首.rotation.set(-.004+.051*run+.007*sin(2*clock),.012*wave*motion,-.045*wave*motion-.054*turn+.019*sin(1.12*clock))
  b.上辫.rotation.set(-.012-.11*motion-.14*run+.029*bob,-.079*motion*swing-.02*turn,0)
  b.下辫.rotation.set(.103*motion+.056*run*wave,-.102*motion*wave-.037*turn,0)
  b.穗.rotation.set(-.108+.05*wave*motion,.087+.039*swing*motion,.04*wave*motion)
  for(const leg of legs){
   const {side:s,name:k,footY,rise,toe,level}=leg
   const v=hipZ-.083-rise-level
   const flex=acos(clamp((v*v+footY*footY-.428**2-.414**2)/(2*.428*.414),-.97,1))
   const thigh=atan2(footY,v)+atan2(.414*sin(flex),.428+.414*cos(flex))
   if(s<0)b.穗.rotation.x=Math.min(b.穗.rotation.x,thigh-.22)
   b[k+'髋'].rotation.set(thigh,.022*motion*wave,0)
   b[k+'膝'].rotation.x=-flex
   b[k+'足'].rotation.set(flex-thigh+toe,0,-.055*s)
   const arm=s*motion*(swing-.32*wave)
   b[k+'臂'].rotation.set(-.067-.25*run-(.31+.289*run)*arm,-s*(.098+.05*run+.006*breath),0)
   b[k+'肘'].rotation.set(.122+.102*motion+.63*run-.093*arm,.018*s,s*.031)
   b[k+'手'].rotation.set(-.036-.063*arm,.03*s,.076*s)
  }
 }
 return {root,update}
}

// Keep the walking controller's eye, route coordinates and saved views intact.
// A temporary camera boom is installed only during a real-time walking frame.
export function followTraveller(scene,cam,m,ground,tell,params=new URLSearchParams(location.search)){
 let enabled=params.has('traveller')&&params.get('traveller')!=='0'
 if(enabled&&!location.hash&&m.id==='shore'&&m.mode==='fly'&&!params.has('reel')&&!params.has('photo')&&!params.has('resume')){
  m.jump('gate');m.tick(0)
 }
 const prev=new T.Vector3(),eye=new T.Vector3(),focus=new T.Vector3(),orient=new T.Quaternion()
 const ratio=a=>1-Math.exp(-a)
 let actor=null,tracking=false,mounted=false,viewYaw=0,boom=0,lastId=null,fov=0
 let fading=0,turning=false,paused=false
 window.addEventListener('keydown',e=>{
  if(e.code!=='KeyC'||e.altKey||e.ctrlKey||e.metaKey||e.repeat||e.isComposing||!m.active||m.crossing||paused||document.querySelector('dialog[open]'))return
  if(m.mode!=='walk'){tell('步行时按 C 切换视角');return}
  e.preventDefault()
  enabled=!enabled
  turning=true
  tell(enabled?'随行视角　拖动环顾':'人眼视角')
 })
 function begin(dt,allowed){
  paused=!allowed
  const permitted=allowed&&m.mode==='walk'&&!m.crossing
  if(!permitted||(!enabled&&!tracking)){
   if(actor)actor.root.visible=false
   const changed=tracking
   tracking=false;turning=false;fading=0
   return changed
  }
  const p=cam.position
  const dx=p.x-prev.x,dy=p.y-prev.y,travel=Math.hypot(dx,dy)
  const reset=!tracking||travel>1.2||lastId!==m.id||Math.abs(p.z-prev.z)>.87
  const speed=reset?0:travel/Math.max(.003,dt)
  if(reset){
   viewYaw=m.fa
   lastId=m.id
   if(!turning)fading=1
  }else if(speed>.039){
   const d=atan2(dx,dy)-viewYaw
   viewYaw+=atan2(sin(d),cos(d))*ratio((14+clamp(speed,0,5))*dt)
  }
  prev.copy(p)
  fading=clamp(fading+(enabled?1:-1)*dt/.33)
  if(fading===0){
   if(actor)actor.root.visible=false
   tracking=false;turning=false
   return true
  }
  const changing=turning
  if(fading===1)turning=false
  actor??=traveller(scene)
  const origin=p.z-1.58,floor=ground(p.x,p.y,origin)
  const z=Number.isFinite(floor)&&floor>.075&&Math.abs(floor-origin)<.36?floor:origin
  const target=smooth(fading),pitch=clamp(m.fp*.85-.144,-1.24,.49)
  const sx=sin(m.fa),sy=cos(m.fa),ahead=cos(pitch)
  const field=clamp(cam.fov,47,74)
  const span=(3.43+.25*smooth((speed-1.7)/2))*.521/Math.tan(field*PI/360)
  const side=.126
  const bx=-sx*ahead+sy*side,by=-sy*ahead-sx*side
  // Sweep a three-point cross section through the actual navigable grid.
  // Pull in immediately before a wall and ease out once the corner clears.
  let room=span,height=z
  for(let d=.1;d<span+.099;d+=.10){
   const ix=p.x+d*bx,iy=p.y+d*by
   let center=height,ok=true
   for(let k=-1;k<=1;k++){
    const h=ground(ix+sy*k*.105,iy-sx*k*.105,height)
    if(!(h>.075)||Math.abs(h-height)>.405||h>p.z-.54-d*sin(pitch)){ok=false;break}
    if(k===0)center=h
   }
   if(!ok){room=Math.max(0,d-.215);break}
   height=center
  }
  boom=reset?room:Math.min(room,boom+ratio(dt*6.6)*(room-boom))
  const distance=boom*target
  const visible=distance>(actor.root.visible?.48:.69)
  actor.update(dt,p.x,p.y,z,viewYaw,speed,visible,ground)
  const mix=smooth(distance/1.05)
  const tilt=m.fp+(pitch-m.fp)*mix
  tracking=true
  eye.copy(p);orient.copy(cam.quaternion);fov=cam.fov
  // m.p normally aliases cam.position. Keep UI, route, sound and mooring
  // queries on the actual walker while culling and optics use the lens.
  m.p=eye
  mounted=true
  cam.position.set(eye.x+distance*bx,eye.y+distance*by,eye.z-.319*mix-distance*sin(pitch))
  focus.set(sx*cos(tilt),sy*cos(tilt),sin(tilt)).add(cam.position)
  cam.lookAt(focus)
  if(field!==fov){cam.fov=fov+(field-fov)*mix;cam.updateProjectionMatrix()}
  return reset||changing||Math.abs(boom-room)>.004||!enabled
 }
 function restore(){
  if(!mounted)return
  mounted=false
  cam.position.copy(eye);cam.quaternion.copy(orient)
  if(cam.fov!==fov){cam.fov=fov;cam.updateProjectionMatrix()}
  cam.updateMatrixWorld()
  m.p=cam.position
 }
 return {begin,restore,get enabled(){return enabled}}
}
