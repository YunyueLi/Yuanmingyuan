// SPDX-License-Identifier: GPL-3.0-or-later
// Real-time sound layers. Only created on the first deliberate press of the audio button.
// All positions and rates are shared with the room, the mouths of the fountain and the drive.
export function acousticField(m,wet,tell){
 const beds=[new Audio('sound/lake.flac'),new Audio('sound/summer.flac')]
 for(const a of beds){a.loop=true;a.preload='none';a.volume=0}
 let ctx,master,noise,tracks,enabled=false,prevStep=0,peg=-1,last=-10,phase=0
 function node(type,params,output){
   const n=ctx['create'+type]()
   for(const k in params){
     if(typeof n[k]==='object'&&n[k]&&'value'in n[k])n[k].value=params[k]
     else n[k]=params[k]
   }
   n.connect(output);return n
 }
 function setup(){
   const C=window.AudioContext||window.webkitAudioContext
   if(!C)return
   ctx=new C()
   master=node('Gain',{gain:0},ctx.destination)
   noise=ctx.createBuffer(1,ctx.sampleRate*3,ctx.sampleRate)
   let seed=1831
   const sample=noise.getChannelData(0)
   for(let i=0;i<sample.length;i++)sample[i]=(seed=Math.imul(seed,16807)>>>0)/2147483648-1
   tracks=[[1640,510,2.4,12,.034,2780],[1771,513,2.5,18,.042,1830],[1694,510,9.1,9,.011,521], [0,0,0,0,.025,524]].map(([x,y,z,r,g,f],i)=>{
     const stereo=node('StereoPanner',{pan:0},master),gain=node('Gain',{gain:0},stereo)
     const filter=node('BiquadFilter',{type:'bandpass',frequency:f,Q:.43},gain)
     const hiss=node('BufferSource',{buffer:noise,loop:true},filter);hiss.start(0,i*.39)
     return {x,y,z,r,g,f,gain,stereo,filter}
   })
 }
 function point(x,y,z,r){
   const dx=x-m.p.x,dy=y-m.p.y,d=Math.hypot(dx,dy,z-m.p.z)
   return [1/(1+(d/r)**2),.78*(dx*Math.cos(m.fa)-dy*Math.sin(m.fa))/Math.max(1,d)]
 }
 function tap(pan,vol,wood,gear){
   const at=ctx.currentTime+.008
   const stereo=node('StereoPanner',{pan},master)
   const freq=(gear?116:wood?138:91)*(.94+.12*Math.random())
   const modes=gear?[[1,1,.19],[2.67,.53,.088],[4.76,.38,.051]]:[[1,.69,.11],[1.95,.29,.08]]
   const sources=[]
   for(const [harmonic,level,life] of modes){
     const gain=node('Gain',{gain:0},stereo)
     gain.gain.setValueAtTime(0,at);gain.gain.linearRampToValueAtTime(vol*level,at+.003)
     gain.gain.exponentialRampToValueAtTime(.000001,at+life)
     const tone=node('Oscillator',{type:'sine',frequency:freq*harmonic},gain)
     tone.start(at);tone.stop(at+life+.01);sources.push(tone)
   }
   const env=node('Gain',{gain:0},stereo)
   env.gain.setValueAtTime(0,at);env.gain.linearRampToValueAtTime(vol*1.7,at+.009)
   env.gain.exponentialRampToValueAtTime(.000001,at+.182)
   const color=node('BiquadFilter',{type:'bandpass',frequency:gear?1870:wood?724:1210,Q:.47},env)
   const scuff=node('BufferSource',{buffer:noise},color)
   scuff.onended=()=>{stereo.disconnect();for(const src of sources)src.disconnect();scuff.disconnect()}
   scuff.start(at,Math.random());scuff.stop(at+.25)
 }
 function resume(){
   if(ctx){ctx.resume().catch(()=>{});master.gain.setTargetAtTime(.77,ctx.currentTime,.12)}
   for(let a of beds)a.play().catch(()=>tell('浏览器未能播放环境声'))
 }
 function pause(){
   if(ctx)master.gain.setTargetAtTime(0,ctx.currentTime,.025)
   for(let a of beds)a.pause()
 }
 document.addEventListener('visibilitychange',()=>{if(enabled)document.hidden?pause():resume()})
 return {
   enable(on){
     enabled=on
     if(on){if(!ctx)try{setup()}catch{ctx=null};prevStep=m.step;resume()}
     else pause()
   },
   update(t,branch,night){
     if(!enabled||t-last<.048)return
     last=t
     const {x,y,z}=m.p,boat=m.mode==='boat'
     const near=boat||[[0,0],[8,0],[0,-8],[-8,0],[0,8],[21,0],[-21,0],[0,21],[0,-21]].some(([i,j])=>wet(x+i,y+j))
     const air=Math.max(.05,Math.min(1,21/Math.max(z,1)))
     const wheels=x>1694?1713.97:1674.83
     const [drive,pan]=point(wheels,510,4.3,4.2)
     for(let i=0;i<2;i++){
       const target=(i?.106*(1-.88*night):boat?.29:near?.19:.017)*air*(1.-drive*.87)
       beds[i].volume+=(target-beds[i].volume)*.117
     }
     if(!ctx)return
     const now=ctx.currentTime
     for(const [i,tr] of tracks.entries()){
       let [power,p]=point(tr.x,tr.y,tr.z,tr.r||1)
       if(i===0&&branch>=0){
         const [a,b]=YMY.jets[branch]
         ;[power,p]=point(...b,7);power*=.31
       }
       if(i===3){power=boat?Math.min(1.,m.vel.length()*.16):0;p=.23*Math.sin(.8*t)}
       tr.gain.gain.setTargetAtTime(tr.g*power*(.92+.08*Math.sin(1.8*t)),now,.14)
       tr.stereo.pan.setTargetAtTime(p,now,.095)
       tr.filter.frequency.setTargetAtTime(tr.f*(.62+.38*power),now,.09)
     }
     const tick=Math.floor(t*.24*48/(2*Math.PI))
     if(peg>=0&&peg!==tick&&drive>.024)tap(pan,.042*drive,true,true)
     peg=tick
     if(m.step<prevStep||m.mode!=='walk'||m.crossing){prevStep=m.step;phase=0}
     if(m.step-prevStep>2.43){
       const wood=(Math.abs(x)<21&&Math.abs(y)<21)||(Math.abs(x-106)<15&&Math.abs(y+50)<6)||(Math.abs(x-43)<5&&Math.abs(y+44.5)<3)
       tap(++phase%2?.13:-.13,wood?.024:.019,wood,false)
       prevStep=m.step
     }
   }
 }
}
