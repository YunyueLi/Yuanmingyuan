// SPDX-License-Identifier: GPL-3.0-or-later
// Acceptance at the public page, not the negative renderer. Check each reel
// marker against the same schedule the Blender rigs use, then leave the film.
'use strict'
const {chromium}=require('playwright-core'),fs=require('node:fs'),assert=require('node:assert/strict')
const {premiere,sample}=require('./track.cjs')
const host='http://127.0.0.1:'+(process.env.PORT||18760)+'/'
const dest='.work/premiere/review/'
fs.mkdirSync(dest,{recursive:true})
async function film(p){
  await p.goto(host+'gallery.html?t=0#premiere')
  await p.waitForFunction(()=>movie.readyState>=2&&!movie.seeking&&movie.paused)
  assert.equal(await p.locator('#chapters button').count(),premiere.length)
  const check=await p.evaluate(()=>[movie.duration,movie.videoWidth,movie.videoHeight,document.querySelector('#editions [aria-pressed=true]').textContent])
  assert.deepEqual(check,[90,1920,1080,'圆明园'])
  let start=0
  for(const [index,[name,dur]] of premiere.entries()){
    const t=start+dur/2,view=sample('premiere',t)
    await p.locator('#movie').evaluate((v,t)=>{v.currentTime=t},t)
    await p.waitForFunction(([name,t])=>movie.paused&&movie.readyState>=2&&!movie.seeking&&Math.abs(movie.currentTime-t)<.0001&&document.querySelector('#cutTitle').textContent===name,[name,t])
    assert.equal(await p.locator('#chapters [aria-current]').textContent(),name)
    assert.equal(await p.locator('#cutNumber').textContent(),String(index+1).padStart(2,'0'))
    if([3,12].includes(index))await p.screenshot({path:dest+'cinema-'+index+'.jpg',quality:91})
    console.log('verified',name,view.id,t)
    start+=dur
  }
  assert.equal(start,90)
  for(const [width,height] of [[1920,1080],[1280,720],[960,540],[1680,720],[1440,810]]){
    await p.setViewportSize({width,height})
    const dims=await p.evaluate(()=>{
      const elements=['#cinema','.screen','#movie','#filmFoot','#toggleFilm','#enterClip','#clip','#enlargeFilm']
      return elements.map(q=>{
        const {left,right,top,bottom}=document.querySelector(q).getBoundingClientRect()
        return [q,left,right,top,bottom]
      })
    })
    for(const [q,a,b,c,d] of dims)assert(a>=-1&&b<=width+1&&c>=-1&&d<=height+1&&b-a>10&&d-c>10,q+' outside '+width+' x '+height)
    assert(Math.abs((dims[2][1]+dims[2][2])/2-width/2)<1,'projection is off centre')
  }
  await p.locator('#muteFilm').click()
  assert(await p.locator('#movie').evaluate(v=>v.muted))
  await p.keyboard.press('m')
  assert(!(await p.locator('#movie').evaluate(v=>v.muted)))
  await p.locator('#scrub').focus()
  await p.keyboard.press('Home')
  await p.waitForFunction(()=>movie.readyState>=2&&!movie.seeking&&movie.currentTime<1/24)
  await p.keyboard.press('End')
  await p.waitForFunction(()=>movie.readyState>=2&&!movie.seeking&&movie.currentTime>90-1/24)
  await p.locator('#priorCuts').click()
  await p.waitForFunction(()=>document.querySelector('#chapters').scrollLeft<600)
  await p.locator('#nextCuts').click()
  // Refreshing a bookmark should keep it. A cold open should play or
  // provide the user gesture required by the browser's autoplay policy.
  assert.equal(p.url(),host+'gallery.html?t=0#premiere')
  await p.reload()
  await p.waitForFunction(()=>movie.readyState>=2&&!movie.seeking&&movie.paused&&movie.currentTime===0)
  await p.goto(host+'gallery.html#premiere')
  await p.waitForFunction(()=>!movie.paused||!document.querySelector('#playFilm').hidden)
  if(await p.locator('#playFilm').isVisible()){
    await p.screenshot({path:dest+'preview.jpg',quality:92})
    await p.locator('#playFilm').click()
  }
  await p.waitForFunction(()=>movie.currentTime>.16&&!movie.paused)
  const nextChapter=10
  const at=24*premiere.slice(0,nextChapter).reduce((sum,shot)=>sum+shot[1],0)
  await p.locator('#chapters button').nth(nextChapter).click()
  await p.waitForFunction(([first,last])=>!movie.seeking&&!movie.paused&&
    movie.currentTime*24>=first&&movie.currentTime*24<last,[at,at+24*premiere[nextChapter][1]])
  await p.locator('#movie').evaluate(v=>v.pause())
  await p.locator('#editions [href="#springs"]').click()
  await p.waitForFunction(()=>movie.readyState>=2&&movie.duration===32)
  await p.locator('#editions [href="#premiere"]').click()
  await p.waitForFunction(()=>movie.readyState>=2&&movie.duration===90)
  await p.locator('#movie').evaluate(v=>v.pause())
  console.log('Verified widescreen bounds, controls, bookmarks, all cuts and reel changes')
}
async function traveller(p){
  await p.goto(host+'?traveller#gate',{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>window.garden?.ready()&&garden.m.active&&garden.scene.getObjectByName('随行人')?.visible,null,{timeout:75000})
  await p.locator('#splash').waitFor({state:'detached'})
  await p.waitForTimeout(650)
  const current=()=>p.evaluate(()=>{let a=garden.scene.getObjectByName('随行人'),m=garden.m;return {p:m.p.toArray(),v:a.visible,q:a.position.toArray(),mode:m.mode}})
  const a=await current()
  assert.equal(a.mode,'walk')
  const image=tag=>p.screenshot({path:dest+tag+'.jpg',quality:91})
  await image('gate')
  await p.keyboard.down('w')
  try{await p.waitForFunction(x=>garden.m.p.y>x+2,a.p[1],{timeout:10000})}finally{await p.keyboard.up('w')}
  await p.waitForTimeout(400)
  const b=await current()
  assert(b.v&&Math.hypot(b.q[0]-b.p[0],b.q[1]-b.p[1])<.12)
  await p.keyboard.press('c')
  await p.waitForFunction(()=>!garden.scene.getObjectByName('随行人').visible)
  const c=await current()
  assert(Math.abs(c.p[1]-b.p[1])<.2)
  await image('pov')
  await p.keyboard.press('c')
  await p.waitForFunction(()=>garden.scene.getObjectByName('随行人').visible)
  console.log('C toggled twice. walked',b.p[1]-a.p[1], 'metres; leaked distance',c.p[1]-b.p[1])
}
;(async()=>{
 const chrome=await chromium.launch({executablePath:process.env.CHROME||undefined,args:['--mute-audio','--enable-gpu','--ignore-gpu-blocklist']})
 try{
   const p=await chrome.newPage({viewport:{width:1440,height:810}})
   const errors=[]
   p.on('pageerror',e=>errors.push(e.message))
   p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
   p.setDefaultTimeout(15000)
   if(!process.env.FIGURE_ONLY)await film(p)
   if(!process.env.FILM_ONLY)await traveller(p)
   assert.deepEqual(errors,[])
 }finally{await chrome.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
