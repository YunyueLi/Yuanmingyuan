// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'
import {lightAxis} from './light.js'

// Probe the buildings, sky, landscaping and masonry of the actual garden.
// Do not feed a probe back into itself through the lake's planar mirrors.
export function basinLight(scene,renderer,group,uniforms){
 const dir=new T.Vector3()
 let camera,zone=-1,last=-Infinity,value=0
 uniforms.court={value:null}
 return (p,t)=>{
   if(!renderer)return
   const side=p.x<1700?0:1,x=side?1771:1644
   if(Math.abs(x-p.x)>71||Math.abs(p.y-512)>66||p.z>49)return
   const changed=dir.distanceToSquared(lightAxis.value)>.014||Math.abs(value-uniforms.dusk.value)>.08
   if(side===zone&&(!changed||Math.abs(t-last)<.65))return
   if(!camera){
     const cube=new T.WebGLCubeRenderTarget(192,{type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter})
     camera=new T.CubeCamera(.13,44500,cube)
     uniforms.court.value=cube.texture
   }
   camera.position.set(x,side?514.5:509.48,side?4.2:3.37)
   const mirrors=scene.children.filter(o=>o.visible&&o.isReflector)
   const needed=renderer.shadowMap.needsUpdate
   try{
     group.visible=false
     for(const o of mirrors)o.visible=false
     renderer.shadowMap.needsUpdate=false
     camera.update(renderer,scene)
     dir.copy(lightAxis.value);zone=side;last=t;value=uniforms.dusk.value
   }finally{
     group.visible=true;renderer.shadowMap.needsUpdate=needed
     for(const o of mirrors)o.visible=true
   }
 }
}

// Optical response of a moving water column. Exit rays use a second interface.
// A wide lobe from bubbles and a narrow sun lobe react differently to breakup.
export const column=/* glsl */`
uniform samplerCube court;
uniform vec3 lightAxis;
uniform float dusk,overcast,damp;
varying vec3 eyeRay,surface,courseInfo;
varying float supply;
float scatterSeed(vec3 p){
 p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);
}
float eddy(vec3 p){
 vec3 u=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec3 x=vec3(1.,0.,0.);
 vec4 a=mix(vec4(scatterSeed(u),scatterSeed(u+x.yxz),scatterSeed(u+x.zyx),scatterSeed(u+x.yxx)),
            vec4(scatterSeed(u+x),scatterSeed(u+x.xxy),scatterSeed(u+x.xyx),scatterSeed(u+1.)),f.x);
 return mix(mix(a.x,a.y,f.y),mix(a.z,a.w,f.y),f.z)-.5;
}
void main(){
 if(supply<.002)discard;
 float distanceEye=length(eyeRay);
 vec3 V=eyeRay/max(.0001,distanceEye),N=normalize(surface);
 float id=courseInfo.x,t=courseInfo.y,phase=courseInfo.z;
 float angle=phase*1.87+sin(.52*phase+id);
 float visible=1.-smoothstep(1.07,5.24,fwidth(angle));
 vec3 waves=sin(N.zxy*6.8+vec3(1.11,.72,1.36)*phase);
 vec3 facets=sin(N.yzx*15.+waves*1.3+vec3(.91,1.45,1.)*angle);
 float crumble=smoothstep(.15,.96,t);
 vec3 vol=N*2.7+vec3(phase*.337,id*5.,phase*.049);
 float turbulence=eddy(vol);
 vec3 rough=vec3(turbulence,eddy(vol*1.87+4.63),eddy(vol*3.61));
 // Fine air pockets are anchored in stream coordinates; no screen noise.
 // Filter the smallest bubbles by projected footprint. The highest band
 // advects independently, so subpixel detail cannot flash on every frame.
 vec3 surfaceFlow=N*8.8+vec3(phase*.23,id*.37,phase*.17);
 float footprint=length(fwidth(surfaceFlow));
 float hair=eddy(surfaceFlow)*(1.-smoothstep(.5,2.,footprint));
 float bubbles=eddy(surfaceFlow*2.31+1.6*turbulence)*(1.-smoothstep(.26,1.,footprint));
 float glints=eddy(N*36.+vec3(phase*.29,id*2.,phase*.08)+.62*hair)*(1.-smoothstep(.14,.56,footprint));
 vec3 fractal=vec3(hair,bubbles,glints);
 float fizzle=dot(fractal,vec3(.32,.50,.18));
 
 float cell=.31*hair+waves.y*.25+.28*waves.x+.22*facets.z+.81*turbulence;
 float foam=clamp((.13+.32*crumble+.31*cell+.51*fizzle)*smoothstep(.065,.86,t),0.,1.);
 float shiver=phase*1.46+id*.8;
 vec3 sheets=sin(vec3(8.64,6.83,7.7)*N.yzx+shiver+3.2*waves.zxy);
 float roughness=(.37+.63*visible)*(.52+.48*smoothstep(.0,.23,t));
 N=normalize(N+roughness*((.16+.24*t)*waves+(.066+.104*t)*facets+.086*sheets));
 N=normalize(N+(rough+hair*vec3(.32,.52,.63))*(.93+.74*t)*roughness);
 N=normalize(N+.67*visible*fractal); N=faceforward(N,-V,N);
 vec3 R=reflect(-V,N);
 vec3 through=refract(-V,N,.75019);
 float f=.0204+.9796*pow(1.-min(1.,abs(dot(N,V))),5.);
 // Spherical local interface at the measured normal. Traverse the chord
 // and refract back out into the air, falling back to total reflection.
 vec3 exitNormal=normalize(2.*dot(through,N)*through-N);
 vec3 outgoing=refract(through,exitNormal,1.333);
 if(dot(outgoing,outgoing)<.001)outgoing=R;
 float lod=1.34+2.55*(1.-visible)+foam*1.24;
 vec3 tint=textureLod(court,outgoing,lod).rgb;
 vec3 incident=textureLod(court,R,lod).rgb;
 vec3 sky=vec3(.98,1.19,1.46)*(1.-.87*dusk);
 vec3 deep=vec3(.027,.078,.074)*(1.-.87*dusk);
 // Probe directions below the pool see water before the bottom of the basin.
 incident=mix(deep,incident,smoothstep(-.65,-.12,R.z));
 tint=mix(deep,tint,smoothstep(-.82,-.245,outgoing.z));
 float sun=max(0.,dot(lightAxis,R));
 float scatter=pow(max(0.,dot(-V,lightAxis)),4.);
 float hot=(.63*pow(sun,96.)+.37*pow(sun,26.))*(1.-.94*overcast)*(1.-.73*damp);
 vec3 white=vec3(.88,.94,.99)*(1.-.87*dusk);
 float cap=smoothstep(.135,.38,abs(R.z+.11*facets.x));
 float fineBand=.48+.52*sin(1.45*phase+9.8*N.z+3.56*waves.x);
 float top=smoothstep(.12,.71,outgoing.z+.18*facets.y);
 vec3 col=mix(tint*.36+(.021+.34*top)*sky,incident*.72+.18*sky,.23+.69*f);
 col*=.58+.48*cap+.41*fineBand+.41*hair;
 col+=sky*(.036+.22*fineBand)*smoothstep(.45,.78,abs(N.y));
 col=mix(col,white*(.81+.75*scatter),.69*foam);
 col+=vec3(5.4,4.1,2.92)*hot*(1.-dusk);
 float alpha=.128+.34*f+.33*foam+.43*hot+.23*fizzle;
 float breakup=smoothstep(.14,.85,t)*mix(.62,1.,visible);
 alpha*=mix(1.,(.09+.91*smoothstep(-.31,.30,.84*cell+.62*fizzle)),breakup);
 gl_FragColor=vec4(max(vec3(.0),col),supply*clamp(alpha,.009,.92));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`

