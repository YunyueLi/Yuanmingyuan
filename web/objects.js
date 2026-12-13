// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'
// Each study uses a pivot in the editable garden. Angles are constrained by
// the physical clearances around the object. Nothing is copied to a studio.
const folios=[
 ['莲房','万方安和南池','物候推演','荷花初绽时，花心的莲房已经成形。绕到侧面，可看见花丝围着淡黄的花托，莲子分嵌在凹穴里。','flora/README',[5.358,-26.208,1.262,5.142,-25.517,.699],28,1.65,.57,0],
 ['案头香炉','万方安和南明间','陈设推演','沿着炉耳看向案面。炉足将铜腹托起，背后隔扇的细棂把光分成一格一格。案上位置和尺度取自这次陈设设计。','research/万方安和',[8.24,-19.13,2.48,7.885,-18.46,2.14],25,.64,.38,.78],
 ['紫砂提梁壶','东岸值房北房','同类实物','扁圆腹，短弯流，弧形提梁在壶身分为三脚。器形参照故宫藏道光宜兴窑提梁壶，素钮与托盘是本次配设。','research/值房陈设',[43.61,23.70,2.50,43.09,24.15,2.154],30,.83,.45,.86],
 ['圆光罩','万方安和北连宇','建筑图档','圆洞在这里收住视线。稍稍转向一边，隔扇、立柱和另一重房间会在圆内错开。格心细部按同类木作推演。','research/万方安和',[.19,10.04,2.63,0,5.35,2.56],48,.31,.14,.55],
 ['御门匾额','大宫门南檐','题字推演','由额枋下仰望门额。转到斜侧可见匾框与凸起的字面。此处使用楷体转成的立体字，未获原匾笔迹。','research/大宫门',[277.4,-578.2,4.1,279,-568.5,7.3],24,.49,.28,.19],
 ['孔雀羽屏','正大光明殿明间','纹饰推演','中扇略高，侧扇逐次向内收。金边之内，蓝绿两色的羽眼顺着翎轴展开。扇数、镶边与羽眼纹样按室内尺度推演。','research/正大光明',[279.65,-457.6,4.44,279,-449.13,5.04],33,.42,.18,.75],
 ['三孔石桥','方壶胜境迎薰亭','桥跨推演','从水面看券洞与台岸的衔接。石桥引向北面的宜春殿。三孔取自桥梁图文，逐块券石的尺度和水面高度仍待校核。','research/方壶胜境',[1218,517.5,1.64,1242,531,2.8],32,.14,.12,.1],
 ['御座团龙','正大光明殿御座东侧','同类实物','从座前侧望，螭纹、团龙与盘金绣垫叠在孔雀羽屏之前。龙纹、髹饰和座垫纹样取自同类清宫家具的推演。','research/正大光明',[280.313,-452.701,4.234,278.705,-450.228,4.202],23,.37,.15,.54],
 ['甪端','正大光明殿西侧几案','陈设推演','兽首昂起，独角下有弯曲双耳。兽身与座下木几分开制作。陈设位置和造型借鉴清宫同类器物。','research/正大光明',[277.912,-452.57,4.279,277.536,-451.04,4.24],25,.44,.19,.55],
 ['檐铃','海岳开襟正楼东南角','清代同类实物','桥钮连着悬钩，方形铃壁下部镂空，内有铃舌。依清代同类实物比照制作，此处原悬何式尚不可考。','research/檐铃',[1539.301,190.481,8.847,1537.375,192.62,9.166],17,.78,.25,.27],
 ['十二时辰','海晏堂西侧水池','铜版画与推演','十二座生肖沿池分列。循水线看向高处的贝壳与曲梯。眼前取十二处同时喷水的时刻，兽首细部和水柱弧度含推演。','research/西洋楼',[1617,510,3.45,1643,510,4.65],40,.4,.18,.15],
 ['午马','海晏堂池南','存世铜首比照','从眼侧观察眉骨、分缕的鬃毛和鼻孔内缘。口中的出水管按展示需求配制。','research/生肖水法',YMY.plates['午马'].slice(0,2).flat(),28,.61,.28,.12],
 ['木齿交接','蓄水楼东水车房','传动推演','一对直交的木轮将转动传到连杆。近处是铜箍和榫齿。原机械的齿数与轮径尚待考证。','research/机汲与锡海',YMY.plates['汲水轮'].slice(0,2).flat(),29,.29,.17,1.11],
 ['花鸟座屏','绮春园迎晖殿','陈设推演','座屏朝向南面的明间。绕过屏侧，门内的光影逐渐收窄。绣饰与尺度取意于清代宫廷陈设。','research/绮春园新景',YMY.plates['堂内'].slice(0,2).flat(),27,.26,.12,.78],
 ['叶式洗','杏花春馆春雨轩','馆藏比照','沿仿哥釉的卷边看向浅水。器长十七点七厘米，仿故宫藏清乾隆叶式洗。陈设位置据案面推演。','research/近邻',YMY.plates['叶式洗'].slice(0,2).flat(),29,.61,.35,.72],
 ['荷心','万方安和南池西缘','中国莲','绕到花瓣旁，内侧细长的雄蕊聚拢在花托周围。镜位贴近荷塘的真实花枝。','research/荷塘',YMY.plates['荷心'].slice(0,2).flat(),18.9,.91,.31,.07],
 ['青房','万方安和南池西缘','中国莲','青果嵌在花托中。开花、结实处于不同阶段的植株在这片荷塘中并存。','research/荷塘',YMY.plates['青房'].slice(0,2).flat(),15,.66,.24,.12],
 ['荷脉','万方安和南池西缘','中国莲','沿着盾形叶面转动，叶脉从叶柄处向外展开。水珠在蜡质叶面上隆起，透过水珠可以看见下方的叶脉。','research/荷塘',YMY.plates['荷脉'].slice(0,2).flat(),11.9,.77,.24,.23],
 ['鹿与水法','大水法南侧','铜版画与推演','从御座一侧望去，水柱在鹿角与群犬之间交会。石龛后的高墙遮住水路，前后两层建筑从这里叠在一起。','research/西洋楼',[1771,499,4.0,1771,519,5.31],39,.34,.2,.08]
]
const $=id=>document.getElementById(id)
const clamp=T.MathUtils.clamp
export function studies(camera,stage,m,show,exit){
 const panel=$('cabinet'),pivot=new T.Vector3(),delta=new T.Vector3()
 let index=0,frame,radius,bearing,rise,az,el,fov,before,turn,tilt,zoom,drag,showing=false
 function open(){
  if(showing)return
  showing=true
  before={p:m.p.clone(),active:m.active,fov:camera.fov,near:camera.near,rotation:camera.quaternion.clone(),ev:$('ev').value}
  m.stop();m.active=false;document.exitPointerLock?.()
  document.body.classList.add('reading');panel.hidden=false
  let d=Infinity,best=0
  for(const [i,item] of folios.entries()){
   const s=m.p.distanceToSquared(new T.Vector3(...item[5]))
   if(s<d){best=i;d=s}
  }
  choose(best);$('returnView').focus({preventScroll:true})
 }
 function choose(i){
  index=(i+folios.length)%folios.length
  const [name,place,kind,text,doc,view,angle,limit,vertical,exposure]=folios[index]
  frame=folios[index]
  $('objName').textContent=name;$('objPlace').textContent=place;$('objKind').textContent=kind
  $('objText').textContent=text;$('objDoc').href=doc+'.md'
  $('objNo').textContent=String(index+1).padStart(2,'0')+'　/　'+String(folios.length).padStart(2,'0')
  $('ev').value=exposure
  pivot.set(...view.slice(3));delta.set(...view).sub(pivot)
  radius=delta.length();bearing=Math.atan2(delta.x,-delta.y);rise=Math.asin(delta.z/radius)
  turn=az=tilt=el=0;fov=zoom=angle;drag=null
  show();step(0);panel.classList.remove('revealed');void panel.offsetWidth;panel.classList.add('revealed')
 }
 function step(dt){
  const k=1-Math.exp(-dt*19)
  az+=(turn-az)*k;el+=(tilt-el)*k;fov+=(zoom-fov)*k
  const a=bearing+az,b=clamp(rise+el,Math.asin(clamp((.24-pivot.z)/radius,-1,1)),1.43)
  delta.set(Math.sin(a)*Math.cos(b),-Math.cos(a)*Math.cos(b),Math.sin(b))
  m.p.copy(pivot).addScaledVector(delta,radius);camera.lookAt(pivot)
  camera.fov=fov;camera.near=radius<3?.01:.037
  camera.setViewOffset(innerWidth,innerHeight,-innerWidth*.125,0,innerWidth,innerHeight)
  camera.updateProjectionMatrix()
 }
 function close(){
  if(!showing)return
  showing=false;panel.hidden=true;document.body.classList.remove('reading')
  m.p.copy(before.p);camera.quaternion.copy(before.rotation);camera.fov=before.fov;camera.near=before.near;camera.clearViewOffset()
  $('ev').value=before.ev;m.active=true;before=null;drag=null;exit()
 }
 $('returnView').onclick=close
 $('prevObj').onclick=()=>choose(index-1)
 $('nextObj').onclick=()=>choose(index+1)
 stage.addEventListener('pointerdown',e=>{
   if(!showing)return
   stage.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,turn,tilt]
 })
 stage.addEventListener('pointermove',e=>{
   if(!showing||!drag)return
   turn=clamp(drag[2]-(e.clientX-drag[0])*.005,-frame[7],frame[7])
   tilt=clamp(drag[3]+(e.clientY-drag[1])*.004,-frame[8],frame[8])
 })
 stage.addEventListener('lostpointercapture',()=>drag=null)
 stage.addEventListener('wheel',e=>{
   if(!showing)return
   zoom=clamp(zoom+clamp(e.deltaY,-90,90)*.061,frame[6]*.54,frame[6]*1.39)
 },{passive:true})
 window.addEventListener('keydown',e=>{
   if($('library').open||!showing||e.metaKey||e.ctrlKey)return
   e.stopImmediatePropagation()
   if(e.key==='Tab')return
   if(['Enter',' '].includes(e.key))return
   e.preventDefault()
   if(e.key==='Escape'||e.code==='KeyV')close()
   if(e.code==='ArrowRight')choose(index+1)
   if(e.code==='ArrowLeft')choose(index-1)
 },true)
 return {open,step,get pivot(){return pivot},get focus(){return radius},get active(){return showing},restore(){if(showing)close()}}
}
