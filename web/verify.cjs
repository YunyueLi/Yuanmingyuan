// SPDX-License-Identifier: GPL-3.0-or-later
/*
 * 只读验证发布版，使用独立临时浏览器，不覆盖项目或写入个人 Chrome 配置。
 * 先在项目根目录启动本地服务，例如 python3 -m http.server 18760 --bind 127.0.0.1
 * NODE_PATH="$PWD/.work/web/node_modules" node web/verify.cjs
 * 可选 CHROME=/path/to/chrome PORT=18760 VERBOSE=1
 */
'use strict'
const {chromium}=require('playwright-core')
const fs=require('node:fs')
const exe=[process.env.CHROME,'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome','/usr/bin/chromium'].find(p=>p&&fs.existsSync(p))
const port=Number(process.env.PORT||18760)

function survey(){
  const {floorAt,wet,stops,m,store}=window.garden
  const names=['walk','axis','walk_isle','walk_nine','walk_west','walk_jade','walk_fanghu','walk_moon']
  const errors=[],summary=[]
  const mm=n=>Number.isFinite(n)?n.toFixed(3):String(n)
  const at=(x,y)=>'('+mm(x)+', '+mm(y)+')'
  const good=z=>Number.isFinite(z)&&z>.075
  for(const name of names)if(!store.grids[name]?.step)errors.push('缺少碰撞网格 '+name)
  const walkers=stops.filter(d=>d.mode==='walk'),boats=stops.filter(d=>d.mode==='boat')
  for(const d of walkers){
    const [x,y,z]=d.view,h=floorAt(x,y,z-1.58)
    if(!good(h))errors.push(d.name+' '+at(x,y)+' 落脚点不可用，脚下 '+mm(h))
    else {
      m.jump(d)
      if(Math.abs(m.p.z-h-1.58)>.08)errors.push(d.name+' '+at(x,y)+' 定位标高不符，眼高 '+mm(m.p.z)+'，脚下 '+mm(h))
      const choices=[[0,.18],[0,-.18],[.18,0],[-.18,0]]
      if(!choices.some(([u,v])=>Math.abs(floorAt(x+u,y+v,h)-h)<.35))errors.push(d.name+' '+at(x,y)+' 四向均不可走')
    }
  }
  for(const d of boats)if(!wet(...d.view.slice(0,2)))errors.push(d.name+' 起点无法泛舟')
  summary.push('步行落脚点 '+walkers.length+'，泛舟起点 '+boats.length)
  const routes=new Map()
  routes.set('大宫门至后湖',[[279,-598,1.5],[279,-455],[274.02,-455],[274.02,-447.005],[279,-447.005],
    [279,-430,1.5],[250,-428],[223,-427],[207,-418],[206,-361],[206,-339.52],[228,-341],[245,-346],[276,-346],
    [276,-333.29],[272,-332.02],[272,-326.64],[276,-326.64],[276,-255.748,2.204],[276,-264.828],
    [264.04,-264.828],[264.04,-247.838],[268.08,-241.078],[276,-240],[276,-233,1.5]])
  routes.set('方壶胜境三进楼阁',[[1242,506.24],[1242,517,1.72],[1242,556,2.42],[1242,582,2.94],[1242,608,3.14]])
  routes.set('宜春殿西梢间楼梯',[[1242,545.5,1.72],[1242,550.9,2.42],[1233.6,550.9],[1233.6,552.45,2.42],
      [1233.6,559.8,6.60],[1233.6,560.51,6.60],[1242,560.51,6.60],[1242,551,6.60]])
  const moon=[[1524.684,199.20,3.93]]
  for(const [z,platform,up] of [[3.93,7.17,10.41],[10.41,12.93,15.45]]){
    if(z>4)moon.push([1524.684,199.20,z])
    moon.push([1524.684,204.10,platform],[1525.861,204.10,platform],[1525.861,199.20,up])
  }
  moon.push([1528,199.20,15.45],[1528,202,15.45])
  routes.set('海岳开襟两层折梯',moon)
  for(const dir of [-1,1]){
    const x=1771+dir*21.273
    routes.set('观水法至远瀛观'+(dir<0?'西梯':'东梯'),[[1771,498,1.72],[x,498],[x,525.56],[x,537.5,5.72],
      [1771,537.5,5.72],[1771,551.4,6.03]])
  }
  if(window.YMY?.stairs?.length!==2)errors.push('海晏堂两翼弧梯坐标缺失')
  for(const line of window.YMY?.stairs||[]){
    const [x,y]=line[line.length-1]
    routes.set('海晏堂'+(y<510?'南翼':'北翼')+'弧梯',[[1617,510,1.72],[1617,y],[x-2.4,y],
      ...line.slice().reverse().map(([x,y])=>[x,y]),[1653.136,510,6.67],[1658.5,510,6.67]])
  }
  // 以调用方上一步的脚底标高来选层，X、Y 两方向按正式控制器的次序分别试走。
  function trace(title,path){
    const [x0,y0,goal]=path[0]
    let z=floorAt(x0,y0),max=0,count=0,high=z
    function stop(text){errors.push(title+' '+text);return false}
    if(!good(z)||goal!=null&&Math.abs(z-goal)>.22)return stop('起点 '+at(x0,y0)+' 实测 '+mm(z)+'，预期 '+goal)
    for(let i=1;i<path.length;i++){
      const [x,y]=path[i-1],[ex,ey,h]=path[i]
      const n=Math.max(1,Math.ceil(Math.hypot(ex-x,ey-y)/.035))
      for(let j=1;j<=n;j++)for(const k of [j-1,j]){
        const a=x+(ex-x)*j/n,b=y+(ey-y)*k/n,next=floorAt(a,b,z)
        const delta=Math.abs(next-z)
        if(!good(next)||delta>=.35)return stop('第 '+i+' 段 '+at(a,b)+' 台阶 '+mm(z)+' → '+mm(next))
        max=Math.max(max,delta);high=Math.max(high,next);z=next;count++
      }
      if(h!=null&&Math.abs(z-h)>.22)return stop('第 '+i+' 段 '+at(ex,ey)+' 误入其他楼层，实测 '+mm(z)+'，预期 '+h)
    }
    summary.push(title+'，双向采样 '+count+' 次，最高 '+mm(high)+' 米，最大步差 '+mm(max)+' 米')
    return true
  }
  // 用实际按键监听器和 tick 执行定向步行。只在独立页面内运行，不改写控制器。
  // 每次转向前松开前进键，固定 60 Hz，终点允许 3 厘米平面误差。
  function exercise(title,path){
    const [x,y]=path[0],base=walkers.find(d=>d.id==='gate')||walkers[0]
    const key=type=>window.dispatchEvent(new KeyboardEvent(type,{code:'KeyW',key:'w',bubbles:true,cancelable:true}))
    const advance=()=>key('keydown'),release=()=>key('keyup')
    m.jump({...base,view:[x,y,floorAt(x,y)+1.58,x,y+1,2,55]})
    let frames=0
    try{
      for(let i=1;i<path.length;i++){
        const [tx,ty,h]=path[i]
        m.stop();m.fa=m.yaw=Math.atan2(tx-m.p.x,ty-m.p.y);advance()
        let last=Infinity,stuck=0
        for(;;){
          const left=Math.hypot(tx-m.p.x,ty-m.p.y)
          if(left<.005)break
          if(left>=last-.0001)stuck++;else stuck=0
          if(stuck>=8||frames>65000){
            errors.push(title+' 实际前进受阻，第 '+i+' 段 '+at(m.p.x,m.p.y)+' 脚下 '+mm(m.p.z-1.58)+'，目标 '+at(tx,ty))
            return
          }
          last=left;m.tick(Math.min(1/60,left/1.61/m.pace));frames++
        }
        release();m.stop()
        if(h!=null){
          for(let t=0;t<26;t++)m.tick(1/60)
          if(Math.abs(m.p.z-1.58-h)>.22){errors.push(title+' 实际落脚 '+at(tx,ty)+' 标高 '+mm(m.p.z-1.58)+'，预期 '+h);return}
        }
      }
      summary.push(title+'，键盘控制器往返 '+frames+' 帧')
    }finally{release();m.stop()}
  }
  for(const [name,way] of routes){
    const path=[...way,...way.slice(0,-1).reverse()]
    if(trace(name,path))exercise(name,path)
  }
  return {summary,errors,count:routes.size}
}

async function main(){
  if(!exe)throw new Error('找不到本机 Chrome，可通过 CHROME 指明路径')
  const browser=await chromium.launch({headless:true,executablePath:exe,args:['--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--enable-gpu','--disable-background-timer-throttling']})
  const fatal=[]
  try{
    const page=await browser.newPage({viewport:{width:768,height:432}})
    page.on('pageerror',e=>fatal.push(e.message))
    page.on('console',m=>{if(process.env.VERBOSE&&m.type()==='error')console.error(m.text().slice(0,500))})
    const res=await page.goto('http://127.0.0.1:'+port+'/',{timeout:65000})
    if(!res.ok())throw Error('本地服务响应 '+res.status())
    await page.waitForFunction(()=>window.garden?.ready(),null,{timeout:90000})
    const {errors,summary,count}=await page.evaluate(survey)
    for(const line of summary)console.log(line)
    fatal.push(...errors)
    if(fatal.length)throw new Error(fatal.join('\n'))
    console.log('通过 '+count+' 条往返路线')
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e.message);process.exitCode=1})