export const aeration=/* glsl */`
uniform float clock,dusk,damp,overcast;
uniform vec3 lightAxis;
varying vec2 rel;
varying vec3 incident;
varying float amount,offset;
float random2(vec2 p){
 vec3 x=fract(vec3(p.xyx)*vec3(.1031,.0973,.1099));
 x+=dot(x,x.yxz+33.33);return fract((x.x+x.y)*x.z);
}
float froth(vec2 p){
 vec2 i=floor(p),a=fract(p);a=a*a*(3.-2.*a);
 return mix(mix(random2(i),random2(i+vec2(1,0)),a.x),mix(random2(i+vec2(0,1)),random2(i+1.),a.x),a.y);
}
void main(){
 vec2 p=rel;float d=length(p);
 vec2 tangent=p/max(.005,d);
 vec2 u=p*vec2(8.,10.)+offset;
 float body=froth(u+vec2(.43,-1.3)*clock);
 float filament=froth(3.35*u+body*1.65-vec2(2.13,-1.12)*clock);
 float fine=froth(11.4*u+filament*2.+vec2(.75,.83)*clock);
 float pulse=body*.41+filament*.36+fine*.23;
 float field=d+(.5-pulse)*.57;
 float bubbly=(1.-smoothstep(.11,.51,field))*smoothstep(.21,.61,pulse);
 float turbulence=(1.-smoothstep(.001,.28,d))*(.14+.32*fine);
 float rim=sin(51.*d-clock*10.9+offset+body*2.8);
 float wake=sin(38.*d-clock*8.6+offset+filament);
 float edge=(rim*.57+wake*.43)*(1.-smoothstep(.16,.93,d));
 vec3 N=normalize(vec3(tangent*edge*.29+(pulse-.5)*.25,1.));
 float spec=pow(max(dot(reflect(-normalize(incident),N),lightAxis),0.),110.)*(1.-.95*overcast)*(1.-.78*damp);
 vec3 c=mix(vec3(.025,.074,.068),vec3(.4,.59,.67),.5+.49*edge);
 c=mix(c,vec3(.95,1.01,.94)*(.56+.84*fine),clamp(bubbly+turbulence,0.,1.));
 c+=vec3(2.52,1.87,1.4)*spec;
 float alpha=clamp(bubbly*.76+.72*turbulence+abs(edge)*.133+spec*.29,0.,.92);
 gl_FragColor=vec4(c*(1.-.89*dusk),alpha*amount);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`
export const springTime={value:0}
