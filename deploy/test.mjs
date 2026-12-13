// SPDX-License-Identifier: GPL-3.0-or-later
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import vm from 'node:vm'
import {root,cache,site,stage,probe,digest,readJSON,signature} from './media.mjs'
import {serve,interval} from './worker.mjs'
import {cleanPNG} from './images.mjs'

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
const failLeak=['/Users/','/Volumes/','/private/var/','/home/','file:///','127.0.0.1:','localhost:', 'CLOUDFLARE_API_TOKEN','BEGIN PRIVATE KEY','oauth_token =','refresh_token =','-----BEGIN OPENSSH']
const managed=[]
function scan(dir=''){
 for(const file of fs.readdirSync(path.join(site,dir),{withFileTypes:true})){
  const id=dir+file.name
  assert(!file.name.startsWith('.')&&!file.isSymbolicLink(),id)
  if(file.isDirectory()){scan(id+'/');continue}
  assert(file.isFile()&&accepted.has(id),'未授权资源 '+id)
  assert(/^(?:share\.jpg|_headers|README\.md|(?:index|gallery)\.html|web\/(?:plates\/[\p{L}\d-]+\.jpg|plates\/index\.js|data\/\w+\.js|(?:album|game|daylight|surfaces)\.js|(?:garden|landscape|imprint|walks|album)\.css|ink\.ttf|brush\.svg|(?:FONT|THREE)-LICENSE\.txt)|atlas\/(?:section\.svg|guide\.png)|sound\/(?:lake|summer)\.flac|gallery\/(?:[\p{L}\d-]+\.png|圆明园封面\.jpg|圆明园\.en\.srt)|preview\/[\p{L}\d-]+\.webp|segments\/[a-f0-9]{64}\.bin)$/u.test(id),'资源类型不匹配 '+id)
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
  assert(accepted.has(name),'缺少网页引用 '+name)
 }
}
assert(text('gallery.html').includes('1920 px'))
assert(text('web/album.js').includes("file='preview/'"))
assert(read('share.jpg').equals(fs.readFileSync('发布/封面/圆明园封面横版1.91比1.jpg')))
const pictures=Object.keys(JSON.parse(text('web/plates/index.js').split('window.photographs=')[1].split(/[;\n]/)[0]))
for(const key of pictures)for(const name of ['preview/'+key+'.webp','gallery/'+key+'.png','web/plates/'+key+'.jpg'])assert(accepted.has(name),name)
for(const [file,f] of files){
 assert(f.list.length<50&&f.list.every(p=>accepted.has(p.slice(1))))
 assert.equal(readJSON(path.join(cache,path.basename(file)+'.json')).sha,f.sha)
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
if(origin)for(const name of ['/web/imprint.css','/web/data/world.js','/web/plates/方壶胜境.jpg','/preview/殿内宝座.webp','/gallery/殿内宝座.png','/share.jpg','/gallery.html','/README.md']){
 const res=await get(name)
 assert.equal(res.status,200,name)
 assert((await body(res)).equals(read(name.slice(1))),name)
}
for(const [file,f] of files){
 const src=fs.readFileSync(path.join(cache,path.basename(file)))
 assert.equal(digest(src),f.sha)
 const info=probe(src)
 assert(info.fast&&info.fps===24&&info.width===1920)
 const target=file+'?v=garden15'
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
