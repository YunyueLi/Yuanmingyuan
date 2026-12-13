// SPDX-License-Identifier: GPL-3.0-or-later
// Shared frame geometry for capture and "入画" in the gallery. All positions are metres.
const long=require('../source/itinerary.json'), short=require('../source/lakeside.json')
const premiere=require('../source/premiere.json')
const springs=require('../source/springs.json')
const sun=[[3,3,3,0,3,0,3,3,3,0,3,0,3,1],[3,0,3,3,3,1]]
const locations=[['gate','inner','hall','throne','three','shore','hallway','lotus','fuhai','fuhai','qichun','fountain','cascade','shore'],['roof','shore','hallway','hallway','lotus','shore']]
function pose(take,j,n,small){
 const [,,a,b,,night]=take
 const t=Math.min(1,Math.max(0,j/(n-1))), f=premiere.includes(take)?.19:small?.32:.49
 const u=small&&night?.44*t+.56*t*t*(3-2*t):t*(1-f)+f*t*t*(3-2*t)
 const xyz=a.map((x,h)=>x+(b[h]-x)*u)
 if(Array.isArray(take[11]))take[11].forEach((v,i)=>xyz[i]+=4*u*(1-u)*v)
 if(small&&night)xyz[1]-=.76*u*(1-u)
 return xyz
}
function sample(reel,seconds){
 const small=reel==='water',list=reel==='premiere'?premiere:reel==='springs'?springs:small?short:long
 let index=Math.max(0,Math.floor(seconds*24+.00001))
 for(let i=0;i<list.length;i++){
   const take=list[i],n=Math.round(take[1]*24)
   if(index<n||i===list.length-1)return {xyz:pose(take,index,n,small),lens:take[4],mode:take[7]??sun[+small][i],ev:take[6],id:take[8]??locations[+small][i]}
   index-=n
 }
}
module.exports={premiere,springs,long,short,pose,sun,sample}
