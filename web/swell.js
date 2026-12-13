// SPDX-License-Identifier: GPL-3.0-or-later
// First-order response of the wooden skiff to two long waves. The vertical
// slopes use bow/stern and gunwale samples. The camera remains stabilised.
import * as T from 'three'
const WAVE=[[.016,.37,.79],[.009,-1.49,.47]]
const at=(x,y,t)=>WAVE.reduce((z,[A,i,j])=>z+A*Math.sin(i*x+j*y-t*Math.sqrt(9.81*Math.hypot(i,j))),0)
const damp=(a,b,q)=>a+(b-a)*q
export function swell(){
 const track=Array.from({length:14},()=>new T.Vector4(0,0,0,0))
 const suspended=new T.Vector4(),origin=new T.Vector2()
 const last=new T.Vector2(),vel=new T.Vector2()
 let clock=-1,bearing,stamp=-1,load=0,head=0,bank=0,heave=0
 function tick(t,m,hulls,watch){
   const dt=clock<0?0:Math.min(.09,Math.max(0,t-clock));clock=t
   const sailing=m?.mode==='boat'&&!m.crossing&&!watch&&hulls.length>0
   if(!sailing){
     bearing=undefined;stamp=-1;load=heave=head=bank=0
     suspended.w=0
     for(const pt of track)pt.w=0
     for(const g of hulls){g.rotation.x=g.rotation.y=0;g.position.z=0}
     return
   }
   const {x,y}=m.p
   origin.set(x,y)
   if(bearing===undefined||origin.distanceToSquared(last)>9){
     bearing=m.berthYaw??m.fa;m.berthYaw=null;last.copy(origin);vel.setScalar(0);load=0;stamp=-1
     for(const pt of track)pt.w=0
   }
   if(dt>.001){
     const k=-Math.expm1(-8*dt)
     vel.x=damp(vel.x,(x-last.x)/dt,k)
     vel.y=damp(vel.y,(y-last.y)/dt,k)
   }
   last.copy(origin)
   const speed=vel.length(),turn=vel.x*Math.cos(bearing)-vel.y*Math.sin(bearing)
   // With no way on, let the viewer look sideways or aft independently.
   if(speed>.09){
     const a=Math.atan2(vel.x,vel.y)-bearing
     const gap=Math.atan2(Math.sin(a),Math.cos(a))
     const delta=Math.abs(gap)>2.37?gap-Math.sign(gap)*Math.PI:gap
     bearing+=T.MathUtils.clamp(delta*(-Math.expm1(-3.9*dt)),-1.69*dt,1.69*dt)
   }
   const s=Math.sin(bearing),c=Math.cos(bearing),q=-Math.expm1(-5*dt)
   const bow=at(x+1.61*s,y+1.61*c,t),stern=at(x-1.61*s,y-1.61*c,t)
   const port=at(x-.58*c,y+.58*s,t),starboard=at(x+.58*c,y-.58*s,t)
   heave=damp(heave,(bow+stern+port+starboard)*.25,q)
   head=damp(head,(bow-stern)/3.22+Math.min(.012,speed*speed*.00066),q)
   bank=damp(bank,(port-starboard)/1.16+T.MathUtils.clamp(turn*.007,-.018,.018),q)
   for(const g of hulls){g.position.z=heave;g.rotation.set(head,bank,-bearing,'ZXY')}
   // Water packets stay where they were emitted. No sliding bow wave when turning.
   load=damp(load,Math.min(1,speed*.39),q)
   if(t-stamp>.147&&load>.014){
     const pt=track.pop();pt.set(x-.89*s,y-.89*c,t,load);track.unshift(pt);stamp=t
   }
   suspended.set(x,y,t,load>.018||t-stamp<2.45&&stamp>=0?1:0)
 }
 return {tick,trail:{value:track},cradle:{value:suspended}}
}
