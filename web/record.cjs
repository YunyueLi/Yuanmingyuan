// SPDX-License-Identifier: GPL-3.0-or-later
// Deterministic web renderer for the local Three.js application, without HUD or browser chrome.
const fs=require('node:fs'),path=require('node:path'),{once}=require('node:events')
const root=path.resolve(__dirname,'..')
process.chdir(root)
const {createHash}=require('node:crypto')
const premiere=process.env.REEL==='premiere'
const springs=process.env.REEL==='springs',short=process.env.REEL==='water',source=premiere?'premiere':springs?'springs':short?'lakeside':'itinerary'
const trajectory=require('./track.cjs')
const takes=premiere?trajectory.premiere:springs?trajectory.springs:short?trajectory.short:trajectory.long
const {spawn,execFileSync}=require('node:child_process')
const width=+(process.env.WIDTH||3840),height=2*Math.round(width*(short?9/32:67/320)),fps=24,proof=!!process.env.PROOF
const out=path.join(root,'.work',source)
const force=process.env.FORCE==='1'||process.argv.includes('--force')
const verify=process.argv.includes('--verify')
const ffmpeg=process.env.FFMPEG||'ffmpeg'
const digest=bytes=>createHash('sha256').update(bytes).digest('hex')
const hash=value=>digest(JSON.stringify(value))
async function fileHash(file){
 const sum=createHash('sha256')
 for await(const block of fs.createReadStream(file))sum.update(block)
 return sum.digest('hex')
}

