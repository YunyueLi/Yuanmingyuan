// SPDX-License-Identifier: GPL-3.0-or-later
// Changing daylight, freeze, resumption and the two independent navigation modes.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),fs=require('node:fs')
const exe=[process.env.CHROME,'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>p&&fs.existsSync(p))
async function check(){
 const browser=await chromium.launch({executablePath:exe,args:['--enable-gpu','--ignore-gpu-blocklist','--mute-audio']})
 try{
 const p=await browser.newPage({viewport:{width:1440,height:810}})
 const errors=[]
 p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
 p.on('console',m=>{if(m.type()==='error'){errors.push(m.text());console.error(m.text().slice(-510))}})
 const wait=n=>p.waitForTimeout(n)
 const shot=async name=>{fs.mkdirSync('.work/look',{recursive:true});await wait(380);await p.screenshot({path:'.work/look/'+name+'.jpg',quality:93,timeout:20000})}
 const sun=()=>p.evaluate(()=>{const s=garden.scene.children.find(o=>o.isDirectionalLight);return [...s.position.clone().sub(s.target.position).normalize().toArray(),s.intensity,garden.render.toneMappingExposure]})
 const label=()=>p.locator('nav [data-act=day]').getAttribute('data-label')
 await p.goto('http://127.0.0.1:'+(process.env.PORT||18760)+'/index.html#shore')
 await p.waitForFunction(()=>window.garden?.ready(),null,{timeout:48000});await wait(1530)
 await p.keyboard.press('l')
 assert((await p.locator('#sunFace').boundingBox()).height>100)
 await p.click('[data-minute="340"]');await shot('firstsun');const morning=await sun()
 await p.click('[data-minute="720"]');await wait(400);const noon=await sun()
 await p.click('[data-minute="1080"]');await shot('lastsun');const evening=await sun()
 await p.click('[data-minute="1260"]');await shot('afterdark');const night=await sun()
 console.log('晨、午、暮、夜',morning,noon,evening,night)
 assert(morning[0]>.7&&evening[0]<-.7&&noon[2]>.9&&night[3]<.01)
 await p.click('[data-minute="720"]');await p.click('#passDay');await wait(960)
 await p.keyboard.press('Escape');await wait(690)
 assert.equal(await p.locator('#sundial').isVisible(),false)
 const after=await sun()
 assert(after[0]<noon[0]-.004)
 await p.keyboard.press('p');await wait(320)
 const locked=await sun();await wait(780);assert.deepEqual(locked,await sun())
 await p.keyboard.press('Escape')
 await p.click('nav [data-act=day]');await p.click('[data-minute="1080"]');await p.keyboard.press('l')
 await p.keyboard.press('m');await p.click('#journals');await p.click('#sealNow');await p.keyboard.press('Escape')
 await p.keyboard.press('t');await wait(1050);assert(!(await label()).includes('18∶00'))
 await p.keyboard.press('m');await p.click('#journals');await p.click('#impressions button:first-child');await wait(1200)
 assert((await label()).includes('18∶00'))
 assert.deepEqual(errors,[])
 console.log('日影、流转、暂停取景与钤印回读通过。')
 }finally{await browser.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
