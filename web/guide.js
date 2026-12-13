// SPDX-License-Identifier: GPL-3.0-or-later
// Walks follow measured support, in the same grid as keyboard travel. At corners
// the head turns before the feet. Each segment still passes through its gateway.
const palace=[[279,-598],[279,-455],[274.02,-455],[274.02,-447.005],[279,-447.005],
 [279,-430],[250,-428],[223,-427],[207,-418],[206,-361],[206,-339.52],[228,-341],[245,-346],[276,-346],
 [276,-333.29],[272,-332.02],[272,-326.64],[276,-326.64],[276,-255.748]]
const orchard=[[25.6,-18.9],[26.81,-18.9],[30,-19],[33,-26],[34,-34],[33,-44.5],[36,-44.5],
 [50,-44.5],[54,-44.5],[61,-65],[63,-89],[83,-90],[88,-80],[92,-79.25],[106,-79.25],[106,-43]]
const a=7.7*Math.PI/180
const moon=[[0,-55],[0,0],[0,24],[0,37],[0,46],[0,53],[0,60],[0,64],[-4,64],[-4,71.12],[0,71.12],[0,81],[0,92]]
 .map(([x,y])=>[1595.5+x*Math.cos(a)-y*Math.sin(a),-880+x*Math.sin(a)+y*Math.cos(a)])
