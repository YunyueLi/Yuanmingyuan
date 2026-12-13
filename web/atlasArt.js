// SPDX-License-Identifier: GPL-3.0-or-later
// A metre-based atlas. Water margins are traced from signed bed heights; elevations
// and botanical washes are not photographs or external map tiles. y here points down.
const pi=Math.PI,tau=2*pi,{sin,cos,min,max,hypot}=Math
function sheet(w,h){
 const c=document.createElement('canvas')
 c.width=w;c.height=h;return c
}
function random(seed){
 return ()=>{seed=seed*16807%2147483647;return seed/2147483647}
}
function trace(g,x0,y0,step,f,water){
 // Marching squares. Each edge belongs to exactly two neighbouring cells.
 const {w,h,z}=g,ends=new Map(),loops=[]
 const at=i=>water?z[i]<f:z[i]>f
 function join(i,j){
  let a=ends.get(i),b=ends.get(j)
  if(!a&&!b){const t=[i,j];ends.set(i,t);ends.set(j,t);return}
  if(a&&a===b){ends.delete(i);ends.delete(j);loops.push(a);return}
  if(a&&b){
   ends.delete(i);ends.delete(j)
   if(a[0]===i)a.reverse()
   if(b[0]!==j)b.reverse()
   if(a.length>=b.length){for(const k of b)a.push(k);ends.set(a.at(-1),a)}
   else{for(let k=a.length-1;k>=0;k--)b.unshift(a[k]);ends.set(b[0],b)}
   return
  }
  const t=a||b,u=a?i:j,v=a?j:i
  ends.delete(u)
  if(t[0]===u)t.unshift(v);else t.push(v)
  ends.set(v,t)
 }
 for(let y=0;y<h-1;y++){
  for(let x=0,i=y*w;x<w-1;x++,i++){
   let a=at(i),b=at(i+1),c=at(i+w+1),d=at(i+w)
   if(a===b&&b===c&&c===d)continue
   const t=i*2,r=t+3,l=t+1,u=t+w*2
   if(a!==b&&b!==c&&c!==d){
    if(((z[i]+z[i+1]+z[i+w]+z[i+w+1] <4*f)===water)===a){join(t,r);join(u,l)}
    else{join(t,l);join(u,r)}
   }else if(a!==b)join(t,b!==c?r:c!==d?u:l)
   else if(b!==c)join(r,c!==d?u:l)
   else join(u,l)
  }
 }
 const result=[]
 for(const t of loops){
  if(t.length<6)continue
  let X=1e5,Y=1e5,U=-1e5,V=-1e5
  const points=t.map(e=>{
   const i=e>>1,j=i+(e%2?w:1),r=(f-z[i])/(z[j]-z[i])
   const x=x0+step*(i%w+(e%2?0:r)),y=y0+step*(Math.floor(i/w)+(e%2?r:0))
   X=min(X,x);Y=min(Y,y);U=max(U,x);V=max(V,y)
   return [x,y]
  })
  const pts=points.map(([x,y],i)=>{
   const a=points.at(i-1),b=points[(i+1)%points.length]
   return [(a[0]+x*2+b[0])*.25,(a[1]+y*2+b[1])*.25]
  })
  let p=new Path2D(),a=pts[0],prev=pts.at(-1)
  p.moveTo((a[0]+prev[0])/2,(a[1]+prev[1])/2)
  for(let i=0;i<pts.length;i++){
   const [x,y]=pts[i],b=pts[(i+1)%pts.length]
   p.quadraticCurveTo(x,y,(x+b[0])/2,(y+b[1])/2)
  }
  p.closePath();result.push({X,Y,U,V,p})
 }
 return b=>{
  const all=new Path2D()
  for(const q of result)if(b(q.X,q.Y,q.U,q.V))all.addPath(q.p)
  return all
 }
}

