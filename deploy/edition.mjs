// SPDX-License-Identifier: GPL-3.0-or-later
// One small, offline-compatible index shared by the local tour and both web targets.
import fs from 'node:fs'
import path from 'node:path'
import crypto from 'node:crypto'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {root,signature,digest,write} from './media.mjs'

export function cues(s) {
 const clock=t=>{
  const m=/^(\d\d):([0-5]\d):([0-5]\d)[,.](\d{3})$/.exec(t)
  assert(m,'无效的字幕时间 '+t)
  return (+m[1]*3600 + +m[2]*60 + +m[3])*1000 + +m[4]
 }
 let last=0
 return s.replace(/^\uFEFF/,'').replaceAll('\r','').trim().split(/\n[ \t]*\n+/).map((part,i)=>{
  const [n,span,...lines]=part.split('\n')
  assert(+n===i+1 && lines.length && lines.every(t=>t.trim()),'字幕缺行 '+(i+1))
  const [start,end]=span.trim().split(/\s+-->\s+/).map(clock)
  assert(last<=start && start<end && end<=90000,'字幕越界或重叠 '+n)
  last=end
  return [start,end,lines.join('\n')]
 })
}
export function subtitles(){
 const track=lang=>cues(fs.readFileSync(path.join(root,'gallery','圆明园.'+lang+'.srt'),'utf8'))
 const zh=track('zh'),en=track('en')
 assert.deepEqual(zh.map(a=>a.slice(0,2)),en.map(a=>a.slice(0,2)),'中英文字幕时码不一致')
 // The second Chinese cue is lettered onto the picture. Leave the SRT
 // intact for interchange, but remove the duplicate in the player.
 assert(zh[1]?.[2]==='圆明园\n三园数字复原计划','请核对片名字标时间')
 return {zh:zh.filter((_,i)=>i!==1),en}
}
export function edition(){
 const dir=path.join(root,'web/data'),weights={},hashes={},captions=subtitles()
 const buf=Buffer.allocUnsafe(512*1024)
 for(const file of fs.readdirSync(dir).filter(s=>/^[a-z0-9_]+\.js$/.test(s)).sort()){
  const p=path.join(dir,file),before=signature(p),key=file.slice(0,-3)
  const h=crypto.createHash('sha256'),fd=fs.openSync(p,'r')
  let length=0
  try{
   for(;;){
    const n=fs.readSync(fd,buf,0,buf.length,null)
    if(!n)break
    h.update(buf.subarray(0,n));length+=n
   }
  }finally{fs.closeSync(fd)}
  assert(length>0&&signature(p)===before,'分区写入中 '+key)
  weights[key]=length;hashes[key]=h.digest('hex')
 }
 for(const key of ['gate','region27','region17','world'])assert(weights[key],'缺少 '+key)
 const media=fs.readdirSync(path.join(root,'gallery')).filter(n=>/\.(png|mp4|jpg)$/.test(n)).sort()
 const web=['game.js','album.js','gauge.js','imprint.css','walks.css','landscape.css','garden.css','album.css','plates/index.js']
 const stamps=media.map(n=>signature(path.join(root,'gallery',n)))
 for(const file of web)stamps.push(signature(path.join(root,'web',file)))
 const revision=digest(JSON.stringify([hashes,captions,stamps])).slice(0,16)
 return {weights,hashes,captions,revision}
}
export function script(info){
 return 'window.gardenEdition='+JSON.stringify(info)+';\n'
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const info=edition(),src=script(info),file=path.join(root,'web/edition.js')
 if(!fs.existsSync(file)||fs.readFileSync(file,'utf8')!==src)write(file,src)
 console.log('网页版本',info.revision,Object.keys(info.weights).length,'个分区文件')
 for(const k of ['gate','region27','region17'])console.log(k,info.weights[k],info.hashes[k])
}