const dike=[[495,-1079.25],[469,-1044],[462,-1033],[377,-871],[371,-858],[366,-842],[365,-822],[365,-648],[364.72,-644.7],[363.96,-642.04],[362.62,-639.85],[361.31,-638.69],[359.94,-638.12],[358.99,-638],[337.567,-638],[279,-638],[279,-598]]
const temple=[[1341.00718,-957.95790],[1335.24082,-854.81897],[1343.62772,-854.35007],[1342.57270,-835.47954],[1334.18579,-835.94844],[1333.46570,-823.06855]]
const entrance=dike.slice(1).reduce((d,p,i)=>d+Math.hypot(p[0]-dike[i][0],p[1]-dike[i][1]),0)
export const lanes={
 fan:['从斜堤入九洲',dike.slice(0,-1).concat(palace)],
 temple:['入寺至文殊亭',temple],
 gate:['循御路至九洲清晏',palace],xing:['过木桥至春雨轩',orchard],
 qGate:['过月牙河至中和堂',moon],
 heaven:['由迎薰亭至琼华楼',[[1242,506.24],[1242,608]]]
}
// Named thresholds are cumulative plan distances, measured on the same
// polyline as the feet. Gateways on a straight stretch need no steering knot.
const stages={
 fan:[[0,'前湖南岸'],[44,'斜堤'],[240,'北汊'],[292,'东路'],[entrance-98.567,'栅口'],[558,'门前广场']],
 temple:[[0,'寺前'],[27,'山门'],[62.5,'天王殿'],[79,'前庭'],[103,'正殿'],[131,'后庭']],
 gate:[[0,'御路'],[34,'大宫门'],[82,'内御河'],[98,'出入贤良门'],[143,'正大光明殿'],
       [207.03,'寿山口'],[319.4,'南大桥'],[401.66,'九洲南岸'],[416.9,'圆明园殿'],[468.6,'奉三无私']],
 xing:[[0,'东南桥'],[12,'长堤'],[40.63,'木梁桥'],[73.29,'西溪'],[117.4,'杏花村'],[146.65,'前池'],[152.9,'门殿'],[175.9,'春雨轩']],
 qGate:[[0,'宫门广场'],[55,'绮春园宫门'],[79,'月牙河'],[92,'二宫门'],[121,'迎晖殿'],[144,'后院']],
 heaven:[[0,'南码头'],[10.76,'迎薰亭'],[24,'三券石桥'],[39.26,'月台'],[49.76,'宜春殿'],[75.76,'哕鸾殿']]
}
stages.fan.push(...stages.gate.map(([d,name])=>[entrance+d,name]))
const ends={fan:'九洲清晏',temple:'文殊亭',gate:'九洲清晏',xing:'后厦',qGate:'中和堂',heaven:'琼华楼'}
// Keyed by waypoint. Closely spaced turns around a screen get one cue.
const cues={
 fan:{7:'左转入栅口',15:'右转向宫门'},temple:{1:'右绕正殿',2:'左转出后檐',3:'左转入后庭',4:'右转向文殊亭'},
 gate:{1:'左绕宝座',5:'左转出西口',8:'右转沿西岸',10:'右转向东',13:'左转入前殿',14:'左绕座屏'},
 xing:{2:'右转上长堤',5:'左转过木桥',8:'右转沿西溪',10:'左转绕库院',11:'左转向北',12:'右转临前池',14:'左转入院'},
 qGate:{7:'左绕宝座'},heaven:{}
}
for(const [j,cue] of Object.entries(cues.gate))cues.fan[dike.length-1+Number(j)]=cue
export function stationsFor(id){
 const path=lanes[id][1]
 return {marks:stages[id],end:ends[id],total:path.slice(1).reduce((d,p,i)=>d+Math.hypot(p[0]-path[i][0],p[1]-path[i][1]),0)}
}
export function passage(id,floor,start=0){
 const [label,controls]=lanes[id]
 const track=[],turns=[];let x0,y0,total=0,prev
 for(const [x,y] of controls){
   if(x0!==undefined){
     const length=Math.hypot(x-x0,y-y0),n=Math.ceil(length/.04)
     for(let i=0;i<n;i++){
       const j=i/n,X=x0+(x-x0)*j,Y=y0+(y-y0)*j
       const h=floor(X,Y,prev)
       if(!(h>.075)||prev!==undefined&&Math.abs(h-prev)>.35)throw Error(label+'，请检查落脚点 '+[X,Y,h,prev])
       track.push([X,Y,h+1.58,total+length*j]);prev=h
     }
     total+=length;turns.push(total)
   }
   x0=x;y0=y
 }
 track.push([x0,y0,prev+1.58,total])
 // Smooth the eye, never the footprint. A raised cosine about the stair
 // nosing removes a discrete vertical snap when a foot changes treads.
 const profile=track.map(([x,y,z,t],j)=>{
   let sum=0,weights=0
   for(let i=Math.max(0,j-13);i<=Math.min(track.length-1,j+13);i++){
     const r=Math.abs(track[i][3]-t)/.43
     if(r>=1)continue
     const w=1+Math.cos(r*Math.PI);sum+=track[i][2]*w;weights+=w
   }
   return z+(sum/weights-z)*Math.min(1,t/.47,(total-t)/.47)
 })
 const at=d=>{
   let l=0,h=track.length-1
   while(h-l>1){const k=(l+h)>>1;if(track[k][3]>d)h=k;else l=k}
   const u=track[l],v=track[h],t=(d-u[3])/(v[3]-u[3])
   return [u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t,profile[l]+(profile[h]-profile[l])*t]
 }
 const stations=stages[id].map(([at,name])=>({at,name}))
 stations.push({at:total,name:ends[id]})
 const junctions=[]
 turns.forEach((at,index)=>{
   const text=cues[id][index+1]
   if(text)junctions.push({at,text,side:text[0]==='左'?'left':'right'})
 })
 let distance=Math.min(total-.1,Math.max(0,start)),vel=0,paused=false,join=null
 // Locate the current feet on the existing measured path. Keep a held camera
 // and the lateral approach continuous. Do not cross walls or jump floors.
 function rejoin(point){
   let best=Infinity,d=0
   for(let k=1;k<track.length;k++){
     const [x,y,,t]=track[k-1],[a,b,,end]=track[k]
     const dx=a-x,dy=b-y
     const u=Math.min(1,Math.max(0,((point.x-x)*dx+(point.y-y)*dy)/(dx*dx+dy*dy)))
     const r=(point.x-x-u*dx)**2+(point.y-y-u*dy)**2
     if(r<best){best=r;d=t+u*(end-t)}
   }
   if(d>total-.15)return '已经到达终点'
   if(best>.92**2)return '距原路约 '+Math.ceil(Math.sqrt(best))+' 米，回到路上按 J 续行'
   const goal=at(d),eye=[point.x,point.y,point.z]
   let h=point.z-1.58
   for(let k=0;k<=24;k++){
     const t=k/24,x=eye[0]+(goal[0]-eye[0])*t,y=eye[1]+(goal[1]-eye[1])*t
     const z=floor(x,y,h)
     if(!(z>.075)||Math.abs(h-z)>.31||Math.abs(z+1.58-(eye[2]+t*(goal[2]-eye[2])))>.315)
       return '前面有阻隔，请回到原路再按 J'
     h=z
   }
   distance=d;paused=false;vel=0
   join={eye,goal,duration:.28+.82*Math.sqrt(best),elapsed:0}
   return ''
 }
 function sample(dt,pace){
   if(paused)dt=0
   if(join){
     join.elapsed+=dt
     const t=Math.min(1,join.elapsed/join.duration),w=t*t*(3-2*t)
     const p=join.eye.map((v,i)=>v+(join.goal[i]-v)*w),aim=at(Math.min(total,distance+2.1))
     if(t===1)join=null
     return {p,yaw:Math.atan2(aim[0]-p[0],aim[1]-p[1]),pitch:.055,end:false}
   }
   let gap=total-distance
   for(const turn of turns)gap=Math.min(gap,Math.abs(turn-distance))
   let rate=(1.18+.95*Math.min(gap*.39,1))*pace
   const slope=Math.abs(at(Math.min(total,distance+.7))[2]-at(distance)[2])
   rate=Math.min(rate,Math.max(1.09,2.15-3.8*slope)*pace,Math.sqrt(2.5*(total-distance)))
   vel+=(rate-vel)*(1-Math.exp(-5*dt))
   distance=Math.min(total,distance+vel*dt)
   const p=at(distance),near=at(distance+.95),far=at(distance+3.42)
   const yaw=Math.atan2(.72*(near[0]-p[0])+.28*(far[0]-p[0]),.72*(near[1]-p[1])+.28*(far[1]-p[1]))
   const pitch=Math.atan2(.23+.48*(far[2]-p[2]),3.42)
   return {p,yaw,pitch,end:distance>=total}
 }
 const u=at(distance),v=at(Math.min(total,distance+2));v[2]+=.14
 return {id,label,view:[...u,...v,55],sample,rejoin,total,stations,junctions,
  get distance(){return distance},
  get paused(){return paused},
  set paused(on){paused=!!on}
 }
}
