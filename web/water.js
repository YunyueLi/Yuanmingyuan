// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'
import { Reflector } from 'three/examples/jsm/objects/Reflector.js'
import {swell} from './swell.js'
import {lightAxis,damp,amber,mist,overcast,fogPath} from './light.js'
export function pond(s,tone,preference,grids){
 // Aerial water colour comes from the actual navigation bed, not a sky swatch.
 const pulse=swell()
 let depthMap
 const bedMap=()=> {
   const {rows,cols,data}=grids.far
   const pixels=Uint8Array.from(data,z=>Math.min(255,Math.max(0,-z)))
   const tex=new T.DataTexture(pixels,cols,rows,T.RedFormat)
   tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true
   tex.needsUpdate=true;return tex
 }
 const plane=new T.PlaneGeometry(3024,2064);plane.translate(1014,-214,0)
 const shader={
  name:'福海湖光',
  uniforms:{tDiffuse:{value:null},color:{value:null},textureMatrix:{value:null},phase:{value:0},dusk:{value:0},farLake:{value:0}},
  vertexShader:`uniform mat4 textureMatrix;
  varying vec4 uvReflect; varying vec3 p;
  void main(){uvReflect=textureMatrix*vec4(position,1.);p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:fogPath+`uniform sampler2D tDiffuse,depthBed;uniform float fogLevel;uniform vec3 aerialFog;
  varying vec4 uvReflect; varying vec3 p;
  uniform vec4 cradle,trail[14];
  uniform vec3 lightAxis;uniform float damp,amber,mist,overcast;uniform float phase;uniform float dusk;uniform float farLake;
  float noise21(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float ripple(vec2 u){vec2 i=floor(u),f=fract(u);f=f*f*(3.-2.*f);return mix(mix(noise21(i),noise21(i+vec2(1,0)),f.x),mix(noise21(i+vec2(0,1)),noise21(i+1.),f.x),f.y)-.5;}
  void main(){
   vec3 dp=cameraPosition-p;float distanceToEye=length(dp); vec3 v=normalize(dp);vec2 a=p.xy*.98;
   float u=ripple(vec2(1.1,5.3)*a+vec2(phase*.25,phase*.48));
   float b=ripple(vec2(2.6,12.)*a-vec2(.12,.82)*phase);
   float r=(u+.39*b+.2*ripple(vec2(6.,22.)*a+phase*1.18));
   r+=.16*ripple(a*vec2(4.3,8.)+vec2(.51,-.43)*phase);
   r*=1.-smoothstep(42.,280.,distanceToEye)*.83;
   float basin=step(1.,p.z);float churn=0.;
   if(basin>.5){
     vec2 local=p.xy-vec2(1642.,510.);
     // The upper and lower pools meet real discharges at different positions.
     float rings=length(local);
     vec2 gap=p.xy-vec2(1771.,519.42);
     if(abs(gap.x)<3.&&abs(gap.y)<3.)churn=1.-smoothstep(.15,1.21,abs(length(gap)-1.68));
     if(abs(local.x)<7.4&&abs(local.y)<7.8){
       float band=length(local);
       churn=max(churn,exp(-2.*abs(band-1.16)));
       for(int j=0;j<6;j++){
         vec2 delta=vec2(local.x-(5.11847-1.248*float(j)),abs(local.y)-(1.5809888+.80984*float(j)));
         float len=length(delta);
         float pulse=exp(-2.46*len);
         r+=.31*pulse*sin(len*34.-phase*10.+float(j)+.84*u);
         churn=max(churn,pulse);
       }
     }
     r=r*.43+.082*sin(rings*21.-phase*5.)*exp(-rings*.29);
     r+=.16*ripple(local*vec2(8.4,7.1)+vec2(phase*.39,-phase*.58));
     r+=churn*(.84*ripple(local*vec2(21.,29.)+phase*1.3)+.62*b);
     u+=churn*(2.8*ripple(local*vec2(18.,17.)-phase*.9)+2.*r);
   }
   float wake=0.;
   if(cradle.w>.5&&distanceToEye<22.&&basin<.5){
     for(int j=0;j<14;j++){
       vec4 o=trail[j];
       float age=cradle.z-o.z;
       float delta=length(p.xy-o.xy)-(.47+1.18*age);
       float packet=o.w*(1.-smoothstep(.18,2.39,age))*smoothstep(0.,.16,age);
       wake+=packet*exp(-4.6*abs(delta))*cos(14.*delta);
     }
     r+=.16*wake;
   }
   float crest=clamp(1.-v.z+r*.064,.0,1.);
   float fr=.18+.78*pow(crest,3.7)+.08*basin*(1.-crest);
   vec2 distorted=uvReflect.xy/max(.0001,uvReflect.w)+vec2((.006*u+.005*b)*(1.-.35*dusk),(.029+.028*churn-.014*dusk)*r)*clamp(34./distanceToEye,.06,1.);
   vec2 texel=vec2(.00024,.00061); vec3 ref=texture2D(tDiffuse,clamp(distorted,.002,.998)).rgb*.5;ref+=.25*(texture2D(tDiffuse,clamp(distorted+texel,.002,.998)).rgb+texture2D(tDiffuse,clamp(distorted-texel,.002,.998)).rgb);
   // The solar lobe is evaluated independently below. Roll off isolated
   // highlights in the planar reflection, preserving the reflected hue.
   float peak=max(ref.r,max(ref.g,ref.b));
   if(peak>1.5)ref*=(1.5+(peak-1.5)/(1.+.7*(peak-1.5)))/peak;
   if(dusk>.01){
     // Resolve the finite footprint of a lamp on a rippled mirror. Average in linear light
     // before applying the response of the water, keeping the direct lamp itself unchanged.
     vec2 centre=clamp(distorted,.005,.995);
     vec2 stepX=vec2(.00105,.0002),stepY=vec2(-.00017,.00185);
     vec3 blur=textureLod(tDiffuse,centre,2.28).rgb*4.;
     blur+=2.*(textureLod(tDiffuse,centre+stepX,2.28).rgb+textureLod(tDiffuse,centre-stepX,2.28).rgb+
               textureLod(tDiffuse,centre+stepY,2.28).rgb+textureLod(tDiffuse,centre-stepY,2.28).rgb);
     blur+=textureLod(tDiffuse,centre+stepX+stepY,2.28).rgb+textureLod(tDiffuse,centre-stepX+stepY,2.28).rgb+
           textureLod(tDiffuse,centre+stepX-stepY,2.28).rgb+textureLod(tDiffuse,centre-stepX-stepY,2.28).rgb;
     blur*=.0625;
     ref=mix(ref,blur/(1.+.63*max(blur.r,max(blur.g,blur.b))),dusk);
   }
   vec3 lake=mix(vec3(.019,.073,.061),vec3(.009,.026,.043),dusk);
   lake+=vec3(.015,.036,.034)*basin*(1.-dusk);
   vec3 sky=mix(mix(vec3(.43,.68,.84),vec3(.90,.75,.55),amber*.65),vec3(.121,.181,.312),dusk);
   vec3 c=mix(lake*(1.+.34*r+.18*ripple(a*.31)),mix(ref*.91,sky,farLake),fr);
   vec3 h=normalize(v+lightAxis);
   float flash=pow(clamp(dot(normalize(vec3(.106*b,.127*r,1.)),h),0.,1.),390.);
   c+=vec3(3.8,2.49,1.25)*flash*(1.-dusk)*(1.-.85*damp)*(1.-.98*overcast);
   c=mix(c,mix(vec3(.63,.72,.78),vec3(.115,.161,.26),dusk),smoothstep(90.,1200.,distanceToEye)*.82);
   c+=vec3(.054,.068,.067)*max(0.,wake)*(1.-.79*dusk);
   float flight=smoothstep(53.,166.,cameraPosition.z);
   if(flight>0.){
     vec2 grid=(vec2(p.x+500.,820.-p.y)*.5+.5)/vec2(textureSize(depthBed,0));
     float depth=texture2D(depthBed,grid).r;
     float waterTint=.94+.11*ripple(a*.005)+.058*ripple(a*.031);
     vec3 pigment=mix(vec3(.087,.137,.075),vec3(.009,.045,.043),smoothstep(.01,.39,depth));
     float fresnel=.029+.82*pow(1.-max(v.z,0.),4.);
     vec3 watery=mix(pigment*waterTint,sky*.59,fresnel)*(1.-dusk*.79);
     float air=1.-exp(-pow(fogLevel*distanceToEye,2.));
     c=mix(c,mix(watery,aerialFog,air),flight);
   }
   float veil=throughMist(distanceToEye,p.z,cameraPosition.z,.012);
   c=mix(c,vec3(.53,.63,.67),mist*veil*.84);
   gl_FragColor=vec4(c,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`
 }
 const film=window.__gardenFilm?.width===1920||window.__gardenFilm?.width===3840||new URLSearchParams(location.search).has('negative')
 const width=film?2048:preference==='high'?1728:1280
 // Planes are constructed from the contours that generated the Blender coping.
 // Render other planes only in the primary camera, never in one another.
 let reflecting=false,turning=false
 const guardCam=new T.PerspectiveCamera(),ray=new T.Vector3(),relative=new T.Quaternion()
 let padded=false
 function covered(c){
   if(!padded||!guardCam.position.equals(c.position)||c.fov!==guardCam.fov||c.aspect!==guardCam.aspect)return false
   relative.copy(guardCam.quaternion).invert().multiply(c.quaternion)
   const sx=1/c.projectionMatrix.elements[0],sy=1/c.projectionMatrix.elements[5]
   for(const x of [-sx,sx])for(const y of [-sy,sy]){
     ray.set(x,y,-1).applyQuaternion(relative)
     if(ray.z>=0||Math.abs(ray.x)>-1.13*sx*ray.z||Math.abs(ray.y)>-1.09*sy*ray.z)return false
   }
   return true
 }
 const frustum=new T.Frustum(),view=new T.Matrix4(),clip=new T.Vector4()
 function mirror(geometry,z,span,loops=[]){
   const surface=new Reflector(geometry,{textureWidth:span,textureHeight:span*9/16,clipBias:.00012,multisample:film?4:preference==='high'?2:0,shader})
   const outlines=loops.map(row=>{
     const points=row.map(([x,y])=>new T.Vector3(x,y,z))
     return {points,box:new T.Box3().setFromPoints(points).expandByScalar(.05)}
   })
   surface.position.z=z
   const target=surface.getRenderTarget(),u=surface.material.uniforms,draw=surface.onBeforeRender
   target.texture.generateMipmaps=true
   target.texture.minFilter=T.LinearMipmapLinearFilter
   Object.assign(u,{trail:pulse.trail,cradle:pulse.cradle,depthBed:{value:null},fogLevel:{value:0},aerialFog:{value:new T.Color()},dusk:tone,lightAxis,damp,amber,mist,overcast})
   let changed=true,last=-5
   surface.onBeforeRender=function(r,scene,c){
     if(reflecting||u.farLake.value>=1||!changed&&u.phase.value-last<(z?.083:.085))return
     // At a fixed eye a planar mirror is invariant under rotation. Its stored
     // world-to-texture matrix still projects the new rays correctly. Reuse
     // only within the padded footprint. The moving water is shaded every frame.
     if(!z){
       if(turning&&u.phase.value-last<.045&&covered(c))return
       padded=turning
       if(padded){
         guardCam.copy(c,false)
         guardCam.projectionMatrix.elements[0]/=1.16
         guardCam.projectionMatrix.elements[5]/=1.16
         c=guardCam
       }
     }
     // The ten lower pools share a water level but not a single footprint.
     // Use their actual outlines in the eye frustum. Across a horizontal
     // mirror the virtual view reverses X; do not crop a near-plane crossing.
     if(outlines.length&&!film){
       frustum.setFromProjectionMatrix(view.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse))
       let l=1,b=1,h=0,t=0,intersects=false,near=false
       for(const loop of outlines){
         if(!frustum.intersectsBox(loop.box))continue
         intersects=true
         for(const p of loop.points){
           clip.set(p.x,p.y,p.z,1).applyMatrix4(view)
           if(clip.w<=c.near){near=true;break}
           const u=.5-.5*clip.x/clip.w,v=.5+.5*clip.y/clip.w
           l=Math.min(l,u);h=Math.max(h,u);b=Math.min(b,v);t=Math.max(t,v)
         }
       }
       if(!intersects)return
       target.scissorTest=!near
       if(!near){
         // Include displaced samples, the dusk kernel and the mip footprint.
         const w=target.width,y=target.height
         const x0=Math.floor(w*Math.max(0,l-.064)),y0=Math.floor(y*Math.max(0,b-.112))
         target.scissor.set(x0,y0,Math.ceil(w*Math.min(1,h+.064))-x0,Math.ceil(y*Math.min(1,t+.112))-y0)
       }
     }
     last=u.phase.value;changed=false;reflecting=true
     const active=planes.map(q=>q.mesh.visible)
     for(const q of planes)if(q.mesh!==surface)q.mesh.visible=false
     try{draw.call(this,r,scene,c)}finally{reflecting=false;planes.forEach((q,j)=>q.mesh.visible=active[j])}
   }
   s.add(surface)
   return {mesh:surface,z,u,refresh(){changed=true},target}
 }
 const planes=[mirror(plane,0,width)]
 for(const sets of YMY.basins||[]){
    const shapes=sets.map(row=>new T.Shape(row.map(([x,y])=>new T.Vector2(x,y))))
    const z=sets[0][0][2]+.005
    planes.push(mirror(new T.ShapeGeometry(shapes),z,film?width:Math.min(1280,width),sets))
 }
 return function(t,p,moved,economy,quality,helmsman,hulls,watch,reuse=false){
  const settle=turning&&!reuse
  turning=reuse&&!film&&!economy
  if(hulls)pulse.tick(t,helmsman,hulls,watch)
  else pulse.cradle.value.w=0
  const {x,y,z}=p
  if(!depthMap)depthMap=bedMap()
  for(const q of planes){
    q.u.depthBed.value=depthMap;q.u.fogLevel.value=s.fog.density;q.u.aerialFog.value.copy(s.fog.color)
    if(!film&&quality&&quality!==preference){
      const high=quality==='high',w=high?1728:1280
      q.target.samples=high?2:0;q.target.setSize(w,w*9/16);q.refresh()
    }
    const use=q.z===0||(!economy&&z<93&&Math.abs(y-510)<92&&(q.z>8?Math.abs(x-1694)<55:Math.abs(x-1708)<167))
    q.u.phase.value=t;q.u.farLake.value=economy?1:T.MathUtils.smoothstep(z,78,178)
    if(moved||settle||film)q.refresh()
    q.mesh.visible=use&&z>q.z+.005
  }
  if(quality)preference=quality
 }
}
export function heavens(scene,tone){
 const mesh=new T.Mesh(new T.SphereGeometry(41000,48,28),new T.ShaderMaterial({uniforms:{dusk:tone,damp,amber,mist,overcast,lightAxis},depthWrite:false,side:T.BackSide,
 // Infinity: project directions, then put the sky exactly at the clear depth.
 // The directional dome must also fill cameras with a short far clip.
 vertexShader:`varying vec3 v;void main(){v=position;gl_Position=(projectionMatrix*modelViewMatrix*vec4(position,1.)).xyww;}`,
 fragmentShader:`varying vec3 v;uniform vec3 lightAxis;uniform float dusk,amber,damp,mist,overcast;
 float hash(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
 void main(){
  vec3 r=normalize(v);
  float a=pow(max(.0,r.z),.49);
  float cs=max(0.,dot(r,lightAxis));
  float aureole=pow(cs,7.);
  vec3 humid=mix(vec3(1.02,1.23,1.35),vec3(1.51,1.04,.58),amber*(.42+.58*aureole));
  vec3 clear=mix(humid,mix(vec3(.061,.205,.54),vec3(.116,.227,.365),amber),1.-pow(1.-a,1.68));
  clear=mix(clear,vec3(.76,.93,1.02)*(.96-.39*a),damp*.82);
  vec3 sky=mix(clear,mix(vec3(.51,.315,.265),vec3(.014,.037,.111),min(1.,a*1.23)),dusk);
  vec2 p=r.xy/max(r.z+.092,.052)*vec2(1.6,2.8)+vec2(13.,3.);
  mat2 rot=mat2(.826,.564,-.564,.826);
  float cl=.0;float amp=.516;
  for(int i=0;i<6;i++){cl+=amp*n(p);amp*=.508;p=rot*p*2.14;}
  float ci=smoothstep(.45-damp*.19,.81,cl);
  vec3 cloud=mix(vec3(1.92,1.84,1.68),vec3(.63,.71,.77),smoothstep(.49,.86,cl));
  cloud*=mix(vec3(1.),vec3(1.09,.86,.64),amber*.73);
  sky=mix(sky,mix(cloud,vec3(.23,.215,.269),dusk),ci*smoothstep(.0,.1,r.z)*.85);
  float disk=smoothstep(.99996,.999989,cs);
  sky+=mix(vec3(1.,.91,.81),vec3(1.,.68,.34),amber)*(pow(cs,12.)*.85+pow(cs,130.)*1.34+pow(cs,650.)*1.32+disk*14.)*(1.-.52*ci)*(1.-dusk)*(1.-damp*.97);
  sky=mix(sky,vec3(.64,.73,.78)+.38*pow(cs,11.),mist*.73*(1.-.41*a));
  sky=mix(sky,vec3(.73,.79,.86)*(.83+.5*(1.-cl)-a*.33)+vec3(.34,.33,.30)*aureole,overcast);
  gl_FragColor=vec4(sky,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
 }`}))
 mesh.renderOrder=3;mesh.frustumCulled=false;scene.add(mesh);return mesh
}
