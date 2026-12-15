// SPDX-License-Identifier: GPL-3.0-or-later
import {lanes} from './guide.js'
import {chartMargin} from './art.js'
import {store} from './mesh.js'
import {destinations as stops} from './motion.js'
const $=id=>document.getElementById(id)
const pi=Math.PI
import {landscape} from './atlasArt.js'
import {traces} from './traces.js'
export function chart(m,go,context){
 const record=traces(m,stops,context,queue,()=>{identify(null);list(false)})
 const paint=landscape(store),dialog=$('map'),map=$('diagram'),ctx=map.getContext('2d')
 let margin
 const rim=new Path2D()
 // This is the outline of the paper. Draw actual palace boundaries separately.
 for(const [name,border] of Object.entries(YMY.precincts)){
  const line=name==='圆明园'?[...border.slice(0,10),[311,-592],[424,-592],
   [440,-833],[583,-862],[584,-1119],[74,-1119],[85,-930],[121,-826],
   [136,-602],[250,-602],...border.slice(-2)]:border
  rim.moveTo(line[0][0],-line[0][1]);for(const [x,y] of line)rim.lineTo(x,-y);rim.closePath()
 }
 function layer(c,x,y,s,w,h,mask=false){
  c.save();c.translate(w/2,h/2);c.scale(s,s);c.translate(-x,y)
  if(mask){
    c.lineJoin='round';c.shadowBlur=14;c.shadowColor='#050e0f80'
    c.lineWidth=3.4/s;c.strokeStyle='#d7b782bc';c.stroke(rim)
    c.shadowBlur=0
    c.clip(rim)
  }
  paint(c,x,y,s,w,h,mask)
  c.lineWidth=1.2/s;c.strokeStyle='#936744b3'
  for(const line of Object.values(YMY.precincts)){
   c.beginPath();for(const [a,b] of line)c.lineTo(a,-b);c.closePath();c.stroke()
  }
  c.restore()
 }
 function cursor(c,x,y,size){
  c.save();c.translate(x,y);c.rotate(m.fa);c.scale(size,size)
  c.fillStyle='#f9db8a56';c.beginPath();c.moveTo(0,0);c.arc(0,0,38,-2.15,-.99);c.fill()
  c.fillStyle='#fff6db';c.strokeStyle='#143b36';c.lineWidth=2;c.beginPath();c.moveTo(0,-13);c.lineTo(9,10);c.lineTo(0,6);c.lineTo(-9,10);c.closePath();c.fill();c.stroke();c.restore()
 }
 const anchor=d=>({heaven:[1242,547],changchun:[1528,202],qichun:[1456,-778],temple:[1339.5,-908],fan:[421,-954]}[d.id]||d.view)
 const areas={'三园':[956,-228,1],'圆明园':[480,-177,1.055],'长春园':[1782,148,2.13],'绮春园':[1311,-656,1.87]}
 let z=1,ox=956,oy=-226,drag,markers=[],w,h,s,active,selected='三园',track,seen=new Set()
 try{seen=new Set(JSON.parse(localStorage.getItem('yuan.walked')||'[]'))}catch{}
 const hunt=$('hunt'),tag=$('dispatch'),needle=$('needle'),needleRange=needle.querySelector('span')
 const d0=stops.find(d=>d.id==='hallway')
 const top=['shore','gate','nine','isles','heaven','fountain','qichun','qGate','fan','temple','hall','fuhai','changchun','cascade','xing']
 const distance=d=>Math.hypot(d.view[0]-m.p.x,d.view[1]-m.p.y,d.view[2]-m.p.z)
 const range=d=>Math.round(distance(d))+' 米'
 function trackTo(d){
   track=d
   needle.hidden=true
   hunt.hidden=!d
   if(d)hunt.querySelector('strong').textContent=d.name
 }
 trackTo(seen.has('hallway')?null:d0)
 const directory=dialog.querySelector('aside')
 dialog.style.overflow='clip'
 function list(show){
  directory.inert=!show
  dialog.classList.toggle('listing',show)
  dialog.scrollLeft=0
  $('directory').setAttribute('aria-expanded',String(show))
 }
 function identify(d){
   record.close()
   active=d;hovered=null
   list(false);tag.inert=!d;tag.classList.toggle('open',!!d)
   if(d)tag.dataset.place=d.id;else delete tag.dataset.place
   if(!d)return
   tag.querySelector('h2').textContent=d.name
   tag.querySelector('p').textContent=d.text
   const where=document.createElement('span'),away=document.createElement('span')
   where.textContent=d.sub;away.textContent='距此 '+range(d)
   tag.querySelector('.kicker').replaceChildren(where,away)
   $('pin').textContent=track===d?'取消循景':'循景'
   tag.dispatchEvent(new CustomEvent('atlaspick',{detail:d}))
 }
 function leave(){
   dialog.close();m.active=true;$('stage').focus()
 }
 $('pin').onclick=()=>{trackTo(active===track?null:active);leave();hud()}
 $('travel').onclick=()=>go(active)
 $('directory').onclick=()=>{record.close();list(!dialog.classList.contains('listing'));tag.classList.remove('open');tag.inert=true;active=null;redraw()}
 function marker(c,x,y,d,size){
   c.save();c.translate(x,y);c.scale(size,size)
   const on=d===active||d===track||hovered===d,lit=seen.has(d.id)
   c.save();c.rotate(pi*.25)
   c.shadowColor='#0b1315bb';c.shadowBlur=6
   c.fillStyle=on?'#7c3727':lit?'#315349':'#172323';c.strokeStyle=on?'#ffe099':'#f6e6be'
   c.lineWidth=1.4;c.fillRect(-11,-11,22,22);c.strokeRect(-11,-11,22,22)
   if(on)c.strokeRect(-15,-15,30,30)
   c.restore()
   c.fillStyle=d.terrain?'#d0d8cc':'#f5dca6'
   c.fill(new Path2D(d.mode==='boat'?'M-10 1Q0 4 10 1L6 6H-6ZM-6 0Q0-12 6 0Z':d.terrain?'M-9 5L-3-5 0 0 3-7 10 5Z':'M-10-2Q-4-2 0-10Q4-2 10-2L5 0V5H8V7H-8V5H-5V0ZM-3 0V5H3V0Z'))
   c.restore()
 }
 function redraw(){
  if(!dialog.open)return
  const ratio=Math.min(2,devicePixelRatio)
  w=map.clientWidth;h=map.clientHeight;if(map.width!==Math.round(w*ratio)||map.height!==Math.round(h*ratio)){map.width=Math.round(w*ratio);map.height=Math.round(h*ratio)}
  ctx.setTransform(ratio,0,0,ratio,0,0);s=Math.min(w/2810,(h-72)/2150)*z
  if(!margin)margin=chartMargin()
  ctx.drawImage(margin,0,0,w,h)
  ctx.save();ctx.translate(0,27);layer(ctx,ox,oy,s,w,h,true);ctx.restore()
  const point=(x,y)=>[w/2+s*(x-ox),h/2+27-s*(y-oy)]
  ctx.textAlign='center';markers=[]
  if(w>810){
   ctx.save();ctx.translate(w-80,118);ctx.strokeStyle='#f0d9a0ad';ctx.fillStyle='#f8e4b5'
   ctx.font='17px mo';ctx.fillText('北',0,-19)
   ctx.lineWidth=1;ctx.beginPath();ctx.arc(0,12,23,0,pi*2);ctx.stroke()
   ctx.beginPath();ctx.moveTo(0,-16);ctx.lineTo(6,25);ctx.lineTo(0,19);ctx.lineTo(-6,25);ctx.closePath();ctx.fill()
   ctx.restore()
   const dist=[1,2,5,10,20,50,100,200].filter(n=>s*n<137).at(-1)||1,L=s*dist
   ctx.save();ctx.translate(w-53-L,h-34);ctx.shadowColor='#172720';ctx.shadowBlur=3;ctx.strokeStyle='#ecdfbf';ctx.lineWidth=1.4
   ctx.beginPath();ctx.moveTo(0,-6);ctx.lineTo(0,0);ctx.lineTo(L,0);ctx.lineTo(L,-6);ctx.moveTo(L/2,-4);ctx.lineTo(L/2,0);ctx.stroke()
   ctx.fillStyle='#f3e1b9';ctx.font='14px "Songti SC",serif';ctx.fillText(dist+' 米',L*.5,-12);ctx.restore()
  }
  // Keep the compass, actual scale and site register clear of place-name ink.
  const drawn=[[0,h-102,Math.min(w*.45,420),h],[w-135,h-271,w,h],[w-136,0,w,176]]
  const factor=w<680?.76:w<1280?.92:1
  const rank=d=>d===active?-2:d===track&&s>1?-1:top.includes(d.id)?top.indexOf(d.id):30
  const [ax,ay]=point(m.p.x,m.p.y)
  const itinerary=lanes[active?.id]||lanes[m.trip?.id]
  if(itinerary){
   const road=itinerary[1]
   ctx.save();ctx.beginPath()
   road.forEach(p=>ctx.lineTo(...point(...p)))
   ctx.lineCap='round';ctx.lineJoin='round'
   ctx.lineWidth=5.5;ctx.strokeStyle='#fff5c4d9';ctx.stroke()
   ctx.lineWidth=2.9;ctx.strokeStyle='#873626';ctx.stroke()
   ctx.setLineDash([.8,7]);ctx.lineWidth=1.48;ctx.strokeStyle='#ffdb90';ctx.stroke()
   ctx.setLineDash([])
   for(const p of [road[0],road.at(-1)]){
    const [x,y]=point(...p);ctx.beginPath();ctx.arc(x,y,5,0,2*pi);ctx.fillStyle='#8b2c24';ctx.strokeStyle='#ffe3a0';ctx.fill();ctx.stroke()
   }
   ctx.restore()
  }
  if(track&&!itinerary){
    ctx.save();ctx.strokeStyle='#f7ebba9c';ctx.lineWidth=3.3;ctx.beginPath()
    ctx.moveTo(ax,ay);ctx.lineTo(...point(...track.view));ctx.stroke()
    ctx.strokeStyle='#80382ae6';ctx.lineWidth=1.6;ctx.setLineDash([4,5]);ctx.stroke();ctx.restore()
  }
  function free(x,y,u,v){
   return x>=9&&y>=71&&u<w-9&&v<h-40&&!drawn.some(([a,b,c,d])=>x<c&&y<d&&u>a&&v>b)
  }
  drawn.push([ax-12,ay-12,ax+12,ay+12])
  for(const d of [...stops].sort((a,b)=>rank(a)-rank(b))){
   const r=rank(d),on=active===d||hovered===d||d===track
   if(d.terrain||d.id==='roof'||s<1.72&&r>=top.length)continue
   const [x,y]=point(...(s<1&&d.id==='shore'?[0,0]:anchor(d)))
   if(x<0||x>w||y<60||y>h-22)continue
   const near=Math.hypot(x-ax,y-ay)<21
   if(!near&&!free(x-11,y-11,x+11,y+11))continue
   const font=(r>=top.length?15:17)*factor, L=.5*(d.name.length*font+20),H=font*.5+5
   const offset=s<.9?31:s<2?46:Math.min(87,46+s*3)
   const side=d.id==='gate'||d.id==='nine'||d.id==='hall'||d.id==='fountain'||s>1.1
   const right=[L+offset,0],left=[-L-offset,0],up=[0,-offset],down=[0,offset]
   const places=side?[right,left,up,down]:[up,down,right,left]
   if(d.id==='changchun'&&s>1.5)places.unshift([0,-s*51-H])
   if(d.id==='shore'&&s>2)places.unshift([0,offset])
   let rect
   for(const [dx,dy] of places){
    const X=x+dx,Y=y+dy
    if(!free(X-L-5,Y-H-7,X+L+5,Y+H+7))continue
    rect=[X-L,Y-H,X+L,Y+H]
    drawn.push(rect)
    ctx.save()
    ctx.strokeStyle='#ffebb1d4';ctx.lineWidth=2.3;ctx.beginPath();ctx.moveTo(x,y)
    ctx.lineTo(X-Math.sign(dx)*L,Y-Math.sign(dy)*H);ctx.stroke()
    ctx.strokeStyle=on?'#934631':'#183e38';ctx.lineWidth=.95;ctx.stroke()
    ctx.translate(X,Y)
    if(on){
      ctx.fillStyle='#82382a';ctx.fillRect(-L,-H,L*2,H*2)
      ctx.fillStyle='#fff1d6';ctx.font=font+'px mo,serif'
    }else{
      // A thin paper halo lets topography continue behind unselected names.
      ctx.font='500 '+font+'px "Songti SC","Noto Serif CJK SC",serif'
      ctx.lineJoin='round';ctx.lineWidth=4.6;ctx.strokeStyle='#faefd5dc'
      ctx.strokeText(d.name,0,font*.334)
      ctx.fillStyle='#102e29'
    }
    ctx.fillText(d.name,0,font*.334);ctx.restore()
    break
   }
   if(!rect&&(!on&&s<1.4||near))continue
   if(!near){
    drawn.push([x-11,y-11,x+11,y+11])
    marker(ctx,x,y,d,factor*(on?.66:s>1.5?.48:.58))
   }
   markers.push([x,y,d,rect])
  }
  if(s>1.16)for(const [k,item] of Object.entries(YMY.landmarks)){
   const [x,y]=point(...item),L=k.length*7
   if(stops.some(d=>d.name===k)||!free(x-L-19,y-25,x+L+19,y+20))continue
   drawn.push([x-L-19,y-25,x+L+19,y+20]);ctx.fillStyle='#243b33e8';ctx.font='14px "Songti SC",serif'
   ctx.strokeStyle='#fcf2ccbf';ctx.lineWidth=3;ctx.strokeText(k,x,y-5);ctx.fillText(k,x,y-5)
  }
  record.draw(ctx,point)
  cursor(ctx,ax,ay,.82)
  const discovered=stops.filter(d=>!d.terrain&&seen.has(d.id)).length
  $('explored').textContent='已访　'+discovered+' / '+stops.filter(d=>!d.terrain).length
  dialog.querySelector('output strong').textContent=selected
 }
 const mc=$('mini').getContext('2d'),sc=$('scale').getContext('2d')
 function hud(){
  if(m.active)record.visit()
  const p=m.p,offset=Math.hypot(p.x-960,p.y+190),outer=offset>1750||p.z>700
  const scale=outer?Math.min(.11,161/(Math.max(offset,p.z)+1130)):Math.min(4.7,Math.max(.11,122/(p.z+43)))
  if(!m.crossing)for(const d of stops)if(!d.terrain&&!seen.has(d.id)&&distance(d)<4){
    seen.add(d.id);try{localStorage.setItem('yuan.walked',JSON.stringify([...seen]))}catch{}
  }
  let bearing=null
  if(track){
   const dist=distance(track)
   hunt.querySelector('small').textContent='距此 '+range(track)
   const a=Math.atan2(track.view[0]-p.x,track.view[1]-p.y)-m.fa
   const heading=Math.atan2(Math.sin(a),Math.cos(a))
   // Resolve the destination against the live camera's horizontal field of view.
   // The dial remains north-up. An off-screen destination points to its edge.
   needle.hidden=dist<3
   if(dist>=3){
     bearing=heading
     const dx=track.view[0]-p.x,dy=track.view[1]-p.y,dz=track.view[2]-p.z+.92
     const forward=dx*Math.sin(m.fa)+dy*Math.cos(m.fa)
     const z=forward*Math.cos(m.fp)+dz*Math.sin(m.fp)
     const f=.5*innerHeight/Math.tan(m.fov*Math.PI/360)
     const right=dx*Math.cos(m.fa)-dy*Math.sin(m.fa)
     const up=dz*Math.cos(m.fp)-forward*Math.sin(m.fp)
     const x=z>0?f*right/z/innerWidth:Math.sign(heading)
     const y=z>0?-f*up/z/innerHeight:0
     const limit=innerWidth<1050?.265:.34
     const turn=Math.abs(x)>limit?Math.sign(x)*90:y<-.32?0:y>.21?180:0
     needle.style.left=(50+Math.max(-limit,Math.min(limit,x))*100)+'%'
     needle.style.top=(50+Math.max(-.32,Math.min(.21,y))*100)+'%'
     needle.style.setProperty('--turn',turn+'deg')
     needleRange.textContent=range(track)
   }
   hunt.style.setProperty('--azimuth',heading+'rad')
   if(dist<2.6&&!m.crossing)trackTo(null)
  }
  mc.fillStyle='#d7cfaa';mc.fillRect(0,0,384,384)
  layer(mc,p.x,p.y,scale,384,384)
  if(m.trip?.stations&&lanes[m.trip.id]){
   mc.save();mc.translate(192,192);mc.beginPath()
   for(const [x,y] of lanes[m.trip.id][1])mc.lineTo((x-p.x)*scale,(p.y-y)*scale)
   mc.lineJoin='round';mc.strokeStyle='#fff2bd';mc.lineWidth=9;mc.stroke()
   mc.strokeStyle='#942f24';mc.lineWidth=4.5;mc.stroke();mc.restore()
  }
  let dots=[]
  for(let d of [...stops].sort((a,b)=>(a===track?-1:b===track?1:0))){
   const x=(d.view[0]-p.x)*scale,y=(p.y-d.view[1])*scale
   if(Math.hypot(x,y)>167||Math.hypot(x,y)<43||dots.some(([a,b])=>Math.hypot(a-x,b-y)<72)||d.id==='roof')continue
   marker(mc,x+192,y+192,d,1.61,false);dots.push([x,y])
  }
  cursor(mc,192,192,2.6)
  sc.clearRect(0,0,820,104);sc.textAlign='center';sc.fillStyle='#fffbec';sc.strokeStyle='#fff4dbb0';sc.lineWidth=1.6
  sc.beginPath();sc.moveTo(0,70);sc.lineTo(820,70);sc.stroke()
  const dirs=['北','东北','东','东南','南','西南','西','西北']
  let k=m.fa*36/pi
  for(let i=Math.floor(k)-19;i<=k+19;i++){
   const x=410+22*(i-k)
   sc.fillRect(x,70,i%9===0?2.55:1.7,i%3===0?-11:-5)
   if(i%9===0){sc.font='35px "Songti SC",serif';sc.fillText(dirs[(i/9%8+8)%8],x,47)}
  }
  sc.fillStyle='#fff9eb';sc.fillRect(408,54,4,21)
  // Express the target on the same five-degree scale as the heading.
  // Outside the readable part of the scale the marker points back to it.
  if(bearing!==null){
    const delta=22*36*bearing/pi
    sc.save()
    sc.translate(410+Math.max(-301,Math.min(301,delta)),87)
    if(Math.abs(delta)>301)sc.rotate(Math.sign(delta)*pi/2)
    sc.fillStyle='#ffdf98';sc.beginPath()
    sc.moveTo(0,-10);sc.lineTo(11,7);sc.lineTo(0,4);sc.lineTo(-11,7)
    sc.closePath();sc.fill();sc.restore()
  }
 }
 let frame=0,goal,hovered,paintFrame
 function stop(){
  cancelAnimationFrame(frame);goal=null
 }
 function queue(){
  if(!paintFrame)paintFrame=requestAnimationFrame(()=>{paintFrame=null;redraw()})
 }
 function focus(x,y,v){
  const running=!!goal
  goal=[Math.max(-500,Math.min(2528,x)),Math.max(-1248,Math.min(820,y)),v]
  if(matchMedia('(prefers-reduced-motion:reduce)').matches){[ox,oy,z]=goal;stop();redraw();return}
  if(running)return
  let t=performance.now()
  function tick(now){
   if(!dialog.open){stop();return}
   const [a,b,q]=goal
   const f=1-Math.exp(-Math.max(5,now-t)/65),u=z*Math.pow(q/z,f)
   t=now
   const p=Math.abs(z-q)>.001?(1/z-1/u)/(1/z-1/q):f
   ox+=(a-ox)*p;oy+=(b-oy)*p;z=u
   if(Math.hypot(a-ox,b-oy)*s<.45&&Math.abs(z/q-1)<.001){ox=a;oy=b;z=q;stop()}
   else frame=requestAnimationFrame(tick)
   redraw()
  }
  frame=requestAnimationFrame(tick)
 }
 function changeZoom(d,x=w/2,y=h/2+27,direct=false){
  const v=Math.min(85,Math.max(1,(goal?.[2]||z)*d))
  const a=v===1?956:ox+(x-w/2)*(1-z/v)/s,b=v===1?-226:oy-(y-h/2-27)*(1-z/v)/s
  if(direct){z=v;ox=a;oy=b;queue()}else focus(a,b,v)
 }
 const hit=e=>markers.find(([x,y,d,r])=>Math.hypot(e.offsetX-x,e.offsetY-y)<14||r&&e.offsetX>r[0]&&e.offsetX<r[2]&&e.offsetY>r[1]&&e.offsetY<r[3])
 $('plus').onclick=()=>changeZoom(2);$('minus').onclick=()=>changeZoom(.5)
 $('recenter').onclick=()=>{identify(null);focus(m.p.x,m.p.y,30)}
 map.onwheel=e=>{e.preventDefault();changeZoom(Math.exp(-e.deltaY*.003),e.offsetX,e.offsetY)}
 const touches=new Map()
 let pinch
 map.onpointerdown=e=>{
  stop();map.setPointerCapture(e.pointerId);touches.set(e.pointerId,[e.offsetX,e.offsetY])
  if(touches.size===1)drag=[e.offsetX,e.offsetY,ox,oy]
  else{pinch=null;drag=null}
 }
 map.onpointermove=e=>{
  if(touches.has(e.pointerId))touches.set(e.pointerId,[e.offsetX,e.offsetY])
  if(touches.size>=2){
   const [[x,y],[a,b]]=[...touches.values()],len=Math.max(8,Math.hypot(x-a,y-b))
   if(pinch)changeZoom(len/pinch,(x+a)*.5,(y+b)*.5,true)
   pinch=len;return
  }
  if(!drag){
   const item=hit(e)?.[2]
   if(item!==hovered){hovered=item;map.style.cursor=item?'pointer':'';queue()}
   return
  }
  ox=Math.max(-500,Math.min(2528,drag[2]+(drag[0]-e.offsetX)/s));oy=Math.max(-1248,Math.min(820,drag[3]+(e.offsetY-drag[1])/s));queue()}
 map.onpointerup=e=>{touches.delete(e.pointerId);if(drag&&Math.hypot(drag[0]-e.offsetX,drag[1]-e.offsetY)<6){
  const found=hit(e)
  if(found){identify(found[2]);redraw()}else if(active||dialog.classList.contains('listing')){identify(null);redraw()}else changeZoom(2,e.offsetX,e.offsetY)
 }drag=null}
 map.onpointercancel=e=>{touches.delete(e.pointerId);drag=null}
 for(const d of stops){
  const b=document.createElement('button');b.dataset.place=d.id;b.innerHTML='<span>'+d.name+'</span><small>'+(d.terrain?'山形水系':d.sub)+'　›</small>'
  b.onclick=()=>{
   identify(d);const [x,y]=anchor(d)
   const span=['changchun','heaven','heavenUp','gate','moon','hall','fountain','cascade','nine','isles','qichun','qGate','yinghui','cistern','xing','temple','fan'].includes(d.id)?275:112
   const v=Math.min(w/2810,(h-72)/2150)
   const v2=d.terrain?1:Math.max(2,Math.min(49,Math.min(w*.82,h*.92)/(span*v)))
   if(v2===1)focus(...areas['三园']);else focus(x+(w>760?w*.162:0)/(v2*v),y-(w<=760?h*.14:0)/(v2*v),v2)
  };$('places').appendChild(b)
 }
 function area(a){
  selected=a;identify(null);hovered=null;stop();if(s)focus(...areas[a]);else [ox,oy,z]=areas[a]
  document.querySelectorAll('[data-area]').forEach(b=>{
   b.classList.toggle('sel',b.dataset.area===a)
   b.setAttribute('aria-pressed',String(b.dataset.area===a))
  })
  document.querySelectorAll('#places [data-place]').forEach(b=>{b.hidden=a!=='三园'&&a!==stops.find(t=>t.id===b.dataset.place).region})
  redraw()
 }
 document.querySelectorAll('[data-area]').forEach(b=>b.onclick=()=>area(b.dataset.area))
 window.addEventListener('resize',redraw)
 return {hud,arrive(d){record.lift();if(d===track||track&&Math.hypot(d.view[0]-track.view[0],d.view[1]-track.view[1])>100)trackTo(null)},open(){
   drag=null;touches.clear();s=null;z=1;ox=956;oy=-226
   document.querySelectorAll('#places [data-place]').forEach(b=>b.classList.toggle('sel',b.dataset.place===m.id))
   dialog.showModal();area('三园');map.tabIndex=-1;map.focus({preventScroll:true})
 }}
}
