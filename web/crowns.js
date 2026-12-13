// SPDX-License-Identifier: GPL-3.0-or-later
// Each woodland prototype is authored as trunk rings, primary limbs, and
// three-ring branchlets with their own leaf sprays (source/canopy.py).
// All three distances sample those same branchlets. No billboards, alphas,
// per-frame randomness or hidden opaque core.
import * as T from 'three'
import {components} from './breeze.js'
const V=T.Vector3
const loose=(seed)=>{
 let x=seed|1
 return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296}
}
const hash=s=>{let h=338912817;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return h>>>0}
const mean=(v,i,n,out=new V())=>{
 out.set(0,0,0)
 for(let j=i;j<i+n;j++){out.x+=v.getX(j);out.y+=v.getY(j);out.z+=v.getZ(j)}
 return out.multiplyScalar(1/n)
}
const read=(p,i)=>new V().fromBufferAttribute(p,i)
const sideOf=(a,b,z)=>{
 const x=b.x-a.x,y=b.y-a.y,len=Math.sqrt(x*x+y*y)
 return len>.00001?new V(-y/len,x/len,z):new V(1,0,z)
}
function stream(src,capacity){
 let positions=new Float32Array(capacity*3),colors=new Uint8Array(capacity*4),tris=new Uint32Array(capacity*5)
 const p=src.attributes.position,c=src.attributes.powder.array
 const breeze=src.attributes.flex?.array
 let wind=breeze?new Uint8Array(capacity*2):null
 let n=0,k=0
 function grow(old){const more=new old.constructor(old.length*2);more.set(old);return more}
 function add(x,y,z,i,f,kind){
   if(n*3>=positions.length){positions=grow(positions);colors=grow(colors);if(wind)wind=grow(wind)}
   positions[3*n]=x;positions[3*n+1]=y;positions[3*n+2]=z
   const a=n*4,q=i*4
   colors[a]=Math.min(255,c[q]*f+.5)
   colors[a+1]=Math.min(255,c[q+1]*f+.5)
   colors[a+2]=Math.min(255,c[q+2]*f+.5)
   colors[a+3]=kind
   if(wind){wind[n*2]=breeze[i*2];wind[n*2+1]=breeze[i*2+1]}
   return n++
 }
 function tri(a,b,d){
   if(k+3>tris.length)tris=grow(tris)
   tris[k++]=a;tris[k++]=b;tris[k++]=d
 }
 function original(first,size,at,count,kind){
   const s=n-first,t=src.index.array
   for(let i=first;i<first+size;i++)add(p.getX(i),p.getY(i),p.getZ(i),i,1,kind??c[i*4+3])
   for(let i=at;i<at+count;i+=3)tri(t[i]+s,t[i+1]+s,t[i+2]+s)
 }
 // A narrow ridgeline along the whole spray, differently inclined wings
 // and asymmetric shoulders give a meaningful profile even under the tree.
 function fold(a,b,w,bend,i,f,skew=0){
   const dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z
   const l=.51+skew,r=.51-skew
   const j=add(a.x,a.y,a.z,i,f*.709,1)
   add(a.x+dx*l+w.x,a.y+dy*l+w.y,a.z+dz*l+w.z+bend,i,f*.96,1)
   add(b.x,b.y,b.z,i,f*1.085,1)
   add(a.x+dx*r-w.x*.91,a.y+dy*r-w.y*.91,a.z+dz*r-w.z*.91+bend*.83,i,f*.91,1)
   tri(j,j+2,j+1);tri(j,j+3,j+2)
 }
 function twig(a,b,r,i,endIndex=i){
   const axis=new V().subVectors(b,a).normalize(),u=sideOf(a,b,0).multiplyScalar(r)
   const w=new V().crossVectors(axis,u).multiplyScalar(.866)
   const j=add(a.x+u.x,a.y+u.y,a.z,i,.88,13)
   add(a.x-u.x*.5+w.x,a.y-u.y*.5+w.y,a.z+w.z,i,.78,13)
   add(a.x-u.x*.5-w.x,a.y-u.y*.5-w.y,a.z-w.z,i,.94,13)
   add(b.x,b.y,b.z,endIndex,.84,13)
   tri(j,j+1,j+3);tri(j+1,j+2,j+3);tri(j+2,j,j+3)
 }
 function finish(){
   if(!k)return null
   const out=new T.BufferGeometry()
   out.setAttribute('position',new T.BufferAttribute(positions.slice(0,n*3),3))
   out.setAttribute('powder',new T.BufferAttribute(colors.slice(0,n*4),4,true))
   if(wind)out.setAttribute('flex',new T.BufferAttribute(wind.slice(0,n*2),2,true))
   out.setIndex(new T.BufferAttribute(n<=65535?new Uint16Array(tris.subarray(0,k)):tris.slice(0,k),1))
   out.computeVertexNormals()
   const a=out.attributes.normal.array
   const sn=new Int8Array(a.length)
   for(let i=0;i<a.length;i++)sn[i]=Math.round(a[i]*127)
   out.setAttribute('normal',new T.BufferAttribute(sn,3,true))
   out.computeBoundingSphere()
   return out
 }
 return {original,fold,twig,finish}
}

