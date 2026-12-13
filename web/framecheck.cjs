// SPDX-License-Identifier: GPL-3.0-or-later
// Test exact frames on both sides of cuts and the edges of each real film.
const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const exe=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const base='http://127.0.0.1:'+(process.env.PORT||18760)+'/gallery.html'
async function run(){
 const browser=await chromium.launch({executablePath:exe,headless:true,args:['--mute-audio']})
 try{
   const p=await browser.newPage({viewport:{width:1440,height:810}})
   const errors=[]
   p.on('pageerror',e=>errors.push(e.message))
   for(const [id,n,cut] of [['premiere',2160,108],['film',1500,108],['springs',768,96],['water',456,72]]){
     await p.goto(base+'?t='+((cut-.5)/24)+'#'+id)
     await p.locator('#inspectFrames').waitFor({state:'visible'})
     async function frame(i){
       await p.waitForFunction(i=>movie.readyState>=2&&movie.paused&&!movie.seeking&&Math.floor(movie.currentTime*24+.00001)===i,i)
       const info=await p.evaluate(()=>[document.querySelector('#frameNumber').textContent,document.querySelector('#cutName').textContent])
       assert.equal(Number(info[0].match(/[0-9]+/)[0]),i+1)
       assert.equal(Number(info[0].split('/')[1]),n)
       return info[1].slice(0,2)
     }
     assert.equal(await frame(cut-1),'01')
     await p.keyboard.press('Period');assert.equal(await frame(cut),'02')
     await p.keyboard.press('Comma');assert.equal(await frame(cut-1),'01')
     for(const [i,b] of [[0,'earlier'],[n-1,'later']]){
       await p.evaluate(i=>{movie.currentTime=(i+.5)/24},i)
       await frame(i)
       assert(await p.locator('#'+b).isDisabled())
     }
     console.log(id,n,'frames, first cut and both ends verified')
   }
   assert.deepEqual(errors,[])
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
