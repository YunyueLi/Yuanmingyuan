// SPDX-License-Identifier: GPL-3.0-or-later
import catalog from '../.work/public/videos.json' with {type:'json'}

// Only single byte ranges are needed by HTML video. A malformed or multipart
// Range is ignored as allowed by HTTP. Unsatisfiable byte offsets return 416.
export function interval(raw,size){
 if(!raw)return [0,size-1,200]
 const m=/^bytes=(\d*)-(\d*)$/i.exec(raw.trim())
 if(!m||!m[1]&&!m[2])return [0,size-1,200]
 const start=m[1]?Number(m[1]):Math.max(0,size-Number(m[2]))
 const end=m[1]&&m[2]?Math.min(size-1,Number(m[2])):size-1
 if(start>end)return null
 return [start,end,206]
}

async function part(env,url,file,start,end){
 const i=Math.floor(start/file.chunk)
 const lo=start-i*file.chunk, hi=Math.min(end-i*file.chunk,file.chunk-1)
 const size=Math.min(file.chunk,file.size-file.chunk*i)
 const dest=new URL(file.list[i],url)
 const headers={}
 if(lo!==0||hi!==size-1)headers.Range='bytes='+lo+'-'+hi
 const res=await env.ASSETS.fetch(new Request(dest,{headers}))
 if((res.status!==200&&res.status!==206)||!res.body)throw Error('Video segment unavailable')
 let offset=0
 if(res.status===206){
  const range=res.headers.get('Content-Range')
  if(range!=='bytes '+lo+'-'+hi+'/'+size)throw Error('Video segment range mismatch')
  offset=lo
 }
 return {stream:res.body,lo,hi,offset}
}

// Never buffer the full movie. Static asset backends that do not implement
// byte ranges return 200, in which case trim the first/last chunks in flight.
async function pump(first,writer,env,url,file,from,to){
 let reader
 try{
  for(let at=from;at<=to;){
   const p=at===from?first:await part(env,url,file,at,to)
   reader=p.stream.getReader()
   let pos=p.offset
   while(pos<=p.hi){
    const {done,value}=await reader.read()
    if(done)throw Error('Incomplete video segment')
    const n=pos+value.length
    if(n>p.lo)await writer.write(value.subarray(Math.max(0,p.lo-pos),Math.min(value.length,p.hi+1-pos)))
    pos=n
   }
   await reader.cancel()
   reader=null
   at+=p.hi-p.lo+1
  }
  await writer.close()
 }catch(e){
  if(reader)await reader.cancel().catch(()=>{})
  await writer.abort(e).catch(()=>{})
 }
}

const streams={...catalog.files,...catalog.geometry,...catalog.photos}
export async function serve(request,env,videos=streams){
 const url=new URL(request.url)
 if(!['GET','HEAD'].includes(request.method))return new Response(null,{status:405,headers:{Allow:'GET, HEAD'}})
 if(url.pathname==='/'){
  url.pathname='/index.html'
  return env.ASSETS.fetch(new Request(url,request))
 }
 let name
 try{name=decodeURIComponent(url.pathname)}catch{return new Response(null,{status:400})}
 if(!Object.hasOwn(videos,name))return new Response(null,{status:404})
 const file=videos[name],etag='"'+file.sha+'"'
 const type=name.endsWith('.png')?'image/png':name.endsWith('.js')?'text/javascript; charset=utf-8':'video/mp4'
 const headers=new Headers({'Accept-Ranges':'bytes','Content-Type':type,'Cache-Control':'public, max-age=0, must-revalidate','ETag':etag,'X-Content-Type-Options':'nosniff','Content-Disposition':'inline'})
 const match=request.headers.get('If-None-Match')
 if(match==='*'||match?.split(',').some(v=>v.trim().replace(/^W\//,'')===etag))return new Response(null,{status:304,headers})
 const guard=request.headers.get('If-Range')
 const range=request.method==='GET'&&(!guard||guard===etag)?request.headers.get('Range'):null
 const span=interval(range,file.size)
 if(!span){
  headers.set('Content-Range','bytes */'+file.size)
  return new Response(null,{status:416,headers})
 }
 const [from,to,status]=span,length=to-from+1
 headers.set('Content-Length',String(length))
 if(status===206)headers.set('Content-Range','bytes '+from+'-'+to+'/'+file.size)
 if(request.method==='HEAD')return new Response(null,{headers})
 let first
 try{first=await part(env,url,file,from,to)}catch{return new Response(null,{status:502})}
 const stream=typeof FixedLengthStream==='function'?new FixedLengthStream(length):new TransformStream()
 void pump(first,stream.writable.getWriter(),env,url,file,from,to)
 return new Response(stream.readable,{headers,status})
}
export default {fetch:(request,env)=>serve(request,env)}
