// SPDX-License-Identifier: GPL-3.0-or-later
/*
 * node web/approach.cjs
 * 只读。可指定 WALK_OUT=/path/to/data 和 NODE_PATH=/path/to/node_modules。
 * 在 Node 中执行网页的 motion.js，载入导出的实测通行面。地表逐点查验后，
 * 再让同一位行人按 W 实走往返。中间仅制动、调整朝向，禁止重设脚位。
 */
'use strict'
const fs=require('node:fs'), path=require('node:path'), zlib=require('node:zlib')
const T=require(require.resolve('three',{paths:[__dirname,path.join(__dirname,'../.work/web')]}))
const web=file=>path.join(__dirname,file)
const source=file=>fs.readFileSync(web(file),'utf8').replace(/^import .*$/gm,'').replace(/^export /gm,'')
const dir=process.env.WALK_OUT||web('data')
const win=new EventTarget(),store={grids:{},boats:[]}
for(const pack of ['beds','axis','walk','walk_nine','walk_xing','walk_fan','walk_qichun','walk_temple','walk_fanghu']){
 const file=path.join(dir,pack+'.js')
 const payload=fs.readFileSync(file,'utf8').match(/loadGarden\("[^"]+","([^"]+)"/)
 if(!payload)throw Error('通行面封包格式异常 '+file)
 const raw=zlib.gunzipSync(Buffer.from(payload[1],'base64'))
 let at=4+raw.readUInt32LE()
 for(const [name,rows,cols,x,y,step] of JSON.parse(raw.subarray(4,at))){
  const data=new Int16Array(raw.buffer,raw.byteOffset+at,rows*cols)
  store.grids[name]={x,y,step,rows,cols,data}
  at+=(data.byteLength+3)&~3
 }
 if(at!==raw.length)throw Error('网格长度异常 '+file)
}
for(const name of ['far','axis','court29','posts29','walk','walk_nine','walk_xing','walk_fan','walk_qichun','walk_temple','link36','walk_fanghu','level_fanghu']){
 if(!store.grids[name]?.data)throw Error('缺少通行面 '+name)
}
new Function('window',fs.readFileSync(web('data/world.js'),'utf8'))(win)
const {floorAt,controls,destinations,landing}=new Function('T','store','YMY','window','document',
 source('motion.js')+'\nreturn {floorAt,controls,destinations,landing}')(T,store,win.YMY,win,{})
const {lanes,stationsFor,passage}=new Function(source('guide.js')+'\nreturn {lanes,stationsFor,passage}')()
const m=controls(new T.PerspectiveCamera(),new EventTarget(),()=>{},()=>{})
const forward=down=>win.dispatchEvent(Object.assign(new Event(down?'keydown':'keyup'),{code:'KeyW'}))
const pose=(X,Y,degrees)=>{
 const a=degrees*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
 return ([x,y])=>[X+c*x-s*y,Y+s*x+c*y]
}
const temple=pose(1339.5,-931,3.2),qichun=pose(1595.5,-880,7.7)
const routes=[]
const add=(title,route)=>routes.push({title,route})
const court=(title,pts)=>add(title,pts.map(temple))
// 取导览中正在使用的折线，附加部分对应 temple.py 的 TURN、REAR 与各处门心。
add('寺前横路至绮春园宫门',[lanes.temple[1][0],temple([0,-30.8]),temple([47,-30.8]),
 qichun([-42,-57]),qichun([0,-57]),lanes.qGate[1][0],qichun([0,0])])
add('绮春园门前广场至中和堂',lanes.qGate[1])
add('山门经正殿至文殊亭',lanes.temple[1])
court('北院门',[[0,146],[0,153]])
for(const s of [-1,1]){
 const side=s===1?'东':'西'
 court('绕佛台'+side+'侧至最上楼',[[0,108.1],[s*3.58,109.1],[s*3.58,114.77],[s*2.85,115.78],[0,115.78],[0,132.36]])
 court(side+'侧穿正殿',[[0,76.3],[s*8.4,76.3],[s*8.4,95.2],[0,95.2]])
 court('最上楼'+side+'侧开间至北院门',[[0,128],[0,130.34],[s*8.402,130.34],[s*8.402,134],
  [s*11.17,134],[s*11.17,138.84],[s*8.402,138.84],[s*8.402,141.69],[s*11,141.69],
  [s*11,146],[0,146],[0,153]])
 for(const [name,y,outside,inside] of [
  ['正殿月台',64.1,18.63,0],['抱厦后',94.82,18.63,0],
  ['文殊亭旁',111.98,18.63,6.74],['最上楼前',126.9,18.63,0]
 ])court(name+side+'阶',y===111.98?[[s*outside,108],[s*11.8,108],[s*11.8,y],[s*inside,y]]:[[s*outside,y],[s*inside,y]])
 court(side+'角门',[[s*16.72,-4],[s*16.72,7]])
 court('天王殿'+side+'掖门',[[s*18.7,28],[s*18.7,44]])
 court('正殿'+side+'掖门',[[s*23.94,70],[s*23.94,83]])
 court(s===1?'东钟楼':'西鼓楼',[[0,15.4],[s*23.58,15.4]])
 for(const [name,y,x] of [['五佛配殿',55.6,28.11],['北院配殿',99.46,28.39],['金刚配殿',120.99,28.39],['转角房',135.88,28.39]]){
  court(side+name,name==='转角房'?[[s*18.63,134],[s*22.7,134],[s*22.7,y],[s*x,y]]:[[s*18.63,y],[s*x,y]])
 }
}
for(const y of [19,63,102])court('东院僧舍 '+y,[[35,y],[41.73,y]])
// 向北过两道栅口之一，再穿过大宫门，终点设在门内。
const west=[[141,-1079.25],[141,-1049],[140,-1006],[141,-945],[143,-908],[145,-893],[149,-877],
 [157,-860],[169,-847],[181,-834],[188,-821],[191,-803],[192,-659],[192.2,-650],[192.7,-645],
 [193.8,-642],[195.51,-639.61],[197.45,-638.34],[199.01,-638],[220.433,-638],[279,-638],[279,-598]]
const dike=lanes.fan[1],stop=dike.findIndex(([x,y])=>x===279&&y===-598)
if(stop<0)throw Error('导览缺大宫门前广场，请复核导览折线')
add('斜堤经东栅入大宫门',[...dike.slice(0,stop+1),[279,-550]])
add('西路经西栅入大宫门',[...west,[279,-550]])
add('南岸两岔口',[[141,-1079.25],[141,-1082],[495,-1082],[495,-1079.25]])
add('西路至诗碑',[[143,-908],[157.2,-909.2]])
add('西路至进水口西岸',[[157,-860],[185,-860],[205.52,-860],[205.52,-867.25]])
add('西路至进水口东岸',[[157,-860],[185,-860],[211.76,-860],[211.76,-867.25]])
// 盖梁与岸高差大，绕到东南角有一组较低的驳石可逐层上去。
// 现有 22 厘米格网中只留两行有效格，此处专测临界通行，不能据此推定有历史踏跺。
add('西路至进水口石盖梁',[[157,-860],[185,-860],[211.76,-860],[211.76,-869.54],[210.08,-869.54],[210.08,-867.25],[208.5,-867.25]])

const fmt=n=>n.toFixed(3)
const xy=(x,y)=>'('+fmt(x)+', '+fmt(y)+')'
const mm=n=>Math.round(1000*n)
function expect(ok,message){if(!ok)throw Error(message)}
function test({title,route}){
 const [x0,y0]=route[0],z0=floorAt(x0,y0)
 expect(z0>.075&&landing(x0,y0,z0)>.075,'无落脚面 '+xy(x0,y0))
 m.jump({id:'probe',mode:'walk',view:[x0,y0,z0+1.58,x0,y0+1,z0+1.58,55]})
 expect(m.mode==='walk'&&m.id==='probe'&&Math.hypot(m.p.x-x0,m.p.y-y0)<1e-5,'起点漂移')
 let total=0,frames=0,walked=0,samples=1,step=0,error=0,eye=0,foot=z0,plane=z0
 // 往返都取样，转角只计一次。
 for(const back of [false,true]){
  const pts=back?route.slice().reverse():route,tag=back?'回程':'去程'
  for(let i=1;i<pts.length;i++){
   const [a,b]=pts[i-1],[u,v]=pts[i]
   const d=Math.hypot(u-a,v-b),n=Math.ceil(d/.025)
   total+=d
   for(let j=1;j<=n;j++){
    const x=a+(u-a)*j/n,y=b+(v-b)*j/n,h=floorAt(x,y,plane)
    if(!(h>.075&&Math.abs(h-plane)<.35))throw Error(tag+i+' 地面中断 '+xy(x,y)+' '+fmt(plane)+' → '+fmt(h))
    step=Math.max(step,Math.abs(h-plane));plane=h;samples++
   }
   m.stop();m.fa=m.yaw=Math.atan2(u-m.p.x,v-m.p.y)
   forward(true)
   let prev=Infinity,stall=0
   for(let k=0;k<Math.ceil(d*60)+120;k++){
    const x=m.p.x,y=m.p.y,z=m.p.z,remain=Math.hypot(u-x,v-y)
    if(remain<.004)break
    stall=prev-remain<.0001?stall+1:0
    if(stall>10)break
    prev=remain
    m.tick(Math.min(1/60,remain/1.61))
    const h=floorAt(m.p.x,m.p.y,foot),move=Math.hypot(m.p.x-x,m.p.y-y)
    if(m.mode!=='walk'||move>.027||!(h>.075&&Math.abs(h-foot)<.35))throw Error(tag+i+' 行走异常 '+xy(x,y)+' '+fmt(foot)+' → '+fmt(h))
    step=Math.max(step,Math.abs(h-foot));foot=h
    eye=Math.max(eye,Math.abs(z-m.p.z))
    walked+=move;frames++
   }
   forward(false)
   const miss=Math.hypot(m.p.x-u,m.p.y-v)
   if(!(miss<.004))throw Error(tag+i+' 受阻 '+xy(m.p.x,m.p.y)+'，距 '+xy(u,v)+' 余 '+fmt(miss)+' m')
   error=Math.max(error,miss)
  }
 }
 m.stop()
 for(let k=0;k<36;k++)m.tick(1/60)
 const drift=Math.hypot(m.p.x-x0,m.p.y-y0,m.p.z-z0-1.58)
 expect(drift<.005&&Math.abs(walked-total)<.05,'返回偏差过大 '+fmt(drift))
 return {title,walked,total,samples,step,frames,eye,error,drift}
}
const results=[],failed=[]
const stops=['fan','stele','gate','temple','wisdom','qGate','yinghui']
let landed=0
for(const id of stops){
 try{
  const d=destinations.find(r=>r.id===id)
  expect(d?.mode==='walk','缺少步行景点')
  const [x,y,z]=d.view,h=floorAt(x,y,z-1.58)
  m.jump(id)
  expect(landing(x,y,h)>.075&&m.id===id&&m.mode==='walk'&&Math.hypot(m.p.x-x,m.p.y-y,m.p.z-h-1.58)<1e-5,'无法落脚')
  landed++
 }catch(e){failed.push(id+' '+e.message)}
}
console.log('网页景点步行落脚 '+landed+'/'+stops.length)
for(const r of routes){
 try{
  const t=test(r)
  results.push(t)
  console.log(t.title+'　单程 '+fmt(t.total/2)+' m，实走往返 '+fmt(t.walked)+' m，'+t.samples+
   ' 点，最大阶差 '+mm(t.step)+' mm，眼高帧差 '+mm(t.eye)+' mm，返程偏差 '+mm(t.drift)+' mm')
 }catch(e){failed.push(r.title+' '+e.message)}
}
// 山门只开中券。分别从门内和门外向两扇闭门疾行，防止穿透或错误改层。
let stopped=0
for(const s of [-1,1])for(const side of [-1,1]){
 const [x,y]=temple([s*4.03,side*3]),[u,v]=temple([s*4.03,-side*3])
 const title=(s===1?'东':'西')+'侧券门'+(side===1?'内':'外')
 try{
  const z=floorAt(x,y)
  expect(z>.075&&landing(...temple([s*4.03,-.14]),z)<0,'闭门通行面异常')
  m.jump({id:'door',mode:'walk',view:[x,y,z+1.58,u,v,z+1.58,55]})
  expect(m.mode==='walk'&&m.id==='door','起点不可达')
  m.pace=3;forward(true)
  for(let frame=0;frame<36;frame++){
   m.tick(1/20)
   const progress=((m.p.x-x)*(u-x)+(m.p.y-y)*(v-y))/6
   expect(m.mode==='walk'&&progress<3.0&&Math.abs(z+1.58-m.p.z)<.05,'闭门穿越或掉层')
   if(frame===35)expect(progress>2,'未走近门扇')
  }
  stopped++
 }catch(e){failed.push(title+' '+e.message)}
 finally{forward(false);m.stop();m.pace=1}
}
console.log('山门两侧闭券内外截停 '+stopped+'/4')
const sum=k=>results.reduce((a,t)=>a+t[k],0)
console.log('双向通行 '+results.length+'/'+routes.length+'，实走共 '+fmt(sum('walked'))+' m，'+sum('samples')+' 个高程采样，'+sum('frames')+' 帧')
if(results.length)console.log('最大转角落点偏差 '+fmt(1000*Math.max(...results.map(r=>r.error)))+' mm，最大返程偏差 '+fmt(1000*Math.max(...results.map(r=>r.drift)))+' mm')

// 仅提供菜单用到的 DOM 接口，不请求图片。路线按钮、起点按钮、键盘选择和起行回调
// 均来自 walks.js，避免在测试里复制各景点里程或漏掉新加的起点。
function walkIndex(){
 class Control extends EventTarget{
  constructor(){super();this.children=[];this.parts={}}
  appendChild(child){this.children.push(child)}
  replaceChildren(...children){this.children=children}
  querySelector(key){return this.parts[key]??=new Control()}
  setAttribute(key,value){this[key]=String(value)}
  focus(){}
  showModal(){}
 }
 const document={body:new Control(),createElement:()=>new Control()}
 const {walks,chapters}=new Function('document','Image','window','lanes','stationsFor',
  source('walks.js')+'\nreturn {walks,chapters}')(document,class {},{photographs:{}},lanes,stationsFor)
 const freeze=()=>{m.active=false;m.stop()},restore=()=>{m.active=true}
 let selected
 const open=walks(m,freeze,restore,(id,offset)=>{selected={id,offset}})
 const dialog=document.body.children[0],q=key=>dialog.querySelector(key)
 const press=code=>dialog.dispatchEvent(Object.assign(new Event('keydown'),{code}))
 function start(i,j){
  selected=null
  open()
  const [id,,,,,items]=chapters[i],{marks,end}=stationsFor(id)
  const [offset,label]=marks[items[j]]
  q('.walkRows').children[i].onclick()
  expect(q('.walkNodes').children.length===items.length,'节点数与路线不一致')
  if(j%2)for(let k=0;k<j;k++)press('ArrowRight')
  else q('.walkNodes').children[j].onclick()
  const button=q('.walkNodes').children[j],out=q('output').innerHTML
  expect(button['aria-pressed']==='true'&&button.innerHTML.includes(label)&&out.includes(label)&&out.includes(end),'选中节点或终点题名错误')
  if(j%2)press('Enter')
  else q('.depart').onclick()
  expect(m.active&&selected?.id===id&&selected.offset===offset,'起行回调与选中节点不一致')
  return selected
 }
 return {chapters,start}
}

// 用导览原始折线独立量取里程位置，再与相机实际落点比较。
function pointOnLane(points,d){
 for(let i=1;i<points.length;i++){
  const [x,y]=points[i-1],[a,b]=points[i],len=Math.hypot(a-x,b-y)
  if(len>0&&d<=len)return [x+(a-x)*d/len,y+(b-y)*d/len]
  d-=len
 }
 return points.at(-1)
}
function guided({id,offset}){
 const info=stationsFor(id),points=lanes[id][1],d=destinations.find(r=>r.id===id)
 const path=passage(id,floorAt,offset),[x,y]=pointOnLane(points,offset),[u,v]=points.at(-1)
 expect(d&&path.id===id&&path.distance===offset&&Math.abs(path.total-info.total)<.001,'起始里程或总长错误')
 let h=floorAt(x,y),yaw=0,pitch=0,rise=0,frames=0
 expect(h>.075&&landing(x,y,h)>.075,'节点不能落脚 '+xy(x,y))
 m.jump({...d,mode:'walk',view:path.view})
 expect(m.id===id&&m.mode==='walk'&&Math.hypot(m.p.x-x,m.p.y-y,m.p.z-1.58-h)<.001,'落点偏离节点 '+xy(x,y))
 m.trip=path
 const limit=Math.ceil((path.total-offset+3)*65)
 while(m.trip&&frames<limit){
  const a=m.fa,b=m.fp,z=m.p.z,dist=path.distance
  m.tick(1/60);frames++
  const next=floorAt(m.p.x,m.p.y,h)
  if(!(next>.075&&Math.abs(next-h)<.35&&Math.abs(m.p.z-1.58-next)<.25&&m.mode==='walk'))
   throw Error('脚面或视高异常 '+xy(m.p.x,m.p.y))
  h=next
  const [rx,ry]=pointOnLane(points,path.distance)
  if(!(path.distance>dist&&path.distance-dist<.036&&Math.hypot(rx-m.p.x,ry-m.p.y)<.001))
   throw Error('导览里程停滞、跳变或偏离路线 '+fmt(dist)+' m')
  // 以最小夹角度量，排除越过正负 π 时等价的整圈。
  const angle=m.fa-a
  yaw=Math.max(yaw,Math.abs(Math.atan2(Math.sin(angle),Math.cos(angle))))
  pitch=Math.max(pitch,Math.abs(m.fp-b))
  rise=Math.max(rise,Math.abs(m.p.z-z))
 }
 expect(!m.trip&&path.distance===path.total,'未走到终点')
 expect(yaw<.055&&pitch<.035&&rise<.045,'单帧转向或升降过大 '+[yaw,pitch,rise].map(fmt).join(' / '))
 // 结束引导后继续空走一秒，检查是否能留在原来的通行面上。
 for(let i=0;i<60;i++)m.tick(1/60)
 const error=Math.hypot(m.p.x-u,m.p.y-v,m.p.z-1.58-floorAt(u,v,h))
 expect(error<.002&&m.mode==='walk'&&landing(u,v,h)>.075,'终点漂移 '+fmt(error)+' m')
 return {frames,yaw,pitch,rise,error,metres:path.total-offset}
}
const menu=walkIndex(),guidedResults=[]
let options=0
for(const [i,[id,title,,,,marks]] of menu.chapters.entries()){
 const info=stationsFor(id),passed=[]
 expect(marks.length&&new Set(marks).size===marks.length,title+' 的起点缺失或重复')
 for(const [j,mark] of marks.entries()){
  options++
  try{
   const result=guided(menu.start(i,j))
   guidedResults.push(result);passed.push(result)
  }catch(e){failed.push(title+'的'+(info.marks[mark]?.[1]||mark)+' '+e.message)}
  finally{m.takeOver();m.stop()}
 }
 const peak=k=>Math.max(0,...passed.map(r=>r[k])),deg=k=>fmt(peak(k)*180/Math.PI)
 console.log('行游录　'+title+' 至 '+info.end+'　'+passed.length+'/'+marks.length+' 个起点，单帧最大水平转角 '+
  deg('yaw')+'°，俯仰变化 '+deg('pitch')+'°，眼高变化 '+mm(peak('rise'))+' mm，终点误差 '+fmt(peak('error')*1000)+' mm')
}
const guideSum=k=>guidedResults.reduce((s,r)=>s+r[k],0)
console.log('行游录 '+menu.chapters.length+' 线，'+guidedResults.length+'/'+options+' 个起点完成全程，'+
 fmt(guideSum('metres'))+' m，'+guideSum('frames')+' 帧')
for(const message of failed)console.error('未通过　'+message)
if(failed.length)process.exitCode=1
