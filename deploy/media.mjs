// SPDX-License-Identifier: GPL-3.0-or-later
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import crypto from 'node:crypto'
import {execFileSync} from 'node:child_process'

export const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..')
export const cache=path.join(root,'.work/online-cache')
export const stage=path.join(root,'.work/public')
export const site=path.join(stage,'assets')
const movies=[['听泉',768,804],['水殿',456,1080],['入苑',1500,804],['圆明园',2160,1080]]
export const digest=b=>crypto.createHash('sha256').update(b).digest('hex')
export function signature(p) {
 const s=fs.lstatSync(p,{bigint:true})
 if(!s.isFile())throw Error('Only regular files are accepted')
 return [s.size,s.mtimeNs,s.ino].join(':')
}
export function write(p,b){
 fs.mkdirSync(path.dirname(p),{recursive:true})
 const temp=p+'.pending-'+process.pid
 fs.writeFileSync(temp,b)
 fs.renameSync(temp,p)
}
export function readJSON(p){
 try{return JSON.parse(fs.readFileSync(p,'utf8'))}catch(e){if(e.code!=='ENOENT')throw e}
}
export function ff(...args){
 const bins=fs.globSync('.work/runtime/lib/python*/site-packages/imageio_ffmpeg/binaries/ffmpeg-*',{cwd:root})
 const exe=process.env.FFMPEG||(bins[0]?path.join(root,bins[0]):'ffmpeg')
 execFileSync(exe,['-hide_banner','-loglevel','error','-nostdin','-y','-threads','2','-filter_threads','1',...args],{stdio:'inherit'})
}
// Read the video sample count and timescale directly from the fast-start index.
export function probe(b){
 const boxes=(pos,end)=>{
  const out={}
  while(pos+8<=end){
   const len=b.readUInt32BE(pos),type=b.toString('ascii',pos+4,pos+8)
   if(len<8||pos+len>end)throw Error('Invalid MP4 atom '+type)
   ;(out[type]??=[]).push({start:pos+8,end:pos+len})
   pos+=len
  }
  return out
 }
 const children=({start,end})=>boxes(start,end)
 const main=boxes(0,b.length)
 const vid=children(main.moov[0]).trak.map(t=>children(children(t).mdia[0])).find(m=>b.toString('ascii',m.hdlr[0].start+8,m.hdlr[0].start+12)==='vide')
 const table=children(children(vid.minf[0]).stbl[0])
 const md=vid.mdhd[0].start
 if(b[md]!==0)throw Error('Unsupported media timescale')
 const frames=b.readUInt32BE(table.stsz[0].start+8)
 const seconds=b.readUInt32BE(md+16)/b.readUInt32BE(md+12)
 const codec=table.stsd[0].start+8
 return {frames,seconds,fps:frames/seconds,width:b.readUInt16BE(codec+32),height:b.readUInt16BE(codec+34),codec:b.toString('ascii',codec+4,codec+8),fast:main.moov[0].end<main.mdat[0].start}
}
// Skip mdat entirely when inspecting the source reel. An old 2.39:1 master
// must fail before any conversion can stretch it to the new 16:9 aperture.
export function inspectMaster(input){
 const fd=fs.openSync(input,'r'),size=fs.fstatSync(fd).size,head=Buffer.alloc(16)
 try{
  for(let at=0;at+8<=size;){
   if(fs.readSync(fd,head,0,8,at)!==8)break
   let n=head.readUInt32BE(0)
   if(n===1){
    if(fs.readSync(fd,head,8,8,at+8)!==8)break
    n=Number(head.readBigUInt64BE(8))
   }
   if(n<8||at+n>size)break
   if(head.toString('ascii',4,8)==='moov'){
    if(n>16*1024*1024)break
    const b=Buffer.alloc(n+8)
    if(fs.readSync(fd,b,0,n,at)!==n)break
    b.writeUInt32BE(8,n);b.write('mdat',n+4)
    const p=probe(b)
    if(p.width!==1920||p.height!==1080||p.frames!==2160||p.seconds!==90||p.fps!==24)
     throw Error('请先安装 1920×1080，24 fps，90 秒的新版圆明园影片。当前 '+JSON.stringify(p))
    return {codec:p.codec,size}
   }
   at+=n
  }
  throw Error('正片缺少可读的 MP4 时码表')
 }finally{fs.closeSync(fd)}
}
function transcode(name,frames,height){
 const input=path.join(root,'gallery',name+'.mp4'), sig=signature(input)
 const master=name==='圆明园'?inspectMaster(input):null
 const copy=master?.codec==='avc1'&&master.size<94*1024*1024
 const opts=['-map','0:v:0','-map','0:a:0','-map_metadata','-1','-map_chapters','-1',
  ...(copy?['-c:v','copy']:['-vf','scale=1920:'+height+':flags=lanczos,setsar=1','-c:v','libx264','-threads:v','2',
  '-pix_fmt','yuv420p','-preset','fast','-crf',master?'16':'18','-maxrate','8M','-bufsize','12M','-g','48',
  '-fps_mode','passthrough','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
  '-color_range','tv']),'-c:a','copy','-movflags','+faststart','-f','mp4']
 const key=digest(JSON.stringify([sig,opts]))
 const out=path.join(cache,name+'.mp4'), record=out+'.json'
 const hit=readJSON(record)
 if(hit?.key===key&&fs.existsSync(out)&&signature(out)===hit.file)return hit
 const tmp=out+'.'+process.pid+'.part'
 fs.mkdirSync(cache,{recursive:true})
 console.log('正在制作网页片',name)
 try{
  ff('-i',input,...opts,tmp)
  if(signature(input)!==sig)throw Error('原片转码期间发生变化，请重试')
  const b=fs.readFileSync(tmp), p=probe(b)
  if(p.width!==1920||p.height!==height||p.frames!==frames||p.fps!==24||!p.fast)throw Error(name+JSON.stringify(p))
  fs.renameSync(tmp,out)
  const info={name,key,...p,file:signature(out),size:b.length,sha:digest(b)}
  write(record,JSON.stringify(info))
  console.log(name,p.frames,'帧',p.seconds,'秒',b.length,'字节')
  return info
 } finally{if(fs.existsSync(tmp))fs.unlinkSync(tmp)}
}
export function media(names=[]){
 if(names.some(n=>!movies.some(m=>m[0]===n)))throw Error('未知片名')
 return movies.filter(([n])=>!names.length||names.includes(n)).map(args=>transcode(...args))
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)) media(process.argv.slice(2))
