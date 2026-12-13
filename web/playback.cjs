// SPDX-License-Identifier: GPL-3.0-or-later
// Play the shipped files in real time. The media clock and compositor report different failures.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),fs=require('node:fs')
const host='http://127.0.0.1:'+(process.env.PORT||18760)+'/'
const executablePath=[process.env.CHROME,'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>p&&fs.existsSync(p))
;(async()=>{
 const browser=await chromium.launch({executablePath,args:['--mute-audio','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling']})
 try{
  const p=await browser.newPage({viewport:{width:1920,height:1080}})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  for(let [film,w,h,n] of [['premiere',3840,1608,2160],['film',3840,1608,1500],['water',3840,2160,456],['springs',3840,1608,768]]){
   if(process.env.REEL&&film!==process.env.REEL)continue
   // A zero cue is a genuine frame bookmark. It must not autoplay on return.
   await p.goto(host+'gallery.html?t=0#'+film)
   await p.waitForFunction(()=>{const v=document.querySelector('video');return v.readyState>=2&&!v.seeking})
   const run=await p.evaluate(async()=>{
    const v=document.querySelector('video')
    if(!v.paused)throw Error('首帧返回后应暂停')
    v.muted=true
    const time=performance.now(),log=[],buffer=[]
    let done=false
    const sample=(t,meta)=>{log.push([meta.mediaTime,t,meta.presentedFrames]);if(!done)v.requestVideoFrameCallback(sample)}
    v.requestVideoFrameCallback(sample)
    const end=new Promise((ok,fail)=>{
      v.onended=ok;v.onerror=()=>fail(Error('解码失败'))
      v.addEventListener('waiting',()=>{if(v.currentTime>.05)buffer.push(v.currentTime)})
      setTimeout(()=>fail(Error('播放超时')),1000*(15+v.duration*1.25))
    })
    await v.play();await end;done=true
    const result=v.getVideoPlaybackQuality()
    const span=log.slice(1).map(([sec],i)=>sec-log[i][0])
    return {size:[v.videoWidth,v.videoHeight],duration:v.duration,seconds:+((performance.now()-time)/1000).toFixed(2),
       decoded:result.totalVideoFrames,drops:result.droppedVideoFrames,buffer,callbacks:log.length,
       reversed:span.filter(dt=>dt<-.0001).length,largestStep:Math.round(24*Math.max(...span)),
       end:document.querySelector('#cutName').textContent}
   })
   console.log(film,run)
   assert.deepEqual(run.size,[w,h]);assert(Math.abs(run.duration-n/24)<.04)
   assert(run.decoded>=n-1);assert.equal(run.reversed,0);assert(run.callbacks>n*.9)
  }
  assert.deepEqual(errors,[])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
