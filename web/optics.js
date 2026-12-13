// SPDX-License-Identifier: GPL-3.0-or-later
import {scattering} from './filmLight.js'
import * as T from 'three'
// Evaluate contact occlusion and a thin-lens blur from the same frame's linear scene radiance and depth.
import {lightAxis,amber} from './light.js'
export function optics(renderer,scene,camera,sun){
 const solar=new T.Vector3(),v=new T.Vector3()
 const accumulation=new T.WebGLRenderTarget(2,2,{depthBuffer:false,type:T.HalfFloatType})
 const target=new T.WebGLRenderTarget(2,2,{samples:2,type:T.HalfFloatType,depthBuffer:true})
 target.depthTexture=new T.DepthTexture(2,2,T.UnsignedIntType)
 const u={sunFromEye:{value:new T.Matrix4()},worldFromEye:{value:camera.matrixWorld},invLens:{value:camera.projectionMatrixInverse},sunlight:{value:null},sunColor:{value:new T.Color()},sunDir:lightAxis,dust:{value:0},phaseShift:{value:0},sunUV:{value:solar},weight:{value:1},fast:{value:false},light:{value:target.texture},zbuffer:{value:target.depthTexture},dim:{value:new T.Vector2()},range:{value:new T.Vector2()},focus:{value:3},mm:{value:32},stop:{value:5}}
 const pass=new T.Scene(),eye=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const mat=new T.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,
 vertexShader:`varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:`varying vec2 st;uniform bool fast;uniform float weight;uniform vec3 sunUV;uniform vec2 dim,range;uniform float focus,mm,stop;uniform sampler2D light,zbuffer;
 ${scattering}
 float readZ(vec2 p){float z=texture2D(zbuffer,p).r;return range.x*range.y/(range.y-z*(range.y-range.x));}
 float radius(float z){return clamp(mm*mm*abs(1.-focus/z)*dim.x/(72.*stop*max(2.,focus*1000.-mm)),0.,dim.x*.008);}
 float occlude(float z,vec2 d){
    float a=readZ(st+d);float b=readZ(st-d);
    float bound=.36+.023*z;
    float va=smoothstep(.003+.0004*z,.056+.006*z,z-a)*(1.-smoothstep(bound*.52,bound*1.8,z-a));
    float vb=smoothstep(.003+.0004*z,.056+.006*z,z-b)*(1.-smoothstep(bound*.52,bound*1.8,z-b));
    return (va+vb)*smoothstep(.003,.045,(z-a)+(z-b));
 }
 void main(){
  float z=readZ(st);float rad=fast?0.:radius(z);
  vec3 rgb=texture2D(light,st).rgb;
  vec2 d=vec2(.92,.39);mat2 spin=mat2(-.7373689,.67549,-.67549,-.7373689);
  float beta=phaseShift*6.2831853;
  d=mat2(cos(beta),sin(beta),-sin(beta),cos(beta))*d;
  if(rad>.78){
    float norm=1.;
    for(int i=0;i<24;i++){
      d=spin*d;float r=sqrt((float(i)+.5)/24.)*rad;
      vec2 q=st+r*d/dim;float b=readZ(q);
      float edge=mix(.00045,.03,smoothstep(.3,2.,z));
      float weight=b<z-edge?smoothstep(r-.69,r+.69,radius(b)):1.;
      rgb+=texture2D(light,q).rgb*weight;norm+=weight;
    }
    rgb/=norm;
  }
  float occ=0.;
  if(z<65.&&rad<5.){
    float r0=clamp(dim.x*.13/max(z,1.),5.,dim.x*.029);
    for(int i=0;i<11;i++){
     if(fast&&i>=6)break;d=spin*d;float t=(float(i)+.4)/(fast?6.:11.);
     occ+=occlude(z,d*(1.5+r0*t*t)/dim);
    }
  }
  rgb*=1.-clamp(occ*(fast?.115:.066),0.,.52)*(1.-smoothstep(2.,5.,rad));
  if(dust>0.)rgb+=airLight(z);
  vec2 r=st*2.-1.;
  rgb*=1.08-.125*dot(r,r);
  float y=dot(rgb,vec3(.23,.68,.09));
  rgb=mix(rgb,vec3(y),.068);
  rgb*=mix(vec3(.94,1.008,1.044),vec3(1.064,1.016,.967),smoothstep(.02,.49,y));
  if(sunUV.z>.01&&z>1.5){
     vec2 ray=sunUV.xy-st;
     float len=length(ray*vec2(dim.x/dim.y,1.));
     float halo=0.;
     for(int i=0;i<12;i++){
        vec2 p=st+ray*(1.-float(i)*.07);
        halo+=smoothstep(36.,180.,readZ(p));
     }
     rgb+=sunUV.z*vec3(1.,.625,.277)*halo*.013*exp(-len*2.9)*smoothstep(1.,13.,z);
  }
  gl_FragColor=vec4(rgb*weight,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
 }`})
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),mat);quad.frustumCulled=false;pass.add(quad)
 const resolve=new T.Scene()
 const finalMat=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{sum:{value:accumulation.texture}},
   vertexShader:mat.vertexShader,fragmentShader:`varying vec2 st;uniform sampler2D sum;
   void main(){gl_FragColor=vec4(texture2D(sum,st).rgb,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
   }`})
 resolve.add(new T.Mesh(quad.geometry,finalMat))
 function expose(width,height,focal,mm,fstop,fast=false,sample=0,steps=1,dust=0){
  if(width!==target.width||height!==target.height)target.setSize(width,height)
  if(steps>1&&(width!==accumulation.width||height!==accumulation.height))accumulation.setSize(width,height)
  u.dim.value.set(width,height);u.range.value.set(camera.near,camera.far)
  u.focus.value=focal;u.mm.value=mm;u.stop.value=fstop;u.fast.value=fast
  camera.updateMatrixWorld()
  solar.copy(lightAxis.value).multiplyScalar(3200).add(camera.position).project(camera)
  solar.x=solar.x*.5+.5;solar.y=solar.y*.5+.5
  solar.z=amber.value*T.MathUtils.smoothstep(camera.getWorldDirection(v).dot(lightAxis.value),.63,.89)*
    T.MathUtils.smoothstep(Math.min(solar.x,solar.y,1.-solar.x,1.-solar.y),-.1,.08)
  renderer.setRenderTarget(target);renderer.render(scene,camera)
  u.dust.value=dust
  u.phaseShift.value=dust>0?sample*.61803399:0
  if(dust>0&&sun.shadow.map){
    u.sunFromEye.value.multiplyMatrices(sun.shadow.matrix,camera.matrixWorld)
    u.sunlight.value=sun.shadow.map.texture
    u.sunColor.value.copy(sun.color).multiplyScalar(.24*sun.intensity)
  }
  u.weight.value=1/steps
  if(steps===1){
    mat.blending=T.NoBlending;renderer.setRenderTarget(null);renderer.render(pass,eye);return
  }
  // Integrate separate camera poses in linear light. Display-transform once after shutter close.
  renderer.setRenderTarget(accumulation);renderer.autoClear=false
  if(sample===0)renderer.clear()
  mat.blending=T.AdditiveBlending;mat.transparent=true;renderer.render(pass,eye)
  renderer.autoClear=true;renderer.setRenderTarget(null)
  if(sample===steps-1)renderer.render(resolve,eye)
 }
 // Read a single pixel of the last lens pass. The same depth value drives the
 // circle of confusion in the shader, so foreground and through-window picks agree.
 const probe=new T.WebGLRenderTarget(1,1,{depthBuffer:false})
 const read=new T.Scene(),xy=new T.Vector2(),bytes=new Uint8Array(4)
 const sample=new T.ShaderMaterial({depthTest:false,depthWrite:false,vertexShader:mat.vertexShader,
    uniforms:{depth:u.zbuffer,xy:{value:xy},range:u.range},
    fragmentShader:`uniform sampler2D depth;uniform vec2 xy,range;
      void main(){float z=texture2D(depth,xy).r;
      float d=range.x*range.y/(range.y-z*(range.y-range.x));
      float q=floor(.5+65535.*clamp((log(d)+2.3)/7.8,0.,1.));
      gl_FragColor=vec4(floor(q/256.)/255.,mod(q,256.)/255.,0.,1.);}`})
 read.add(new T.Mesh(quad.geometry,sample))
 expose.meter=(x,y)=>{
    xy.set(x,y)
    const saved=renderer.getRenderTarget()
    try{
      renderer.setRenderTarget(probe);renderer.render(read,eye)
      renderer.readRenderTargetPixels(probe,0,0,1,1,bytes)
      return (256*bytes[0]+bytes[1])/65535*7.8-2.3
    }finally{renderer.setRenderTarget(saved)}
 }
 return expose

}