// Use the same lag and travel as the corresponding full-resolution stem.
// The sampled leaves remain attached when the garden breeze is enabled.
export function willow(src,name){
 const p=src.attributes.position,u=loose(hash(name))
 const out=stream(src,Math.ceil(p.count*.21))
 let retain=false,branch=0,leaf=0,offset=0
 const spans=components(src),count=spans.reduce((a,s)=>a+(s[1]===52),0)
 for(const [i,n] of spans){
   if(n===52){
     if(branch%3===0)offset=Math.floor(u()*Math.min(3,count-branch))
     retain=branch++%3===offset
     leaf=Math.floor(u()*3)
     if(!retain)continue
     let a=mean(p,i,4)
     for(let k=1;k<=12;k++){
       const b=mean(p,i+k*4,4)
       out.twig(a,b,.0098-.00045*k,i+(k-1)*4,i+k*4)
       a=b
     }
   }else if(n===4&&retain&&leaf++%3===0){
     const a=read(p,i),b=read(p,i+3).lerp(a,-.76)
     const w=read(p,i+1).sub(read(p,i+2)).multiplyScalar(1.62+.38*u())
     out.fold(a,b,w,.013+.008*u(),i+1,.98+.09*u(),.15*u()-.075)
   }
 }
 return out.finish()
}

function sections(source){
 const s=components(source),tri=source.index.array
 let j=0
 for(const span of s){
   const stop=span[0]+span[1],first=j
   while(j<tri.length&&tri[j]<stop)j+=3
   span.push(first,j-first)
 }
 return s
}

