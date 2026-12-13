// SPDX-License-Identifier: GPL-3.0-or-later
// Local integration check. Run against the built garden after the film is installed.
// NODE_PATH="$PWD/.work/web/node_modules" node web/return.cjs
const assert=require('node:assert/strict')
const {chromium}=require('playwright-core')
const base='http://127.0.0.1:'+(process.env.PORT||18760)+'/'
async function run(){
 const b=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--mute-audio']})
 try{
  const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.setDefaultTimeout(60000)
  await p.addInitScript(()=>localStorage.setItem('yuan.quality','low'))
  const ready=async()=>{
   await p.waitForFunction(()=>window.garden?.ready()&&garden.m.active)
   await p.locator('#splash').waitFor({state:'detached'})
  }
  const person=()=>p.waitForFunction(()=>garden.scene.getObjectByName('随行人')?.visible===true)
  await p.goto(base+'#gate');await ready()
  assert(await p.locator('#walkHint').isVisible())
  await p.keyboard.press('c');await person()
  const before=await p.evaluate(()=>{document.getElementById('ev').value=.31;return garden.m.p.toArray()})
  await p.keyboard.press('Escape')
  await p.locator('#pause .screening').click()
  await p.waitForFunction(()=>document.querySelector('#movie')?.readyState>=1)
  await p.locator('#movie').evaluate(v=>{v.pause();v.currentTime=.64})
  await p.waitForFunction(()=>movie.paused&&!movie.seeking&&movie.readyState>=2)
  await p.locator('#enterClip').click();await ready()
  const link=await p.locator('#backToFrame').evaluate(a=>a.href)
  assert.equal(new URL(link).hash,'#premiere')
  await p.evaluate(()=>garden.go('hall'))
  assert(await p.locator('#backToFrame').isVisible())
  assert.equal(await p.locator('#backToFrame').evaluate(a=>a.href),link)
  assert.equal(Number(await p.locator('#ev').inputValue()),0)
  assert.notEqual(await p.locator('nav [data-act=day]').getAttribute('data-label'),'片中光影')
  await p.keyboard.press('Escape')
  assert.equal(await p.locator('#pause .screening').evaluate(a=>a.href),link)
  await p.locator('#pause .screening').click()
  await p.waitForFunction(()=>document.querySelector('#cinema')?.open&&movie.paused&&movie.readyState>=2&&!movie.seeking)
  assert.deepEqual(await p.evaluate(()=>['yuan.bookmark','yuan.frameBookmark'].map(k=>JSON.parse(sessionStorage.getItem(k))?.id)),['gate','hall'])
  await p.locator('#cinema a.return').click();await ready();await person()
  assert.deepEqual(await p.evaluate(()=>[garden.m.id,garden.m.mode,garden.m.p.toArray()]),['gate','walk',before])
  assert.equal(Number(await p.locator('#ev').inputValue()),.31)
  assert.deepEqual(errors,[])
  console.log('大宫门随行进入影片，跳景返回原帧，再回原位置与曝光，通过')
 }finally{await b.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
