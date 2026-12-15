// SPDX-License-Identifier: GPL-3.0-or-later
import {premiere,sample} from './track.cjs'
import {destinations} from './motion.js'
// Resolve a photograph against the Blender camera table, never against its rendered pixels.
const districts={'斜堤':'fan','扇面湖':'fan','东荷':'eastLake','扇湖风荷':'eastLake','西岸':'stele','正觉寺':'temple','文殊亭':'wisdom','天王殿':'temple','正觉殿':'temple','骑狮文殊':'wisdom','寺额':'temple','殊像阁':'wisdom','庭柏':'temple','京西山水':'west','荷脉':'lotus','荷汀并影':'lotus','叶式洗':'xing','荷心':'lotus','青房':'lotus','东夹道':'gate','藤岸':'shore','春雨轩':'xing','涧壑余清':'xing','蕙气清阴':'xing','杏岛木桥':'xing','绮春园宫门':'qGate','月牙河':'qGate','迎晖殿':'yinghui','堂内':'yinghui','汲水轮':'pump','水车房':'pump','锡海':'cistern','午马':'fountain','丑牛':'fountain','水力钟':'fountain','大宫门':'gate','出入贤良':'inner','正大光明':'hall','御座团龙':'throne','殿内宝座':'throne','奉三无私':'three','蓬岛瑶台':'fuhai','方壶胜境':'heaven','引桥':'heaven','方一桥':'heaven','海岳湖面':'moonBoat','海岳开襟':'changchun','海晏堂':'fountain','大水法':'cascade','鉴碧亭':'qichun','汀芷':'qichun','檐铃':'changchun','铜铎云纹':'changchun','方一桥水口':'heaven','桥下':'heaven','三园':'sky'}
const nearby={2:'roof',4:'hallway',6:'lotus',12:'shore',18:'hallway',20:'hallway',24:'shore',27:'shore',31:'hallway',37:'pond',41:'east',47:'east',48:'east'}
export function takePosition(params){
 let frame,href
 const reel=params.get('reel'),photo=params.get('still'),seconds=Number(params.get('t'))||0
 if(reel==='premiere'||reel==='springs'||reel==='water'||reel==='film'){
   frame=sample(reel,seconds)
   href='gallery.html?t='+encodeURIComponent(seconds)+'#'+reel
 }else if(photo&&Object.hasOwn(window.photographs,photo)){
   const night=photo.startsWith('dusk-'),name=photo.replace('dusk-','')
   if(Object.hasOwn(window.viewpoints,name)){
     const [p,q,lens]=window.viewpoints[name]
     frame={xyz:[...p,...q],lens,mode:['汀芷','鉴碧亭','海岳开襟','海岳湖面'].includes(name)?0:3,id:districts[name]||'changchun',ev:['殊像阁','骑狮文殊'].includes(name)?.58:name==='殿内宝座'?.22:name==='荷脉'?.47:['荷心','青房','荷汀并影'].includes(name)?.37:name==='叶式洗'?.77:name.includes('御座')?.43:['汲水轮','水车房'].includes(name)?1.1:['蕙气清阴','堂内'].includes(name)?.68:0}
   }else{
     const camera=YMY.cameras.find(a=>parseInt(a[0])===Number(name))
     if(!camera)return
     const [,p,v,lens]=camera
     frame={xyz:[...p,...v.map((x,j)=>p[j]+x*4)],lens,mode:night?1:3,id:nearby[name]||'shore',ev:night?.55:[4,20,31,48].includes(+name)?.7:0}
   }
   href='gallery.html#photo-'+encodeURIComponent(photo)
   const take=!night&&premiere.find(row=>row[13]?.plate?.[0]===name)
   if(take){frame.mode=take[7];frame.ev=take[6]}
   else if(!night){
     const still=premiere.flatMap(row=>row[13]?.companionPlates||[]).find(p=>p.plate[0]===name)
     if(still){frame.mode=still.mode;frame.ev=still.ev}
   }
   const stillFrame=!night&&premiere.find(row=>row[13]?.printView?.[0]===name)
   if(stillFrame&&frame){frame.id=stillFrame[8];frame.mode=stillFrame[7];frame.ev=stillFrame[6]}
 }
 if(!frame)return
 const {xyz,lens,mode,ev,id}=frame
 const place=destinations.find(a=>a.id===id)
 const fov=360/Math.PI*Math.atan(18/(lens*(innerWidth/innerHeight)))
 const stop={...place,mode:'fly',view:[...xyz,fov]}
 if(Object.hasOwn(frame,'filmBoat'))stop.filmBoat=frame.filmBoat
 const back=document.getElementById('backToFrame')
 back.href=href;back.textContent=reel?'回到影片':'回到原图';back.hidden=false
 return {stop,mode,ev,seconds:reel?seconds:0}
}