function contourData(source,near){
 const w=source.cols,h=source.rows,z=new Float32Array(w*h)
 const step=near?.25:2,offset=near?[-124,-76]:[-500,-820],x0=offset[0],y0=offset[1]
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  z[j*w+i]=source.data[(near?h-1-j:j)*w+i]*(near?.001:.01)
 }
 // The extra edge at the limits of the local sheet closes off-screen paths.
 for(let j=0;j<h;j++)for(let i=0;i<w;i++)if(!i||i===w-1||!j||j===h-1)z[j*w+i]=.88
 const field={z,w,h},coast=trace(field,x0,y0,step,-.002,true)
 const ink=sheet(w,h),pen=ink.getContext('2d'),wash=pen.createImageData(w,h),rgb=wash.data
 const norm=near?.25:2,rr=random(1848),noise=new Float32Array(128*128)
 for(let i=0;i<noise.length;i++)noise[i]=rr()-.5
 const noiseAt=(x,y)=>{
  const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=(i&127),b=((i+1)&127),l=(j&127)*128,m=((j+1)&127)*128
  return (noise[l+a]*(1-u)+noise[l+b]*u)*(1-v)+(noise[m+a]*(1-u)+noise[m+b]*u)*v
 }
 const hatch=[new Path2D(),new Path2D()]
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const k=j*w+i,v=z[k],x=x0+i*step,y=y0+j*step
  const a=(z[k-2]-z[k+2])/(norm*4)||0,b=(z[k-w*2]-z[k+w*2])/(norm*4)||0
  const cloud=noiseAt(x*.021,y*.021)*11+noiseAt(x*.08,y*.08)*4
  const relief=min(1,max(0,(v-1.12+cloud*.021)*.308))
  const bank=max(0,1-Math.abs(v-.19)*1.34),grain=(rr()-.5)*5+cloud
  const sun=min(21,max(-27,(a+b)*82))*(.33+.67*relief)
  const r=grain+sun
  rgb[k*4]=230+r-relief*140-bank*33
  rgb[k*4+1]=213+r-relief*68-bank*32
  rgb[k*4+2]=173+r-relief*49-bank*23
  rgb[k*4+3]=255
  if(v<0){
   const m=142+r*2+max(-4,v)*20+noiseAt(x*.014,y*.014)*24
   rgb[k*4]=m;rgb[k*4+1]=m+7;rgb[k*4+2]=m+3
  }
  if(!near&&v>1.75&&rr()<.23){
   const d=hypot(a,b)
   if(d<.034)continue
   const path=hatch[a+b>.03?0:1],u=(a/d)*4.2,t=(b/d)*4.2
   path.moveTo(x,y);path.quadraticCurveTo(x+u+t*.36,y+t-u*.36,x+1.8*u,y+1.8*t)
  }
 }
 pen.putImageData(wash,0,0)
 const strata=[2.32,3.84,5.52].map(l=>trace(field,x0,y0,step,l,false))
 return {ink,x0,y0,step,w,h,coast,strata,hatch,
   height(x,y){return z[Math.round((x-x0)/step)+Math.round((y-y0)/step)*w]||0}}
}
function grove(kind,seed){
 const art=sheet(106,132),c=art.getContext('2d'),rnd=random(seed)
 c.translate(52,124);c.scale(1,.98)
 const pine=kind===1,willow=kind===0,cypress=kind===3,green=kind===4?'#b47c47':willow?'#758d55':pine?'#37685a':cypress?'#365b4a':'#4c775b'
 c.strokeStyle='#583e28';c.lineCap='round';c.lineJoin='round';c.lineWidth=3
 const line=(a,b,x,y,u,v,w=3)=>{
  c.lineWidth=w;c.beginPath();c.moveTo(a,b);c.quadraticCurveTo(x,y,u,v);c.stroke()
 }
 line(1,0,-7,-36,3,-93,4.4)
 line(-2,-9,-3,0,-12,2,3);line(-2,-5,5,2,9,2,2.2)
 const cloud=(x,y,w,h)=>{
  c.beginPath()
  c.moveTo(x-w,y)
  for(let j=0;j<11;j++){
   const a=pi+j*tau/11,t=a+tau/11,k=1+rnd()*.5
   c.quadraticCurveTo(x+w*cos(a+.29)*k,y+h*sin(a+.29)*k,x+w*cos(t),y+h*sin(t))
  }
  c.closePath();c.fillStyle=green;c.fill();c.strokeStyle='#2a493b';c.lineWidth=1.71;c.stroke()
  c.strokeStyle='#e4cd848f'
  for(let j=0;j<7;j++){
   const u=x+(rnd()-.5)*w*1.53,t=y-h*(.31+.51*rnd())
   line(u-3,t+2,u,t-1,u+3,t,1.44)
  }
  c.strokeStyle='#1c40368f'
  for(let j=0;j<6;j++){
   const u=x+(rnd()-.5)*w*1.41,t=y+h*(.26+.45*rnd())
   line(u-4,t-1,u,t+3,u+4,t,1.87)
  }
 }
 const N=cypress?9:7
 for(let j=0;j<N;j++){
  const f=j/(N-1),x=(j%2?-1:1)*(1-f)*((cypress?10:18)+rnd()*10)
  const y=-37-62*f-rnd()*7
  c.strokeStyle='#5b482d';line(-3,y+18,x*.73,y+19,x,y,3.2)
  cloud(x,y,(13+rnd()*6)*(cypress?.63:1.15),pine?8:13)
  if(willow){
   c.strokeStyle='#395538ab'
   for(let k=0;k<7;k++){
    const xx=x+(k-3)*3.7
    line(xx,y+7,xx+x*.31,y+22,xx+x*.16,y+23+rnd()*19,1.5)
   }
  }
 }
 return art
}
function vegetation(store){
 const rnd=random(1260),trees=[],brushes=Array.from({length:15},(_,j)=>grove(j%5,1421+j*941))
 for(const {key,name,instances} of store.lists){
  const forest=key==='forest',willow=name.startsWith('Salix.skeleton'),near=/^(Woodland\.bank|Grove\.(pine|locust|cypress|tree)|海岳  湖石间白皮松)/.test(name)
  if(!forest&&!willow&&!near&&!/^修剪  (柱柏|层伞塔树|三叠修剪)/.test(name))continue
  const kind=forest?+name.split('.')[1]:willow?0:/pine|松/.test(name)?1:/柏|修剪/.test(name)?3:2
  for(const {sphere:S,m} of instances){
   const x=forest?S.center.x:m.elements[12],y=-(forest?S.center.y:m.elements[13])
   if(!Number.isFinite(x+y))continue
   const d=forest?min(15,max(8,S.radius*.78)):min(8,max(2,S.radius*.80))
   const height=d*(.82+rnd()*.48)
   trees.push({x,y,h:height,k:kind+5*Math.floor(rnd()*3)})
   if(forest&&rnd()>.34)trees.push({x:x+(rnd()-.5)*d*1.6,y:y+d*.18,h:.61*d,k:kind+5*Math.floor(rnd()*3)})
  }
 }
 trees.sort((a,b)=>a.y-b.y)
 return (c,b,near)=>{
  c.save();c.globalAlpha=.84
  for(const {x,y,h,k} of trees){
   if(!b(x-h,y-h,x+h,y+.3*h))continue
   if(near&&near.height(x,y)<.1)continue
   c.drawImage(brushes[k%15]||brushes[2],x-h*.375,y-.94*h,h*.77,h)
  }
  c.restore()
 }
}

