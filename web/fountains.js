// SPDX-License-Identifier: GPL-3.0-or-later
import {basinLight,column,aeration,springTime} from './whitewater.js'
import * as T from 'three'
import {lightAxis} from './light.js'
// Each outlet follows the Blender centreline. Emission changes reach the pool
// after sqrt(8*rise/g) seconds. Water already in flight continues after cut-off.
export function fountains(scene,tone,renderer){
 const lines=YMY.jets
 if(!lines?.length)return ()=>{}
 const verts=[],indices=[],drop=[],flux=[],impacts=[],impactFaces=[],wave=[]
 let seed=31
 const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
 for(const [id,[a,b,h,r]] of lines.entries()){
   const p=new T.Vector3(...a),v=new T.Vector3(...b).sub(p)
   const up=new T.Vector3(0,0,1),right=v.clone().cross(up).normalize()
   if(!right.lengthSq())right.x=1
   const count=id<12?408:80,n=id<12?24:9
   const duration=Math.sqrt(8*h/9.81)
   for(let i=0;i<=count;i++){
     const t=i/count,pt=p.clone().addScaledVector(v,t);pt.z+=4*t*(1-t)*h
     let tangent=v.clone();tangent.z+=4*h*(1-2*t)
     const top=right.clone().cross(tangent).normalize()
     const base=verts.length/3
     for(let j=0;j<n;j++){
       // Q = area × speed. The stream narrows as it accelerates towards the basin.
       const angle=j*2*Math.PI/n
       const contraction=Math.sqrt(Math.hypot(v.x,v.y,v.z+4*h)/Math.max(tangent.length(),1.45))
       const size=r*contraction*(id<12?1.15-.15*Math.min(1,t*23):1)*(1.+(.019+.045*t)*Math.sin(3*angle+17*t+id)+(.018+.071*t)*Math.sin(5*angle+51*t+id*1.7))
       verts.push(...pt.clone().addScaledVector(right,size*Math.cos(angle)).addScaledVector(top,size*Math.sin(angle)).toArray())
       flux.push(id,t*duration,t)
       let k=base+j,l=base+(j+1)%n
       if(i)indices.push(k-n,l-n,l,l,k,k-n)
     }
   }
   // The surface peels into smaller ligaments around the dense core.
   // Keep their phase independent of the centreline and of the point spray.
   if(id<32)for(let arm=0;arm<4;arm++){
     const rotation=rand()*6.283,delay=.07+.14*rand()
     const drift=(.78+rand()*.72)*r,angle=arm*1.5708+rotation
     for(let i=0;i<=112;i++){
       const t=delay+(1-delay)*i/112
       const f=(t-delay)/(1-delay)
       const anchor=p.clone().addScaledVector(v,t)
       anchor.z+=4*t*(1-t)*h
       const tangent=v.clone();tangent.z+=4*h*(1-2*t)
       const radial=right.clone().cross(tangent).normalize()
       const ang=angle+f*3.16+.21*Math.sin(17*f+angle)
       const shift=drift*(.37+f*1.2+.14*Math.sin(11*f+rotation))
       anchor.addScaledVector(radial,shift*Math.cos(ang)).addScaledVector(right,shift*Math.sin(ang))
       const start=verts.length/3
       for(let j=0;j<7;j++){
         const a=6.283185*j/7,w=r*(.07+.148*Math.sin(Math.PI*f))*(.74+.34*Math.cos(33*f+arm))
         const pt=anchor.clone().addScaledVector(right,w*Math.sin(a)).addScaledVector(radial,w*Math.cos(a))
         verts.push(...pt.toArray());flux.push(id,t*duration,t+arm+1)
         const k=start+j,l=start+(j+1)%7
         if(i)indices.push(k-7,l-7,l,l,k,k-7)
       }
     }
   }
   // Each crown has its own contact point and trajectory delay. Short
   // cascades on the scallop stair retain only their tight spray envelope.
   const N=id<12?48:22,L=id<12?28:12,size=id<12?.78:id<22?.245:id<96?.31:id<117?.22:.058
   for(let i=0;i<=L;i++)for(let k=0;k<N;k++){
    const theta=k*2*Math.PI/N,dist=size*(.015+.985*i/L)
    const j=impacts.length/3,l=k===N-1?j-k:j+1
    impacts.push(b[0]+dist*Math.cos(theta),b[1]+dist*Math.sin(theta),b[2]+.007)
    wave.push(id,duration,theta,i/L)
    if(i)impactFaces.push(j-N,j,l,l,l-N,j-N)
   }
   for(let j=0;j<(id<12?5560:id<32?1000:240);j++)drop.push(...a,...b,h,rand(),rand(),rand(),rand(),r,id)
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setIndex(indices);g.computeVertexNormals()
 g.setAttribute('course',new T.Float32BufferAttribute(flux,3))
 const group=new T.Group(),clock={value:0}
 // Preserve pulse history when a visitor changes the hour before a jet lands.
 // Start fully open. Each valve tracks the time and direction of the last local change.
 const valves=Array.from({length:12},()=>new T.Vector4(-10,-10,-10,-10))
 const back=valves.map(v=>v.clone()),state=new Float32Array(12).fill(1)
 const uniforms={clock,dusk:tone,lightAxis,valves:{value:valves},back:{value:back},level:{value:state}}
 const gate=`uniform float clock;uniform vec4 valves[12],back[12];uniform float level[12];
 float feed(float id,float delay){
   if(id>11.5)return 1.;
   int k=int(id+.5);
   vec4 a=smoothstep(vec4(0.),vec4(.105),valves[k]+delay+.105-clock);
   vec4 b=smoothstep(vec4(0.),vec4(.105),back[k]+delay+.105-clock);
   float past=dot(a+b,vec4(1.,-1.,1.,-1.));
   return mix(level[k],1.-level[k],clamp(past,0.,1.));
 }`
 const refresh=basinLight(scene,renderer,group,uniforms)
 const mat=new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,side:T.DoubleSide,
 vertexShader:gate+`attribute vec3 course;varying vec3 eyeRay,surface,courseInfo;varying float supply;
 void main(){
   supply=feed(course.x,course.y);
   float thread=floor(course.z-.00001);float t=course.z>1.?course.z-thread:course.z;thread=max(0.,thread);
   float seed=course.x*3.44+thread*13.2;
   // Advected surface waves follow the velocity of the column.
   float phase=course.y*112.-clock*17.37+seed;
   float turn=course.y*16.33-clock*6.2+seed;
   float breakup=smoothstep(.08,1.,t);
   vec3 ripple=sin(vec3(phase,turn,turn*1.83)+normal.zxy*4.16);
   vec3 drift=vec3(cos(turn),sin(1.3*turn+seed),.55*sin(turn*.68+seed));
   vec3 bend=drift*(thread>.5?.018:.011)*breakup;
   float wave=dot(ripple,vec3(.5,.25,.25))+.63*sin(phase*1.31+5.7*normal.x);
   wave+=.24*sin(phase*2.4+normal.y*7.+ripple.z*4.1);
   bend+=vec3(.0038,.0042,.0036)*ripple.zxy*smoothstep(.003,.15,t);
   float radius=course.x<11.5?.024:course.x<116.5?.021:.012;
   float breakupRate=thread>.5?.15:1.;
   // Preserve a connected, tapered liquid core even in the fastest reach.
   float shear=(.029+.244*breakup+.046*smoothstep(.012,.17,t))*wave-.136*breakup-.31*(1.-supply);
   shear=max(-.405,shear);
   vec3 pos=position+normal*radius*breakupRate*shear+bend;
   if(thread>.5)supply*=.81*smoothstep(-.63,.42,sin(.33*phase)+.33*wave); 
   eyeRay=cameraPosition-pos;
   surface=normal+.16*breakup*ripple;
   courseInfo=vec3(course.x,t,phase);
   gl_Position=projectionMatrix*modelViewMatrix*vec4(pos,1.);
 }`,fragmentShader:column})
 const arcs=new T.Mesh(g,mat);arcs.renderOrder=1;group.add(arcs);scene.add(group)
 // Transmit both interfaces and the spray before writing lens depth. An
 // early depth write can cut the back of the stream at each triangle seam.
 const depth=new T.ShaderMaterial({uniforms,vertexShader:mat.vertexShader,
    transparent:true,side:T.DoubleSide,colorWrite:false,depthWrite:true,
    fragmentShader:`varying float supply;void main(){
       if(supply<.36) discard;
       gl_FragColor=vec4(0.);
    }`})
 depth.forceSinglePass=true
 const mask=new T.Mesh(g,depth);mask.renderOrder=3;group.add(mask)
 const pool=new T.BufferGeometry()
 pool.setAttribute('position',new T.Float32BufferAttribute(impacts,3))
 pool.setAttribute('wave',new T.Float32BufferAttribute(wave,4));pool.setIndex(impactFaces)
 const swash=new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,side:T.DoubleSide,
 vertexShader:gate+`attribute vec4 wave; varying vec2 rel;varying vec3 incident;varying float amount,offset;
 void main(){
   float d=wave.w,theta=wave.z;
   float t=clock-wave.y;
   offset=wave.x*5.72;
   rel=d*vec2(cos(theta),sin(theta));
   float size=wave.x<11.5?1.:wave.x<116.5?.53:.105;
   float stream=feed(wave.x,wave.y+.56*d*size);
   float ring=sin(29.*d-9.2*t+offset);
   float noise=sin(rel.x*27.+t*9.2+offset)*sin(rel.y*31.+t*7.17);
   float mound=exp(-22.*d*d);
   vec3 pos=position;
   pos.z+=size*stream*((.024+.016*noise)*mound+.0048*ring*(1.-d));
   amount=stream*(1.-smoothstep(.58,.96,d));incident=cameraPosition-pos;
   gl_Position=projectionMatrix*modelViewMatrix*vec4(pos,1.);
 }`,fragmentShader:aeration})
 swash.forceSinglePass=true
 const contact=new T.Mesh(pool,swash);contact.name='入水处的水冠与涟漪'
 group.add(contact)
 const spray=new T.BufferGeometry()
 const buf=new T.InterleavedBuffer(new Float32Array(drop),13)
 for(const [k,n,i] of [['position',3,0],['end',3,3],['rise',1,6],['dust',4,7],['r',1,11],['outlet',1,12]])spray.setAttribute(k,new T.InterleavedBufferAttribute(buf,n,i))
 // Droplets retain their emission phase and tangent velocity. During
 // a valve change the crown decays only after the last water reaches it.
 uniforms.viewport={value:720}
 const sunlit=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms,
 vertexShader:gate+`
 attribute vec3 end;attribute float rise,outlet,r;attribute vec4 dust;
 uniform float viewport;uniform vec3 lightAxis;
 varying vec4 weight;varying vec2 speed;
 void main(){
   float duration=sqrt(8.*rise/9.81);
   float t=fract(clock/duration+dust.x);
   float age=t*duration;
   float az=dust.y*6.283185;
   vec2 dir=vec2(cos(az),sin(az));
   vec3 axis=end-position;vec3 velocity=axis;
   velocity.z+=4.*rise*(1.-2.*t);
   velocity/=duration;
   vec3 p=mix(position,end,t);p.z+=4.*rise*t*(1.-t);
   float width=r*(.025+.129*pow(dust.w*2.4,2.));
   float influence=smoothstep(.004,.27,t);
   // A faster parcel leaves the surface at a different angle, then
   // follows gravity from its release time with the inherited velocity.
   float release=.003+dust.w*1.74;
   float dt=max(0.,t-release)*duration;
   float dispersion=(.016+.415*pow(dust.z,3.6))*min(1.,r*48.);
   vec3 drift=vec3(dir,dust.x-.43)*dispersion;
   p.xy+=dir*r*(.74+.96*dust.w);
   p+=drift*dt;velocity+=drift;
   float alpha=.36;
   if(dust.w>.46){
      float impulse=min(1.1,r/.022);
      float h=(.002+.245*pow(dust.z,4.2))*impulse;
      float flight=sqrt(8.*h/9.81);
      t=fract(clock/flight+dust.x);
      float spread=impulse*(.047+.36*dust.z)*(.41+.83*fract(dust.w*7.72));
      p=end;
      vec2 ish=axis.xy/max(.001,length(axis.xy));
      p.xy+=dir*(.016+spread*t)+ish*(.11*t*impulse);
      p.z+=.009+4.*t*(1.-t)*h;
      velocity=vec3(dir*spread+.11*impulse*ish,4.*(1.-2.*t)*h)/flight;
      age=duration+flight*t;influence=1.;
      width=r*(.026+.171*(1.-dust.z)*dust.w*dust.w+.063*fract(dust.z*52.));
      alpha=.46;
   }
   vec4 view=modelViewMatrix*vec4(p,1.);
   gl_Position=projectionMatrix*view;
   float scale=viewport*projectionMatrix[1][1]*.5/max(.05,-view.z);
   float px=width*scale;
   vec2 travel=(mat3(viewMatrix)*velocity).xy*scale*.0026;
   float tail=min(3.1*max(px,1.),length(travel));
   float size=clamp(2.*px+tail,1.09,26.);
   gl_PointSize=size;
   speed=travel/max(.00001,length(travel));
   float backlit=pow(max(0.,dot(normalize(p-cameraPosition),lightAxis)),4.);
   float visibility=influence*feed(outlet,age)*smoothstep(.0,.061,t)*(1.-smoothstep(.84,1.,t));
   float bright=.66+.27*sin(az+age*17.)+.52*backlit;
   weight=vec4(visibility*alpha*min(1.,.21+px),bright,clamp((1.9*px+.81)/size,.26,1.),dust.x);
 }`,
 fragmentShader:`
 varying vec4 weight;varying vec2 speed;uniform float dusk;
 void main(){
   vec2 c=(gl_PointCoord-.5)*vec2(2.,-2.);
   vec2 axis=dot(speed,speed)<.5?vec2(0.,1.):speed;
   vec2 q=vec2(dot(c,vec2(-axis.y,axis.x))/weight.z,dot(c,axis));
   float length2=dot(q,q);
   if(length2>1.)discard;
   float rim=smoothstep(.32,.91,length2);
   float glint=exp(-18.*dot(c+vec2(.18,-.29),c+vec2(.18,-.29)));
   vec3 col=mix(vec3(.32,.54,.63),vec3(.94,1.03,1.16),.48+.45*rim);
   col+=vec3(2.3,1.93,1.53)*glint;
   gl_FragColor=vec4(col*weight.y*(1.-.88*dusk),weight.x*(1.-smoothstep(.45,1.,length2)));
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
 }`})
 const beads=new T.Points(spray,sunlit);beads.frustumCulled=false;beads.renderOrder=2;group.add(beads)
 const screen=new T.Vector2()
 beads.onBeforeRender=renderer=>{uniforms.viewport.value=renderer.getRenderTarget()?.height||renderer.getDrawingBufferSize(screen).y}
 return (t,p,branch=-1)=>{
   group.visible=Math.abs(p.x-1711)<270&&Math.abs(p.y-518)<215&&p.z<205
   clock.value=springTime.value=t
   if(group.visible)refresh(p,t)
   for(let i=0;i<12;i++){
     const open=+(branch<0||i===branch)
     if(state[i]!==open){
       const v=valves[i],w=back[i]
       w.set(v.w,w.x,w.y,w.z);v.set(t,v.x,v.y,v.z);state[i]=open
     }
   }
 }
}
