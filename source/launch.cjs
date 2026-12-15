// SPDX-License-Identifier: GPL-3.0-or-later
// Record the production garden itself. No HUD is re-created in the compositor.
// Run with the same NODE_PATH as web/return.cjs and the local exhibition server.
const { chromium }=require('playwright-core'),fs=require('node:fs'),assert=require('node:assert/strict')
const base='http://127.0.0.1:'+(process.env.PORT||18760)+'/'
const proof=!!process.env.PROOF, dir=process.env.CAPTURE_DIR||'.work/launch/'+(proof?'proof':'final')
const take=process.env.TAKE||'', W=1600,H=670
fs.mkdirSync(dir,{recursive:true})
function engine(production){
 if(production)window.__gardenFilm={width:3840,rolling:false}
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
   if(window.__gardenFilm)window.__gardenFilm.rolling=b
   if(b){
    if(framecopy)framecopy.hidden=false
    if(!t)t=wall();performance.now=()=>t
    for(const a of document.getAnimations()){clocks.set(a,a.currentTime||0);a.pause()}
    if(window.garden?.m.active&&devicePixelRatio>2){
     if(stage.width!==3840)garden.render.setDrawingBufferSize(innerWidth,innerHeight,devicePixelRatio)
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
 const b=await chromium.launch({executablePath:process.env.CHROME||undefined,args:['--disable-background-timer-throttling','--enable-gpu','--ignore-gpu-blocklist','--mute-audio']})
 let p,cdp,i=0,previous=0,seen=[],shots={},part='',x=880,y=334,pulse=-90,alpha=0
 const errors=[],start=Date.now()
 const wait=t=>p.waitForTimeout(t)
 async function load(path){
   p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:proof?.8:2.4,acceptDownloads:true})
   p.setDefaultTimeout(90000)
   p.on('pageerror',e=>{errors.push(e.message);console.error('ERROR',e.message)})
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
   cdp=await p.context().newCDPSession(p)
   await p.addInitScript(engine,!proof)
   await p.goto(base+path)
 }
 async function fullPlate(){
    await p.waitForFunction(()=>{
      const im=document.getElementById('mainImage')
      return im?.style.opacity==='1'&&im.complete&&im.naturalWidth===3840
    },null,{polling:40})
    await p.locator('#mainImage').evaluate(im=>im.decode())
 }
 const key=k=>p.keyboard.press(k)
 const hold=async()=>{
   await p.evaluate(()=>window.recordHold(true))
   // A live rAF may still be waiting for the compositor when we seize
   // the clock. Let pending callbacks join the queue before exposure.
   if(!proof)await p.waitForFunction(()=>{
     if(!window.garden?.m.active)return true
     if(!garden.stats.filmSamples)window.recordTick(1000/24)
     return !!garden.stats.filmSamples
   },null,{polling:80,timeout:30000})
 }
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
   await p.evaluate(d=>{window.recordTick(d);if(window.__gardenFilm&&window.garden?.ready()&&garden.m.active){
     const canvas=document.getElementById('stage')
     if(canvas.width!==3840||canvas.height!==1608||!garden.stats.filmSamples)throw Error('Missing full resolution sample '+[canvas.width,canvas.height,garden.stats.filmSamples])
   }
   if(window.garden?.render&&!garden.render.getContext().getContextAttributes()?.preserveDrawingBuffer)throw Error('framebuffer lost');if(window.garden?.scene.getObjectByName('随行人')?.visible)throw Error('third-person mode')},dt)
   if(!proof||i%12===0||hard){
    const img=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:proof?89:100,fromSurface:true,captureBeyondViewport:true,clip:{x:0,y:0,width:W,height:H,scale:proof?1:2.4},optimizeForSpeed:true})
    const bytes=Buffer.from(img.data,'base64')
    if(!proof){
      // Read the JPEG's SOF marker instead of inferring size from CSS.
      let q=2
      while(q<bytes.length-9&&bytes[q]===255&&![192,193,194].includes(bytes[q+1]))q+=bytes.readUInt16BE(q+2)+2
      assert.equal(bytes.readUInt16BE(q+5),1608);assert.equal(bytes.readUInt16BE(q+7),3840)
    }
    fs.writeFileSync(dir+'/'+String(i).padStart(4,'0')+'.jpg',bytes)
   }
 }
 const mark=async t=>{
   const n=Math.round(t*24);assert.equal(i,n)
   console.log(t+'s',Math.round((Date.now()-start)/100)/10+'s elapsed',await p.evaluate(()=>window.garden?[garden.m.id,garden.m.mode,stage.width,stage.height,garden.stats.filmSamples,document.querySelector('dialog[open]')?.id||'',garden.m.p.toArray().map(q=>q.toFixed(1)),document.getElementById('objName').textContent]:document.title))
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
 if(want('settings')){
   startAt('settings',40)
   // A stand-alone take must start on the same spot and at the same solar
   // minute as the impression recalled by "trace". Keep its camera if present.
   if(!p||!(await p.evaluate(()=>window.garden?.m.id==='shore'&&garden.m.active))){
     if(p)await p.close()
     await load('index.html?time=1220#shore');await ready()
   }
   const eyes=()=>p.evaluate(()=>[...garden.m.p.toArray(),garden.m.fa,garden.m.fp,garden.m.fov])
   const locked=await eyes()
   await key('g')
   assert(await p.locator('#sheet[open] .bindings').count())
   const select=p.locator('#quality')
   await select.selectOption('auto')
   assert.equal(await select.inputValue(),'auto')
   await until(40.50);await move('#quality',41)
   await select.selectOption('high')
   assert.equal(await select.inputValue(),'high')
   await until(41.33)
   const dragRange=async(id,to,begin,end)=>{
     const {from,dest}=await p.locator('#'+id).evaluate((el,v)=>{
       const r=el.getBoundingClientRect()
       const at=n=>[r.left+5.5+(r.width-11)*(n-el.min)/(el.max-el.min),r.top+r.height/2]
       return {from:at(+el.value),dest:at(v)}
     },to)
     await move(from,begin);await p.mouse.down()
     // With a stepped animation clock Chrome can coalesce drag events.
     // Drive each native range input at the same position as the pointer.
     const initial=await p.evaluate(k=>garden.m[k],id)
     await until(end,async k=>{
       x=from[0]+(dest[0]-from[0])*k;y=dest[1];await p.mouse.move(x,y)
       await p.locator('#'+id).evaluate((el,value)=>{
         el.value=value;el.dispatchEvent(new Event('input',{bubbles:true}))
       },initial+(to-initial)*k)
     })
     await p.mouse.up()
     const actual=await p.evaluate(k=>garden.m[k],id)
     assert(Math.abs(actual-to)<(id==='pace'?.06:.00006),id+' '+actual)
   }
   await dragRange('pace',1.85,41.83,42.58)
   await dragRange('look',.00415,43.04,43.83)
   await click('#baseline',44.46)
   assert.deepEqual(await p.evaluate(()=>[garden.m.pace,garden.m.look]),[1,.00265])
   await until(44.79);await move('.bindings h3',45.58)
   await until(46.04);await move('[data-season="4"]',46.79)
   await until(47);await mark(47)
   // Invoke the six genuine preset controls. T cycles in menu order. Here
   // the same timeOfDay() callbacks play in solar order without re-opening
   // the panel or interrupting the view between changes of light.
   for(const [id,name,end] of [[4,'晓雾',49.25],[2,'雨霁',51.33],[3,'晴昼',53.42],
                              [5,'云阴',55.5],[0,'斜阳',57.67],[1,'上灯',60]]){
     const button=p.locator('[data-season="'+id+'"]')
     if(id===4){
       pulse=i;await p.mouse.click(x,y)
       assert.equal(await p.locator('#sheet[open]').count(),0)
       // Changing quality in the live menu resets the drawing buffer.
       await hold()
       if(!proof)assert.deepEqual(await p.evaluate(()=>[stage.width,stage.height]),[3840,1608])
       await fade(47.29)
     }else await button.evaluate(b=>b.click())
     const label=await p.locator('nav [data-act=day]').getAttribute('data-label')
     assert(label.endsWith(name),label)
     assert.equal(await button.getAttribute('aria-pressed'),'true')
     await until(end)
     assert.deepEqual(await eyes(),locked)
     console.log('LIGHT',label,end)
   }
   await mark(60)
   await key('h');assert(await p.evaluate(()=>document.body.classList.contains('clear')))
   await until(60.5);await p.mouse.move(828,313);await p.mouse.down()
   await until(63.88,async k=>p.mouse.move(828+46*k,313+8*k))
   await p.mouse.up();await until(64);await mark(64)
   assert(Math.abs((await eyes())[3]-locked[3])>.02)
 }
 if(want('water')){
   startAt('water',64)
   await newGarden('fountain')
   await p.evaluate(()=>document.querySelector('#branches button:nth-child(2)').click())
   await until(64.5);await click('#branches button:nth-child(7)',65.15)
   await until(66.04);await click('#noon',66.7);await fade(67.27);await until(68);await mark(68)
   assert.equal(await p.locator('#clepsydra').getAttribute('data-state'),'正午齐喷')
   await jump('pump');await until(69.44);await key('v');await until(70.3)
   await p.mouse.move(970,295);await p.mouse.down();await until(72,async k=>p.mouse.move(970-115*k,295+21*k));await p.mouse.up()
   await mark(72)
 }
 if(want('study')){
   startAt('study',72)
   if(!p){await newGarden('pump');await key('v')}
   for(let j=0;j<19&&await p.locator('#objName').textContent()!=='午马';j++)await key('ArrowLeft')
   assert.equal(await p.locator('#objName').textContent(),'午马')
   await p.mouse.move(974,345);await p.mouse.down()
   await until(75.3,async k=>p.mouse.move(974+174*k,345+30*k));await p.mouse.up()
   await until(75.5);await click('#objDoc',76.5,240)
   await fade(77.24);await until(79);await mark(79)
   assert(await p.locator('#library[open]').count())
 }
 if(want('photo')){
   startAt('photo',79)
   await newGarden('shore')
   await key('p');await until(79.21)
   const s=await p.locator('#angle').boundingBox()
   x=s.x+s.width*.62;y=s.y+s.height*.5;alpha=1;await p.mouse.move(x,y);await p.mouse.down()
   await move([s.x+s.width*.31,y],80.36);await p.mouse.up()
   await click([790,334],81.04);await until(81.7)
   console.log('meter',await p.locator('#rangeMark').textContent())
   const down=p.waitForEvent('download')
   await click('#snap',82.4)
   const dl=await down;await dl.saveAs(dir+'/photo.png')
   const header=fs.readFileSync(dir+'/photo.png')
   assert.equal(header.readUInt32BE(16),3840);assert.equal(header.readUInt32BE(20),1608)
   await until(83);await mark(83)
 }
 if(want('album')){
   startAt('album',83)
   if(!p)await newGarden('shore');else await key('Escape')
   await key('Escape');await until(83.63)
   await move('#actions a',84.35);await release();await p.mouse.click(x,y);await p.waitForURL(/gallery.html/)
   await fullPlate()
   await wait(860);await hold();alpha=0
   await until(85.38);await click('#compare',86.13,200);await fullPlate();await until(87.25)
   await click('#all',87.94,280);await until(88.22)
   const box='#grid button[aria-label=方壶胜境]'
   await until(89.16,async k=>p.evaluate(([s,f])=>{
      const item=document.querySelector(s),grid=document.getElementById('grid')
      grid.scrollTop=(item.getBoundingClientRect().y+grid.scrollTop-innerHeight*.39)*f
   },[box,k]))
   await wait(240)
   await click('#grid button[aria-label=方壶胜境]',89.7,340);await fullPlate()
   await until(90.68);await move('#enterPhoto',91.44);await until(91.55)
   await release();await p.mouse.click(x,y);await p.waitForURL(/index.html/)
   await ready();alpha=0
   await p.keyboard.down('w');await until(93);await mark(93)
   assert.equal(await p.evaluate(()=>garden.m.id),'heaven')
   await key('h');await until(96);await p.keyboard.up('w')
 }
 flush();assert.deepEqual(errors,[]);console.log('PASS',i,Date.now()-start)
 }catch(e){flush();if(p)await p.screenshot({path:dir+'/failed.jpg',timeout:3000}).catch(()=>{});throw e}
 finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