function shores(c,g,b,zoom){
 const {ink,x0,y0,w,h,step,coast,strata,hatch}=g
 c.drawImage(ink,x0-step/2,y0-step/2,w*step,h*step)
 c.lineCap='round';c.lineJoin='round'
 const size=max(.075,min(1.57,1.15/zoom))
 for(let j=0;j<strata.length;j++){
  const rock=strata[j](b)
  c.fillStyle=['#68947d59','#2d70586e','#13665e67'][j];c.fill(rock,'evenodd')
  c.strokeStyle='#395c4e8c';c.lineWidth=size*.6;c.stroke(rock)
  c.save();c.translate(-.66,-.82);c.strokeStyle='#f9e7afa1';c.lineWidth=size*.45;c.stroke(rock);c.restore()
 }
 if(zoom<3.4){
  c.lineWidth=size*.46;c.strokeStyle='#e6dbac90';c.stroke(hatch[0]);c.strokeStyle='#19382c70';c.stroke(hatch[1])
 }
 const path=coast(b)
 const line=(color,n)=>{c.strokeStyle=color;c.lineWidth=n;c.stroke(path)}
 line('#8d784d46',size*6+.73);line('#6e5939',size*2.3+.33);line('#f4e1aa',size*1.27+.18)
 c.save();c.clip(path,'evenodd')
 const water=c.createLinearGradient(0,-700,0,1020)
 water.addColorStop(0,'#307375');water.addColorStop(.57,'#3c8285');water.addColorStop(1,'#366965')
 c.fillStyle=water;c.fill(path,'evenodd')
 c.globalCompositeOperation='soft-light';c.globalAlpha=.46
 c.drawImage(ink,x0-step/2,y0-step/2,w*step,h*step)
 c.globalCompositeOperation='source-over';c.globalAlpha=1
 line('#92b39859',size*15+2.3)
 line('#d7d8a477',size*7+.91)
 line('#ebe0b6c4',size*2.3+.42)
 line('#2f5346cc',size*.74+.056)
 c.restore()
}
function currents(c,g,bounds,zoom){
 let [x1,y1,x2,y2]=bounds
 // Fine horizontal ripples clump in differently sized schools. No tiled screen.
 for(const pitch of [42,11,3]){
  if(pitch*zoom<10||pitch*zoom>330)continue
  const dark=new Path2D(),light=new Path2D()
  for(let j=Math.floor(y1/pitch);j<y2/pitch;j++)for(let i=Math.floor(x1/pitch);i<x2/pitch;i++){
   const r=random((i+1061)*353+(j+1531)*25921)
   const x=(i+r())*pitch,y=(j+r())*pitch
   if(g.height(x,y)>-.24)continue
   const count=2+Math.floor(r()*3)
   for(let k=0;k<count;k++){
    let u=x+(r()-.5)*pitch*.52,v=y+k*pitch*.092,len=pitch*(.119+.385*r())
    if(g.height(u-len*.5,v)>-.15||g.height(u+len*.5,v)>-.15)continue
    const p=r()>.27?light:dark
    p.moveTo(u-len*.5,v);p.bezierCurveTo(u-len*.236,v+len*.086,u+.192*len,v-len*.088,u+len*.5,v)
   }
  }
  c.lineWidth=min(pitch*.025,.91/zoom);c.strokeStyle='#fff2bb69';c.stroke(light);c.strokeStyle='#052f3d69';c.stroke(dark)
 }
}