// Fingerprint the actual scene handed to Chromium, including when GARDEN_URL
// serves a staged build. The negative doesn't use the gallery, CSS or manuals.
const asset=/\bweb\/(?:game|surfaces|daylight|data\/[\w-]+)\.js$/
function sceneKey(files){
 const names=[...files.keys()].sort()
 for(const name of ['web/game.js','web/surfaces.js','web/daylight.js','web/data/world.js','web/data/beds.js']){
   if(!files.has(name))throw Error('Missing render input: '+name)
 }
 return {files:names,scene:hash(names.map(name=>[name,files.get(name)]))}
}
async function observeScene(page){
 const files=new Map()
 let failed
 // Bound simultaneous responses rather than keeping a second copy of the
 // entire garden. Each resource is hashed once, before executing it.
 const lanes=[Promise.resolve(),Promise.resolve()]
 let lane=0
 await page.route(url=>asset.test(url.pathname),route=>{
   const j=lane++%lanes.length
   return lanes[j]=lanes[j].then(async()=>{
     let response
     try{
       const name=new URL(route.request().url()).pathname.match(asset)[0]
       response=await route.fetch()
       if(!response.ok())throw Error(name+' HTTP '+response.status())
       const sum=digest(await response.body())
       if(files.has(name)&&files.get(name)!==sum)throw Error('Changed during load: '+name)
       files.set(name,sum)
       await route.fulfill({response})
     }catch(e){failed=e;await route.abort().catch(()=>{})}
     finally{await response?.dispose()}
   })
 })
 return ()=>{if(failed)throw failed;return sceneKey(files)}
}
function settingsFor({i,night}){
 const mode=takes[i][7]??trajectory.sun[+short][i]
 const revised=premiere||({lakeside:[1,2,3,4,6],itinerary:[1,2,3,4,5,6,7,10,11,12,13,14],springs:[1,2,3,6,7,8]})[source].includes(i+1)
 const tracking=premiere&&({6:[36,.66],10:[20,.96]})[i+1]
 const samples=+(process.env.SAMPLES||(tracking?tracking[0]:revised?(short&&i===3?10:8):short&&night?8:4))
 const indoor=premiere?[7,10,14].includes(i):short&&i===3||source==='itinerary'&&(i===6||i===3)
 const indirect=Number(process.env.ROOM??(revised?(indoor?.72:.68):0))
 const gain=Number(process.env.EXTRA_EV??(premiere?0:revised?(indoor?.32:springs||i>8?.055:.09):0))
 const stop=takes[i][9]??(short?[11,11,9,8,11,8][i]:undefined)
 const near=premiere||springs?takes[i][10]:short?[.4,.38,.08,.115,.046,.275][i]:[.72,.56,.74,.21,.53,.29,.116,.046,1.25,.63,.6,.64,.42,.27][i]
 const radius=revised?Number(process.env.RADIUS||tracking?.[1]||1.19):undefined
 const shutter=revised?undefined:Number(process.env.SHUTTER)||(short&&night?.90:springs?(i===0?.89:.69):.5)
 if(!Number.isSafeInteger(samples)||samples<1||![gain,indirect,radius??shutter].every(Number.isFinite))throw Error('Invalid sampling settings')
 return {mode,samples,indirect,gain,stop,near,radius,shutter,tracking:!!tracking}
}
const shots=[]
let cursor=0
for(const [i,take] of takes.entries()){
 const [,duration,a,b,lens,night,ev]=take,n=Math.round(duration*fps),tag=String(i+1).padStart(2,'0')
 if(!process.env.CUTS||process.env.CUTS.split(',').includes(tag)){
   shots.push({i,n,a,b,lens,night,ev,tag,clock:cursor,settings:settingsFor({i,night}),file:path.join(out,tag+'.mp4'),meta:path.join(out,tag+'.capture.json')})
 }
 cursor+=n // All earlier durations affect water, wheel and mist time, even in a partial run.
}
const recorder=proof?null:hash([__filename,require.resolve('./track.cjs')].map(p=>digest(fs.readFileSync(p))))
function identity(shot,common){
 const {i,n,clock,tag,settings}=shot
 const data={schema:1,source,tag,frames:n,start:clock,width,height,fps,settings,take:takes[i],recorder,...common}
 return {...data,inputs:hash(data)}
}
function manifest(meta){
 try{return JSON.parse(fs.readFileSync(meta,'utf8'))}
 catch(e){if(e.code==='ENOENT'||e instanceof SyntaxError)return null;throw e}
}
async function valid(shot,want){
 const m=manifest(shot.meta)
 if(!m||m.inputs!==want.inputs||!m.size)return false
 const {inputs,output,size,...data}=m
 if(hash(data)!==inputs)return false
 try{return fs.statSync(shot.file).size===size&&await fileHash(shot.file)===output}
 catch(e){if(e.code==='ENOENT')return false;throw e}
}
async function publish(shot,want,target){
 const size=fs.statSync(target).size
 if(!size)throw Error('Empty movie: '+shot.tag)
 const output=await fileHash(target),tmp=shot.meta+'.'+process.pid+'.tmp'
 fs.writeFileSync(tmp,JSON.stringify({...want,size,output})+'\n')
 // A crash between renames leaves a detectable miss, never a false hit.
 fs.renameSync(target,shot.file)
 fs.renameSync(tmp,shot.meta)
}
// Run before a full conform, without starting Chromium or a local server.
// Require one common renderer/encoder and verify the exact local asset list.
async function audit(){
 if(!shots.length||proof||force)throw Error('Select nonempty recording cuts without PROOF or FORCE')
 const m=manifest(shots[0].meta)
 if(!Array.isArray(m?.files)||!m.runtime)throw Error('Missing capture record: '+shots[0].tag)
 const files=new Map()
 for(const name of m.files){
   if(typeof name!=='string'||name.match(asset)?.[0]!==name)throw Error('Invalid asset name')
   files.set(name,await fileHash(name))
 }
 const common={...sceneKey(files),runtime:m.runtime}
 const stale=[]
 for(const shot of shots)if(!await valid(shot,identity(shot,common)))stale.push(shot.tag)
 if(stale.length)throw Error('Missing, stale or damaged captures: '+stale.join(','))
 console.log('Verified',shots.length,'captures',common.scene)
}
async function run(){
 if(verify)return audit()
 const {chromium}=require(path.join(root,'.work/web/node_modules/playwright-core'))
 fs.mkdirSync(out,{recursive:true})
 const browser=await chromium.launch({executablePath:process.env.CHROME||undefined,headless:true,args:['--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling']})
 try{
  const page=await browser.newPage({viewport:{width:1280,height:720}})
  page.on('pageerror',e=>console.error(String(e).slice(0,300)))
  page.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,240))})
  const snapshot=proof?null:await observeScene(page)
  await page.goto((process.env.GARDEN_URL||'http://127.0.0.1:18760/')+'?negative')
  await page.waitForFunction(()=>window.garden?.ready(),null,{timeout:40000})
  const common=proof?null:{...snapshot(),runtime:hash([browser.version(),process.platform,process.arch,digest(execFileSync(ffmpeg,['-version']))])}
  for(const shot of shots){
   const {i,n,a,b,lens,night,ev,tag,clock}=shot
   const {mode,samples,indirect,gain,stop,near,tracking,radius,shutter}=shot.settings
   const want=proof?null:identity(shot,common)
   if(!proof&&!force&&await valid(shot,want)){console.log(tag,'verified, reusing');continue}
   const target=path.join(out,tag+'.'+process.pid+'.part.mp4')
   let proc,done
   if(!proof){
    proc=spawn(process.env.FFMPEG||'ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','24','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf',premiere?'10':'15','-g','48',target],{stdio:['pipe','ignore','inherit']})
    done=once(proc,'close')
   }
   const seen=new Set()
   let start=Date.now()
   for(let j of proof?[0,Math.floor(n/2),n-1]:Array.from({length:n},(_,k)=>k)){
    const poses=[]
    for(let k=0;k<samples;k++){
      // Integrate actual geometry in time. A triangular low-pass before 24 Hz
      // sampling prevents railings and window muntins strobing during travel.
      const t=(k+.5)/samples,dt=t<.5?Math.sqrt(2*t)-1:1-Math.sqrt(2-2*t)
      // A flatter exposure between tapered ends avoids isolated ghost edges on door studs.
      const u=2*t-1
      const offset=tracking?(.63*u+.37*dt)*radius:radius!==undefined?dt*radius:(t-.5)*shutter
      const xyz=trajectory.pose(takes[i],j+offset,n,short)
      const jitter=samples===10?[([3,8,1,6,0,9,2,7,4,5][k]-4.5)/10,([0,6,4,9,2,7,1,5,8,3][k]-4.5)/10]:samples===1?[0,0]:samples===2?[[.23,.25],[-.23,-.25]][k]:samples===8?[[.0625,-.1875],[-.0625,.1875],[.3125,.0625],[-.1875,-.3125],[-.3125,.3125],[-.4375,-.0625],[.1875,.4375],[.4375,-.4375]][k]:[[-.125,-.375],[.375,-.125],[-.375,.125],[.125,.375]][k%4]
      const shift=samples>10?[(.5+.754877666*(k-(samples-1)/2)+50)%1-.5,(.5+.569840296*(k-(samples-1)/2)+50)%1-.5]:jitter
      poses.push([xyz,(clock+j+offset)/fps,...shift])
    }
    const rackPlan=takes[i][12]
    const f=Math.min(1,Math.max(0,(j/(n-1)-.04)/.67))
    const rack=rackPlan?rackPlan[0]+(rackPlan[1]-rackPlan[0])*f*f*(3-2*f):0
    const frame=await page.evaluate(data=>{
      const gl=garden.render.getContext()
      if(gl.isContextLost())throw Error('WebGL context lost before rendering')
      const uri=garden.drawPlate(data)
      if(gl.isContextLost())throw Error('WebGL context lost during readback')
      return uri
    },{a,b,premiere,rack,mode,near,stop,poses,lens,ev:ev+gain,indirect,night,width,height,first:!j})
    const pixels=Buffer.from(frame.split(',')[1],'base64')
    if(pixels.length<12000)throw Error('empty output')
    if(!proof){
      const key=digest(pixels)
      if(seen.has(key))throw Error('Repeated camera output at shot '+tag+', frame '+j)
      seen.add(key)
    }
    if(proof)fs.writeFileSync(path.join(out,tag+(j===0?'a':j===n-1?'b':'m')+'.jpg'),pixels)
    else if(!proc.stdin.write(pixels))await once(proc.stdin,'drain')
    if(j%24===0)console.log(tag,j,n,Date.now()-start)
   }
   if(proc){
    proc.stdin.end();if((await done)[0]!==0)throw Error('encoder failed')
    await publish(shot,want,target)
   }
  }
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
