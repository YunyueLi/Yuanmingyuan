// SPDX-License-Identifier: GPL-3.0-or-later
import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
import {root,cache,site,stage,media,digest,write,readJSON,signature} from './media.mjs'
import {photos,cleanJPG,cleanPNG} from './images.mjs'

process.chdir(root)
const demo=process.argv.includes('--partial')
assert(process.argv.slice(2).every(a=>a==='--partial'),'Use --partial only for local tests')
const kept=new Set(),pack=path.join(cache,'files.json'),old=readJSON(pack)||{},stamp={}
const release=path.join(stage,'videos.json')
const text=b=>b.toString('utf8')
const bytes=p=>fs.readFileSync(p)
const publicFile=p=>path.join(site,p)
const base='https://yuanmingyuan.ungetsu.net'
const photoKeys=JSON.parse(text(bytes('web/plates/index.js')).split('window.photographs=')[1].split(/[;\n]/)[0])
function fix(s,from,to){
 const r=s.replace(from,to)
 assert(r!==s,'网页结构已变化，请检查 '+String(from))
 return r
}
function album(s){
 // Keep the PNG download and upgrade the full screen image on first zoom.
 s=fix(s,'const file=still(id),',"const original=still(id),file='preview/'+id+'.webp',")
 s=fix(s,"$('original').href=file","$('original').href=original")
 s=fix(s,"$('large').src=$('mainImage').src=file","$('mainImage').src=file\n  if(zoom<=1)$('large').src=file")
 s=fix(s,"img.onerror=()=>{if(token===flight)notice(", "img.onerror=()=>{if(token!==flight)return;if(!img.src.endsWith('.png')){img.onload=()=>{if(token===flight)$('large').src=$('mainImage').src=original,$('mainImage').style.opacity=1};img.src=original;return}notice(")
 s=fix(s,"zoom=next;transform()", "zoom=next;transform()\n if(zoom>1&&viewer.open&&$('large').getAttribute('src')!==still(records[active][0]))$('large').src=still(records[active][0])")
 return s
}
function page(s,id){
 if(id==='index.html'){
  const weights=Object.fromEntries(fs.readdirSync('web/data').filter(n=>/^[a-z0-9_]+\.js$/.test(n))
    .map(n=>[n.slice(0,-3),fs.statSync('web/data/'+n).size]))
  const hashes=Object.fromEntries(Object.keys(weights).map(k=>[k,digest(bytes('web/data/'+k+'.js'))]))
  s=fix(s,'<body>',"<body data-stream data-weights='"+JSON.stringify(weights)+"' data-hashes='"+JSON.stringify(hashes)+"'>")
 }
 if(id==='gallery.html'){
  s=fix(s,/(id="specData".+?class="resolution">)4K/,'$11920 px')
  s=fix(s,'title="保存影片" aria-label="保存影片"','title="保存网页版影片" aria-label="保存网页版影片"')
 }
 const title=id==='index.html'?'圆明园三园数字复原计划':'圆明三园影像志'
 const desc='从大宫门出发，沿水岸去万方安和，再到海晏堂看十二生肖喷水。三园的数字复原仍在进行。'
 const url=base+(id==='index.html'?'/':'/'+id)
 const tags={'og:type':'website','og:title':title,'og:description':desc,'og:url':url,'og:image':base+'/share.jpg','og:image:width':'1200','og:image:height':'630','og:image:alt':'暮色中的蓬岛瑶台与水面倒影','twitter:card':'summary_large_image','twitter:title':title,'twitter:description':desc,'twitter:image':base+'/share.jpg',description:desc}
 const meta=Object.entries(tags).filter(([k])=>!s.includes('="'+k+'"')).map(([k,v])=>'<meta '+(k.startsWith('og:')?'property':'name')+'="'+k+'" content="'+v+'">')
 return fix(s,'</head>',meta.join('\n')+'\n</head>')
}
const policy=digest(bytes('deploy/build.mjs'))+digest(bytes('deploy/images.mjs'))
function put(id,src=id,convert){
 assert(!kept.has(id),'重复文件 '+id)
 kept.add(id)
 const file=publicFile(id)
 const key=typeof src==='string'?policy+signature(src):digest(src)
 if(old[id]?.key===key&&fs.existsSync(file)&&old[id].file===signature(file)){
  stamp[id]=old[id]
  return
 }
 let data=typeof src==='string'?bytes(src):src
 if(convert)data=convert(data)
 assert(data.length>0&&data.length<=25*1024*1024,id+' 文件体积异常')
 if(typeof src==='string')assert.equal(policy+signature(src),key,'重建时源文件发生变化，请重试')
 write(file,data)
 stamp[id]={key,file:signature(file)}
}
fs.mkdirSync(site,{recursive:true})
photos(kept)
const films=media(demo?['听泉','水殿']:[])
for(const id of ['index.html','gallery.html'])put(id,id,b=>page(text(b),id))
for(const id of ['web/album.css','web/garden.css','web/landscape.css','web/walks.css','web/imprint.css','web/brush.svg','web/ink.ttf',
 'web/FONT-LICENSE.txt','web/THREE-LICENSE.txt','web/surfaces.js','web/daylight.js','web/plates/index.js',
 'atlas/section.svg','sound/lake.flac','sound/summer.flac','gallery/圆明园.en.srt'])put(id)
