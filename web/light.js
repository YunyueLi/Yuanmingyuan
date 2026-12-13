// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'
// The sun vector is shared by the depth pass, sky, glazed roofs and lake.
export const lightAxis={value:new T.Vector3(-.95,.28,.32).normalize()}
export const damp={value:0},amber={value:1},mist={value:0},overcast={value:0}
export const hours=[
 {label:'申时',name:'斜阳',axis:[-.94,.24,.32],sun:4.31,bounce:1.07,color:0xffd396,sky:0xcfdded,earth:0xefbd8e,fog:0xdddad1,haze:.0030,amber:1},
 {label:'戌时',name:'上灯',axis:[-.89,.29,.28],sun:.28,bounce:.26,color:0x98b1ec,sky:0xa3c9ff,earth:0xcc987b,fog:0x485b78,haze:.0034,dusk:1},
 {label:'辰时',name:'雨霁',axis:[.80,-.22,.42],sun:.96,bounce:1.58,color:0xffefdc,sky:0xdee9f1,earth:0xbfc2b7,fog:0xb4c7cb,haze:.0078,wet:1},
 {label:'午时',name:'晴昼',axis:[-.47,-.56,.88],sun:3.55,bounce:1.02,color:0xffebcf,sky:0xc7e2fd,earth:0xffd6af,fog:0xc5d7de,haze:.00216},
 {label:'卯时',name:'晓雾',axis:[.967,.234,.146],sun:2.17,bounce:1.31,color:0xffcf92,sky:0xb3cadb,earth:0xbeb5a0,fog:0xbcc9ca,haze:.0101,amber:.61,mist:1},
 {label:'未时',name:'云阴',axis:[-.3,-.51,.86],sun:.19,bounce:1.83,color:0xf0f3fa,sky:0xd2dfed,earth:0xbeb4a2,fog:0xadbcc8,haze:.0058,overcast:1}
]
export function skyLight(sun,sky,fog,tone){
 const goal=new T.Vector3(),color=new T.Color()
 let density=0
 return function(id,height,t=1){
  const a=typeof id==='object'?id:hours[id]
  lightAxis.value.lerp(goal.fromArray(a.axis).normalize(),t).normalize()
  sun.position.copy(sun.target.position).addScaledVector(lightAxis.value,125)
  sun.intensity+=t*(a.sun-sun.intensity);sky.intensity+=t*(a.bounce-sky.intensity)
  for(const [dest,source] of [[sun.color,a.color],[sky.color,a.sky],[sky.groundColor,a.earth],[fog.color,a.fog]])dest.lerp(color.setHex(source),t)
  density+=t*(a.haze-density);fog.density=.000047+(.000163+density)/(1+Math.pow(Math.max(0,height)/119,2.05))
  for(const [cell,value] of [[tone,a.dusk],[damp,a.wet],[amber,a.amber],[mist,a.mist],[overcast,a.overcast]])cell.value+=((value||0)-cell.value)*t
 }
}

// Density falls exponentially above the lake. Integrate along the sightline.
// Keep the close shots (and the film exposures) calibrated to the low viewpoint.
export const fogPath=`
float throughMist(float d,float terrain,float eye,float sigma) {
  float a=max(0.,terrain-1.)/4.8;
  float b=max(0.,abs(eye)-1.)/4.8;
  float span=abs(a-b);
  float slab=span<.01?exp(-.5*(a+b)):exp(-min(a,b))*(1.-exp(-span))/span;
  return 1.-exp(-sigma*d*mix(1.,slab,smoothstep(4.,24.,abs(eye))));
}
`