function buildings(c,b,s){
 const u=max(.035,min(.32,.37/s)),fine=s>1.44
 const gold='#d69739',green='#38736a',brown='#79432f',ink='#493625',ivory='#fff3cd'
 function path(list,width,tint,outline=null){
  c.beginPath();for(let [x,y] of list)c.lineTo(x,-y)
  c.strokeStyle=tint;c.lineWidth=width;c.stroke()
  if(outline){c.lineWidth=width*.73;c.strokeStyle=outline;c.stroke()}
 }
 function slab(x,y,w,d,fill='#ebd6aa',rim='#86673e'){
  c.fillStyle=fill;c.fillRect(x-w/2,-y-d/2,w,d)
  c.strokeStyle=rim;c.lineWidth=u;c.strokeRect(x-w/2,-y-d/2,w,d)
 }
 function ring(x,y,r,col,edge='#8f704e',v=.19){
  c.beginPath();c.arc(x,-y,r,0,tau);c.fillStyle=col;c.fill();c.strokeStyle=edge;c.lineWidth=max(v,u);c.stroke()
 }
 function rail(x,y,w,d){
  slab(x,y,w,d,'#ecdbb6')
  const horiz=w>d,r=min(w,d)
  for(let k of [-1,1]){
   const a=horiz?0:w*.41*k,j=horiz?d*.41*k:0
   path([[x+a-(horiz?w/2:0),y+j-(horiz?0:d/2)],[x+a+(horiz?w/2:0),y+j+(horiz?0:d/2)]],max(u,r*.082),brown)
  }
 }
 function house(x,y,w,d,pal=green,n=1){
  c.save();c.translate(x,-y)
  if(w<d){c.rotate(pi/2);[w,d]=[d,w]}
  const width=w/2,depth=d/2,edge=depth*.75,e=max(.03,min(.19,.52/s))
  c.fillStyle='#57371f69';c.fillRect(-width+.63,-depth+.67,w,d+.217)
  for(let j=0;j<n;j++){
   let a=width*(1-j*.173),h=depth*(1-j*.162),ds=.39*h
   c.translate(0,j?-h*.307:0)
   c.fillStyle='#a55333';c.fillRect(-a*.87,h*.13,a*1.74,h*.88)
   if(fine){
    for(let i=0;i<max(2,w/3);i++){
     let r=Math.ceil(max(2,w/3))
     slab(a*1.64*((i+.5)/r-.5),-h*.79,a*1.31/r,h*.27,'#e5bb75',brown)
    }
   }
   c.beginPath()
   c.moveTo(-a,-h);c.quadraticCurveTo(0,-h*.65,a,-h)
   c.lineTo(a*.94,-.023*h);c.lineTo(a,h*.413);c.quadraticCurveTo(0,h*.93,-a,h*.413);c.lineTo(-a*.94,-.023*h);c.closePath()
   c.fillStyle=pal;c.fill()
   c.strokeStyle='#493124';c.lineWidth=e*1.82;c.stroke()
   const apex=max(.1,a-edge)
   c.beginPath();c.moveTo(-a,-h);c.quadraticCurveTo(0,-h*.65,a,-h);c.lineTo(apex,-ds);c.lineTo(-apex,-ds);c.closePath()
   c.fillStyle='#ffebad58';c.fill()
   c.beginPath();c.moveTo(-a,-h);c.lineTo(-apex,-ds);c.lineTo(-a,h*.413);c.closePath();c.fillStyle='#181f2692';c.fill()
   if(fine){
    c.strokeStyle='#fff5ca67';c.lineWidth=e*.53;c.beginPath()
    for(let i=1,r=Math.ceil(w/.56);i<r;i++){
     const t=2*i/r-1
     c.moveTo(t*apex,-ds);c.lineTo(t*a,-h*(.825+.175*t*t))
    }
    c.stroke()
    c.strokeStyle='#ffe9a97d';c.lineWidth=e*.59;c.beginPath()
    const r=Math.ceil(w/.56)
    for(let i=1;i<r;i++){
     const t=2*i/r-1
     c.moveTo(t*apex,-ds);c.lineTo(t*a,h*(.671-.258*t*t))
    }
    c.stroke()
   }
   for(const k of [-1,1])path([[a*k,h],[apex*k,ds],[a*k,-h*.413]],e*1.26,'#f3d8a1')
   path([[-apex-.166,ds+.314],[-apex,ds],[apex,ds],[apex+.166,ds+.314]],e*2.76,ink,ivory)
   c.beginPath();c.moveTo(-a,h*.425);c.quadraticCurveTo(0,h*.92,a,h*.425)
   c.strokeStyle='#fce196';c.lineWidth=e*1.83;c.stroke()
  }
  c.restore()
 }
 function stairs(x,y,w,d){slab(x,y,w,d,'#ffeaca');if(fine)for(let j=-2;j<=2;j++)path([[x-w*.49,y+j*d*.173],[x+w*.49,y+j*d*.173]],.083,'#907951')}
 function tree(x,y,h=2){
  ring(x,y,h,'#527658','#43572b');ring(x-.17*h,y+.24*h,.73*h,'#809458','#446333')
  if(fine)ring(x+.22*h,y+.31*h,.33*h,'#aac174','#a0ac64',.025)
 }
 function zone(x,y,rx,ry,paint){
  if(!b(x-rx,-y-ry,x+rx,-y+ry))return
  c.save();c.translate(x,-y);c.lineCap='round';c.lineJoin='round';paint();c.restore()
 }
 if(b(68,535,790,1199)){
  c.save();c.lineJoin='round'
  for(const route of [[[495,-1079.25],[469,-1044],[462,-1033],[377,-871],[371,-858],[366,-842],[365,-822],[365,-648],[364.72,-644.7],[363.96,-642.04],[362.62,-639.85],[361.31,-638.69],[359.94,-638.12],[358.99,-638]],[[141,-1079.25],[141,-1049],[140,-1006],[141,-945],[143,-908],[145,-893],[149,-877],[157,-860],[169,-847],[181,-834],[188,-821],[191,-803],[192,-659],[192.2,-650],[192.7,-645],[193.8,-642],[195.51,-639.61],[197.45,-638.34],[199.01,-638]],[[-93,-1027],[-57,-1035],[-34,-1042],[-8,-1053],[19,-1069],[45,-1078],[73,-1082],[129,-1082],[158,-1082],[479,-1082],[515,-1082],[537,-1083.7],[559,-1088],[580,-1095],[651,-1126],[713,-1153],[737,-1165],[753,-1177],[766,-1197],[770,-1215]]])path(route,5.5,'#96623c','#f4e3ba')
  for(let i=0;i<14;i++){
   const y=-1029+i*11.4,x=462-(y+1033)*85/162
   tree(x-6.8,y,2.5+.42*sin(i*3));tree(x+7.5,y+3,2.4+.58*cos(i*2))
  }
  slab(161.8,-904.5,2.1,3.9);rail(208,-868,9.3,4.6)
  c.restore()
 }
 zone(1339.5,-931,73,165,()=>{
  c.rotate(-3.2*pi/180)
  slab(0,75,77.5,151,'#d9c297',brown)
  slab(0,75,56,151,'#dbc897',brown)
  path([[0,-30.8],[0,144]],4.2,brown,'#ffe6b8')
  for(const t of [-1,1]){
   for(const [x,y,w,h] of [[22,11,7,6],[22,54,7,19],[22,107,7,17],[34,56,7,35],[34,105,7,32]])house(t*x,y,w,h,'#616460')
   for(const y of [15,19,25,48,68,97,125])tree(t*(13+2*sin(y)),y,2.1)
  }
  house(0,0,14.4,6.2,'#65655a')
  house(0,35.5,21,11,'#585c5b')
  stairs(0,70,12,4);slab(0,80.5,34,18)
  house(0,80.5,31,14,gold)
  for(const r of [10.4,8.8,6.7,4.8]){
    c.beginPath()
    for(let j=0;j<8;j++){let a=(j+.5)*pi*.25;c.lineTo(r*cos(a),-112+r*sin(a))}
    c.closePath();c.fillStyle=r===10.4?'#f0d599':r===6.7?'#254f51':'#376966';c.fill()
    c.strokeStyle=r===10.4?brown:'#f3bd6e';c.lineWidth=max(u,.3);c.stroke()
  }
  ring(0,112,1,gold);house(0,136,24,14,'#676459',2)
 })
 if(b(1320,924,1610,976))path([[1341.2193,-961.752],[1388.146,-959.128],[1561.516,-942.113],[1603.137,-936.486]],4.8,'#926538','#fde5b5')
 zone(0,0,55,31,()=>{
  for(let i=0;i<4;i++){
   slab(0,10,8.41,22);slab(-8.96,17.92,26.44,8.4)
   c.rotate(pi/2)
  }
  rail(25.19,17.92,7.50,2.56);rail(-17.92,24.17,2.19,5.29);rail(23.48,-18.91,4.17,1.97)
  stairs(8.96,-23.36,3.3,2.69)
  for(const a of [-1,1]){
   house(0,a*8.854,7.806,13.18,'#53676a')
   house(a*8.854,0,13.18,7.806,'#53676a')
  }
  for(const a of [-1,1]){
   house(-a*8.96,a*17.92,25.68,7.76,'#455b61')
   house(a*17.92,a*8.96,7.76,25.68,'#455b61')
  }
  house(0,0,8,8,'#41585f')
  slab(39.25,22.425,12.5,13.85,'#eddfbd')
  house(40.55,24.5,9.9,6.4,'#677474');house(34.3,18.4,2.6,5.8);house(44.15,16.9,2.7,2.8)
  tree(38.56,19.76,1.19);tree(42.55,18.42,.725)
  if(fine)for(let i=0;i<46;i++){
   const x=11.42+.181*i+.41*sin(i*2),y=-23.36-.67*sin(.7*i)-.074*i
   ring(x,y,.306+.116*cos(i),'#729a60','#294939',.058)
   if(i%7===0)ring(x,y,.161,'#f9d6b2','#b4814b',.061)
  }
 })
 zone(279,-500,92,259,()=>{
  slab(0,-9,84,144);slab(0,-88,55,42)
  path([[0,-229],[0,65]],8.14,'#997d53','#f5e2b7')
  path([[-59,-85],[59,-85]],6.95,'#997d53','#eed9ae')
  for(let k of [-1,1]){
   path([[k*10,-64],[k*16,-64],[k*27,-74],[k*37,-74],[k*37,-8],[k*39,57]],2.2,brown,'#b6623d')
   house(k*20.3,-86.8,8,19,'#485e5c');house(k*26.9,-36.6,8,18,'#526966')
   house(k*20.77,0,20,7,'#607472');house(k*30,26.4,10,24,'#516766')
   for(let j=0;j<6;j++)tree(k*34.2,-54+7*j,1.8)
  }
  c.strokeStyle='#367776';c.lineWidth=4.8;c.beginPath();c.moveTo(-32,12);c.quadraticCurveTo(0,20,32,12);c.stroke()
  for(let x of [-6.31,0,6.58])rail(x,-15.88,x===0?4.95:2.55,6.99)
  for(const j of [-64,0]){stairs(0,j-7.47,13,3.44);house(0,j,22,11,'#3c5655')}
  slab(0,38,44,29);stairs(0,22.38,18,5)
  house(0,48,39,16,'#4d6262')
 })
 zone(276,-298,86,86,()=>{
  rail(-70,-53,5.57,23.44)
  path([[-70,-40],[-47,-44],[-31,-47],[0,-48],[0,57]],6.7,'#907e59','#f2e0ad')
  slab(0,8,42,91,'#dec497')
  for(let k of [-1,1]){
   house(k*19.7,-16.6,5.45,34);house(k*19.7,28.,5.31,27.5)
   for(let i=0;i<5;i++)tree(k*14.2,-20+9*i)
  }
  for(let y of [-33,12,42]){stairs(0,y-8,8,3);house(0,y,24,14,'#5c746c')}
 })
 zone(1009,158,68,56,()=>{
  slab(0,0,41,42)
  path([[10,-17.6],[35,-17.6],[35,-12.7],[40,-12.7],[43,-10],[53.3,-10],[53.3,-5]],4.36,'#997a51',ivory)
  path([[-19,16],[-31,16],[-39,27],[-46,27],[-46,37]],3.9,'#997a51',ivory)
  house(0,6,36,21,gold,2)
  for(let j of [-1,1]){house(j*18,-7,6,28);house(j*16,-22,9,6)}
  stairs(0,-28,5,5);house(0,-25,14,5);house(53,-6,11,11,gold,2);house(-44,29,13,10)
 })
 zone(1528,202,57,57,()=>{
  ring(0,0,39,'#e9d9ad','#705943',.63)
  ring(0,0,38.52,'#e1cc9d','#fdf2d3',.717)
  for(let j=0;j<4;j++){
   slab(0,-42.57,19.65,11.4);stairs(0,-50.11,6.36,3.783)
   c.rotate(pi/2)
  }
  ring(0,0,31.3,'#e9d6a8','#806040',.62);ring(0,0,30.77,'#e9d6a8','#fff8e4',.61)
  for(let j=0;j<4;j++){
   stairs(0,-33.24,4.77,4.16)
   for(let k=0;k<6;k++){
    const u=k*.085+.564
    tree(23.7*cos(u),23.7*sin(u),2.19+.32*sin(k))
   }

   stairs(0,-8.885,3.23,1.11)
   c.rotate(pi/2)
  }
  for(const a of [-1,1]){
   house(a*22.567,0,10.32,15.9,gold,2)
   if(a>0)house(0,26.405,10.561,6.012,green)
   house(0,a*20.104,20.24,11.16,gold,2)
   if(a<0)house(0,-26.405,10.561,6.012,green)
  }
  slab(0,0,16.75,16.75);house(0,0,18.99,18.99,green,2);house(0,2.76,9.11,8.84,gold)
 })
 zone(1242,556,80,68,()=>{
  slab(0,25,82,74);slab(0,0,88,23.2)
  rail(0,-27,5,45);rail(-56.6,4.7,25.62,4.37)
  for(let j of [-1,1]){
   rail(j*38,-14,6.21,17);house(j*38,-21,13,13,'#727059',2);house(j*32,0,18,12,green)
   for(let y of [26,53])house(j*31,y,10,21,green)
  }
  house(0,-39,14,12,gold,2)
  for(let y of [0,26,53]){stairs(0,y-8.3,6.78,3.415);house(0,y,25,14,y===26?'#795161':gold,2)}
 })
 zone(1661,510,70,38,()=>{
  slab(0,0,123,64)
  for(let k of [-1,1]){
   for(let x=-43;x<58;x+=7.73)tree(x,k*26.25,1.81)
   path([[-18.68,k*14.02],[-13.13,k*12.6],[-9.15,k*9.7],[-7.862,k*4.31]],3.71,brown,ivory)
   for(let j of [17.05,49.76,33.4])ring(j,k*16.6,2.612,'#578983')
  }
  house(0,0,12,41,'#7c8a78',2);house(33.4,0,48,11,'#a48d69')
  slab(33.4,0,26,6,'#408386')
  for(let x of [13.83,52.97])house(x,0,11,16,green)
  ring(-16,0,6.55,'#3e8381',ivory,.77);ring(-16,0,1.45,'#be7336',ivory)
 })
 zone(1771,517,36,55,()=>{
  slab(0,8,62,88);slab(0,27,38,37)
  house(0,38,25,14,green,2)
  for(let k of [-1,1]){
   stairs(21*k,13.15,4.94,9.44)
   ring(15.8*k,-7.67,4.87,'#4d8e8a',ivory,.593)
   slab(15.8*k,-7.67,2.4,2.4)
   for(let y=-22;y<49;y+=7)tree(k*26.31,y,1.7)
  }
  slab(0,8,21,2.2);ring(0,0,6.839,'#407a79',ivory,.68);ring(0,0,1.63,'#a65f34')
  ring(0,-25.35,5.83,'#f5e5bc');slab(0,-28.61,14,1.53)
 })
 zone(1456,-778,26,26,()=>{
  c.rotate(-.12479)
  slab(0,0,33,33)
  for(let j=0;j<4;j++){stairs(0,-18,4.5,7);c.rotate(pi/2)}
  house(0,0,18,18,green,2)
 })
}