// Use the exported branch colour ratios to distinguish the dark pine, pale
// locust and flowering peach in mixed patterns, rather than guessing by cell.
function species(c,i,n,spire){
 if(n===12)return 'willow'
 if(n===7)return 'scrub'
 if(spire)return 'cypress'
 const r=c[4*i],g=c[4*i+1]
 return r<.676*g?'pine':r>.754*g?'peach':'locust'
}
export function woodland(name,src){
 const p=src.attributes.position,c=src.attributes.powder.array,N=p.count
 const branches=sections(src),seed=hash(name),u=loose(seed)
 const near=stream(src,Math.ceil(N*1.51)),mid=stream(src,Math.ceil(N*.32)),far=stream(src,Math.ceil(N*.083))
 const a=new V(),b=new V(),w=new V(),tip=new V(),base=new V(),v=new V()
 let spire=false,twigIndex=0,upper=0
 for(let j=0;j<branches.length;j++){
   const [i,n,at,len]=branches[j]
   if(n===25||n===6){
     if(n===25){
       let count=0
       for(let l=j+1;l<branches.length&&branches[l][1]!==25;l++)if(branches[l][1]===6)count++
       spire=count===4
     }
     for(const layer of [far,mid,near])layer.original(i,n,at,len,13)
     continue
   }
   if(n===3){near.original(i,n,at,len,1);continue}
   if(n!==9)return null
   let amount=0
   while(branches[j+1+amount]?.[1]===4)amount++
   if(!amount)return null
   const leaf=i+9,kind=species(c,leaf+1,amount,spire)
   const willow=kind==='willow',small=kind==='scrub',pine=kind==='pine',peach=kind==='peach'
   const start=mean(p,i,3),joint=mean(p,i+3,3),end=mean(p,i+6,3)
   const length=start.distanceTo(joint)+joint.distanceTo(end)
   const rand=loose(seed^Math.imul(i+7,0x9e3779b1))
   const heightBias=Math.max(-.36,Math.min(.32,(end.z-start.z)/Math.max(.001,length)))
   const phase=twigIndex++*2.399963+seed*.023
   upper=.962+heightBias*.18+.092*Math.sin(phase+start.y*.43)
   const width=small?.205:willow?.179:pine?.256:spire?.213:peach?.276:.295
   near.original(i,9,at,len,13)
   const scale=length*(.84+.24*rand())
   // Broad interior sprays are darker, shallow and noncoplanar. Their
   // repeated direction comes from the three measured rings, not a sphere.
   const core=sideOf(start,end,rand()-.44).multiplyScalar(width*scale)
   const out=tip.copy(end).lerp(joint,-(.21+rand()*.27))
   if(willow)out.z-=.35
   if(spire)out.z+=.42
   const bend=scale*(pine?.109:.15)
   const shade=upper*(.82+.22*rand())
   const first=leaf+1+4*Math.min(amount-1,Math.floor(amount*.72))
   // The thin distal outline survives the last transition even when a
   // branchlet is grazing the view. Retain a second divergent tip on some.
   if(!small&&rand()>.113){
    const farTip=out.clone().addScaledVector(core,.42*(rand()-.5))
    const fan=core.clone().multiplyScalar(willow?1.58:1.34)
    far.fold(start,farTip,fan,bend*1.63,first,shade*1.04,rand()*.34-.17)
    if(rand()<.126){
     base.copy(start).lerp(farTip,.51)
     b.copy(farTip).addScaledVector(fan,rand()<.5?1.24:-1.24)
     b.z+=scale*(willow?-.46:pine?.085:.32)
     far.fold(base,b,sideOf(base,b,-.51).multiplyScalar(scale*width*.54),bend*.43,first,shade*1.13,.062)
    }
   }
   if(rand()>.22||small){
    mid.fold(start,out,core.clone().multiplyScalar(.76),bend,first,shade*.91,rand()*.29-.145)
    for(let l=0;l<(small?2:willow?5:4);l++){
      const m=leaf+4*Math.min(amount-1,Math.floor((l+.32)*amount/(small?2:willow?5:4)))
      const f=.22+.7*(l+.38)/(small?2:willow?5:4)
      base.copy(start).lerp(out,f)
      b.fromBufferAttribute(p,m+2).addScaledVector(core,(l%2?-1:1)*(.51+.83*rand()))
      if(willow)b.z-=.29+.31*rand()
      else b.z+=scale*(spire?.322:pine?.042:.132)*(rand()*1.4-.22)
      const h=Math.max(.18,Math.min(scale,base.distanceTo(b)))
      mid.fold(base,b,sideOf(base,b,(rand()-.5)*1.42).multiplyScalar(h*(willow?.183:pine?.261:.322)),h*.184,m+1,upper*(.88+.23*rand()),rand()*.21-.105)
    }
   }
   // Branchlets nearest the eye follow the actual bole and tip. Subdivide
   // each former large diamond into unequal, diverging compound leaf fans.
   for(let l=0;l<amount;l++){
    const m=leaf+l*4
    a.fromBufferAttribute(p,m);b.fromBufferAttribute(p,m+2)
    v.fromBufferAttribute(p,m+1);w.fromBufferAttribute(p,m+3).sub(v).multiplyScalar(.5)
    const s=Math.max(.014,w.length())
    const ratio=willow?.868:pine?.738:.806
    const length1=.83+u()*.20
    const f=upper*(.93+.17*u())
    const tilt=u()<.5?-1:1
    tip.copy(a).lerp(b,length1).addScaledVector(w,tilt*(.25+.38*u()))
    tip.z+=s*(pine?.32:willow?-.38:.13)*(u()+.15)
    w.multiplyScalar(ratio)
    near.fold(a,tip,w,s*(.30+.22*u()),m+1,f,u()*.22-.11)
    if(u()>(pine?.59:.478))continue
    base.copy(a).lerp(tip,.16+u()*.37)
    b.lerp(a,.05+u()*.31).addScaledVector(w,-tilt*(1.04+1.52*u()))
    b.z+=s*(willow?-1.08:spire?.84:pine?.21:u()*1.82-.76)
    v.copy(sideOf(base,b,u()*1.27-.63)).multiplyScalar(s*(.265+.38*u()))
    near.fold(base,b,v,s*.269,m+3,f*(.92+.24*u()),u()*.26-.13)
    if(!small&&u()<(pine?.19:.105)){
     base.lerp(tip,.48)
     b.copy(tip).addScaledVector(w,tilt*(.73+u()*.7))
     b.z+=s*(willow?-1.38:spire?1.08:u()-.25)
     w.multiplyScalar(.52)
     near.fold(base,b,w,s*.142,m+1,f*1.035,-.073)
    }
   }
   j+=amount
 }
 return {near:near.finish(),mid:mid.finish(),far:far.finish()}
}