put('README.md','deploy/visitor.md')
put('_headers','deploy/headers.txt')
put('atlas/guide.png','atlas/guide.png',cleanPNG)
put('gallery/圆明园封面.jpg','gallery/圆明园封面.jpg',cleanJPG)
put('share.jpg','发布/封面/圆明园封面横版1.91比1.jpg',cleanJPG)
put('web/album.js','web/album.js',b=>album(text(b)))
put('web/game.js','web/game.js',b=>fix(text(b),/\.src="gallery\/"\+([\w$]+)\+"\.png"/,'.src="preview/"+$1+".webp"'))
for(const id of [...Object.keys(photoKeys),'film','water','springs']){
 assert(/^[\p{L}\d-]+$/u.test(id))
 const file='web/plates/'+id+'.jpg'
 put(file,file,cleanJPG)
}
const parts=['axis','base','beds','boat','forest','gate','grove','hall','inside','land','life','palace','world','walk',
 ...['fan','fanghu','isle','jade','moon','nine','qichun','temple','west','xing'].map(n=>'walk_'+n),
 ...Array.from({length:23},(_,i)=>'region'+(i+15))]
for(const id of parts)put('web/data/'+id+'.js')
assert.deepEqual(fs.readdirSync('web/data').filter(f=>f.endsWith('.js')&&!f.startsWith('.')).sort(),parts.map(k=>k+'.js').sort(),'请检查有变动的网页场景分区')
const manifest={complete:!demo,files:{}},chunk=8*1024*1024
for(const film of films){
 const b=bytes(path.join(cache,film.name+'.mp4'))
 assert.equal(digest(b),film.sha)
 const list=[]
 for(let start=0;start<b.length;start+=chunk){
  const part=b.subarray(start,start+chunk),id='segments/'+digest(part)+'.bin'
  if(!kept.has(id))put(id,part)
  list.push('/'+id)
 }
 manifest.files['/gallery/'+film.name+'.mp4']={size:b.length,chunk,list,sha:film.sha}
}
// Only remove previous managed outputs. Unknown additions always prevent publication.
const members=path.join(cache,'managed.json'),previous=new Set(readJSON(members)||[])
function walk(folder=''){
 for(const f of fs.readdirSync(publicFile(folder),{withFileTypes:true})){
  const id=folder+f.name
  if(f.isDirectory()&&!f.name.startsWith('.')){walk(id+'/');continue}
  if(!f.isFile())throw Error('拒绝非普通文件 '+id)
  if(!kept.has(id)){
   if(previous.has(id)&&old[id]?.file===signature(publicFile(id)))fs.unlinkSync(publicFile(id))
   else throw Error('公开目录有未列入清单的文件 '+id)
  }
 }
}
walk()
write(pack,JSON.stringify(stamp))
write(members,JSON.stringify([...kept].sort()))
write(release,JSON.stringify(manifest))
console.log(kept.size,'个公开资源，'+films.length+' 条网页影片',demo?'本地不完整测试版，不能部署':'')
