// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'
// Two ground footprints, one sampler. Red/green hold gap fractions for the
// upper and lower strata. Blue is the locally weighted crown top in metres.
// The inner field uses a 20 cm cell so a trunk and its contact are distinct.
export const underleaf={value:null}
export function treeCover(entries){
 const w=1536,h=w*2,buf=new Uint8Array(w*h*4)
 const dot=(x,y,r,strength,height,low,local)=>{
   const k=local?w/307.2:w/3072
   const u=(x+(local?154:500))*k-.5,v=(y+(local?202:1249))*k-.5
   const size=Math.max(r*k,1.16)
   if(u+size<0||u-size>w||v+size<0||v-size>w)return
   const b=1/(size*size),z=Math.min(255,Math.round(height*8)),offset=local?w*w:0
   const right=Math.min(w-1,Math.ceil(u+size)),top=Math.min(w-1,Math.ceil(v+size))
   for(let j=Math.max(0,Math.floor(v-size));j<=top;j++){
     const a=1-(j-v)*(j-v)*b
     for(let i=Math.max(0,Math.floor(u-size));i<=right;i++){
       const f=a-(i-u)*(i-u)*b
       if(f<=0)continue
       const index=4*(i+w*j+offset),amplitude=f*f*strength
       const dst=index+Number(low)
       const old=buf[dst]
       if(!low)buf[index+2]=Math.round((old*buf[index+2]+255*amplitude*z)/Math.max(.001,old+255*amplitude))
       buf[dst]=Math.round(old+(255-old)*amplitude)
     }
   }
 }
 for(const {key,name,instances} of entries){
   const patch=key==='forest'
   if(!patch&&!/^(Grove|Shore|Salix|Bank|Fan\.tree|Phyllostachys|修剪|水际叠石)/.test(name))continue
   if(/spray|tuft|dapple|gravel|lotus/.test(name))continue
   for(const {m,sphere} of instances){
     const [x,y,z]=m.elements.slice(12,15),r=sphere.radius
     const local=x>-175&&x<176&&y>-230&&y<126
     if(r>34||r<.22)continue
     const low=r<2.8, column=/cypress|修剪/.test(name)
     const scale=patch?.96:column?.71:low?1.18:.91
     const cx=patch?sphere.center.x:x,cy=patch?sphere.center.y:y
     const top=Math.max(z+.6,sphere.center.z+r*.86)
     for(let j=0;j<=(local?1:0);j++){
       dot(cx,cy,r*scale,low?.72:patch?.83:.77,top,low,j)
       if(!low&&!patch)dot(x,y,Math.min(r*.29,1.6),.9,0,true,j)
     }
   }
 }
 const field=new T.DataTexture(buf,w,h,T.RGBAFormat)
 field.minFilter=field.magFilter=T.LinearFilter
 field.needsUpdate=true;underleaf.value?.dispose();underleaf.value=field
}
export const lookup=/* glsl */`
uniform sampler2D underleaf;
vec2 shadeBelow(vec3 p){
 vec2 loc=(p.xy+vec2(154.,202.))/307.2;
 vec2 outer=(p.xy+vec2(500.,1249.))/3072.;
 vec2 margin=min(loc,1.-loc);
 vec3 f=texture2D(underleaf,vec2(outer.x,clamp(outer.y,.001,.999)*.5)).rgb;
 if(min(margin.x,margin.y)>0.){
   vec3 closeUp=texture2D(underleaf,vec2(loc.x,loc.y*.5+.5)).rgb;
   f=mix(f,closeUp,smoothstep(.01,.073,min(margin.x,margin.y)));
 }
 float space=f.b*31.875-p.z;
 return vec2(f.r*smoothstep(-.5,5.,space),f.g*(1.-smoothstep(.45,3.9,p.z)));
}
`
