// SPDX-License-Identifier: GPL-3.0-or-later
import fs from 'node:fs'
import path from 'node:path'
import {root,cache,site,ff,write,signature,readJSON} from './media.mjs'

// Reuse compressed rows, palette, transparency and colour information verbatim.
export function cleanPNG(bytes){
 if(bytes.toString('hex',0,8)!=='89504e470d0a1a0a')throw Error('PNG header missing')
 const keep=new Set(['IHDR','PLTE','IDAT','IEND','iCCP','sRGB','gAMA','cHRM','cICP','sBIT','bKGD','tRNS','pHYs'])
 const chunks=[bytes.subarray(0,8)]
 for(let i=8;i+12<=bytes.length;){
  const type=bytes.toString('ascii',i+4,i+8),end=i+12+bytes.readUInt32BE(i)
  if(end>bytes.length)throw Error('Truncated PNG')
  if(keep.has(type))chunks.push(bytes.subarray(i,end))
  else if(type[0]===type[0].toUpperCase())throw Error('Unsupported PNG chunk '+type)
  if(type==='IEND')return Buffer.concat(chunks)
  i=end
 }
 throw Error('Incomplete PNG')
}
export function cleanJPG(b){
 if(b.readUInt16BE(0)!==0xffd8)throw Error('JPEG header missing')
 const chunks=[b.subarray(0,2)]
 for(let i=2;b[i]===255;){
  const type=b[i+1]
  if(type===218)return Buffer.concat([...chunks,b.subarray(i)])
  const end=i+2+b.readUInt16BE(i+2)
  if(type!==254&&(type<224||type>239||type===224||type===226))chunks.push(b.subarray(i,end))
  i=end
 }
 throw Error('Truncated JPEG')
}

export function photos(keep,stream){
 const folder=path.join(root,'gallery'), originals=fs.readdirSync(folder).filter(n=>/^[\p{L}\d-]+\.png$/u.test(n))
 const memo=path.join(cache,'photos.json'),old=readJSON(memo)||{}
 const existing=p=>fs.existsSync(p)?signature(p):null
 let changed=0
 for(const file of originals){
  const src=path.join(folder,file),rel='gallery/'+file,view='preview/'+file.slice(0,-4)+'.webp'
  const out=path.join(site,rel),preview=path.join(site,view),key='3:'+signature(src)
  const split=fs.statSync(src).size>25*1024**2
  keep.add(view)
  if(!split){
   keep.add(rel)
   if(old[file]?.key===key&&old[file].png===existing(out)&&old[file].webp===existing(preview))continue
  }
  const clean=cleanPNG(fs.readFileSync(src))
  if(clean.readUInt32BE(16)!==3840||clean.readUInt32BE(20)!==2160)throw Error(rel+' 需要 4K 原图')
  if(split){
   stream('/'+rel,clean)
   if(existing(out)){
    if(old[file]?.png!==existing(out))throw Error('Unexpected pre-existing photo '+rel)
    fs.renameSync(out,path.join(cache,'previous-'+file))
   }
   if(old[file]?.key===key&&old[file].png===null&&old[file].webp===existing(preview))continue
  }else write(out,clean)
  const temp=path.join(cache,'photo-'+process.pid+'.webp')
  fs.mkdirSync(cache,{recursive:true})
  try{
   ff('-i',split?src:out,'-vf','scale=2048:1152:flags=lanczos','-map_metadata','-1','-c:v','libwebp','-threads:v','1',
     '-pix_fmt','yuv420p','-quality','91','-compression_level','3','-frames:v','1',temp)
   if(signature(src)!==key.slice(2))throw Error(rel+' 构建时发生变化')
   write(preview,fs.readFileSync(temp))
  }finally{if(fs.existsSync(temp))fs.unlinkSync(temp)}
  old[file]={key,png:existing(out),webp:signature(preview)}
  write(memo,JSON.stringify(old))
  if(++changed%10===0)console.log('已更新',changed,'张照片')
 }
 console.log('4K 原图及 2K 预览',originals.length,'组，本轮更新',changed,'组')
}
