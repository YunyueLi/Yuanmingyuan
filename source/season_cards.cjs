// SPDX-License-Identifier: GPL-3.0-or-later
// Photograph the actual daylight presets from a fixed southern pond position.
const {chromium}=require('playwright-core'),fs=require('node:fs')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME||undefined,args:['--enable-gpu','--ignore-gpu-blocklist']})
 try{
  const p=await b.newPage()
  await p.goto('http://127.0.0.1:'+(process.env.PORT||18760)+'/?negative')
  await p.waitForFunction(()=>window.garden?.ready(),null,{timeout:90000})
  for(const id of [0,1,2,3,4,5]){
    const data=await p.evaluate(i=>{
      const a=[23.45,-33.65,2.31,5.2,-17.4,4.5]
      const poses=[[.0625,-.1875],[-.0625,.1875],[.3125,.0625],[-.1875,-.3125],[-.3125,.3125],[-.4375,-.0625],[.1875,.4375],[.4375,-.4375]].map(t=>[a,5.1,...t])
      return garden.drawPlate({poses,a,b:a,premiere:true,ev:[-.13,.82,-.06,-.44,.07,.02][i],lens:22,stop:6.3,night:i===1,mode:i,width:480,height:436,first:true,indirect:.76,near:.28})
    },id)
    fs.writeFileSync('web/season-'+id+'.jpg',Buffer.from(data.split(',')[1],'base64'))
    console.log(id,data.length)
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
