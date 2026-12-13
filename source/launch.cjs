// SPDX-License-Identifier: GPL-3.0-or-later
// Record the production garden itself. No HUD is re-created in the compositor.
// Run with the same NODE_PATH as web/return.cjs and the local exhibition server.
const { chromium }=require('playwright-core'),fs=require('node:fs'),assert=require('node:assert/strict')
const base='http://127.0.0.1:'+(process.env.PORT||18760)+'/'
const proof=!!process.env.PROOF, dir=process.env.CAPTURE_DIR||'.work/launch/'+(proof?'proof':'final')
const take=process.env.TAKE||'', W=1600,H=670
fs.mkdirSync(dir,{recursive:true})
function engine(){
 localStorage.setItem('yuan.quality','high')
 // Keep the last completed WebGL framebuffer available while the OS
 // compositor reads the other layers, even during a long offscreen grab.
 const get=HTMLCanvasElement.prototype.getContext
 HTMLCanvasElement.prototype.getContext=function(type,attrs){
   return get.call(this,type,type==='webgl2'?{...attrs,preserveDrawingBuffer:true}:attrs)
 }
 const raf=window.requestAnimationFrame.bind(window),cancel=window.cancelAnimationFrame.bind(window)
 let offset=0,paused=false,t=0,seq=1,pending=new Map(),wall=performance.now.bind(performance)
 window.requestAnimationFrame=f=>{
   if(!paused)return raf(n=>{if(!paused){t=Math.max(n+offset,t);f(t)}else pending.set(-++seq,f)})
   pending.set(-++seq,f);return -seq
 }
 window.cancelAnimationFrame=i=>i<0?pending.delete(i):cancel(i)
 let clocks=new Map(),framecopy
 function commit(){
    if(!window.garden?.ready())return
    const stage=document.getElementById('stage')
    if(!framecopy){
      framecopy=document.createElement("canvas")
      framecopy.style.cssText='pointer-events:none;position:fixed;inset:0;width:100%;height:100%'
      stage.after(framecopy)
    }
    if(framecopy.width!==stage.width||framecopy.height!==stage.height){framecopy.width=stage.width;framecopy.height=stage.height}
    const css=getComputedStyle(stage)
    framecopy.style.transform=css.transform;framecopy.style.filter=css.filter
    framecopy.getContext('2d',{alpha:false}).drawImage(stage,0,0)
 }
 
 window.recordHold=b=>{
   paused=b
   if(b){
    if(framecopy)framecopy.hidden=false
    if(!t)t=wall();performance.now=()=>t
    for(const a of document.getAnimations()){clocks.set(a,a.currentTime||0);a.pause()}
    if(window.garden?.m.active&&devicePixelRatio>2&&stage.width!==3840){
     garden.render.setDrawingBufferSize(innerWidth,innerHeight,devicePixelRatio)
     window.recordTick(1000/24)
    }
   }
   else {
    if(framecopy)framecopy.hidden=true;offset=t-wall();performance.now=()=>wall()+offset
    for(const a of clocks.keys())try{a.finish()}catch{a.play()}
    clocks.clear()
    const calls=pending;pending=new Map()
    for(const fn of calls.values())window.requestAnimationFrame(fn)
   }
 }
 window.recordTick=dt=>{
   t+=dt
   const calls=pending;pending=new Map()
   for(const fn of calls.values())fn(t)
   commit()
   for(const a of document.getAnimations()){
     if(a.playState==='finished')continue
     if(!clocks.has(a)){a.pause();clocks.set(a,0)}
     const next=clocks.get(a)+dt;clocks.set(a,next)
     if(next>=a.effect.getComputedTiming().endTime){a.finish();clocks.delete(a)}
     else a.currentTime=next
   }
 }
}
async function run(){
 const b=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-timer-throttling','--enable-gpu','--ignore-gpu-blocklist','--mute-audio']})
 let p,cdp,i=0,previous=0,seen=[],shots={},part='',x=880,y=334,pulse=-90,alpha=0
 const errors=[],start=Date.now()
 const wait=t=>p.waitForTimeout(t)
 async function load(path){
   p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:proof?.8:2.4,acceptDownloads:true})
   p.setDefaultTimeout(50000)
   p.on('pageerror',e=>{errors.push(e.message);console.error('ERROR',e.message)})
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
   cdp=await p.context().newCDPSession(p)
   await p.addInitScript(engine)
   await p.goto(base+path)
 }
 const key=k=>p.keyboard.press(k)
 const hold=()=>p.evaluate(()=>window.recordHold(true))
 const release=()=>p.evaluate(()=>window.recordHold(false))
 async function ready(){
   await p.waitForFunction(()=>window.garden?.ready()&&garden.m.active)
   await p.locator('#splash').waitFor({state:'detached'})
   await wait(880);await hold()
   console.log('READY',await p.evaluate(()=>[garden.m.id,garden.m.mode,garden.m.p.toArray(),stage.width,stage.height]))
 }
 const target=async selector=>{
   if(Array.isArray(selector))return selector
   const r=await p.evaluate(s=>{const el=document.querySelector(s),r=el?.getBoundingClientRect();return r&&[r.x+r.width/2,r.y+r.height/2,r.width,r.height]},selector)
   assert(r&&r[0]>0&&r[1]>0&&r[0]<W&&r[1]<H&&r[2]>0&&r[3]>0,selector+' outside '+JSON.stringify(r))
   return r
 }
 const frame=async(n=1,hard=false)=>{
   let dt=1000/24;previous=i
   if(proof&&i%6&&!hard)return
   if(proof)dt=250
   await p.evaluate(d=>{window.recordTick(d);if(window.garden?.render&&!garden.render.getContext().getContextAttributes()?.preserveDrawingBuffer)throw Error('framebuffer lost');if(window.garden?.scene.getObjectByName('随行人')?.visible)throw Error('third-person mode')},dt)
   if(!proof||i%12===0||hard){
    const img=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:proof?89:98,fromSurface:true,captureBeyondViewport:true,clip:{x:0,y:0,width:W,height:H,scale:proof?1:2.4},optimizeForSpeed:true})
    fs.writeFileSync(dir+'/'+String(i).padStart(4,'0')+'.jpg',Buffer.from(img.data,'base64'))
   }
 }
 const mark=async t=>{
   const n=Math.round(t*24);assert.equal(i,n)
   console.log(t+'s',Math.round((Date.now()-start)/100)/10+'s elapsed',await p.evaluate(()=>window.garden?[garden.m.id,garden.m.mode,document.querySelector('dialog[open]')?.id||'',garden.m.p.toArray().map(q=>q.toFixed(1)),document.getElementById('objName').textContent]:document.title))
 }
 const until=async(end,anim)=>{
   const from=i,last=Math.round(end*24)
   assert(last>=i,'reversed time at '+i)
   while(i<last){
     const f=(i+1-from)/(last-from),k=f*f*(3-2*f)
     if(anim)await anim(k,f)
     shots[i]=[x,y,alpha,i-pulse]
     await frame();i++
   }
 }
 const move=async(s,t,visible=1)=>{
   const [xx,yy]=await target(s),sx=x,sy=y,a=alpha
   await until(t,async k=>{x=sx+(xx-sx)*k;y=sy+(yy-sy)*k;alpha=a+(visible-a)*Math.min(1,3*k);await p.mouse.move(x,y)})
 }
 const fade=async(t,amount=0)=>{const a=alpha;await until(t,k=>alpha=a+(amount-a)*k)}
 const click=async(s,t,rest=0)=>{
   await move(s,t);pulse=i;await p.mouse.click(x,y)
   if(rest)await wait(rest)
 }
 const jump=async id=>{
   await release();await p.evaluate(id=>garden.go(id),id);await wait(1340);await hold()
   assert.equal(await p.evaluate(()=>garden.m.id),id);alpha=0
 }
 const flush=()=>{if(part)fs.writeFileSync(dir+'/'+part+'.json',JSON.stringify(shots));shots={}}
 const startAt=(name,t)=>{flush();part=name;previous=i=Math.round(t*24);alpha=0;pulse=-90;x=850;y=330;console.log('START',part,t)}
 const want=s=>!take||take.split(',').includes(s)
 const newGarden=async id=>{if(p)await p.close();await load('index.html#'+id);await ready()}
 try{
 if(want('gate')){
   startAt('gate',0)
   await load('gallery.html?t=21.25#premiere')
   await p.waitForFunction(()=>movie.paused&&movie.readyState>=2&&!movie.seeking&&movie.currentTime>=20)
   await wait(720);await hold()
   await until(.9)
   await move('#enterClip',2.1);await until(2.38)
   await release();await p.mouse.click(x,y);await p.waitForURL(/index.html/)
   await ready();alpha=0
   await p.keyboard.down('w')
   const lens=await p.evaluate(()=>garden.m.fy)
   await until(4,async k=>p.evaluate(f=>{
     const m=garden.m
     stage.dispatchEvent(new WheelEvent('wheel',{deltaY:(f-m.fy)/(.08*Math.max(.22,Math.min(m.fov/45,1))),bubbles:true}))
   },lens+(51-lens)*k));await mark(4)
   await p.keyboard.up('w');await key('1');await p.keyboard.down('Shift');await p.keyboard.down('w');await until(7.9);await p.keyboard.up('w');await p.keyboard.up('Shift')
   await until(8.1);await key('Escape');await until(9.5);await mark(9.5)
 }
 if(want('paths')){
   startAt('paths',9.5)
   if(!p){await newGarden('gate');await key('Escape');await p.evaluate(()=>recordTick(800))}
   await click('[data-page=walks]',10.28,320)
   await p.locator('.walkPhoto img').last().evaluate(img=>img.decode())
   await until(11.5);await click('.walkRows button:nth-child(4)',12.25,350)
   await p.waitForFunction(()=>document.querySelector('.walkCaption')?.textContent.includes('方壶胜境'),null,{polling:40})
   await p.locator('.walkPhoto img').last().evaluate(img=>img.decode())
   await until(13);await click('.walkNodes button:nth-child(2)',13.6)
   await move('.depart',14.45);await until(14.75)
   await release();await p.mouse.click(x,y);alpha=0
   await wait(1250);await hold()
   await until(16.9);await key('Space');await until(17.5);await mark(17.5)
   assert(await p.evaluate(()=>garden.m.trip?.paused))
 }
 if(want('map')){
   startAt('map',17.5)
   if(!p)await newGarden('gate')
   await key('m');await until(18.4)
   await click('#directory',19.16);await until(19.9)
   await click('#places [data-place=pond]',20.68);await until(21.52)
   await move('#travel',22.28);await until(22.5)
   await release();await p.mouse.click(x,y);alpha=0
   await wait(1640);await hold();await mark(22.5)
   assert.equal(await p.evaluate(()=>garden.m.mode),'boat')
   await p.keyboard.down('s');await until(24.65);await p.keyboard.up('s')
   await p.mouse.move(762,279);await p.mouse.down()
   await until(26.5,async k=>p.mouse.move(762-108*k,279+6*k))
   await p.mouse.up();await key('3');await p.keyboard.down('e')
   await p.mouse.move(762,280);await p.mouse.down()
   await until(29.55,async k=>p.mouse.move(762-60*k,280+215*k));await p.mouse.up()
   await p.keyboard.up('e');await until(30);await mark(30)
 }
 if(want('time')){
   startAt('time',30)
   if(!p)await newGarden('shore');else await jump('shore')
   await key('l');await p.evaluate(()=>recordTick(650))
   const slider=await p.locator('#sunTime').boundingBox()
   const my=slider.y+slider.height*.5
   const mx=t=>slider.x+8+(slider.width-16)*t/1439
   x=mx(340);y=my;alpha=1;await p.mouse.move(x,y);await p.mouse.down()
   await until(30.46);await move([mx(1220),my],33.46);await p.mouse.up()
   await until(34);await mark(34)
   console.log('clock',await p.locator('#sunReading').textContent())
 }
 if(want('trace')){
   startAt('trace',34)
   if(!p){await newGarden('shore');await key('l');await p.evaluate(()=>document.querySelector('[data-minute="1080"]').click())}
   await key('l');await key('m');await until(34.38);await click('#journals',35.0);await until(35.47)
   await click('#sealNow',36.1);await until(37.1);await move('#impressions button:first-child',37.75)
   await until(38.12);await release();await p.mouse.click(x,y);alpha=0;await wait(1510);await hold()
   await until(40);await mark(40)
 }
 if(want('water')){
   startAt('water',40)
   await newGarden('fountain')
   await p.evaluate(()=>document.querySelector('#branches button:nth-child(2)').click())
   await until(40.5);await click('#branches button:nth-child(7)',41.15)
   await until(42.04);await click('#noon',42.7);await fade(43.27);await until(44);await mark(44)
   assert.equal(await p.locator('#clepsydra').getAttribute('data-state'),'正午齐喷')
   await jump('pump');await until(45.44);await key('v');await until(46.3)
   await p.mouse.move(970,295);await p.mouse.down();await until(48,async k=>p.mouse.move(970-115*k,295+21*k));await p.mouse.up()
   await mark(48)
 }
 if(want('study')){
   startAt('study',48)
   if(!p){await newGarden('pump');await key('v')}
   for(let j=0;j<19&&await p.locator('#objName').textContent()!=='午马';j++)await key('ArrowLeft')
   assert.equal(await p.locator('#objName').textContent(),'午马')
   await p.mouse.move(974,345);await p.mouse.down()
   await until(51.3,async k=>p.mouse.move(974+174*k,345+30*k));await p.mouse.up()
   await until(51.5);await click('#objDoc',52.5,240)
   await fade(53.24);await until(55);await mark(55)
   assert(await p.locator('#library[open]').count())
 }
 if(want('photo')){
   startAt('photo',55)
   await newGarden('shore')
   await key('p');await until(55.21)
   const s=await p.locator('#angle').boundingBox()
   x=s.x+s.width*.62;y=s.y+s.height*.5;alpha=1;await p.mouse.move(x,y);await p.mouse.down()
   await move([s.x+s.width*.31,y],56.36);await p.mouse.up()
   await click([790,334],57.04);await until(57.7)
   console.log('meter',await p.locator('#rangeMark').textContent())
   const down=p.waitForEvent('download')
   await click('#snap',58.4)
   const dl=await down;await dl.saveAs(dir+'/photo.png')
   const header=fs.readFileSync(dir+'/photo.png')
   assert.equal(header.readUInt32BE(16),3840);assert.equal(header.readUInt32BE(20),1608)
   await until(59);await mark(59)
 }
 if(want('album')){
   startAt('album',59)
   if(!p)await newGarden('shore');else await key('Escape')
   await key('Escape');await until(59.63)
   await move('#actions a',60.35);await release();await p.mouse.click(x,y);await p.waitForURL(/gallery.html/)
   await p.waitForFunction(()=>document.getElementById('mainImage').naturalWidth>3000)
   await wait(860);await hold();alpha=0
   await until(61.38);await click('#compare',62.13,200);await until(63.25)
   await click('#all',63.94,280);await until(64.22)
   const box='#grid button[aria-label=方壶胜境]'
   await until(65.16,async k=>p.evaluate(([s,f])=>{
      const item=document.querySelector(s),grid=document.getElementById('grid')
      grid.scrollTop=(item.getBoundingClientRect().y+grid.scrollTop-innerHeight*.39)*f
   },[box,k]))
   await wait(240)
   await click('#grid button[aria-label=方壶胜境]',65.7,340)
   await until(66.68);await move('#enterPhoto',67.44);await until(67.55)
   await release();await p.mouse.click(x,y);await p.waitForURL(/index.html/)
   await ready();alpha=0
   await p.keyboard.down('w');await until(69);await mark(69)
   assert.equal(await p.evaluate(()=>garden.m.id),'heaven')
   await key('h');await until(72);await p.keyboard.up('w')
 }
 flush();assert.deepEqual(errors,[]);console.log('PASS',i,Date.now()-start)
 }catch(e){flush();if(p)await p.screenshot({path:dir+'/failed.jpg',timeout:3000}).catch(()=>{});throw e}
 finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
