// SPDX-License-Identifier: GPL-3.0-or-later
/**
 * 入画行游往返实测。使用已发布到本地服务的游戏、影片和 4K 照片。
 * NODE_PATH="$PWD/.work/web/node_modules" node web/projection.cjs
 * 可选 PORT、CHROME。独立无头浏览器，顺序执行，不写存档或测试图片到工程。
 */
'use strict'
const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {sample,premiere}=require('./track.cjs')
const base='http://127.0.0.1:'+(process.env.PORT||18760)+'/'
const executablePath=[process.env.CHROME,
  '/usr/bin/google-chrome','/usr/bin/chromium'].find(p=>p&&fs.existsSync(p))
const checks=[
  {reel:'premiere',title:'圆明园',t:1.875,id:'changchun',width:1440,height:810},
  {reel:'premiere',title:'圆明园',t:21.25,id:'gate',width:1440,height:810},
  {reel:'premiere',title:'圆明园',t:76.125,id:'heaven',width:1440,height:810},
  {reel:'premiere',title:'圆明园',t:85.25,id:'fuhai',width:1440,height:810},
  {reel:'springs',title:'听泉',t:14.42,id:'pump',width:1120,height:630},
  {reel:'film',title:'入苑',t:48.2200,id:'fountain',width:1120,height:630},
  {reel:'water',title:'水殿',t:16.7700,id:'shore',width:1260,height:540},
  {reel:'springs',title:'听泉',t:1.6,id:'shore',width:1440,height:810},
  {title:'荷脉',id:'lotus',width:1440,height:810,ev:.47},
  {title:'叶式洗',id:'xing',width:1440,height:810,ev:.77},
  {title:'方壶胜境',id:'heaven',width:1440,height:810,ev:0},
  {title:'正大光明',id:'hall',width:1440,height:810,ev:0},
  {title:'殿内宝座',id:'throne',width:1440,height:810,ev:.22},
  {title:'文殊亭',id:'wisdom',width:1440,height:810,ev:0},
  {title:'扇湖风荷',id:'eastLake',width:1440,height:810,ev:0},
  {title:'御座团龙',id:'throne',width:1120,height:630}
]
const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]))
function close(a,b,field,tol=1e-6){
 assert(Number.isFinite(a)&&Math.abs(a-b)<=tol,field+' 实测 '+a+'，应为 '+b+'，容差 '+tol)
}
async function live(p){
 await p.waitForFunction(()=>window.garden?.ready()&&garden.m.active,null,{timeout:50000})
 await p.locator('#splash').waitFor({state:'detached',timeout:6000})
}
function camera(p){
 return p.evaluate(()=>{
  const {m,cam}=garden
  return {id:m.id,mode:m.mode,pos:cam.position.toArray(),direction:cam.getWorldDirection(cam.position.clone()).toArray(),
   yaw:m.fa,pitch:m.fp,fov:cam.fov,aspect:cam.aspect,light:document.querySelector('[data-act=day]').dataset.label,
   ev:Number(document.getElementById('ev').value),step:Number(document.getElementById('ev').step)}
 })
}
async function original(p,title){
 await p.waitForFunction(name=>{
  const img=document.getElementById('mainImage')
  if(!img?.complete||img.naturalWidth!==3840)return false
  const original=new URL(img.src),revision=window.gardenEdition?.revision
  return decodeURIComponent(original.pathname)==='/gallery/'+name+'.png'&&!!revision&&original.search==='?v='+revision
 },title)
 assert.equal(decodeURIComponent(new URL(p.url()).hash),'#photo-'+title)
 assert.equal(await p.locator('#title').textContent(),title)
}
async function screen(p){
 const video=p.locator('#movie')
 await video.waitFor({state:'visible'})
 return video.evaluate(v=>{
  const rect=v.getBoundingClientRect(),x=rect.x+rect.width/2,y=rect.y+rect.height/2
  if(document.elementFromPoint(x,y)!==v||v.readyState<2||v.seeking||!v.paused)
   throw Error('播放器画面被遮挡、未解码或未停在指定帧')
  const canvas=document.createElement('canvas');canvas.width=64;canvas.height=32
  const ctx=canvas.getContext('2d')
  ctx.drawImage(v,0,0,64,32)
  const colors=ctx.getImageData(0,0,64,32).data
  const luma=Array.from({length:2048},(_,i)=>.2126*colors[4*i]+.7152*colors[4*i+1]+.0722*colors[4*i+2])
  if(Math.max(...luma)-Math.min(...luma)<12)throw Error('视频像素近乎空白')
  return luma
 })
}
async function project(p,test){
 const {reel,title,t,id,width,height}=test
 await p.setViewportSize({width,height})
 const hash=reel?'#'+reel:'#photo-'+encodeURIComponent(title)
 await p.goto(base+'gallery.html'+hash,{waitUntil:'domcontentloaded'})
 let expected,pixels
 if(reel){
  await p.waitForFunction(()=>document.querySelector('#movie')?.readyState>=2)
  // A new browser profile may require a user gesture before playing the first reel.
  if(await p.locator('#playFilm').isVisible())await p.locator('#playFilm').click()
  await p.waitForFunction(()=>!movie.paused&&movie.currentTime>0&&document.getElementById('playFilm').hidden)
  await p.locator('#movie').evaluate((video,time)=>{video.pause();video.currentTime=time},t)
  await p.waitForFunction(time=>movie.paused&&!movie.seeking&&movie.readyState>=2&&Math.abs(movie.currentTime-time)<.001,t)
  const paused=await p.locator('#movie').evaluate(video=>({at:video.currentTime,src:decodeURIComponent(video.currentSrc),width:video.videoWidth}))
  assert(paused.src.includes('/'+title+'.mp4'));assert.equal(paused.width,reel==='premiere'?1920:3840)
  pixels=await screen(p)
  expected=sample(reel,t)
  assert.equal(expected.id,id)
 }else{
  await original(p,title)
  const [eye,look,lens]=await p.evaluate(name=>window.viewpoints[name],title)
  const shot=premiere.find(row=>row[13]?.printView?.[0]===title)
  if(shot){
    assert.equal(shot[8],id)
    assert.deepEqual(shot[13].printView,[title,eye,look,lens])
  }
  expected={xyz:[...eye,...look],lens,mode:shot?shot[7]:3,ev:shot?shot[6]:test.ev??.43}
 }
 const [request]=await Promise.all([
  p.waitForRequest(req=>req.isNavigationRequest()&&new URL(req.url()).pathname==='/index.html'),
  p.locator(reel?'#enterClip':'#enterPhoto').click()
 ])
 const query=new URL(request.url()).searchParams
 assert.equal(query.get(reel?'reel':'still'),reel||title)
 if(reel)close(Number(query.get('t')),t,'入画时间',.0001)
 await live(p)
 const eye=await camera(p)
 const pos=expected.xyz.slice(0,3),delta=expected.xyz.slice(3).map((v,i)=>v-pos[i])
 const vector=delta.map(v=>v/Math.hypot(...delta))
 assert.equal(eye.id,id);assert.equal(eye.mode,'fly')
 close(distance(eye.pos,pos),0,'眼点')
 close(distance(eye.direction,vector),0,'光轴')
 close(eye.yaw,Math.atan2(delta[0],delta[1]),'水平角')
 close(eye.pitch,Math.atan2(delta[2],Math.hypot(...delta.slice(0,2))),'俯仰角')
 close(eye.aspect,width/height,'画幅')
 close(eye.fov,Math.atan(18*height/(width*expected.lens))*360/Math.PI,'垂直视角')
 assert(eye.light.includes(typeof expected.mode==='object'?'片中光影':['斜阳','上灯','雨霁','晴昼','晓雾','云阴'][expected.mode]),'时辰 '+eye.light)
 close(eye.ev,expected.ev,'曝光',Math.max(.00001,(eye.step||0)/2+.00001))
 console.log(title,t===undefined?'照片':t+' 秒',eye.id,'眼点',eye.pos.map(x=>x.toFixed(4)).join(', '),'视角',eye.fov.toFixed(4),eye.light)
 const back=p.locator('#backToFrame')
 assert.equal(await back.textContent(),reel?'回到影片':'回到原图')
 const url=new URL(await back.getAttribute('href'),p.url())
 assert.equal(url.hash,hash)
 if(reel)close(Number(url.searchParams.get('t')),t,'返回链接时间',.0001)
 await p.keyboard.down('w')
 try{
  await p.waitForFunction(start=>Math.hypot(...garden.m.p.toArray().map((v,i)=>v-start[i]))>.12,pos,{timeout:6500})
 }finally{await p.keyboard.up('w')}
 if(!reel){
  await p.keyboard.down('ArrowRight')
  try{await p.waitForFunction(y=>garden.m.fa>y+.08,eye.yaw)}finally{await p.keyboard.up('ArrowRight')}
 }
 const moved=await camera(p)
 assert(distance(moved.pos,pos)>.1)
 await back.click()
 await p.waitForURL(url=>url.pathname==='/gallery.html'&&url.hash===hash)
 if(reel){
  await p.waitForFunction(()=>window.firstFrame&&window.firstSeek!==undefined)
  const restored=await p.evaluate(()=>{
   const video=document.getElementById('movie')
   return {at:window.firstSeek,target:window.seekTarget,frame:window.firstFrame,
    src:decodeURIComponent(video.currentSrc),open:video.closest('dialog').open,paused:video.paused}
  })
  assert(restored.open&&restored.src.includes('/'+title+'.mp4'))
  console.log('  返回影片',restored)
  close(restored.target,t,'播放器寻址时间',.0001)
  // Compare the presentation timestamp, not elapsed wall time after playback resumes.
  close(restored.frame.pts,Math.floor(t*24)/24,'返回画面的时间戳',.0001)
  assert(restored.paused,'返回影片应保持暂停')
  close(restored.at,t,'返回后的首次 seeked 时间',.0001)
  const returned=await screen(p)
  const rms=distance(pixels,returned)/Math.sqrt(pixels.length)
  close(rms,0,'入画前后画面亮度均方根差',1)
  console.log('  实际解码画面亮度均方根差',rms.toFixed(5))
  if(process.env.PROJECTION_PREVIEW){
   await p.waitForTimeout(470)
   console.log('PREVIEW '+(await p.screenshot({type:'jpeg',quality:63})).toString('base64'))
  }
 }else{
  await original(p,title)
  const saved=await p.evaluate(()=>JSON.parse(sessionStorage.getItem('yuan.bookmark')))
  assert.equal(saved.id,id);assert(distance(saved.xyz,pos)>.1&&saved.yaw>eye.yaw+.07)
  await p.locator('a.return:visible').click()
  await live(p)
  const restored=await camera(p)
  assert.equal(restored.id,id);assert.equal(restored.mode,saved.mode)
  close(distance(restored.pos,saved.xyz),0,'返回行游眼点')
  for(const field of ['yaw','pitch','fov'])close(restored[field],saved[field],'返回行游 '+field)
  console.log('  返回 4K 原图并恢复漫游，眼点位移',distance(restored.pos,pos).toFixed(3),'米')
 }
}
async function main(){
 const browser=await chromium.launch({executablePath,headless:true,args:['--mute-audio','--ignore-gpu-blocklist','--enable-gpu']})
 const failures=[]
 try{
  const p=await browser.newPage({deviceScaleFactor:1})
  p.setDefaultTimeout(15000)
  p.on('pageerror',e=>failures.push(e.message))
  p.on('response',r=>{if(r.status()>=400)failures.push(r.status()+' '+r.url())})
  await p.addInitScript(()=>{
   localStorage.setItem('yuan.quality','low')
   // Observe the native seek and first frame submitted to the compositor.
   if(location.pathname.endsWith('gallery.html')&&location.search.includes('t=')){
    document.addEventListener('loadstart',event=>{
     if(event.target.id!=='movie')return
     event.target.requestVideoFrameCallback((now,meta)=>{
      window.firstFrame={pts:meta.mediaTime,sequence:meta.presentedFrames}
     })
    },true)
    document.addEventListener('seeking',event=>{
     if(event.target.id==='movie'&&window.seekTarget===undefined)window.seekTarget=event.target.currentTime
    },true)
    document.addEventListener('seeked',event=>{
     if(event.target.id==='movie'&&window.firstSeek===undefined)window.firstSeek=event.target.currentTime
    },true)
   }
  })
  for(const item of checks){
   if(process.env.REEL&&item.reel!==process.env.REEL)continue
   try{await project(p,item)}catch(error){failures.push(item.title+' '+error.message);console.error(item.title,error.stack)}
  }
 }finally{await browser.close()}
 assert.deepEqual(failures,[])
 console.log('所选三维机位、移动和往返均通过。')
}
main().catch(e=>{console.error(e);process.exitCode=1})