export function landscape(store){
 const trees=vegetation(store),far=contourData(store.grids.far,false)
 let near,detail,overview,western
 function beyond(){
   const {cols:w,rows:h,data:z}=store.grids.western
   const map=sheet(w,h),c=map.getContext('2d'),field=c.createImageData(w,h),r=random(1834)
   for(let i=0;i<w*h;i++){
     const dh=(z[i+w]||0)-(z[i-w]||0)+.76*((z[i-1]||0)-(z[i+1]||0))
     const lift=Math.min(1,Math.sqrt(Math.max(0,z[i])/680))
     const k=4*i,v=Math.max(-52,Math.min(35,-dh*.47))+11*r()
     field.data[k]=217+v-123*lift;field.data[k+1]=196+v-69*lift;field.data[k+2]=148+v-49*lift;field.data[k+3]=255
   }
   c.putImageData(field,0,0)
   c.strokeStyle='#243f36a1';c.lineWidth=.63
   const g={z,w,h}
   for(const level of [27,60,125,200,300,400,500,650,800,1000]){
      c.stroke(trace(g,0,0,1,level,false)(()=>true))
   }
   c.setTransform(1/90,0,0,1/90,240,240)
   c.fillStyle='#316660';c.fill(new Path2D('M-2050 770L-1410 820L-1140 1100L-1470 2330L-1390 2710L-2210 2420L-2810 1310L-2570 1020L-2410 1160Z'))
   return map
 }
 function bake(g,s){
  const node=sheet(Math.ceil(g.w*g.step*s),Math.ceil(g.h*g.step*s))
  const d=node.getContext('2d');d.scale(s,s);d.translate(-g.x0,-g.y0)
  const bounds=[g.x0,g.y0,g.x0+g.w*g.step,g.y0+g.h*g.step]
  const b=(x,y,u,v)=>x<=bounds[2]&&y<=bounds[3]&&u>=bounds[0]&&v>=bounds[1]
  shores(d,g,b,s);currents(d,g,bounds,s);trees(d,b,g)
  return node
 }
 return function(c,x,y,s,w,h,mask){
  const bounds=[x-w/(2*s),-y-(h/2+28)/s,x+w/(2*s),-y+(h/2+28)/s]
  const b=(a,l,u,v)=>a<=bounds[2]&&l<=bounds[3]&&u>=bounds[0]&&v>=bounds[1]
  function layer(g,img){
   if(img)c.drawImage(img,g.x0,g.y0,g.w*g.step,g.h*g.step)
   else{shores(c,g,b,s);currents(c,g,bounds,s);trees(c,b,g)}
  }
  if(!mask&&store.grids.western&&(bounds[0]<-500||bounds[2]>2529||bounds[1]<-820||bounds[3]>1249)){
    if(!western)western=beyond()
    c.drawImage(western,-21645,-21645,western.width*90,western.height*90)
  }
  const close=s>1.18&&b(-121,-73,103,191)
  if(!close||bounds[0]<-121||bounds[1]<-73||bounds[2]>103||bounds[3]>191){
   if(!overview)overview=bake(far,1)
   layer(far,(!mask||s<=1.2)?overview:null)
  }
  if(close){
   if(!near){near=contourData(store.grids.near,true);detail=bake(near,5)}
   c.save();c.beginPath();c.rect(-121,-73,224,264);c.clip()
   layer(near,(!mask||s<=5.4)?detail:null);c.restore()
  }
  buildings(c,b,s)
 }
}
