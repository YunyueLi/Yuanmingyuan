// SPDX-License-Identifier: GPL-3.0-or-later
// Reuse the native 82.25 s WebGL shot and the exact title, seal and gold from source/cover.py.
// A separate safe area and optical balance for each horizontal release.
const fs=require('node:fs'), path=require('node:path'), {execFileSync}=require('node:child_process')
const assert=require('node:assert/strict')
process.chdir(path.resolve(__dirname, '..'))
const stage='.work/launch/covers/'
fs.mkdirSync(stage,{recursive:true})
const py='.work/runtime/bin/python'
const ff=execFileSync(py,['-B','-c',`
import sys
sys.path.insert(0,'source')
import lettering as lt, imageio_ffmpeg
lt.headline().save(".work/launch/covers/title.png")
lt.words("三园数字复原计划",70,31,1152,bold=True).save(".work/launch/covers/sub.png")
print(imageio_ffmpeg.get_ffmpeg_exe())
`],{encoding:'utf8'}).trim()
const call=(...args)=>execFileSync(ff,['-nostdin','-hide_banner','-loglevel','error','-threads','2','-filter_threads','1','-filter_complex_threads','2','-y',...args],{stdio:'inherit'})
// Source crop, horizontal centre, headline centre & scale, subhead centre & scale.
const layouts=[
 ['16比9',2560,1440,null,2848,1602,496,2,1920,715,1,1021,1],
 ['2.39比1',3840,1608,null,3840,1608,0,0,1920,715,1,1021,1],
 ['4比3',2048,1536,null,2144,1608,838,0,1910,725,.888,997,.888],
 ['2比1',3216,1608,null,3216,1608,312,0,1920,715,1,1021,1],
 ['1.91比1',1200,630,null,3040,1596,400,6,1920,714,1,1020,1],
]
const pixels=(w,a)=>2*Math.round(w*a/2)
const dest='发布/封面/'
fs.mkdirSync(dest,{recursive:true})
for(const [id,width,height,original,w,h,left,top,cx,ty,tScale,sy,sScale] of layouts){
 if(process.argv[2] && id!==process.argv[2])continue
 const jpeg=original||stage+id+'.jpg'
 if(!original){
  assert.equal(w*height,h*width)
  const filter=[
   '[0]eq=brightness=-0.054:contrast=1.1:gamma=.91,vignette=PI/5.8[v]',
   '[1]scale='+pixels(1712,tScale)+':'+pixels(608,tScale)+':flags=lanczos,format=rgba[t]',
   '[2]scale='+pixels(1152,sScale)+':'+pixels(210,sScale)+':flags=lanczos,format=rgba[s]',
   '[v][t]overlay='+cx+'-overlay_w/2:'+ty+'-overlay_h/2:format=auto[a]',
   '[a][s]overlay='+cx+'-overlay_w/2:'+sy+'-overlay_h/2:format=auto,format=yuvj444p,crop='+[w,h,left,top].join(':')+',scale='+width+':'+height+':flags=lanczos,setsar=1,format=yuvj444p'
  ].join(';')
  call('-ss','82.25','-i','gallery/圆明园.mp4','-i',stage+'title.png','-i',stage+'sub.png','-filter_complex',filter,'-frames:v','1','-map_metadata','-1','-q:v','1',jpeg)
 }
 const source=fs.readFileSync(jpeg)
 assert.equal(source.readUInt16BE(0),0xffd8)
 let i=(source[2]===255&&source[3]===224)?4+source.readUInt16BE(4):2
 const hdr=source.subarray(0,i)
 while(source[i]===255&&source[i+1]===254)i+=2+source.readUInt16BE(i+2)
 const clean=Buffer.concat([hdr,source.subarray(i)])
 for(const s of ['Exif','/'+'Users/','/'+'Volumes/','Photoshop 3','http://ns.adobe.com/','Software=','Lavc'])assert(!clean.includes(s))
 const frame=clean.indexOf(Buffer.from([255,192]))
 assert(frame>0)
 assert.equal(clean.readUInt16BE(frame+5),height)
 assert.equal(clean.readUInt16BE(frame+7),width)
 assert(clean.length<2000000)
 const output=dest+'圆明园封面横版'+id+'.jpg'
 fs.writeFileSync(output,clean)
 console.log(output,width,height,clean.length)
 call('-i',output,'-vf','scale=900:-2:flags=lanczos','-frames:v','1','-q:v','1',stage+'look-'+id+'.jpg')
}
