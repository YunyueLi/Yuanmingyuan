// SPDX-License-Identifier: GPL-3.0-or-later
import {underleaf,lookup} from './underleaf.js'
import {springTime} from './whitewater.js'
import * as T from 'three'
import {lightAxis,damp,amber,mist,overcast,fogPath} from './light.js'
import {indirect,loadDaylight,room} from './skyroom.js'
const maps={}
export async function surfaces(){
 const bake=loadDaylight()
 const loader=new T.TextureLoader()
 await Promise.all(Object.entries(window.surfaces).map(async ([key,data])=>{
   const texture=await loader.loadAsync('data:image/jpeg;base64,'+data)
   texture.wrapS=texture.wrapT=T.RepeatWrapping
   texture.anisotropy=4
   maps[key]={value:texture}
 }))
 await bake;delete window.surfaces
}
// Use the opaque scene colour behind the actual sealed water mesh. The analytic
// sky approximates off-screen reflection only. Keep the crack network on the clay.
export function liquid(tone,dew){
 const mat=new T.MeshPhysicalMaterial({color:0xffffff,roughness:dew?.055:.072,ior:1.333,transmission:.99,thickness:dew?.0036:.0027,metalness:0,side:T.FrontSide})
 mat.customProgramCacheKey=()=>dew?'lotus-water':'brush-water'
 mat.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,{dusk:tone})
  if(dew){
   shader.vertexShader='attribute float dropWidth; varying float bead;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n bead=dropWidth;')
   shader.fragmentShader='varying float bead;\n'+shader.fragmentShader.replace('#include <transmission_fragment>',
    T.ShaderChunk.transmission_fragment.replace('material.thickness = thickness;', 'material.thickness = bead;'))
  }
  shader.fragmentShader='uniform float dusk;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
   vec3 Vd=normalize(vViewPosition);
   vec3 rayDir=inverseTransformDirection(reflect(-Vd,normal),viewMatrix);
   float edge=.02037+.97963*pow(1.-clamp(dot(normal,Vd),0.,1.),5.);
   vec3 field=mix(vec3(.029,.089,.022),mix(vec3(.93,.97,1.06),vec3(.12,.32,.67),sqrt(max(rayDir.z,0.))),smoothstep(-.08,.13,rayDir.z));
   ${dew?'':`float lattice=abs(fract(rayDir.x*3.9+.1)-.5);
   field=mix(vec3(.089,.055,.028),vec3(3.1,2.27,1.6),smoothstep(.08,.28,rayDir.z)*smoothstep(.06,.4,-rayDir.y)*smoothstep(.033,.079,lattice));`}
   outgoingLight+=edge*field*(1.-.87*dusk);
   #include <opaque_fragment>`)
 }
 return mat
}
export function pigment(tone,flat,ground){
 const mat=new T.MeshPhongMaterial({vertexColors:false,side:T.DoubleSide,flatShading:flat,shininess:24,specular:0x141311})
 mat.customProgramCacheKey=()=>JSON.stringify([flat,ground])
 mat.onBeforeCompile=(shader)=>{
  if(ground)shader.defines={...shader.defines,ORIGINAL_TERRAIN:1}
  Object.assign(shader.uniforms,maps,room,{springTime,underleaf,dusk:tone,lightAxis,damp,amber,mist,overcast})
  shader.vertexShader='attribute vec4 powder; varying vec4 tint; varying vec3 world;\n'+shader.vertexShader.replace('#include <project_vertex>',`
  tint=powder;
  vec4 wp=vec4(transformed,1.);
  #ifdef USE_INSTANCING
  wp=instanceMatrix*wp;
  #endif
  world=(modelMatrix*wp).xyz;
  #include <project_vertex>`)
  if(flat)shader.vertexShader=shader.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0.,0.,1.);')
  shader.fragmentShader=indirect+fogPath+lookup+`uniform float springTime,dusk,damp,amber,mist,overcast;uniform vec3 lightAxis;
  uniform sampler2D woodC,woodN,woodR,stoneC,stoneN,stoneR,barkC,barkN,barkR,grassC,grassN,grassR;
  varying vec4 tint;varying vec3 world;
  float hash3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
  // Two Voronoi scales beneath the slip. Pixel footprint softens the hairline at distance.
  float fissure(vec3 p,float size){
    vec3 u=floor(p),a=fract(p),p1=vec3(0.),p2=vec3(0.);float d=6.,b=7.;
    for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){
      vec3 cell=vec3(i,j,k),s=cell+u;
      vec3 point=cell-a+vec3(hash3(s),hash3(s+17.41),hash3(s+8.17));
      float v=dot(point,point);if(v<d){b=d;p2=p1;d=v;p1=point;}else if(v<b){b=v;p2=point;}
    }
    float g=.5*(b-d)/max(.00001,length(p2-p1)),aa=max(.001,fwidth(g)*.5);
    return (1.-smoothstep(0.,size+aa,g))*size/(size+aa*.57);
  }
  float grain(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   vec4 a=vec4(hash3(i),hash3(i+vec3(1,0,0)),hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)));
   vec4 b=vec4(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),hash3(i+vec3(0,1,1)),hash3(i+1.));
   vec4 c=mix(a,b,f.z);return mix(mix(c.x,c.y,f.x),mix(c.z,c.w,f.x),f.y)-.5;}
`+shader.fragmentShader.replace('#include <color_fragment>',`
   int k=int(tint.w*255.+.5);
   vec3 rgb=tint.rgb*tint.rgb;
   #ifdef ORIGINAL_TERRAIN
    float fieldMix=clamp((tint.w*255.-9.)/222.,0.,1.);k=9;
   #endif
   float distanceEye=length(world-cameraPosition);
   float fine=1.-smoothstep(5.,32.,distanceEye);
   vec3 dx=dFdx(world),dy=dFdy(world);
   float footprint=max(length(dx),length(dy));
   float stoneDetail=1.-smoothstep(.002,.012,footprint);
   vec3 gPalace=world-vec3(279.,-564.,1.5);
   bool atGate=abs(gPalace.x)<45.&&abs(gPalace.y)<43.;
   bool robe=k==21;
   if(robe)k=6;
   if(k==0&&world.y< -711.&&world.x>1495.&&world.x<1680.){
     rgb*=1.+grain(world*4.)*.24+grain(world*24.)*.12+grain(world*73.)*.11;
   }
   if(k==17&&distanceEye<2.8){
     vec3 q=(world-vec3(3.32,-25.35,.48))*100.;
     float aa=1.-smoothstep(.25,1.3,length(fwidth(q)));
     rgb*=1.+(.19*grain(q*.96)+.115*grain(q*4.)+.21*grain(q*17.)*aa)*fine;
   }
   if(k==9){
     float stain=.36*grain(world*1.03)+grain(world*.08)+.21*grain(world*2.2)+fine*.12*grain(world*39.);
     rgb=mix(vec3(.068,.087,.021),vec3(.242,.243,.086),.48+stain);
     rgb=mix(vec3(.069,.051,.033),rgb,smoothstep(.12,.89,world.z+stain*.5));
   }else if(robe){
     // Solid coordinates keep the veins continuous across the shoulders.
     // Pigment already contains the patina baked onto the folds.
     vec3 p=world-vec3(1645.,510.,3.);
     float warp=grain(p*4.8)+.22*grain(p*19.);
     float vein=1.-smoothstep(.012,.103,abs(grain(p*vec3(6.,5.,13.)+.52*warp)));
     rgb*=1.+.093*warp-.057*vein+stoneDetail*.078*grain(p*161.);
   }else if(k==6){
     rgb*=1.+.39*grain(world*3.3)+.21*fine*stoneDetail*grain(world*91.)+.19*grain(world*16.);
     rgb*=mix(vec3(.45,.54,.39),vec3(1.),smoothstep(.045,.41,world.z+grain(world*3.)*.14));
   }else if(k==7){
     rgb*=1.+fine*(.32*grain(world*vec3(64.,67.,3.))+.13*grain(world*vec3(31.,26.,1.3)));
   }else if(k==8){rgb*=1.+.27*grain(world*5.3)+.16*fine*grain(world*34.);
   }else if(k==1){
     // Folded leaf geometry is retained intact. Avoid sorting holes by
     // eye distance: they changed with the camera and flickered in travel.
     float strata=grain(world*vec3(.65,.65,.95));
     float leaf=grain(world*vec3(5.6,5.6,7.7));
     float shoot=grain(world*vec3(1.56,1.56,1.26));
     float spring=clamp(.63+.52*shoot+.45*leaf+.54*strata,0.,1.);
     rgb*=mix(vec3(.52,.79,.82),vec3(1.11,1.26,.92),spring);
     rgb*=.81+.39*smoothstep(.16,6.5,world.z);
     float shelter=clamp(strata*.68+shoot*.47+leaf*.37,-.48,.56);
     rgb*=1.+shelter;
     float cluster=smoothstep(10.,25.,distanceEye)*(1.-smoothstep(185.,345.,distanceEye));
     // The locust canopy behind the palace wall has separate leaflets.
     // Its actual silhouette needs no distance-dependent procedural holes.
     if(cluster>.01&&!atGate){
       float pore=grain(world*vec3(11.5,11.5,17.));
       float gap=grain(world*vec3(3.3,3.3,5.1))+.82*pore+.27*leaf;
       if(gap*cluster<-.337)discard;
       rgb*=1.+cluster*(gap*.79-.083);
     }
   }
   if(k==6&&world.x>1598.&&world.x<1810.&&world.y>482.&&world.y<571.){
     float salt=grain(world*4.2)+.41*grain(world*18.);
     float run=grain(world*vec3(8.,8.,.67))+.27*grain(world*vec3(31.,31.,1.1));
     float height=world.z-2.042;
     float stain=1.-smoothstep(-.05,.68,height+.16*run+.11*salt);
     float moss=smoothstep(.12,.53,salt+run*.42)*stain;
     rgb*=mix(vec3(1.),vec3(.51,.594,.593),stain);
     rgb*=mix(vec3(1.),vec3(.52,.68,.45),moss);
     rgb*=1.+run*.108+grain(world*1.07)*.086;
   }
   vec3 Nw=abs(normalize(cross(dx,dy)));
   bool planar=Nw.z>max(Nw.x,Nw.y);
   vec2 uv=planar?world.xy:(Nw.x>Nw.y?world.yz:world.xz);
   vec2 tex=uv;vec2 ripple=vec2(0.);float scatter=.62;
   vec2 du=dFdx(uv),dv=dFdy(uv);
   float rangeFade=(1.-smoothstep(26.,108.,distanceEye));
   if(k==9){
     vec3 grass=texture2D(grassC,tex*.35).rgb;
     float a=dot(grass*grass,vec3(.21,.72,.07))*3.5;
     rgb*=mix(.72+.28*a,.22+.78*a,rangeFade);
     rgb*=vec3(.72,.78,.76);
     ripple=texture2D(grassN,tex*.35).rg-.5;
     scatter=texture2D(grassR,tex*.35).r;
   }else if(k==7||k==13){
     tex*=k==13?1.:1.35;
     vec3 shade=k==13?texture2D(barkC,tex).rgb:texture2D(woodC,tex).rgb;
     float a=dot(shade*shade,vec3(.21,.72,.07))*(k==13?21.:24.);
     rgb*=1.+(clamp(a,.09,2.95)-1.)*rangeFade*(k==13?.82:.40);
     ripple=((k==13?texture2D(barkN,tex):texture2D(woodN,tex)).rg-.5)*(k==13?1.18:.49);
     scatter=k==13?texture2D(barkR,tex).r:texture2D(woodR,tex).r;
   }else if(robe){
     vec3 p=world-vec3(1645.,510.,3.);
     ripple=vec2(grain(p*172.),grain(p*185.+14.))*.061*stoneDetail;
     scatter=.58+.17*grain(p*28.);
   }else if(k==6||k==12||k==11||k==8){
     tex*=k==12?.556:.94;
     vec3 shade=texture2D(stoneC,tex).rgb;
     float a=dot(shade*shade,vec3(.21,.72,.07))*2.67;
     rgb*=1.+(a-1.)*rangeFade*(k==12?.89:k==6?.39:.21);
     ripple=(texture2D(stoneN,tex).rg-.5)*(k==12?1.:k==6?.34:.19);
     scatter=texture2D(stoneR,tex).r;
     if(k==11)rgb*=.81+grain(world*3.91)*.27+grain(world*.74)*.13;
     if(k==12)rgb*=mix(vec3(.32,.39,.22),vec3(1.),smoothstep(.056,.482,world.z+grain(world*4.)*.23));
   }
   #ifdef ORIGINAL_TERRAIN
   rgb=mix(rgb,tint.rgb*tint.rgb,fieldMix);
   #endif
   // Shadows beneath a deep eave, runoff under the cymatium and
   // capillary staining on the lime base of the outer gate.
   float courtWet=0.;
   if(atGate&&distanceEye<140.){
     if(k==6){
       float pore=grain(19.2*world), variation=grain(world*1.43);
       float runoff=grain(vec3(world.xy*6.25,world.z*.52))+.4*pore;
       float edge=smoothstep(.52,1.98,gPalace.z+.51*runoff);
       bool redLime=rgb.r>rgb.g*1.58;
       if(redLime){
         rgb*=mix(vec3(.53,.57,.56),vec3(1.19,.95,.88),edge);
         rgb*=1.+.124*variation+.19*runoff-.28*smoothstep(.33,.73,runoff);
         ripple*=.51;
       }else{
         float sand=grain(world*4.5)+.44*variation;
         float dampLine=1.-smoothstep(.02,.30,gPalace.z+.09*sand);
         rgb*=1.+.23*pore+.16*sand+.104*runoff;
         rgb*=mix(vec3(1.),vec3(.76,.81,.82),dampLine);
         if(planar&&abs(gPalace.z)<.018){
           float traffic=1.-smoothstep(.22,1.51,abs(gPalace.x));
           rgb*=mix(vec3(.93,.99,1.09),vec3(1.16,1.09,.98),traffic);
           // Capillary moisture spans many bricks while their quarry colour,
           // joints and chipped edges remain part of the source geometry.
           float apron=(1.-smoothstep(14.9,15.85,abs(gPalace.x)))
             *smoothstep(-33.,-31.,gPalace.y)*(1.-smoothstep(-6.,-5.75,gPalace.y));
           float moisture=grain(world*.46)+.34*variation+.12*sand+.073*pore;
           courtWet=apron*(1.-smoothstep(-.20,.14,moisture))*(.61+.13*traffic);
           rgb*=1.-.16*courtWet;
           scatter=mix(scatter,.19,courtWet);
           ripple*=(1.01-.4*traffic)*(1.-.36*courtWet);
         }
       }
     }else if(k==7){
       rgb*=vec3(1.21,1.03,.98)*(1.+.13*grain(vec3(world.xy*37.,world.z*2.)));
       ripple*=.69;
     }else if(k==8){
       rgb*=vec3(1.25,1.17,1.1)*(1.+.21*grain(world*2.7));
     }
   }
   // Match the two film courts in garden coordinates. The pool splashes
   // recede behind the curve of its apron. Do not wet steps or stone walls.
   if(k==6&&planar&&distanceEye<115.){
     bool hallApron=abs(gPalace.x)<39.&&world.y> -495.&&world.y< -454.&&abs(gPalace.z)<.012;
     bool poolApron=abs(world.y-510.)<18.28&&world.x>1624.64&&world.x<1655.08&&abs(world.z-1.716)<.012;
     if(hallApron||poolApron){
       float dyPool=world.y-510.;
       float wetBand=poolApron?mix(1.,.04,smoothstep(.45,7.3,1638.38-world.x+.025*dyPool*dyPool)):.46;
       float breakup=grain(world*(poolApron?.74:.47))+.31*grain(world*2.8)+.08*grain(world*19.);
       courtWet=wetBand*mix(.06,.96,smoothstep(-.19,.17,breakup))*(1.-smoothstep(84.,115.,distanceEye));
       rgb*=1.-.22*courtWet;
       scatter=mix(scatter,.16,courtWet);
       ripple*=1.-.28*courtWet;
     }
   }
   float oxidation=0.;
   if(k==14){
     bool chased=atGate||world.y>400.;
     vec3 local=atGate?gPalace:(chased?world-vec3(1706.,510.,3.):world-vec3(1537.32718,192.67282,9.02053));
     float wear=chased?smoothstep(.17,.37,rgb.r):smoothstep(.35,.59,rgb.r);
     float colour=grain(local*11.4);
     float stain=chased?.36*colour+.46*grain(local*42.)+.18*stoneDetail*grain(local*126.):.46*colour+.54*grain(local*126.);
     float micro=1.-smoothstep(.00034,.0018,footprint);
     float pitting=grain(local*693.)*micro;
     oxidation=(chased?.28:.54)*smoothstep(.117+wear*.086,.301+wear*.087,stain+.094*pitting);
     rgb*=chased?vec3(1.,.975,.956)*(.94+colour*.18+.13*stain+.095*pitting):
                      vec3(1.,.86,.72)*(.93+colour*.62+.26*stain+.19*pitting);
     rgb=mix(rgb,vec3(.047,.105,.081)*(.86+.32*pitting),oxidation);
     ripple=vec2(pitting,grain(local*512.+15.)*micro)*(.043+.077*oxidation);
     scatter=.24+.13*stain+.43*oxidation;
   }
   float wet=mix(courtWet,1.,damp)*(.12+.88*Nw.z);
   if(k==6||k==12||k==8||k==9)rgb*=1.-wet*.31;
   diffuseColor.rgb=mix(rgb,vec3(dot(rgb,vec3(.299,.587,.114))),.093);
   if(k==3)totalEmissiveRadiance=vec3(1.,.364,.058)*(.35+4.4*dusk);
   if(k==4)totalEmissiveRadiance=vec3(1.,.48,.109)*(.047+dusk*.541);
  `).replace('#include <normal_fragment_maps>',`
    #include <normal_fragment_maps>
    if(rangeFade>0.&&dot(ripple,ripple)>.0000001){
       vec3 B1=cross(dFdy(-vViewPosition),normal);
       vec3 B2=cross(normal,dFdx(-vViewPosition));
       vec3 T1=B1*du.x+B2*dv.x,T2=B1*du.y+B2*dv.y;
       float inv=inversesqrt(max(1.e-16,max(dot(T1,T1),dot(T2,T2))));
       normal=normalize(normal+rangeFade*(ripple.x*T1+ripple.y*T2)*inv*(1.43-.88*wet));
    }
  `).replace('#include <lights_phong_fragment>',`
   #include <lights_phong_fragment>
   material.specularColor=k==2?rgb*.89:(k==5?vec3(.27):vec3((k==11?.135:k==7?.033:k==6?.017:.005)*(1.63-1.42*scatter)+wet*(k==6?.22:k==8?.1:.012)));
   material.specularShininess=k==2?50.:(k==5||k==11?78.:(26.+wet*31.));
   if(k==14&&(atGate||world.y>400.)){
     material.specularColor=rgb*(.48-.34*oxidation);
     material.specularShininess=mix(108.,24.,clamp(scatter+oxidation,0.,1.));
   }
   if(k==15){material.specularColor=vec3(.0436);material.specularShininess=145.;}
   if(k==17){material.specularColor=vec3(gl_FrontFacing?.027:.012);material.specularShininess=gl_FrontFacing?63.:27.;}
  `).replace('#include <opaque_fragment>',`
  vec3 look=normalize(world-cameraPosition);
  vec3 localLight=vec3(1.);
  if(k!=1&&k!=3&&k!=4&&k!=9&&distanceEye<78.&&useRoom>.001){
    float strength=useRoom*(1.-smoothstep(54.,78.,distanceEye))*(1.-.54*dusk);
    vec3 collected=shelter(world,inverseTransformDirection(normal,viewMatrix));
    localLight=mix(localLight,vec3(.38,.367,.355)+collected*vec3(.62,.633,.645),strength);
    outgoingLight+=reflectedLight.indirectDiffuse*(localLight-1.);
  }
  float transmitted=pow(max(0.,dot(look,lightAxis)),5.);
  if(k==1||k==9||k==13||k==12||k==6){
    vec2 shade=shadeBelow(world);
    float shelter=clamp(shade.x*.89+shade.y*.78,0.,1.);
    float reach=1.-smoothstep(240.,1300.,distanceEye);
    if(k==1){
      vec3 N=inverseTransformDirection(normal,viewMatrix);
      float folded=clamp(dot(-N,lightAxis),0.,1.);
      float light=clamp(dot(reflectedLight.directDiffuse,vec3(.27,.61,.12))/max(.002,dot(rgb,vec3(.27,.61,.12))),0.,1.);
      float exposed=1.-.81*shelter;
      float diffuse=.055+.12*exposed;
      float thin=.13+.55*folded+.13*abs(N.z);
      float scatter=thin*(.24+1.7*transmitted)*exposed;
      outgoingLight*=1.-.32*shelter;
      outgoingLight-=reflectedLight.indirectDiffuse*shade.x*.26;
      outgoingLight+=rgb*(vec3(.48,.74,.67)*diffuse+vec3(1.12,1.,.44)*scatter*(1.-overcast*.86))*(1.-dusk*.93);
      outgoingLight+=rgb*light*vec3(.099,.059,.013);
    }else{
      float contact=(k==9?1.:k==13?.76:k==12?.7:.34);
      float blocked=contact*shelter*reach;
      outgoingLight*=1.-blocked*vec3(.54,.45,.37);
      if(k==9){
        float low=grain(world*vec3(1.64,1.64,1.19))+.41*grain(world*5.);
        outgoingLight*=mix(vec3(.65,.82,.58),vec3(1.1,1.04,.96),smoothstep(-.46,.66,low));
        outgoingLight*=1.-.25*shade.y;
      }
    }
  }
  if(k==20){
    vec3 q=world-vec3(1771.,517.,1.72);
    float down=fract((5.262-q.z)/.729);
    vec3 N=inverseTransformDirection(normal,viewMatrix);
    vec3 flow=vec3(q.xy,q.z+1.93*springTime);
    float froth=.5+grain(flow*vec3(16.,16.,13.))+.38*grain(flow*32.);
    N=normalize(N+1.43*vec3(froth-.5,grain(flow*12.),grain(flow*23.)));
    vec3 ray=reflect(look,N);
    vec3 colour=mix(vec3(.053,.107,.106),vec3(.81,.903,.992),smoothstep(-.32,.31,ray.z));
    float f=.114+.83*pow(1.-abs(dot(look,N)),4.);
    float ripple=smoothstep(.29,.86,froth+.37*smoothstep(.58,1.,down));
    vec3 jet=mix(vec3(.059,.098,.082)*(.63+.82*froth),colour,.19+.61*f);
    jet=mix(jet,vec3(.63,.73,.77),ripple*.42);
    jet+=vec3(2.8,2.26,1.46)*pow(max(0.,dot(ray,lightAxis)),68.);
    outgoingLight=jet*(1.-.88*dusk)*(.52+.51*froth);
  }
  if(k==17){
    vec3 N=inverseTransformDirection(normal,viewMatrix);
    float facing=min(1.,abs(dot(N,look))),through=max(0.,-dot(N,lightAxis));
    vec3 sheet=rgb*(.14+.42*through+.09*pow(1.-facing,2.));
    outgoingLight+=sheet*(1.-.88*dusk);
    outgoingLight+=vec3(.068,.083,.098)*pow(1.-facing,3.)*(1.-dusk);
  }
  if(k==11||k==7||k==8||k==12||k==6){
    vec3 R=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    float rim=1.-min(1.,abs(dot(normal,normalize(vViewPosition))));
    float strength=(k==11?.48:k==7?.16:.029)+wet*.37;
    float energy=.72+pow(rim,4.)*4.;
    outgoingLight+=localLight*vec3(.23,.30,.46)*strength*energy*smoothstep(-.22,.72,R.z)*(1.1-.68*scatter)*(1.-.82*dusk);
  }
  if(k==2){
    vec3 refl=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    float spark=pow(max(0.,dot(refl,lightAxis)),12.);
    float grazing=1.-min(1.,abs(dot(normal,normalize(vViewPosition))));
    float grainy=grain(235.*world)*.24+grain(world*47.)*.18;
    float sheen=.32+.86*smoothstep(-.24,.48,refl.z)-.59*smoothstep(.62,.93,refl.z);
    float falloff=smoothstep(.31,.73,abs(refl.x))*smoothstep(.18,.5,refl.z);
    float mottled=1.+fine*grainy;
    outgoingLight=outgoingLight*.39+rgb*(.042+sheen*.32+spark*1.32+falloff*1.08+pow(grazing,3.)*.92)*mottled*(1.-.56*dusk);
    outgoingLight+=vec3(.95,.87,.73)*.09*pow(grazing,4.);
  }
  if(k==5&&world.x>1610.&&world.x<1810.&&world.y>483.&&world.y<577.&&world.z>4.1){
    vec3 R=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    float glass=smoothstep(.11,.68,R.z+.009*grain(world*4.6));
    outgoingLight=mix(outgoingLight,vec3(.042,.094,.115)+glass*vec3(.27,.35,.4),.57*(1.-dusk));
  }
  if(k==14){
    vec3 R=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    float horizon=smoothstep(-.22,.42,R.z);
    float roof=smoothstep(.57,.91,R.z);
    float spark=pow(max(dot(R,lightAxis),0.),32.);
    float rim=pow(1.-min(1.,abs(dot(normal,normalize(vViewPosition)))),3.);
    vec3 field=mix(vec3(.13,.07,.039),vec3(.175,.225,.21),horizon);
    float opening=smoothstep(.13,.59,abs(R.x))*smoothstep(.04,.45,R.z)*(1.-roof);
    field+=vec3(.78,.86,1.)*(opening*.71+rim*.64);
    field=mix(field,vec3(.092,.043,.028),roof);
    if(atGate){
      float skyLobe=smoothstep(-.12,.27,R.z);
      field=mix(vec3(.30,.21,.14),vec3(.46,.57,.69),skyLobe);
      field+=vec3(.72,.79,.84)*(1.-roof)*skyLobe*smoothstep(.38,.89,abs(R.x));
      field+=vec3(.71,.57,.39)*rim;
    }else if(world.y>400.){
      field=mix(vec3(.39,.28,.18),vec3(.36,.47,.51),horizon);
      field+=vec3(.72,.81,.87)*(smoothstep(.54,.81,abs(R.x))*(1.-roof)+.45*rim);
      field*=1.-.65*roof;
    }
    vec3 metal=rgb*(field+spark*1.91*(1.-.92*overcast)*(1.-.71*damp))*(1.-.74*dusk);
    outgoingLight=outgoingLight*(.22+.32*oxidation)+metal*(1.-.87*oxidation);
  }
  if(k==15&&distanceEye<3.){
    vec3 uv=world-vec3(103.073,-50.902,2.594);
    float crazing=grain(uv*46.);
    uv+=vec3(crazing,grain(uv*43.+6.),grain(uv*37.+1.2))*.005;
    float ink=.97*fissure(uv*69.,.017)+.35*fissure(uv*167.,.011);
    vec3 reflectDir=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    vec2 w=reflectDir.xy/max(.11,reflectDir.z);
    float cell=abs(fract(w.x*1.72+.1)-.5);
    float windowLight=smoothstep(.09,.22,-reflectDir.y)*smoothstep(.16,.26,reflectDir.z)*smoothstep(.035,.07,cell);
    float coat=.032+.61*pow(1.-min(1.,abs(dot(normal,normalize(vViewPosition)))),4.);
    outgoingLight=outgoingLight*(1.+.27*crazing)*(1.-min(.89,ink));
    outgoingLight+=vec3(.94,.98,1.)*coat*(.17+windowLight*4.6)*(1.-.78*dusk);
  }
  if(k==5&&distanceEye<4.){
    vec3 refl=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    outgoingLight+=vec3(.18,.19,.19)*pow(max(0.,dot(refl,lightAxis)),24.)*(1.-dusk);
  }
  if(k!=1&&k!=9&&k!=10){
    vec2 q=abs(world.xy-vec2(279.,-452.));
    float under=(1.-smoothstep(14.,21.,q.x))*(1.-smoothstep(2.1,10.2,q.y));
    vec2 d=abs(world.xy);
    float hood=(1.-smoothstep(2.1,4.7,min(abs(d.x-17.92),abs(d.y-17.92))))*(1.-smoothstep(18.,23.,max(d.x,d.y)));
    float shade=max(under*.24,hood*.19)*(1.-smoothstep(6.,9.,world.z));
    outgoingLight*=mix(vec3(1.),vec3(1.-shade,1.-shade*1.02,1.-shade*.97),1.-.43*dusk);
    outgoingLight+=localLight*rgb*under*vec3(.285,.195,.136)*(1.-smoothstep(5.,8.,world.z));
    outgoingLight+=localLight*rgb*hood*vec3(.17,.105,.065)*(1.-smoothstep(4.5,6.,world.z))*(1.-dusk);
    outgoingLight*=1.+fine*.11*grain(world*21.);
    vec2 hall=abs(world.xy-vec2(1713.97,510.));
    hall.x=min(hall.x,abs(world.x-1674.83));
    float sheltered=(1.-smoothstep(4.82,5.81,hall.x))*(1.-smoothstep(6.67,8.11,hall.y))*(1.-smoothstep(7.61,8.52,world.z));
    float lightgate=.35+.37*exp(-.48*abs(hall.y-4.2))+.07*grain(world*2.);
    outgoingLight*=mix(vec3(1.),vec3(1.04,.96,.82)*lightgate,sheltered);
  }
  if(atGate && distanceEye<135.){
    vec2 xy=abs(gPalace.xy);
    float reach=1.-smoothstep(55.,135.,distanceEye);
    float middle=(1.-smoothstep(9.5,12.4,xy.x))*(1.-smoothstep(5.6,7.8,xy.y));
    // Indirect light above the terrace, occluded towards the wall.
    float nearEave=(1.-smoothstep(.65,4.6,abs(xy.y-5.19)))*middle;
    float h=smoothstep(.66,2.88,gPalace.z)*(1.-smoothstep(6.135,6.55,gPalace.z));
    float radiance=(nearEave*.62+.18*middle)*h;
    outgoingLight+=rgb*vec3(.59,.48,.36)*radiance*(1.-dusk)*reach;
    float foot=1.-smoothstep(0.,.29,abs(gPalace.z-.77));
    vec2 delta=vec2(min(abs(xy.x-2.40),min(abs(xy.x-6.24),abs(xy.x-10.08))),min(abs(xy.y-4.83),abs(xy.y-2.367)));
    float socket=1.-smoothstep(.16,.83,length(delta));
    float wall=(1.-smoothstep(.22,1.41,xy.y))*smoothstep(6.,6.5,xy.x);
    float stepShadow=(1.-smoothstep(0.,.37,abs(gPalace.y+8.915)))*(1.-smoothstep(.01,.21,gPalace.z))*(1.-smoothstep(6.45,6.95,xy.x));
    vec2 dst=max(vec2(abs(xy.x-8.34)-1.02,abs(gPalace.y+7.47)-1.285),vec2(0.));
    float plinth=(1.-smoothstep(.004,.49,length(dst)))*(1.-smoothstep(.01,.32,gPalace.z));
    float recess=(1.-smoothstep(0.,.12,abs(gPalace.z-5.01)))*middle;
    outgoingLight*=1.-reach*min(.62,.51*foot*socket+.25*foot*wall+.33*stepShadow+.54*plinth+.17*recess);
  }
  if(k==10)outgoingLight+=rgb*.2;
  if(k==19)outgoingLight=mix(vec3(.024,.096,.10),vec3(.043,.11,.141),.5+grain(world*.018))*(1.-.93*dusk);
  if(k==18)outgoingLight*=.91+.28*grain(world*.0097)+.36*grain(world*.031);

  if(dusk>.002 && abs(world.z-2.4)<3.9){
    vec2 d1=abs(abs(world.xy)-vec2(17.92));
    float hw=min(d1.x,d1.y);float xy=d1.x<d1.y?world.y:world.x;
    float wy=abs(mod(xy+4.48,8.96)-4.48);
    float hot=1./(1.+pow(abs(hw-2.65)*.65,2.)+pow(wy*.61,2.)+pow(abs(world.z-3.5)*.6,2.));
    if(max(abs(world.x),abs(world.y))<23.)outgoingLight+=dusk*rgb*vec3(1.32,.47,.087)*hot;
  }
  if(k!=3&&k!=4){
    float air=(1.-exp(-.00122*min(distanceEye,520.)))*(1.-.935*smoothstep(18.,455.,cameraPosition.z));
    outgoingLight+=air*mix(vec3(.246,.316,.374),vec3(.92,.70,.44),transmitted*amber)*(1.-dusk*.88);
  }
  if(mist>.001){
    float altitude=1.-smoothstep(1.,12.,world.z);
    float air=throughMist(distanceEye,world.z,cameraPosition.z,.011);
    outgoingLight=mix(outgoingLight,vec3(.56,.663,.72)+transmitted*vec3(.62,.321,.135),mist*altitude*air*.79);
  }
  // Suppress non-finite highlights before resolving the HDR reflector and its
  // mip chain. A single invalid specular sample would bleed over a whole ripple.
  if(any(isnan(outgoingLight))||any(isinf(outgoingLight)))outgoingLight=rgb*.24;
  outgoingLight=max(outgoingLight,vec3(0.));
  float radiance=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b));
  if(radiance>3.)outgoingLight*=(3.+(radiance-3.)/(1.+.25*(radiance-3.)))/radiance;
  #include <opaque_fragment>`)
 }
 return mat
}
