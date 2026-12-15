// SPDX-License-Identifier: GPL-3.0-or-later
// Optional, localhost-only video seek and high-resolution photo check.
const {chromium}=require('../.work/web/node_modules/playwright-core')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const origin=process.argv[2]||'http://127.0.0.1:18779'
assert(/^http:\/\/127\.0\.0\.1:\d+$/.test(origin))
const executablePath=[process.env.CHROME,'/usr/bin/google-chrome','/usr/bin/chromium'].find(n=>n&&fs.existsSync(n))
async function check(){
 const browser=await chromium.launch({executablePath,headless:true,args:['--mute-audio','--disable-background-networking']})
 try{
  const p=await browser.newPage({viewport:{width:1440,height:810}})
  await p.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort())
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('response',res=>{if(res.status()>=400)errors.push(res.status()+' '+res.url())})
  for(const [film,time,sec,h] of [['premiere',21.25,90,1080],['film',51,62.5,804],['water',8,19,1080],['springs',26,32,804]]){
   await p.goto(origin+'/gallery.html?t='+time+'#'+film,{waitUntil:'domcontentloaded'})
   await p.waitForFunction(t=>{
    const v=document.querySelector('video')
    return v.error||(!v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-t)<.05)
   },time,{timeout:45000})
   const seen=await p.evaluate(()=>[movie.videoWidth,movie.videoHeight,movie.duration,movie.error?.message||''])
   assert.deepEqual(seen,[1920,h,sec,''])
   assert.equal(await p.locator('#scrub').getAttribute('role'),'slider')
   if(film==='premiere'){
     assert.equal(await p.locator('#specData .filmDetail').textContent(),'Blender Cycles')
     await p.waitForFunction(()=>filmCaptions.textContent.includes('大宫门'))
     await p.keyboard.press('c')
     assert((await p.locator('#filmCaptions').textContent()).includes('Great Palace Gate'))
     await p.keyboard.press('c')
     assert(await p.locator('#filmCaptions').isHidden())
     await p.keyboard.press('c')
     await p.evaluate(()=>document.querySelector('video').currentTime=16)
     await p.waitForFunction(()=>!movie.seeking&&Math.abs(movie.currentTime-16)<.05)
     assert(await p.locator('#filmCaptions').isHidden())
   }else assert(await p.locator('#captionMode').isHidden())
   const end=sec-0.25
   await p.evaluate(t=>document.querySelector('video').currentTime=t,end)
   await p.waitForFunction(t=>!movie.seeking&&movie.readyState>=2&&Math.abs(movie.currentTime-t)<.06,end,{timeout:45000})
   console.log(film,'定位与片尾回读通过')
  }
  await p.goto(origin+'/gallery.html#photo-'+encodeURIComponent('殿内宝座'))
  await p.waitForFunction(()=>mainImage.complete&&mainImage.naturalWidth===2048)
  assert.equal((await p.locator('#original').getAttribute('href')).split('?')[0],'gallery/殿内宝座.png')
  await p.keyboard.press('f')
  await p.keyboard.press('=')
  await p.waitForFunction(()=>large.complete&&large.naturalWidth===3840)
  assert.deepEqual(errors,[])
  console.log('照片预览、原图链接、放大载入通过')
 }finally{await browser.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
