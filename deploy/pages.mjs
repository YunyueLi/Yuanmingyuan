// SPDX-License-Identifier: GPL-3.0-or-later
// From project root: node deploy/pages.mjs [--test]
// Optional PAGES_ORIGIN overrides only the canonical URLs in share cards.
import fs from 'node:fs'
import path from 'node:path'
import http from 'node:http'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
import {once} from 'node:events'
import assert from 'node:assert/strict'
import {root,site,stage,cache,digest,readJSON,write} from './media.mjs'

process.chdir(root)
const target=path.join(root,'.work/pages')
const prefix='/Yuanmingyuan/'
const origin=new URL(process.env.PAGES_ORIGIN||'https://yunyueli.github.io')
assert(origin.protocol==='https:'&&!origin.username&&!origin.password)
const address=origin.origin+prefix
const webBase='https://yuanmingyuan.ungetsu.net/'
const source=readJSON(path.join(cache,'managed.json'))
const video=readJSON(path.join(stage,'videos.json'))
const used=new Map(),read=p=>fs.readFileSync(path.join(site,p))
const mime={'.html':'text/html; charset=utf-8','.svg':'image/svg+xml','.css':'text/css','.js':'text/javascript','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.flac':'audio/flac','.ttf':'font/ttf','.mp4':'video/mp4'}
const changes=(s,old,next)=>{
 const result=s.replaceAll(old,next)
 assert.notEqual(result,s,'请核对网页结构 '+String(old))
 return result
}
function transform(file,s){
 if(file==='README.md'){
  s=changes(s,'Choose **原图** to save a 3840 × 2160 PNG.','Choose **下载** to save a 2048 × 1152 WebP image.')
  s=changes(s,'照片先载入预览，选“原图”可保存 3840×2160 的 PNG。','网页照片为 2048×1152 的 WebP。选择“下载”可保存同尺寸照片。')
 }
 if(['index.html','gallery.html','README.md'].includes(file))s=changes(s,webBase,address)
 if(file==='gallery.html'){
  s=changes(s,'保存原始 4K PNG','保存 2048×1152 WebP')
  s=changes(s,'下载原图','下载 2048×1152 WebP')
  s=changes(s,'<span>原图</span>','<span>下载</span>')
  s=changes(s,'class="resolution">4K','class="resolution">2048 px')
 }
 if(file==='web/album.js'){
  s=changes(s,"const still=id=>'gallery/'+id+'.png'","const still=id=>'preview/'+id+'.webp'")
  s=changes(s,"const original=still(id),file='preview/'+id+'.webp'","const file=still(id)")
  s=changes(s,"$('original').href=original","$('original').href=file")
  s=changes(s,'-3840x2160.png','-2048x1152.webp')
  s=changes(s,'const exact=3840/','const exact=2048/')
  s=changes(s,/^ img\.onerror=.+$/gm," img.onerror=()=>{if(token===flight)notice('高清照片未能载入，当前显示缩略图。')}")
  s=changes(s,/^ if\(zoom>1&&viewer\.open&&.+$/gm,'')
  s=changes(s,"if(zoom<=1)$('large').src=file","$('large').src=file")
 }
 if(file==='web/game.js'){
  s=changes(s,/href="gallery\/([^"\n]+)\.png"/g,'href="preview/$1.webp"')
  assert(!s.includes('href="gallery/')||!s.match(/href="gallery\/[^"]+\.png"/))
  for(const [,name] of s.matchAll(/href="preview\/([^"]+\.webp)"/g))
   assert(source.includes('preview/'+JSON.parse('"'+name+'"')),'未找到文章插图 '+name)
 }
 if(file.endsWith('.js'))new vm.Script(s,{filename:file})
 assert(!s.includes(webBase))
 return Buffer.from(s)
}
function put(id,b){
 assert(!used.has(id))
 assert(!path.isAbsolute(id)&&!id.split('/').some(x=>x==='..'||x===''))
 assert(b.length<100*1024**2,'文件超出仓库限制 '+id)
 const out=path.join(target,id)
 let cur=target
 for(const e of id.split('/')){
  cur=path.join(cur,e)
  if(fs.existsSync(cur))assert(!fs.lstatSync(cur).isSymbolicLink())
 }
 if(!fs.existsSync(out)||!fs.readFileSync(out).equals(b))write(out,b)
 used.set(id,b.length)
}
function build(){
 execFileSync(process.execPath,['deploy/test.mjs','--release'],{stdio:'inherit'})
 assert(video.complete)
 fs.mkdirSync(target,{recursive:true})
 assert(!fs.lstatSync(target).isSymbolicLink())
 for(const id of source){
  if(id==='_headers'||id.startsWith('segments/')||/^gallery\/.+\.png$/.test(id))continue
  const b=read(id)
  put(id,['index.html','gallery.html','web/game.js','web/album.js','README.md'].includes(id)?transform(id,b.toString('utf8')):b)
 }
 for(const [id,data] of Object.entries(video.files)){
  const b=fs.readFileSync(path.join(cache,path.basename(id)))
  assert.equal(digest(b),data.sha)
  put(id.slice(1),b)
 }
 put('.nojekyll',Buffer.alloc(0))
 for(const f of fs.readdirSync(target,{recursive:true,withFileTypes:true})){
  const id=path.relative(target,path.join(f.parentPath,f.name))
  assert(!f.isSymbolicLink()&&(f.isDirectory()||used.has(id)),'备用目录含未授权文件 '+id)
 }
 for(const id of ['index.html','gallery.html']){
  const s=fs.readFileSync(path.join(target,id),'utf8')
  assert(s.includes(address+'share.jpg'))
  for(const [,link] of s.matchAll(/(?:src|href|poster)="([^"]+)"/g)){
   if(/^(data:|https?:|#)/.test(link))continue
   const url=new URL(link,address)
   assert(url.pathname.startsWith(prefix)&&used.has(decodeURIComponent(url.pathname.slice(prefix.length))),link)
  }
 }
 const total=[...used.values()].reduce((n,b)=>n+b,0)
 assert(total<1e9)
 console.log('GitHub Pages 备用包',used.size,'个文件',total,'字节',(total/1024**2).toFixed(1),'MiB')
 for(const [k,v] of used)if(v>=50*1024**2)console.log('Git 大文件提醒',k,v)
}
async function test(){
 const {chromium}=await import('../.work/web/node_modules/playwright-core/index.mjs')
 const executablePath=[process.env.CHROME,'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium'].find(n=>n&&fs.existsSync(n))
 const errors=[],seen=new Set()
 const server=http.createServer((req,res)=>{
  let url
  try{url=decodeURIComponent(new URL(req.url,'http://localhost').pathname)}catch{res.writeHead(400).end();return}
  const id=url.slice(prefix.length)||'index.html'
  if(!url.startsWith(prefix)||!used.has(id)||id==='.nojekyll'){
   errors.push('未找到 '+url)
   res.writeHead(404).end()
   return
  }
  seen.add(id)
  const size=used.get(id),range=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range||'')
  const start=range?Number(range[1]):0,end=range&&range[2]?Math.min(+range[2],size-1):size-1
  if(start>end){res.writeHead(416).end();return}
  if(range)res.setHeader('Content-Range','bytes '+start+'-'+end+'/'+size)
  res.writeHead(range?206:200,{'Content-Type':mime[path.extname(id)]||'text/plain; charset=utf-8','Content-Length':end-start+1,'Accept-Ranges':'bytes'})
  if(req.method==='HEAD'){res.end();return}
  const stream=fs.createReadStream(path.join(target,id),{start,end})
  res.on('close',()=>stream.destroy())
  stream.pipe(res)
 })
 server.listen(0,'127.0.0.1')
 await once(server,'listening')
 const base='http://127.0.0.1:'+server.address().port+prefix
 let browser
 try{
  browser=await chromium.launch({headless:true,executablePath,args:['--mute-audio','--disable-background-networking','--ignore-gpu-blocklist','--enable-gpu']})
  const p=await browser.newPage({viewport:{width:1280,height:720}})
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():(errors.push('子路径之外的资源 '+r.request().url()),r.abort()))
  p.on('pageerror',e=>errors.push(e.message))
  for(const [reel,t,seconds] of [['film',22.5,62.5],['springs',17,32],['water',14,19],['premiere',770/24,90]]){
   await p.goto(base+'gallery.html?t='+t+'#'+reel,{waitUntil:'domcontentloaded'})
   await p.waitForFunction(t=>!movie.seeking&&movie.readyState>=2&&Math.abs(movie.currentTime-t)<.05,t)
   assert.deepEqual(await p.evaluate(()=>[movie.videoWidth,movie.duration]),[1920,seconds])
  }
  await p.goto(base+'gallery.html#photo-'+encodeURIComponent('殿内宝座'))
  await p.waitForFunction(()=>mainImage.naturalWidth===2048&&mainImage.complete)
  assert.equal(await p.locator('#original').getAttribute('href'),'preview/殿内宝座.webp')
  const [download]=await Promise.all([p.waitForEvent('download'),p.locator('#original').click()])
  assert(download.suggestedFilename().endsWith('2048x1152.webp'))
  assert.equal(fs.statSync(await download.path()).size,used.get('preview/殿内宝座.webp'))
  await p.keyboard.press('f');await p.keyboard.press('=')
  await p.waitForFunction(()=>large.complete&&large.naturalWidth===2048)
  await p.keyboard.press('f')
  const [nav]=await Promise.all([p.waitForRequest(r=>r.isNavigationRequest()&&r.url().startsWith(base+'index.html?still=')),p.locator('#enterPhoto').click()])
  assert.equal(new URL(nav.url()).searchParams.get('still'),'殿内宝座')
  await p.waitForFunction(()=>window.garden?.ready()&&garden.m.active,null,{timeout:65000})
  assert.equal(await p.evaluate(()=>garden.m.id),'throne')
  assert.equal(p.url(),base+'index.html#throne')
  // Simulate one late district. Its pump and statuary must be ready before
  // the visitor arrives, while the initial view remains independent of them.
  let release
  const valve=new Promise(done=>{release=done})
  await p.route('**/web/data/region17.js',async r=>{await valve;await r.continue()})
  try{
   await p.goto(base,{waitUntil:'domcontentloaded'})
   await p.waitForFunction(()=>window.garden?.ready(),null,{timeout:65000})
   assert.equal(await p.evaluate(()=>garden.m.id),'shore')
   assert(await p.evaluate(()=>Object.keys(garden.store.layers).length<45))
   await p.evaluate(()=>{window.arrivalTest=garden.go('fountain')})
   await p.waitForFunction(()=>document.querySelector('#shutter').textContent.includes('海晏堂'))
   assert.equal(await p.evaluate(()=>garden.m.id),'shore')
  }finally{release()}
  assert.equal(await p.evaluate(()=>window.arrivalTest),true)
  assert.equal(await p.evaluate(()=>garden.m.id),'fountain')
  assert(await p.evaluate(()=>[17,27,28].every(n=>garden.store.layers['region'+n])))
  await p.waitForFunction(()=>Object.keys(garden.store.layers).length===45,null,{timeout:65000})
  for(const f of ['web/imprint.css','web/data/world.js','web/ink.ttf','web/game.js','preview/殿内宝座.webp'])assert(seen.has(f),f)
  assert.deepEqual(errors,[])
  console.log('本地子路径验证通过',prefix,'根入口、四部影片、下载及从照片进入行游，共请求',seen.size,'项')
 }finally{
  if(browser)await browser.close()
  server.closeAllConnections();server.close()
 }
}
build()
if(process.argv.includes('--test'))await test()
