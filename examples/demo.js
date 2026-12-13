// Local gesture study, in metres. The display court has no survey coordinates.
import * as T from './vendor/three.module.min.js'
import {traveller} from './traveller.js'
const $=id=>document.getElementById(id)
async function start(){
 const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
 document.body.prepend(renderer.domElement)
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.toneMapping=T.ACESFilmicToneMapping
 renderer.toneMappingExposure=1.12
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(39,1,.04,95)
 cam.up.set(0,0,1)
 scene.background=new T.Color(0x505851)
 scene.fog=new T.FogExp2(0x555950,.049)
 const light=new T.HemisphereLight(0xfff6eb,0xb7ad94,1.56)
 light.position.set(0,0,1);scene.add(light)
 const sun=new T.DirectionalLight(0xffdfac,3.25)
 sun.position.set(6,-6,8);sun.castShadow=true
 sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.012
 Object.assign(sun.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:.1,far:26})
 sun.shadow.camera.updateProjectionMatrix();scene.add(sun)
 const edge=new T.DirectionalLight(0xffebc7,1.3)
 edge.position.set(-3,7,5);scene.add(edge)
 const tile=new T.BoxGeometry(.794,.794,.056)
 const ground=new T.InstancedMesh(tile,new T.MeshStandardMaterial({roughness:.82}),31*31)
 let i=0
 for(let x=-15;x<=15;x++)for(let y=-15;y<=15;y++){
   ground.setMatrixAt(i,new T.Matrix4().makeTranslation(.8*x,.8*y,-.028))
   ground.setColorAt(i++,new T.Color(0x747267).multiplyScalar(.96+.046*Math.cos(17*x-39*y+3*x*y)))
 }
 ground.receiveShadow=true;scene.add(ground)
 const box=(x,y,z,w,d,h,color)=>{
   const o=new T.Mesh(new T.BoxGeometry(w,d,h),new T.MeshStandardMaterial({color}))
   o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;scene.add(o)
 }
 box(0,0,-.15,30,30,.2,0x504d46)
 // The wall and grille give the gait a constant scale and a moving shadow.
 for(const side of [-1,1]){
   for(const across of [false,true]){
     const panel=(x,z,w,h,d,col)=>across?box(x,side*10,z,w,d,h,col):box(side*10,x,z,d,w,h,col)
     panel(0,2.5,20.5,5,.32,0x6c3e30)
     panel(0,.3,20.55,.6,.49,0x67645e)
     for(const [z,w,h] of [[4.9,.53,.24],[5.14,.75,.16],[5.31,.92,.17]])panel(0,z,20.9,h,w,0x353934)
     for(let p=-9;p<=9;p+=3){
       panel(p,2.85,2.6,2.92,.34,0x342f25)
       for(let k=-6;k<=6;k++)panel(p+k*.196,2.85,.044,2.96,.39,0x784731)
       for(let k=-3;k<=3;k++)panel(p,2.85+k*.48,2.64,.042,.4,0x804d34)
     }
   }
 }
 const actor=traveller(scene)
 actor.root.traverse(o=>{if(o.isSkinnedMesh)o.castShadow=true})
 const keys=new Set(),el=renderer.domElement
 let yaw=0,pitch=.13,r=3.54,x=0,y=0,heading=0,vx=0,vy=0,front=false
 const resize=()=>{
   renderer.setPixelRatio(Math.min(1.6,window.devicePixelRatio||1))
   renderer.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()
 }
 resize();window.addEventListener('resize',resize)
 window.addEventListener('keydown',e=>keys.add(e.code))
 window.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',()=>keys.clear())
 el.onpointerdown=e=>el.setPointerCapture(e.pointerId)
 el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId)){yaw-=e.movementX*.006;pitch=T.MathUtils.clamp(pitch+e.movementY*.005,-.11,.96)}}
 el.onwheel=e=>{e.preventDefault();r=T.MathUtils.clamp(r*Math.exp(e.deltaY*.001),1.64,5.95)}
 $('view').onclick=()=>{front=!front;yaw=heading+(front?0:Math.PI);$('view').textContent=front?'转至背面':'转至正面'}
 function reset(){
   x=y=vx=vy=0;heading=0;yaw=Math.PI;pitch=.13;r=3.54;front=false
   $('view').textContent='转至正面';keys.clear()
 }
 reset();$('home').onclick=reset
 let last=performance.now()
 $('alert').hidden=true
 renderer.setAnimationLoop(now=>{
   const t=T.MathUtils.clamp((now-last)/1000,0,.05);last=now
   const axis=(a,b)=>Number(keys.has(a))-Number(keys.has(b))
   const a=axis('KeyW','KeyS'),b=axis('KeyD','KeyA')
   const gain=(keys.has('ShiftLeft')||keys.has('ShiftRight')?3.65:1.42)/Math.max(1,Math.hypot(a,b))
   const f=1-Math.exp(-10*t)
   vx+=((-Math.sin(yaw)*a-Math.cos(yaw)*b)*gain-vx)*f
   vy+=((-Math.cos(yaw)*a+Math.sin(yaw)*b)*gain-vy)*f
   const xx=T.MathUtils.clamp(x+t*vx,-6,6),yy=T.MathUtils.clamp(y+t*vy,-6,6)
   const speed=t>0?Math.hypot(xx-x,yy-y)/t:0
   if(speed>.1){
     const turn=Math.atan2(xx-x,yy-y)-heading
     heading+=Math.atan2(Math.sin(turn),Math.cos(turn))*(1-Math.exp(-13*t))
   }
   x=xx;y=yy;actor.update(t,x,y,0,heading,speed)
   let radius=r*Math.cos(pitch)
   const dx=Math.sin(yaw),dy=Math.cos(yaw)
   for(const [value,component] of [[x,dx],[y,dy]])if(Math.abs(component)>.001)radius=Math.min(radius,(9.18-Math.sign(component)*value)/Math.abs(component))
   cam.position.set(x+dx*radius,y+dy*radius,1+r*Math.sin(pitch))
   cam.lookAt(x,y,.99)
   $('speed').textContent=speed.toFixed(1)+' m/s'
   renderer.render(scene,cam)
 })
}
start().catch(err=>{$('alert').hidden=false;$('alert').textContent='请使用支持 WebGL 2 的横屏浏览器。'+err.message})
