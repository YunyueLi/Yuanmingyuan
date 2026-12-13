// SPDX-License-Identifier: GPL-3.0-or-later
// Freeze each actual pose for two renders. Compare the default per-pass cull
// with the very same buffers fully submitted, including each visible mirror.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),fs=require('node:fs')
const exe=[process.env.CHROME,'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>p&&fs.existsSync(p))
async function run(){
 const browser=await chromium.launch({executablePath:exe,headless:true,args:['--disable-background-timer-throttling','--enable-gpu']})
 try{
  const page=await browser.newPage({viewport:{width:1280,height:720}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,320))})
  await page.goto('http://127.0.0.1:'+(process.env.PORT||18760)+'/')
  await page.waitForFunction(()=>window.garden?.ready(),null,{timeout:65000})
  await page.waitForTimeout(1700)
  let total=0,full=0
  for(const key of ['shore','fan','eastLake','wisdom','heaven','fountain','pump','cistern','cascade','sky','west','fuhai']){
    await page.evaluate(id=>garden.m.jump(id),key)
    await page.waitForTimeout(610)
    const result=await page.evaluate(()=>{
      const {scene,cam,render:r,store}=garden,gl=r.getContext(),info=r.info
      const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight
      const cull=scene.onBeforeRender,planes=scene.children.filter(o=>o.isReflector)
      const tiles=[],staticMeshes=store.lists.filter(row=>row.g.frustumCulled).map(row=>row.g)
      store.layers.land.traverse(o=>{if(o.isMesh&&!o.frustumCulled)tiles.push(o)})
      if(!planes.length||!tiles.length)throw Error('未读到反射面或地形分片')
      const settings=planes.map(o=>[o,o.onBeforeRender])
      let trial=0
      // Force the color target to refresh while leaving wave phase unchanged
      // on the actual draw of each water surface.
      for(const [o,fn] of settings)o.onBeforeRender=function(...args){
        const phase=o.material.uniforms.phase,t=phase.value
        try{phase.value+=trial*.5;fn.apply(o,args)}finally{phase.value=t}
      }
      function draw(){
        trial++;info.reset();r.render(scene,cam)
        const pixels=new Uint8Array(w*h*4)
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
        return {pixels,tris:info.render.triangles}
      }
      info.autoReset=false
      try{
        const a=draw()
        scene.onBeforeRender=()=>{for(const o of tiles)o.visible=true;r.setScissorTest(false)}
        for(const o of staticMeshes)o.frustumCulled=false
        const b=draw()
        let changed=0,peak=0,sum=0
        for(let j=0;j<a.pixels.length;j+=4){
          let d=0
          for(let i=j;i<j+3;i++)d=Math.max(d,Math.abs(a.pixels[i]-b.pixels[i]))
          peak=Math.max(peak,d);sum+=d;if(d>4)changed++
        }
        return {cut:a.tris,full:b.tris,peak,changed,mean:+(sum/(w*h)).toFixed(4)}
      }finally{
        for(const [o,fn] of settings)o.onBeforeRender=fn
        for(const o of staticMeshes)o.frustumCulled=true
        scene.onBeforeRender=cull;info.autoReset=true
      }
    })
    console.log(key,JSON.stringify(result))
    total+=result.cut;full+=result.full
    if(result.mean>.01||result.changed>96)errors.push([key,result])
  }
  console.log('三角形提交总量',total,full)
  assert(total<full);assert.deepEqual(errors,[])
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
