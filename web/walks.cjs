// SPDX-License-Identifier: GPL-3.0-or-later
// Run against the actual app and its packaged support fields. Screenshots are optional.
const fs=require('node:fs'),{chromium}=require('playwright-core'),assert=require('node:assert/strict')
const exe=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
async function run(){
 const browser=await chromium.launch({executablePath:exe,headless:true,args:['--enable-gpu','--disable-background-timer-throttling']})
 try{
   const p=await browser.newPage({viewport:{width:1440,height:810}})
   const errors=[]
   p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
   await p.goto('http://127.0.0.1:'+(process.env.PORT||18760)+'/?walks')
   const capture=async id=>{if(process.env.WALKS_OUT){fs.mkdirSync(process.env.WALKS_OUT,{recursive:true});await p.screenshot({path:process.env.WALKS_OUT+'/'+id+'.jpg',quality:94})}}
   await p.waitForSelector('#walks[open] img',{timeout:45000})
   await p.waitForTimeout(600);await capture('folio')
   const key=k=>p.keyboard.press(k)
   for(const [width,height] of [[1440,810],[1024,576],[1920,810]]){
    await p.setViewportSize({width,height})
    for(let j=0;j<6;j++){
     const b=p.locator('.walkRows button').nth(j)
     await b.click()
     assert.equal((await p.locator('.walkRows button[aria-pressed=true]').count()),1)
     const n=await p.locator('.walkNodes button').count()
     for(let k=0;k<n;k++){
      await key('ArrowRight')
      const info=await p.evaluate(()=>{
        const items=[...document.querySelectorAll('#walks button,#walks output')]
        const inside=items.every(el=>{const b=el.getBoundingClientRect();return b.x>=0&&b.right<=innerWidth+.5&&b.top>=0&&b.bottom<=innerHeight+.5})
        const tag=document.querySelector('#walks .walkNodes button[aria-pressed=true] span').textContent
        return {inside,ok:document.querySelector('#walks output').textContent.startsWith(tag)}
      })
      assert(info.inside&&info.ok,[j,k,width,height,JSON.stringify(info)])
     }
    }
    await p.waitForTimeout(530);await capture('temple'+width)
    console.log('Layout',width,height,'checked')
   }
   await p.setViewportSize({width:1440,height:810})
   await key('ArrowUp');await key('ArrowDown');await key('ArrowRight');await key('ArrowRight')
   await key('Enter');await p.waitForFunction(()=>garden.m.trip?.id==='temple')
   assert(await p.evaluate(()=>garden.m.trip.distance>=62.5))
   await p.waitForTimeout(1690)
   await p.mouse.move(610,300);await p.mouse.down();await p.mouse.move(910,310,{steps:12});await p.mouse.up()
   await p.waitForTimeout(100);const old=await p.evaluate(()=>({d:garden.m.trip.distance,a:garden.m.fa}))
   await p.waitForTimeout(3200);const current=await p.evaluate(()=>({d:garden.m.trip.distance,a:garden.m.fa}))
   assert(current.d>old.d&&Math.abs(current.a-old.a)>.4,JSON.stringify({old,current}))
   await key('Space');const d=await p.evaluate(()=>garden.m.trip.distance)
   await p.waitForTimeout(420);assert.equal(d,await p.evaluate(()=>garden.m.trip.distance))
   await key('Space');await p.keyboard.down('w');await p.waitForTimeout(420);await p.keyboard.up('w')
   assert(await p.evaluate(()=>!garden.m.trip&&garden.m.mode==='walk'))
   await p.waitForTimeout(270)
   const rejoin=await p.evaluate(()=>{
     const m=garden.m,prev=m.p.clone()
     garden.action('tour')
     return {id:m.trip?.id,d:m.trip?.distance,move:m.p.distanceTo(prev)}
   })
   assert(rejoin.id==='temple'&&rejoin.d>62&&rejoin.move<.00001,JSON.stringify(rejoin))
   await p.waitForTimeout(1250)
   assert(await p.evaluate(d=>garden.m.trip.distance>d,rejoin.d))
   await key('j')
   assert(await p.evaluate(()=>!garden.m.trip&&!!garden.m.resumePath))
   console.log('原路接续',rejoin)
   await key('g');await p.waitForSelector('#sheet[open] .preferences')
   assert.match(await p.locator('#route').textContent(),/续行.*文殊亭/)
   for(const [width,height] of [[1024,576],[1920,810],[1440,810]]){
     await p.setViewportSize({width,height});await p.waitForTimeout(330)
     await capture('adjust'+width)
     const bounds=await p.evaluate(()=>{
       const sheet=document.getElementById('sheet')
       // The paint around the route button intentionally extends past the
       // hit area. Check the text and controls, excluding painted pseudo-elements.
       const big=[...sheet.querySelectorAll('button,input,select,.bindings>div>div,small')].filter(el=>{
         const box=el.getBoundingClientRect()
         if(box.left<0||box.right>innerWidth||box.top<0||box.bottom>innerHeight)return true
         if(el.matches('input,select'))return el.scrollWidth>el.clientWidth+2
         const r=document.createRange();r.selectNodeContents(el)
         const txt=r.getBoundingClientRect()
         return txt.width>0&&(txt.left<box.left-2||txt.right>box.right+2)
       }).map(el=>el.textContent)
       return {width:sheet.scrollWidth-sheet.clientWidth,height:sheet.scrollHeight-sheet.clientHeight,big}
     })
     console.log('设置',width,bounds)
     assert(bounds.width<3&&bounds.height<3&&!bounds.big.length)
   }
   for(const id of ['pace','look']){
     await p.locator('#'+id).press('End')
     assert.notEqual(await p.locator('#'+id+'Read').textContent(),'1.00×')
   }
   await p.click('#baseline')
   assert.deepEqual(await p.evaluate(()=>[garden.m.pace,garden.m.look]),[1,.00265])
   assert.deepEqual(await p.locator('#sheet output').allTextContents(),['1.00×','1.00×'])
   await p.click('#route')
   assert(await p.evaluate(()=>garden.m.trip?.id==='temple'&&garden.m.trip.distance>62))
   await key('j')
   await key('m');await p.waitForTimeout(650);await capture('map')
   assert.deepEqual(errors,[])
   console.log('非起点出发、拖动环顾、恢复朝向、停步、接管通过',old,current)
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
