// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'

// Single 3-D lookup shared by the direct and reflected camera. The atlas is
// sampled in garden coordinates and contains no camera-dependent colour.
export const room={irradiance:{value:null},useRoom:{value:1}}
export async function loadDaylight(){
 const data=window.diffuseLight
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(data):Uint8Array.from(atob(data),c=>c.charCodeAt(0))
 const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
 const buf=new Uint8Array(await new Response(stream).arrayBuffer())
 if(buf.length!==352*360*32*4)throw Error('室内天光数据不完整')
 const t=new T.Data3DTexture(buf,352,360,32)
 t.minFilter=t.magFilter=T.LinearFilter
 t.format=T.RGBAFormat;t.needsUpdate=true
 room.irradiance.value=t;delete window.diffuseLight
}
// A small binary spatial index. The rare overlapping edge cells blend across
// the boundary, avoiding hard seams in the room and in its reflected image.
function regions(items){
 const box=items.reduce((b,[x,y,s])=>[Math.min(b[0],x-44*s),Math.min(b[1],y-36*s),Math.max(b[2],x+44*s),Math.max(b[3],y+36*s)],[1e4,1e4,-1e4,-1e4])
 const [l,b,r,t]=box.map(n=>n.toFixed(3))
 let inner
 if(items.length===1){
   const [x,y,s,i]=items[0]
   inner=`vec3 q=(p-vec3(${x.toFixed(3)},${y.toFixed(3)},0.))/${s.toFixed(3)}+vec3(44.,36.,0.);
     vec3 edge=min(q,vec3(88.,72.,32.)-q);
     float w=smoothstep(.55,6.,min(edge.x,edge.y))*smoothstep(0.,3.,edge.z);
     vec3 uv=clamp(q+normal*.69,vec3(.51),vec3(87.49,71.49,31.49));
     vec3 e=texture(irradiance,(uv+vec3(${i%4*88}.,${Math.floor(i/4)*72}.,0.))/vec3(352.,360.,32.)).rgb;
     incident=mix(incident,e,w);`
 }else{
   const axis=box[2]-box[0]>box[3]-box[1]?0:1
   items.sort((a,b)=>a[axis]-b[axis])
   const mid=items.length>>1
   inner=regions(items.slice(0,mid))+regions(items.slice(mid))
 }
 return `if(p.x>${l} && p.x<${r} && p.y>${b} && p.y<${t}){${inner}}\n`
}
export const indirect=`
 uniform highp sampler3D irradiance;
 uniform float useRoom;
 vec3 shelter(vec3 p,vec3 normal){
   vec3 incident=vec3(1.);
   if(useRoom>.001 && p.z<28. && p.z>.0){
     ${regions(window.enclosures.map(([x,y,s],i)=>[x,y,s,i]))}
   }
   return incident;
 }`

// Low-pass metering in world space. No frame luminance is read back. A sliver
// of sun, turning in place, and moving water cannot make the exposure pump.
export function adaptation(){
 const from=new T.Vector3(1e6,0,0)
 let ev=0
 function read(x,y,z){
    const a=room.irradiance.value.image.data
    let light=1
    for(let i=0;i<window.enclosures.length;i++){
      const [u,v,s]=window.enclosures[i]
      const p=(x-u)/s+43.5,q=(y-v)/s+35.5,r=z/s-.5
      const fade=T.MathUtils.smoothstep(Math.min(p,87-p,q,71-q,r,31-r),0,6)
      if(!fade)continue
      const off=Math.floor(p)+88*(i%4)+352*(Math.floor(q)+72*Math.floor(i/4)+360*Math.floor(r))
      let sum=0
      const px=p%1,py=q%1,pz=r%1
      for(let k=0;k<2;k++)for(let j=0;j<2;j++)for(let h=0;h<2;h++)
       sum+=(h?px:1-px)*(j?py:1-py)*(k?pz:1-pz)*a[4*(off+h+352*(j+360*k))+1]/244
      light+=fade*(sum-light)
    }
    return light
 }
 return (p,dt,freeze,night)=>{
    if(freeze)return ev
    const {x,y,z}=p
    let g=0
    if(z<28&&z>0){
      const l=(read(x,y,z)*2+read(x-.85,y,z)+read(x+.85,y,z)+read(x,y-.85,z)+read(x,y+.85,z))/6
      g=.77*(1-T.MathUtils.smoothstep(l,.025,.65))*(1-.53*night)
    }
    const alpha=from.distanceToSquared(p)>24?1:1-Math.exp(-dt*(g>ev?1.73:2.81))
    from.copy(p);ev+=alpha*(g-ev)
    return ev
 }
}
