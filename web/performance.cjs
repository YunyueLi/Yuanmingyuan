// SPDX-License-Identifier: GPL-3.0-or-later
// Exercise the actual rAF loop while turning, after the initial shader compile.
const {chromium}=require('playwright-core')
const fs=require('node:fs')
const exe=[process.env.CHROME,'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>p&&fs.existsSync(p))
async function run(){
 const browser=await chromium.launch({executablePath:exe,headless:true,args:['--disable-background-timer-throttling','--enable-gpu']})
 try{
  const page=await browser.newPage({viewport:{width:+process.env.W||1440,height:+process.env.H||810}})
  page.on('pageerror',e=>console.error(e.message))
  let start=Date.now()
  await page.goto('http://127.0.0.1:'+(process.env.PORT||18760)+'/')
  await page.waitForFunction(()=>window.garden?.ready(),null,{timeout:45000})
  console.log('首次可交互',Date.now()-start,'ms')
  await page.waitForTimeout(1800)
  for(const key of (process.env.PLACES||'shore,fan,eastLake,temple,wisdom,hall,heaven,changchun,cascade,qGate,yinghui,xing,pump,cistern,fountain,sky,west,fuhai').split(',')){
   await page.evaluate(key=>garden.m.jump(key),key);await page.waitForTimeout(830)
   await page.keyboard.down('ArrowRight')
   const stats=await page.evaluate(async()=>{
     let start=performance.now(),last=0,count=0,a=[]
     const {render,m}=garden,gl=render.getContext()
     for(;;){
       const t=await new Promise(r=>requestAnimationFrame(r))
       if(last&&count!==render.info.render.frame&&t-start>500)a.push(t-last)
       if(count!==render.info.render.frame){last=t;count=render.info.render.frame}
       if(t-start>3800)break
     }
     a.sort((x,y)=>x-y)
     return {fps:+(a.length*1000/a.reduce((x,y)=>x+y,0)).toFixed(1),p95_ms:+a[Math.floor(a.length*.95)].toFixed(1),width:gl.drawingBufferWidth,height:gl.drawingBufferHeight}
   })
   await page.keyboard.up('ArrowRight');console.log(key,stats)
  }
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
