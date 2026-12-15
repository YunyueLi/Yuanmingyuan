// SPDX-License-Identifier: GPL-3.0-or-later
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import vm from 'node:vm'
import {root,cache,site,stage,probe,digest,readJSON,signature} from './media.mjs'
import {subtitles} from './edition.mjs'
import {serve,interval} from './worker.mjs'
import {cleanJPG,cleanPNG} from './images.mjs'

process.chdir(root)
const partial=process.argv.includes('--partial'),fast=process.argv.includes('--release')
const origin=process.argv.find(v=>/^http:\/\/127\.0\.0\.1:\d+$/.test(v))
const publicURL=origin||'https://yuanmingyuan.ungetsu.net'
const catalogue=readJSON(path.join(stage,'videos.json'))
const paths=readJSON(path.join(cache,'managed.json'))
const approved=readJSON(path.join(cache,'files.json')),images=readJSON(path.join(cache,'photos.json'))
assert(partial&&!fast||catalogue.complete,'发布需要四部影片，请运行 node deploy/build.mjs')
const files=Object.entries(catalogue.files)
assert.equal(files.length,catalogue.complete?4:2)
const read=id=>fs.readFileSync(path.join(site,id))
const text=id=>read(id).toString('utf8')
const accepted=new Set(paths)
const failLeak=['/'+'Users/','/'+'Volumes/','/'+'private/var/','/'+'home/','file:///','127.0.0.1:','localhost:', 'CLOUDFLARE_'+'API_TOKEN','BEGIN '+'PRIVATE KEY','oauth_token =','refresh_token =','-----BEGIN '+'OPENSSH']
const managed=[]
function scan(dir=''){
 for(const file of fs.readdirSync(path.join(site,dir),{withFileTypes:true})){
  const id=dir+file.name
  assert(!file.name.startsWith('.')&&!file.isSymbolicLink(),id)
  if(file.isDirectory()){scan(id+'/');continue}
  assert(file.isFile()&&accepted.has(id),'未授权资源 '+id)
  assert(/^(?:share\.jpg|_headers|README\.md|(?:index|gallery)\.html|web\/(?:plates\/[\p{L}\d-]+\.jpg|plates\/index\.js|data\/\w+\.js|(?:album|game|gauge|edition|daylight|surfaces)\.js|(?:garden|landscape|imprint|walks|album)\.css|ink\.ttf|brush\.svg|(?:FONT|THREE)-LICENSE\.txt)|atlas\/(?:section\.svg|guide\.png)|sound\/(?:lake|summer)\.flac|gallery\/(?:[\p{L}\d-]+\.png|圆明园封面\.jpg|圆明园\.(?:en|zh)\.srt)|preview\/[\p{L}\d-]+\.webp|segments\/[a-f0-9]{64}\.bin)$/u.test(id),'资源类型不匹配 '+id)
  managed.push(id)
  const photo=id.match(/^(?:gallery|preview)\/(.+)\.(png|webp)$/)
  const sig=signature(path.join(site,id))
  assert.equal(sig,photo?images[photo[1]+'.png']?.[photo[2]]:approved[id]?.file,id+' 已变化，请重新构建')
  assert(fs.statSync(path.join(site,id)).size<=25*1024**2,id)
  if(fast)continue
  const content=read(id)
  for(const needle of failLeak)assert(!content.includes(needle),'发现本机路径或凭证标记 '+id)
  if(id.endsWith('.png'))assert(cleanPNG(fs.readFileSync(id)).equals(content),'PNG 像素或色彩块有变化 '+id)
  if(id.endsWith('.js'))new vm.Script(content.toString('utf8'),{filename:id})
 }
}
scan()
assert.deepEqual(managed.sort(),paths)
assert(paths.length<20000)
for(const id of ['index.html','gallery.html']){
 const html=text(id)
 assert(html.includes('https://yuanmingyuan.ungetsu.net/share.jpg'))
 for(const [,target] of html.matchAll(/(?:src|href|poster)="([^"]*)"/g)){
  if(!target||/^(https?:|data:|#)/.test(target))continue
  const name=decodeURIComponent(new URL(target,publicURL).pathname.slice(1))
  assert(accepted.has(name)||Object.hasOwn(catalogue.geometry,'/'+name)||Object.hasOwn(catalogue.photos,'/'+name),'缺少网页引用 '+name)
 }
}
assert(text('gallery.html').includes('id="captionMode"'))
assert(text('gallery.html').includes('id="scrub" role="slider"'))
assert(text('web/album.js').includes('Blender Cycles'))
assert(text('web/album.js').includes("hasAttribute('data-stream')"))
const meta=JSON.parse(text('web/edition.js').trim().split('window.gardenEdition=')[1].slice(0,-1))
assert.equal(catalogue.revision,meta.revision)
assert.deepEqual(meta.captions,subtitles())
for(const lang of ['zh','en'])assert(accepted.has('gallery/圆明园.'+lang+'.srt'))
for(const id of Object.keys(meta.hashes)){
 const key='web/data/'+id+'.js',part=catalogue.geometry['/'+key]
 if(part){
  assert(part.list.length<50&&part.list.every(p=>accepted.has(p.slice(1))))
  assert.equal(part.sha,meta.hashes[id]);assert.equal(part.size,meta.weights[id])
 }else{
  assert(accepted.has(key),key)
  assert.equal(fs.statSync(path.join(site,key)).size,meta.weights[id])
  if(!fast)assert.equal(digest(read(key)),meta.hashes[id])
 }
}
for(const key of ['gate','region27','region17'])assert(meta.hashes[key]?.length===64)
for(const id of ['index.html','gallery.html']){
 assert(text(id).includes('web/edition.js?v='+meta.revision))
 assert(text(id).includes('web/gauge.js?v='+meta.revision))
}
assert(read('share.jpg').equals(cleanJPG(fs.readFileSync('发布/封面/圆明园封面横版1.91比1.jpg'))))
const pictures=Object.keys(JSON.parse(text('web/plates/index.js').split('window.photographs=')[1].split(/[;\n]/)[0]))
for(const key of pictures)for(const name of ['preview/'+key+'.webp','gallery/'+key+'.png','web/plates/'+key+'.jpg'])assert(accepted.has(name)||Object.hasOwn(catalogue.photos,"/"+name),name)
for(const [file,f] of Object.entries(catalogue.photos)){
 assert(/^\/gallery\/[\p{L}\d-]+\.png$/u.test(file))
 assert(f.list.length<50&&f.list.every(p=>accepted.has(p.slice(1))))
 assert.equal(digest(cleanPNG(fs.readFileSync(file.slice(1)))),f.sha)
}
for(const [file,f] of files){
 assert(f.list.length<50&&f.list.every(p=>accepted.has(p.slice(1))))
 const probeResult=readJSON(path.join(cache,path.basename(file)+'.json'))
 assert.equal(probeResult.sha,f.sha)
 if(file==='/gallery/圆明园.mp4')assert.deepEqual([probeResult.width,probeResult.height,probeResult.frames,probeResult.fps,probeResult.seconds],[1920,1080,2160,24,90])
}
console.log('资源清单通过',managed.length,'项，照片',pictures.length,'组，影片',files.length,'部')
if(fast)process.exit(0)

function env(withRange){
 return {ASSETS:{async fetch(req){
  const id=decodeURIComponent(new URL(req.url).pathname.slice(1))
  if(!accepted.has(id))return new Response(null,{status:404})
  const b=read(id)
  if(withRange&&req.headers.has('Range')){
   const [start,end]=interval(req.headers.get('Range'),b.length)
   return new Response(b.subarray(start,end+1),{status:206,headers:{'Content-Range':'bytes '+start+'-'+end+'/'+b.length}})
  }
  return new Response(b)
 }}}
}
async function get(file,headers={},method='GET',ranges=false){
 const req=new Request(new URL(file,publicURL),{headers,method,redirect:'manual'})
 if(origin)return fetch(req)
 return serve(req,env(ranges))
}
const body=async res=>Buffer.from(await res.arrayBuffer())
assert((await body(await get('/?walks'))).equals(read('index.html')))
for(const name of ['/.env','/.git/config','/deploy/worker.mjs','/.work/online-cache','/source/build.py','/web/album.js.map','/videos.json','/project/Wanfang.blend','/unknown.mp4']){
 assert.equal((await get(name)).status,404,name)
}
if(origin)for(const name of ['/web/imprint.css','/web/edition.js','/web/gauge.js','/gallery/圆明园.zh.srt','/gallery/圆明园.en.srt','/web/data/world.js','/web/plates/方壶胜境.jpg','/preview/殿内宝座.webp','/gallery/殿内宝座.png','/share.jpg','/gallery.html','/README.md']){
 const res=await get(name)
 assert.equal(res.status,200,name)
 assert((await body(res)).equals(read(name.slice(1))),name)
}
for(const [file,f] of Object.entries(catalogue.photos)){
 const res=await get(file)
 assert.equal(res.status,200)
 assert.equal(res.headers.get('content-type'),'image/png')
 const b=await body(res)
 assert.equal(digest(b),f.sha)
 assert(cleanPNG(fs.readFileSync(file.slice(1))).equals(b))
 const slice=await get(file,{Range:'bytes='+(f.chunk-13)+'-'+(f.chunk+27)})
 assert.equal(slice.status,206)
 assert((await body(slice)).equals(b.subarray(f.chunk-13,f.chunk+28)))
 console.log(file,'4K',b[24],'bit 原图字节及跨分片回读通过')
}
for(const [file,part] of Object.entries(catalogue.geometry)){
 for(const ranges of origin?[false]:[false,true]){
  const res=await get(file+'?v='+part.sha,{},'GET',ranges)
  assert.equal(res.status,200);assert.match(res.headers.get('content-type'),/javascript/)
  assert.equal(digest(await body(res)),part.sha)
 }
}
for(const [file,f] of files){
 const src=fs.readFileSync(path.join(cache,path.basename(file)))
 assert.equal(digest(src),f.sha)
 const info=probe(src)
 assert(info.fast&&info.fps===24&&info.width===1920)
 if(file==='/gallery/圆明园.mp4')assert.deepEqual([info.height,info.frames,info.seconds],[1080,2160,90])
 const target=file+'?v='+meta.revision
 const head=await get(target,{},'HEAD')
 assert.equal(head.status,200)
 assert.equal(head.headers.get('accept-ranges'),'bytes')
 assert.equal(head.headers.get('content-type'),'video/mp4')
 if(head.headers.has('content-length'))assert.equal(Number(head.headers.get('content-length')),f.size)
 const etag=head.headers.get('etag')
 assert(etag)
 const cases=[['0-1',0,1],['-101',f.size-101,f.size-1],[f.chunk-37+'-'+(f.chunk+111),f.chunk-37,f.chunk+111],[f.size-19+'-',f.size-19,f.size-1],['0-255',0,255]]
 for(const [range,start,end] of cases){
  for(const mode of origin?[false]:[false,true]){
   const res=await get(target,{Range:'bytes='+range,'If-Range':etag},'GET',mode)
   assert.equal(res.status,206,file+' '+range)
   assert.equal(res.headers.get('content-range'),'bytes '+start+'-'+end+'/'+f.size)
   assert.equal(Number(res.headers.get('content-length')),end-start+1)
   assert((await body(res)).equals(src.subarray(start,end+1)),file+' '+range)
  }
 }
 const miss=await get(target,{Range:'bytes='+f.size+'-'})
 assert.equal(miss.status,416)
 assert.equal(miss.headers.get('content-range'),'bytes */'+f.size)
 const cached=await get(target,{'If-None-Match':etag})
 assert.equal(cached.status,304)
 const full=await get(target,{Range:'bytes=1-2','If-Range':'"other"'})
 assert.equal(full.status,200)
 assert.equal(digest(await body(full)),f.sha)
 console.log(file,info.width+'×'+info.height,info.frames,'帧，整片、拖动、跨段和缓存通过')
}
