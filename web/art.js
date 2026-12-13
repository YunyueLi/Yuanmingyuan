// SPDX-License-Identifier: GPL-3.0-or-later
// Line engraving for the silk border of the folio. No scene imagery is loaded.
export function border(node){
 const c=node.getContext('2d'), W=node.width=2280,H=node.height=420
 let seed=1770
 const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647}
 const tau=2*Math.PI,sin=Math.sin,cos=Math.cos
 function ridge(x,j){
  const t=x/W,b=Math.pow(Math.abs(t-.56)*1.8,1.45)
  return H+42-(.25+.85*b)*(240-j*36+67*sin(7*t+j*3)+36*sin(18*t+j)+14*cos(t*45+j)+14*sin(t*51-j)+8*cos(t*91+j)+3*sin(t*250))
 }
 for(let j=0;j<5;j++){
   let path=new Path2D();path.moveTo(0,H)
   for(let x=0;x<W;x+=2)path.lineTo(x,ridge(x,j)+rand()*3)
   path.lineTo(W,H);path.closePath()
   c.fillStyle=['#6d796d24','#4f656339','#354d4c77','#213537d9','#122529f9'][j]
   c.fill(path);c.strokeStyle=['#fff3c32d','#ffecb642','#efd6a755','#f5dba780','#dfbd7387'][j];c.lineWidth=j===4?1.7:.82;c.stroke(path)
   c.save();c.clip(path)
   for(let i=0;i<1000;i++){
     const x=rand()*W,y=ridge(x,j)+rand()*65,r=rand()*76,a=rand()*23
     c.beginPath();c.moveTo(x,y)
     c.bezierCurveTo(x+a,y+r*.25,x-a,y+r*.4,x+a*2+20,y+r);c.strokeStyle='rgba(224,198,132,'+(rand()*.2)+')';c.lineWidth=rand()*1.5;c.stroke()
   }
   c.restore()
 }
 for(let i=0;i<600;i++){
   c.fillStyle='rgba(250,210,138,'+(rand()*.55)+')'
   const r=Math.pow(rand(),6)*3+.4
   c.beginPath();c.arc(rand()*W,H*(1-Math.pow(rand(),2.3)),r,0,tau);c.fill()
 }
}
// Angular ticks and monthly divisions on the astrolabe.
export function wheel(node){
 let s='',n=96
 for(let i=0;i<n;i++){
  let a=i*(360/n),h=i%12===0?14:i%4===0?7:2
  s+='<path transform="rotate('+a+')" d="M0 -248v'+h+'"/>'
  if(i%12===0)s+='<path transform="rotate('+a+')" d="m0 -230 4 7-4 7-4-7Z M0 -201v-15"/>'
 }
 node.innerHTML=s
}

// A dry brush border around the measured data, used only in the atlas.
export function chartMargin(){
 const paper=document.createElement('canvas'),w=paper.width=1860,h=paper.height=1100
 const c=paper.getContext('2d')
 let seed=10629
 const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647}
 const span=c.createRadialGradient(890,540,95,930,550,1110)
 span.addColorStop(0,'#445251');span.addColorStop(.72,'#283938');span.addColorStop(1,'#162425')
 c.fillStyle=span;c.fillRect(0,0,w,h)
 for(let j=0;j<5;j++){
   const sin=Math.sin
   const line=x=>h*.31+j*153+(160*sin(x*.0038+j*2.6)+52*sin(x*.014+j*5.3)+9*sin(x*.042+j*5)+7*sin(x*.098+j*1.4))+7*sin(x*.173+.9*j)
   for(let i=0;i<40;i++){
    c.beginPath()
    for(let x=0;x<=w;x+=3){
      const y=line(x+i*2)+i*5+rand()*1.9
      c.lineTo(x,y)
    }
    c.lineWidth=i===0?1.6:.85
    c.strokeStyle=i===0?'#cbb47959':'rgba(206,198,150,'+(.035+rand()*.08)+')'
    c.stroke()
    if(!i){c.lineTo(w,h);c.lineTo(0,h);c.fillStyle='#09192145';c.fill()}
   }
 }
 for(let i=0;i<12500;i++){
   c.fillStyle='rgba(245,222,165,'+(rand()*.2)+')'
   c.fillRect(rand()*w,rand()*h,rand()*2.5,.5+rand()*1.8)
 }
 for(const [x,y,r] of [[186,244,96],[1781,700,108],[100,811,119],[1684,168,65],[1464,941,100],[286,608,74]]){
    c.save();c.translate(x,y);c.scale(r/100,r/100);c.lineWidth=1.14;c.strokeStyle='#deca9862'
    c.stroke(new Path2D('M-128 0h85c20-2 23-31 2-30-19 0-17 21-5 20 9-1 8-8 4-9m-37 28h117q31-1 19-29-7-12-20-8-19-25-45 1-5-15-22-15-30 0-36 29h-57M-5-5q2-17 19-17t17 15q0 8-10 8H-19M42 19H-5m61 0H96m-9-30H64q7 30-32 41H9m105 1H76M4 44h53'))
    c.restore()
 }
 return paper
}
