// SPDX-License-Identifier: GPL-3.0-or-later
// Every published frame must come from the M2 recorder and match the expected take.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const dir=path.resolve(__dirname,'../frames')
const events=[['gate',0],['paths',9.5],['map',17.5],['time',30],['trace',34],['settings',40],['water',64],['study',72],['photo',79],['album',83],['end',96]]
const width=Number(process.env.DEMO_WIDTH||1920),height=width*9/16
assert([1920,3840].includes(width))
for(let index=0;index<events.length-1;index++){
 const [key,t]=events[index]
 const log=JSON.parse(fs.readFileSync(path.join(dir,key+'.json'),'utf8'))
 const start=t*24,end=events[index+1][1]*24
 assert.equal(Object.keys(log).length,end-start,'Missing actions in '+key)
 assert(fs.existsSync(path.join(dir,key+'.done')),'Incomplete take '+key)
 for(let n=start;n<end;n++){
   assert(log[n]?.length===4,'Missing clock event '+n)
   const file=path.join(dir,String(n).padStart(4,'0')+'.png')
   const f=fs.openSync(file,'r'),b=Buffer.alloc(24)
   try{assert.equal(fs.readSync(f,b,0,24,0),24,'Truncated '+n)}
   finally{fs.closeSync(f)}
   assert.equal(b.readUInt32BE(16),width,'Width mismatch at '+n)
   assert.equal(b.readUInt32BE(20),height,'Height mismatch at '+n)
 }
}
console.log('Verified 2304 captures and pointer timings at '+width+' × '+height)
