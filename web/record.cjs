// SPDX-License-Identifier: GPL-3.0-or-later
// Deterministic web renderer for the local Three.js application, without HUD or browser chrome.
const fs=require('node:fs'),path=require('node:path'),{once}=require('node:events')
const root=path.resolve(__dirname,'..')
process.chdir(root)
const {chromium}=require(path.join(root,'.work/web/node_modules/playwright-core'))
const premiere=process.env.REEL==='premiere'
const springs=process.env.REEL==='springs',short=process.env.REEL==='water',source=premiere?'premiere':springs?'springs':short?'lakeside':'itinerary'
const trajectory=require('./track.cjs')
const takes=premiere?trajectory.premiere:springs?trajectory.springs:short?trajectory.short:trajectory.long
const {spawn}=require('node:child_process')
const width=+(process.env.WIDTH||3840),height=2*Math.round(width*(short?9/32:67/320)),fps=24,proof=!!process.env.PROOF
const out=path.join(root,'.work',source)
fs.mkdirSync(out,{recursive:true})
const shots=takes.map(([title,duration,a,b,lens,night,ev],i)=>({title,i,n:Math.round(duration*fps),a,b,lens,night,ev}))
async function run(){
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling']})
 try{
  const page=await browser.newPage({viewport:{width:1280,height:720}})
  page.on('pageerror',e=>console.error(String(e).slice(0,300)))
  page.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,240))})
  await page.goto((process.env.GARDEN_URL||'http://127.0.0.1:18760/')+'?negative')
  await page.waitForFunction(()=>window.garden?.ready(),null,{timeout:40000})
  let clock=0
  for(const shot of shots){
   const {i,n,a,b,lens,night,ev}=shot,tag=String(i+1).padStart(2,'0')
   if(process.env.CUTS&&!process.env.CUTS.split(',').includes(tag)||!proof&&fs.existsSync(path.join(out,tag+'.mp4'))){clock+=n;continue}
   const target=path.join(out,tag+'.part.mp4')
   let proc,done
   if(!proof){
    proc=spawn(process.env.FFMPEG||'ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','24','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf',premiere?'10':'15','-g','48',target],{stdio:['pipe','ignore','inherit']})
    done=once(proc,'close')
   }
   let start=Date.now()
   for(let j of proof?[0,Math.floor(n/2),n-1]:Array.from({length:n},(_,k)=>k)){
    const mode=takes[i][7]??trajectory.sun[+short][i]
    const revised=premiere||({lakeside:[1,2,3,4,6],itinerary:[1,2,3,4,5,6,7,10,11,12,13,14],springs:[1,2,3,6,7,8]})[source].includes(i+1)
    // Close foreground crossing the frame needs more time samples than a distant façade.
    const tracking=premiere&&({6:[36,.66],10:[20,.96]})[i+1]
    const samples=+(process.env.SAMPLES||(tracking?tracking[0]:revised?(short&&i===3?10:8):short&&night?8:4)),poses=[]
    const indoor=premiere?[7,10,14].includes(i):short&&i===3||source==='itinerary'&&(i===6||i===3)
    const indirect=Number(process.env.ROOM??(revised?(indoor?.72:.68):0))
    const gain=Number(process.env.EXTRA_EV??(premiere?0:revised?(indoor?.32:springs||i>8?.055:.09):0))
    const stops=short?[11,11,9,8,11,8]:[]
    const near=premiere||springs?takes[i][10]:short?[.4,.38,.08,.115,.046,.275][i]:[.72,.56,.74,.21,.53,.29,.116,.046,1.25,.63,.6,.64,.42,.27][i]
    for(let k=0;k<samples;k++){
      // Integrate actual geometry in time. A triangular low-pass before 24 Hz
      // sampling prevents railings and window muntins strobing during travel.
      const t=(k+.5)/samples,dt=t<.5?Math.sqrt(2*t)-1:1-Math.sqrt(2-2*t)
      // A flatter exposure between tapered ends avoids isolated ghost edges on door studs.
      const u=2*t-1
      const offset=tracking?(.63*u+.37*dt)*Number(process.env.RADIUS||tracking[1]):revised?dt*Number(process.env.RADIUS||1.19):((k+.5)/samples-.5)*(Number(process.env.SHUTTER)||(short&&night?.90:springs?(i===0?.89:.69):.5))
      const xyz=trajectory.pose(takes[i],j+offset,n,short)
      const jitter=samples===10?[([3,8,1,6,0,9,2,7,4,5][k]-4.5)/10,([0,6,4,9,2,7,1,5,8,3][k]-4.5)/10]:samples===1?[0,0]:samples===2?[[.23,.25],[-.23,-.25]][k]:samples===8?[[.0625,-.1875],[-.0625,.1875],[.3125,.0625],[-.1875,-.3125],[-.3125,.3125],[-.4375,-.0625],[.1875,.4375],[.4375,-.4375]][k]:[[-.125,-.375],[.375,-.125],[-.375,.125],[.125,.375]][k%4]
      const shift=samples>10?[(.5+.754877666*(k-(samples-1)/2)+50)%1-.5,(.5+.569840296*(k-(samples-1)/2)+50)%1-.5]:jitter
      poses.push([xyz,(clock+j+offset)/fps,...shift])
    }
    const rackPlan=takes[i][12]
    const f=Math.min(1,Math.max(0,(j/(n-1)-.04)/.67))
    const rack=rackPlan?rackPlan[0]+(rackPlan[1]-rackPlan[0])*f*f*(3-2*f):0
    const frame=await page.evaluate(data=>garden.drawPlate(data),{a,b,premiere,rack,mode,near,stop:takes[i][9]??stops[i],poses,lens,ev:ev+gain,indirect,night,width,height,first:!j})
    const pixels=Buffer.from(frame.split(',')[1],'base64')
    if(pixels.length<12000)throw Error('empty output')
    if(proof)fs.writeFileSync(path.join(out,tag+(j===0?'a':j===n-1?'b':'m')+'.jpg'),pixels)
    else if(!proc.stdin.write(pixels))await once(proc.stdin,'drain')
    if(j%24===0)console.log(tag,j,n,Date.now()-start)
   }
   if(proc){
    proc.stdin.end();if((await done)[0]!==0)throw Error('encoder failed')
    fs.renameSync(target,path.join(out,tag+'.mp4'))
   }
   clock+=n
  }
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
