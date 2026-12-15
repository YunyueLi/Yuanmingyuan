// SPDX-License-Identifier: GPL-3.0-or-later
// Native camera negatives from the garden. Run from the project root with
// tour/site.py on PORT (18768 by default), Chrome and playwright-core.
//   node source/stills.cjs --check
//   node source/stills.cjs --proof --only "6,48,桥下,三园,水车房,dusk-37"
//   node source/stills.cjs --samples 12 --out .work/stills/print
//   node source/stills.cjs --only "48" --settings corrections.json
// Settings example: {"48":{"ev":1.1,"stop":9.5,"bounce":1.04}}
// Eyepoint, sightline and lens always come from the gallery. Never read a
// previous plate. Render into a staging directory; the curator publishes it.
'use strict'
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {parseArgs}=require('node:util'),{createHash}=require('node:crypto')
const {values:opt,positionals}=parseArgs({allowPositionals:true,options:{
  check:{type:'boolean'},proof:{type:'boolean'},only:{type:'string'},out:{type:'string'},
  width:{type:'string'},samples:{type:'string'},settings:{type:'string'},root:{type:'string'}
}})
const env=process.env, root=path.resolve(opt.root||(path.basename(__dirname)==='source'?path.join(__dirname,'..'):'.'))
const read=name=>fs.readFileSync(path.join(root,name),'utf8')
const hash=bytes=>createHash('sha256').update(bytes).digest('hex')
const proof=!!opt.proof||env.PROOF==='1'
const width=proof?Number(opt.width||env.WIDTH||1024):3840,height=width*9/16
const samples=Number(opt.samples||env.SAMPLES||(proof?2:12))
assert(Number.isInteger(width)&&width%16===0&&width>=320&&width<=3840,'Width must be a multiple of 16')
assert(proof||!opt.width,'--width is only available for proofs')
assert(Number.isInteger(samples)&&samples>=(proof?1:8)&&samples<=128,'Use at least 8 samples for production')
const out=path.resolve(opt.out||env.STILLS_OUT||path.join(root,'.work/stills',proof?'proof':'print'))
assert(out!==path.join(root,'gallery'),'Use a staging directory for review')
const port=Number(env.PORT||18768)
assert(Number.isInteger(port)&&port>=1&&port<=65535)
const local='http://127.0.0.1:'+port+'/'
const requested=[opt.only||env.STILLS||'',...positionals].flatMap(s=>s.split(/[,，]/)).map(s=>s.trim().normalize('NFC')).filter(Boolean)
const settings=opt.settings?JSON.parse(fs.readFileSync(opt.settings,'utf8')):{}
const shots=JSON.parse(read('.work/m2/premiere.json'))
const index=read('web/plates/index.js').split(/\r?\n/)
function assigned(lines,key){
  const row=lines.find(l=>l.startsWith('window.'+key+'='))
  assert(row,'Missing '+key)
  return JSON.parse(row.slice(row.indexOf('=')+1).replace(/;\s*$/,''))
}
const photos=assigned(index,'photographs'),views=assigned(index,'viewpoints')
const {cameras}=assigned([read('web/data/world.js')],'YMY')
// enter.js uses four metres solely to represent the view vector. Restore the
// lens plane using the authored aim from studio.py and court.py. Preserve
// the direction from world.js, including its Blender float precision.
const aims={
  2:[0,0,1.4],4:[8.96,-17.6,2.39],6:[5.142,-25.517,.699],
  12:[8.96,-17.92,1.32],18:[6.76,-20.99,2.31],20:[8.72,-17.85,2.39],
  24:[-.5,-9,3.75],27:[6,-17.92,2.46],31:[0,5.35,2.56],37:[8.96,-20.1,1.17],
  41:[37.07,19.27,2.66],47:[39.32,19.41,2.68],48:[43.09,24.15,2.154]
}
const distance=(p,q)=>Math.hypot(...q.map((x,i)=>x-p[i]))
function resolve(id){
  let name=id.replace(/^dusk-/,'')
  if(Object.hasOwn(views,name))return views[name]
  const [,p,v,lens]=cameras.find(row=>parseInt(row[0],10)===Number(name))||[]
  assert(p&&aims[name],'Missing Blender camera '+name)
  const d=distance(p,aims[name]),q=p.map((x,i)=>x+v[i]*d/Math.hypot(...v))
  assert(distance(q,aims[name])<.002,'Blender aim changed for '+name)
  return [p,q,lens]
}
// Film lighting reference (one-based), exposure, aperture, near plane,
// optional atmospheric and bounce refinements. Morning, backlight, raking
// light and dry interiors keep their own sky and reflected colour.
const book={
  2:[4,-.46,8,2.1,{haze:.00138,dust:.10}],
  4:[10,.33,4,.16],6:[3,-.15,12,.024],
  12:[5,-.36,5.6,.18,{bounce:.89,dust:.24}],18:[11,.12,5,.095],
  20:[10,.5,5.6,.11],24:[4,-.32,6.3,.53],27:[2,-.40,4.5,.25],
  31:[10,1.04,5.6,.11,{bounce:1.01,dust:.31}],
  41:[5,.07,4.5,.15],47:[4,-.32,6.3,.32],48:[10,.83,9.5,.018,{dust:.19}],
  'dusk-18':[22,.68,4,.1],'dusk-24':[22,.58,5,.45],
  'dusk-27':[22,.45,5,.22],'dusk-37':[22,.61,6.3,.048],
  '三园':[4,-.49,9,45,{haze:.00072,dust:0,mist:0}],
  '京西山水':[14,-.49,9,72,{haze:.00088,dust:0,mist:0}],
  '庭柏':[4,-.41,8,2.3,{haze:.00125,dust:.09}],
  '扇面湖':[4,-.48,8,4.3,{haze:.00094,dust:.055,mist:0}],
  '东荷':[3,-.38,3.2,.19],'扇湖风荷':[3,-.47,3.6,.037],
  '斜堤':[4,-.32,5.6,.49],'西岸':[9,-.05,3.6,.17],
  '东夹道':[9,-.14,5,.25],'出入贤良':[6,-.26,5.6,.37],
  '大宫门':[5,-.36,5.6,.38],'正大光明':[7,-.38,5.6,.55],
  '殿内宝座':[8,.41,4,.14],'御座团龙':[8,.68,9,.064,{dust:.26,bounce:.79}],
  '奉三无私':[10,.68,4.5,.14,{bounce:.98,dust:.47}],
  '蓬岛瑶台':[21,-1.14,5.6,.31],'方壶胜境':[20,-.34,5.6,.86],
  '引桥':[20,-.31,5,.43],'方一桥':[5,-.29,5.6,.25],
  '方一桥水口':[12,-.24,4.5,.084],'桥下':[12,.12,5.6,.047,{bounce:1.07,dust:.14}],
  '鉴碧亭':[12,-.23,5,.35],'汀芷':[12,-.2,4,.13],
  '海岳开襟':[14,-.42,5.6,.85],'海岳湖面':[14,-.36,5.6,.62],
  '檐铃':[1,.13,4,.069],'铜铎云纹':[1,.18,7.1,.031],
  '水车房':[15,1.81,4.5,.14],'汲水轮':[15,2.11,3.6,.082],
  '锡海':[14,-.31,6.3,.65],'丑牛':[16,-.18,4,.059],
  '午马':[16,-.25,3.6,.054],'水力钟':[17,-.29,4.5,.17],
  '海晏堂':[18,-.42,5.6,.34],'大水法':[19,-.26,5.6,.31],
  '文殊亭':[13,-.32,5,.27],'正觉寺':[13,-.32,5.6,.4],
  '正觉殿':[13,-.33,5.6,.44],'殊像阁':[10,.98,4.5,.057,{bounce:.99,dust:.31}],
  '骑狮文殊':[10,.94,4,.062,{bounce:1,dust:.33}],
  '绮春园宫门':[5,-.34,5.6,.35],'月牙河':[12,-.21,4.5,.19],
  '迎晖殿':[13,-.32,5.6,.28],'堂内':[10,.76,4,.14,{bounce:.97}],
  '春雨轩':[5,-.23,5,.24],'涧壑余清':[12,-.24,4.5,.14],
  '杏岛木桥':[12,-.17,5,.15],'蕙气清阴':[10,.65,4.5,.055],
  '叶式洗':[10,.84,11,.014,{dust:.16}],'藤岸':[12,-.18,4,.15],
  '荷脉':[3,.22,11,.009,{bounce:.97,dust:.08}],
  '荷汀并影':[3,-.08,13,.028,{bounce:.89,dust:.1}],
  '荷心':[3,.12,12,.012,{bounce:.92,dust:.08}],
  '青房':[3,.07,16,.015,{bounce:.94,dust:.08}]
}
const names=Object.keys(photos)
assert.deepEqual([...names].sort(),Object.keys(book).sort(),'Update the lighting book to cover the entire photo index')
for(const name of [...requested,...Object.keys(settings)])assert(Object.hasOwn(photos,name),'Unknown photograph '+name)
function plan(id){
  const [p,q,lens]=resolve(id),xyz=[...p,...q]
  const [key,baseEV,aperture,clip,adjust]=book[id],take=shots[key-1]
  const night=id.startsWith('dusk-')
  assert(!!take[5]===night,id+' lighting mismatch')
  const {ev=baseEV,near=clip,stop=aperture,focus=distance(p,q),indirect=baseEV>.25?.76:.68,
    seconds=shots.slice(0,key-1).reduce((t,row)=>t+row[1],0)+take[1]/2,...override}=settings[id]||{}
  for(const k of Object.keys(override))assert(!night&&['axis','bounce','haze','sun','mist','wet','dust','amber'].includes(k),'Unsupported light override '+k)
  const mode=night?1:{...take[7],...adjust,...override}
  assert(p.length===3&&q.length===3&&[...xyz,lens,ev,stop,near,indirect,focus,seconds].every(Number.isFinite),id+' invalid camera')
  assert(p[2]>.1&&lens>0&&near>0&&focus>near&&stop>0&&seconds>=0,id+' invalid optical range')
  assert(photos[id]==null||Math.abs(lens-photos[id])<.01,id+' lens mismatch')
  if(!night)assert(mode.axis.length===3&&mode.axis.every(Number.isFinite)&&[mode.sun,mode.bounce,mode.dust,mode.haze].every(Number.isFinite),id+' missing daylight')
  return {id,reference:take[0],xyz,lens,ev,stop,near,indirect,focus,seconds,mode,night}
}
const plans=names.map(plan)
const queue=requested.length?[...new Set(requested)].map(k=>plans.find(p=>p.id===k)):plans
// Pairs of mirrored quasi-random subpixels ensure a centred lens. Lock
// water, mechanisms and mist to the same instant throughout a photograph.
function offsets(n){
  const rows=[]
  if(n%2)rows.push([0,0])
  for(let i=1;rows.length<n;i++){
    const x=(.5+i*.7548776662466927)%1-.5,y=(.5+i*.5698402909980532)%1-.5
    rows.push([x,y],[-x,-y])
  }
  return rows
}
const taps=offsets(samples)
function exposure(row){
  const {xyz,lens,ev,stop,near,indirect,focus,seconds,mode,night}=row
  return {poses:taps.map(([x,y])=>[xyz,seconds,x,y]),premiere:true,first:true,lossless:true,
    a:xyz,b:xyz,lens,ev,stop,near,indirect,rack:focus,mode,night,width,height}
}
function check(){
  for(const row of queue){
    const e=exposure(row)
    assert.equal(new Set(e.poses.map(p=>p.slice(2).join(','))).size,samples)
    console.log(row.id,row.reference,row.lens.toFixed(2)+'mm','f/'+row.stop,'focus='+row.focus.toFixed(4),'ev='+row.ev)
  }
  console.log(queue.length+'/'+plans.length,width+'x'+height,samples+' samples')
}
// Read a small luminance histogram immediately, while the drawing buffer
// still exists. The saved PNG comes directly from drawPlate, unmodified.
function capture(config){
  const png=window.garden.drawPlate(config)
  if(!png.startsWith('data:image/png;base64,'))throw Error('Rebuild web/game.js with the lossless drawPlate path')
  const stage=document.getElementById('stage')
  if(stage.width!==config.width||stage.height!==config.height)throw Error('Unexpected native resolution')
  const meter=document.createElement('canvas')
  meter.width=192;meter.height=108
  const ctx=meter.getContext('2d',{willReadFrequently:true})
  ctx.drawImage(stage,0,0,192,108)
  const data=ctx.getImageData(0,0,192,108).data
  const bins=new Uint32Array(256)
  let sum=0
  for(let i=0;i<data.length;i+=4){
    const y=Math.round(.2126*data[i]+.7152*data[i+1]+.0722*data[i+2])
    bins[y]++;sum+=y
  }
  const count=data.length/4
  function quantile(r){
    let acc=0
    for(let j=0;j<256;j++){acc+=bins[j];if(acc>=r*count)return j}
  }
  const stats={mean:+(sum/count).toFixed(2),low:quantile(.01),mid:quantile(.5),high:quantile(.99)}
  if(stats.high<7||stats.high-stats.low<4||stats.low>248)throw Error('Blank exposure '+JSON.stringify(stats))
  return {stats,data:png.slice(png.indexOf(',')+1)}
}
async function render(){
  const {chromium}=require('playwright-core')
  const browser=await chromium.launch({...(env.CHROME?{executablePath:env.CHROME}:{channel:'chrome'}),headless:true,
    args:['--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--mute-audio']})
  try{
    fs.mkdirSync(out,{recursive:true})
    const page=await browser.newPage({viewport:{width:1280,height:720}})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('console',m=>{if(m.type()==='error'&&/THREE.WebGLProgram|GL_OUT_OF_MEMORY|CONTEXT_LOST_WEBGL/.test(m.text()))errors.push(m.text().slice(0,300))})
    page.on('response',r=>{if(r.status()>=400&&r.url().includes('/web/'))errors.push(r.status()+' '+r.url())})
    const loaded=await page.goto(local+'?negative',{timeout:120000})
    assert(loaded?.ok(),'Check local tour server on PORT='+port)
    await page.waitForFunction(()=>window.garden?.ready(),null,{timeout:120000})
    const data=await page.evaluate(()=>[window.photographs,window.viewpoints,window.YMY.cameras])
    assert.deepEqual(data,[photos,views,cameras],'The served gallery cameras differ from the project')
    const bundle=await page.request.get(local+'web/game.js')
    const engine=hash(fs.readFileSync(path.join(root,'web/game.js')))
    assert(bundle.ok()&&hash(await bundle.body())===engine,'Check PORT and --root, wrong film bundle')
    const report={width,height,samples,proof,engine,frames:[]}
    const log=path.join(out,'exposures.json')
    const commit=(file,content)=>{fs.writeFileSync(file+'.part',content);fs.renameSync(file+'.part',file)}
    for(const [index,row] of queue.entries()){
      if(errors.length)throw Error(errors.join('\n'))
      const {id}=row
      const {stats,data}=await page.evaluate(capture,exposure(row)).catch(e=>{throw Error(id+': '+e.message)})
      const bytes=Buffer.from(data,'base64')
      assert(bytes.subarray(0,8).equals(Buffer.from('89504e470d0a1a0a','hex'))&&bytes.readUInt32BE(16)===width&&bytes.readUInt32BE(20)===height&&bytes.toString('ascii',-8+bytes.length,-4+bytes.length)==='IEND',id+' incomplete PNG')
      if(errors.length)throw Error(errors.join('\n'))
      const caution=stats.mid<(row.night?9:24)||stats.high-stats.low<44||stats.mid>209?'review exposure':''
      commit(path.join(out,id+'.png'),bytes)
      report.frames.push({...row,stats,caution,sha256:hash(bytes)})
      commit(log,JSON.stringify(report,null,2)+'\n')
      console.log(index+1+'/'+queue.length,id,width+'x'+height,stats,caution)
    }
    console.log('Saved',queue.length,'native plates to',out)
  }finally{await browser.close()}
}
if(opt.check)check()
else render().catch(e=>{console.error(e);process.exitCode=1})