// Local modelled trees retain their sculpted trunk and original leaves. A
// subsidiary shoot starts on a measured segment between consecutive rings,
// then splits into a shaded basal cluster and brighter, irregular outer fans.
function combine(source,extra){
 const out=new T.BufferGeometry()
 for(const k of ['position','powder','normal']){
   const a=source.attributes[k],b=extra.attributes[k]
   const v=new a.array.constructor(a.array.length+b.array.length)
   v.set(a.array)
   if(a.array.constructor===b.array.constructor)v.set(b.array,a.array.length)
   else for(let j=0;j<b.array.length;j++)v[a.array.length+j]=b.array[j]/127
   out.setAttribute(k,new T.BufferAttribute(v,a.itemSize,a.normalized))
 }
 const size=out.attributes.position.count,offset=source.attributes.position.count
 const a=source.index.array,b=extra.index.array
 const indices=size>65535?new Uint32Array(a.length+b.length):new Uint16Array(a.length+b.length)
 indices.set(a);for(let j=0;j<b.length;j++)indices[a.length+j]=offset+b[j]
 out.setIndex(new T.BufferAttribute(indices,1));out.computeBoundingSphere()
 return out
}
export function copse(name,source){
 const match=/^(?:Grove|Shore|Woodland\.bank)\.(locust|pine|maple|bungeana|cypress)\./.exec(name)
 if(!match||!source.attributes.normal)return
 const pine=match[1]==='pine'||match[1]==='bungeana',cypress=match[1]==='cypress',maple=match[1]==='maple'
 const p=source.attributes.position,c=source.attributes.powder.array
 const items=sections(source),seed=hash(name),u=loose(seed),coarse=items[0][1]===90
 const extra=stream(source,14000),far=stream(source,13000)
 const stemScale=cypress?.66:pine?1.15:1
 let count=0
 const base=new V(),tip=new V(),w=new V(),a=new V(),b=new V(),e=new V(),arm=new V()
 function leaflet(builder,start,theta,size,index,light,ratio,up){
   const dx=Math.cos(theta),dy=Math.sin(theta)
   e.set(dx,dy,up).multiplyScalar(size).add(start)
   w.set(-dy,dx,.86*u()-.43).multiplyScalar(size*ratio)
   builder.fold(start,e,w,(.084+.12*u())*size,index,light,.176*u()-.088)
 }
 function fill(i,n,paint){
   const face=n===9?3:4
   const end=mean(p,i+n-face,face)
   const first=mean(p,i,face)
   const theta=Math.atan2(end.y-first.y,end.x-first.x)
   const height=Math.min(1,end.z/10)
   const density=(cypress?1.1:pine?2.15:1.87)+(coarse?.51:0)
   const shoots=Math.floor(density+u()*2.6)
   const rank=u()
   for(let j=0;j<shoots;j++){
    // Attachment is interpolated on the actual swept stem, not its chord.
    const f=(n/face-1)*(.16+.84*(j+u())/shoots)
    const r=Math.floor(f)*face
    mean(p,i+r,face,base).lerp(mean(p,i+r+face,face,a),f%1)
    const az=theta+(j%2?-1:1)*(.45+u()*1.47)
    const h=cypress?.85+u()*.86:pine?-.22+u()*.54:-.49+u()*1.19
    const reach=stemScale*(.51+.76*u())*(.78+.36*rank)
    tip.set(Math.cos(az),Math.sin(az),h).multiplyScalar(reach).add(base)
    const light=(.764+.14*height)*(.88+.27*u())
    extra.twig(base,tip,coarse?.013:.011,i)
    // The folded centre spray covers a similar projected area at either
    // distance. Open gaps remain above and below each whorl of the pine.
    w.copy(sideOf(base,tip,u()-.5)).multiplyScalar(reach*(pine?.32:.38))
    extra.fold(base,tip,w,reach*.185,paint,light*.88,.084)
    if(j===0||j===shoots-1||rank>.69){
     b.copy(base).lerp(tip,1.23)
     far.twig(base,tip,.022,i)
     w.multiplyScalar(1.46)
     far.fold(base,b,w,reach*.29,paint,.98*light,.094)
     const leaves=coarse?4:6
     for(let k=0;k<leaves;k++){
       const f=.13+.84*(k+u())/leaves
       a.copy(base).lerp(b,f)
       leaflet(far,a,az+(k%2?-1:1)*(.31+u()*1.49),(.4+.54*u())*stemScale,paint,light*(1+.31*f),
          cypress?.24:pine?.33:.398,cypress?1.25:pine?u()*.66-.15:u()*.98-.36)
     }
    }
    const forks=coarse?2:2+Math.floor(u()*2)
    for(let k=0;k<forks;k++){
      const t=.19+.76*(k+.26+u()*.66)/forks
      a.copy(base).lerp(tip,t)
      const angle=az+(k%2?-1:1)*(.54+u()*1.08)
      const lift=cypress?1.16+u()*.84:pine?u()*.56-.16:u()*1.22-.61
      arm.set(Math.cos(angle),Math.sin(angle),lift).multiplyScalar((.34+.38*u())*stemScale).add(a)
      extra.twig(a,arm,.007,i)
      const leaves=coarse?4:5+Math.floor(u()*3)
      for(let m=0;m<leaves;m++){
        const f=(m+.28+u()*.51)/leaves
        b.copy(a).lerp(arm,f)
        const angle2=angle+(m%2?-1:1)*(.41+u()*1.21)
        const size=(coarse?.46:pine?.31:maple?.245:.275)*(.69+.87*u())*(cypress?.69:1)
        leaflet(extra,b,angle2,size,paint,light*(.89+.34*f+.09*u()),cypress?.17:pine?.245:maple?.439:.337,
            cypress?.85+u()*.84:pine?.08+u()*.74:u()*1.13-.47)
      }
    }
   }
 }
 let keep=false,shaft=null,wood=0,sub=0
 for(let j=0;j<items.length;j++){
   const [i,n,at,len]=items[j]
   if(n>=9&&c[4*i+3]===13){
     far.original(i,n,at,len,13)
     if(n!==9&&n!==16)continue
     const next=items[j+1+(items[j+1]?.[1]===3?1:0)]
     if(!next||![4,5,10].includes(next[1]))return
     fill(i,n,next[0]+1)
     count++;sub=0;wood=i
     shaft=n===9?mean(p,i+6,3):null
     continue
   }
   if(n===3){
    c[4*i+3]=c[4*i+7]=c[4*i+11]=13
    if(c[4*i+1]>c[4*i])continue
    keep=u()<(p.count>62000?.103:.23)
    if(keep)far.original(i,n,at,len,13)
    sub=0
    continue
   }
   if(n!==4&&n!==5&&n!==10)continue
   const tipIndex=n===10?5:2,wingIndex=n===10?9:3
   a.fromBufferAttribute(p,i);b.fromBufferAttribute(p,i+tipIndex)
   const grow=(pine?1.24:maple?1.12:1.18)*(.98+u()*.21)
   for(let k=1;k<n;k++){
      const t=(i+k)*3,v=p.array
      v[t]=a.x+(v[t]-a.x)*grow;v[t+1]=a.y+(v[t+1]-a.y)*grow;v[t+2]=a.z+(v[t+2]-a.z)*grow
   }
   if(shaft&&sub%4===0){
     keep=u()<.54
     if(keep&&items[j+3]?.[1]===n)far.twig(shaft,read(p,items[j+3][0]),.018,wood)
   }
   if(sub++%2||!keep)continue
   w.fromBufferAttribute(p,i+1).sub(e.fromBufferAttribute(p,i+wingIndex))
   w.multiplyScalar(shaft?.74:.92)
   b.lerp(a,-(shaft?.53:1.11))
   far.fold(a,b,w,.057,i+1,1.02,.068)
 }
 return count?{near:combine(source,extra.finish()),far:far.finish()}:null
}

// Grove.spray.* is a linked, true-scale close tree spray. Its woody parent
// stays in Grove.<species>.0.*, so the map still sees one symbol per tree.
export function spray(name,src){
 if(!name.startsWith('Grove.spray.'))return
 const pine=name.includes('.pine.'),maple=name.includes('.maple.')
 const c=src.attributes.powder.array,p=src.attributes.position
 const branches=sections(src).filter(([i,n])=>n===16&&c[4*i+3]===13)
 if(!branches.length)return
 const u=loose(hash(name)),far=stream(src,160),mid=stream(src,520)
 let shoots=0
 for(let q=0;q<branches.length;q++){
   const [i]=branches[q],stop=branches[q+1]?.[0]??p.count
   const a=mean(p,i,4),b=mean(p,i+4,4),d=mean(p,i+8,4),end=mean(p,i+12,4)
   const len=Math.min(1.4,Math.max(.32,a.distanceTo(b)+b.distanceTo(d)+d.distanceTo(end)))
   const angle=Math.atan2(end.y-a.y,end.x-a.x)
   let total=0,index=0
   const average=[0,0,0]
   for(let v=i+16;v<stop;v++)if(c[v*4+3]===1){
     index=v;total++
     for(let k=0;k<3;k++)average[k]+=c[v*4+k]
   }
   if(!total)continue
   // Use the measured mean colour of this branch, then restore the source.
   const rgb=c.slice(index*4,index*4+3)
   for(let k=0;k<3;k++)c[4*index+k]=Math.round(average[k]/total)
   shoots++
   const lower=pine?.106:maple?.188:.156
   const width=(pine?.142:maple?.174:.163)*(.77+.43*u())*(.47+.62*len)
   const finish=end.clone().lerp(d,.18)
   const wing=sideOf(a,finish,u()-.5).multiplyScalar(width)
   const foldHeight=lower*len*(.53+.46*u())
   far.fold(a,finish,wing,foldHeight,index,.827,u()*.32-.16)
   const dir=u()<.5?-1:1
   const count=len>.69?3:2
   for(let k=0;k<count;k++){
     const start=a.clone().lerp(finish,.24+.67*(k+u()*.48)/count)
     const az=angle+(k%2?-dir:dir)*(.49+.68*u())
     const tip=new V(Math.cos(az),Math.sin(az),pine?u()*.56:u()*.98-.43)
       .multiplyScalar((pine?.486:.535)*(.735+u()*.54)).add(start)
     const side=sideOf(start,tip,.88*u()-.44).multiplyScalar((pine?.09:.122)*(.79+.355*u()))
     far.fold(start,tip,side,.047,index,.95+.098*u(),.28*u()-.14)
   }
   const path=[a,b,d,end]
   for(let k=0;k<3;k++)mid.twig(path[k],path[k+1],.009-.0018*k,i)
   const n=pine?8:7
   for(let j=0;j<n;j++){
     const f=(j+.31+.54*u())*3/n,part=Math.floor(f)
     const root=path[part].clone().lerp(path[part+1],f-part)
     const az=angle+(j%2?-1:1)*(.43+1.04*u())
     const reach=(pine?.306:maple?.28:.32)*(.78+.53*u())
     const leaf=new V(Math.cos(az),Math.sin(az),pine?.095+u()*.55:u()*1.06-.42).multiplyScalar(reach).add(root)
     const w=sideOf(root,leaf,u()*.82-.41).multiplyScalar(reach*(pine?.189:maple?.298:.219))
     const light=.813+.228*f/3+.133*u()
     mid.fold(root,leaf,w,reach*.132,index,light,.26*u()-.13)
     if(j%3!==1){
       const split=root.clone().lerp(leaf,.176+.39*u())
       const tip=root.clone().lerp(leaf,.73+.43*u()).addScaledVector(w,(j%2?-1:1)*(1.07+u()*1.07))
       tip.z+=reach*(pine?.26:u()*.67-.22)
       const wing=sideOf(split,tip,u()-.5).multiplyScalar(reach*(pine?.114:.155))
       mid.fold(split,tip,wing,reach*.081,index,light*1.07,.153*u()-.076)
     }
   }
   c.set(rgb,index*4)
 }
 return shoots?{near:src,mid:mid.finish(),far:far.finish(),shoot:true}:null
}
