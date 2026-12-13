# SPDX-License-Identifier: GPL-3.0-or-later
"""只读检查网页碰撞场。用带 NumPy 的 Python 运行 python3 web/route_check.py。
优先读取 .work/check*.npy。--bundle 可在清理临时目录后直接复核 web/data/*.js。
依 web/motion.js 按 x、y 顺序分步，判据只涉及脚底和栅格通行性。
"""
from pathlib import Path
import os, subprocess, argparse, ast, base64, gzip, json, math, struct
import numpy as np

ROOT=Path(__file__).resolve().parents[1]

def literals(path,name):
    """不导入 Blender，在检查脚本的字面量中读取同一条路线。"""
    for node in ast.walk(ast.parse((ROOT/path).read_text(encoding='utf8'))):
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
            return ast.literal_eval(node.value)
        if name is None and isinstance(node,ast.For) and isinstance(node.iter,ast.Call):
            f=node.iter.func
            if isinstance(f,ast.Attribute) and f.attr=='items' and isinstance(f.value,ast.Dict):
                return ast.literal_eval(f.value)
    raise ValueError(f'未找到路线 {path} {name}')

def routes():
    """从厅前进入正门，沿可见铺地、台阶和实际门洞行走。"""
    water=literals('tour/walk.py','APPROACHES')|literals('source/check.py',None)
    # 东次间茶案占据 (43.1,24.3)。早期 Blender 检验只处理围护，网页须绕开实物。
    if (40.55,24.5) in water.get('院中至东抱厦',[]):
        water['院中至东抱厦']=[(36.9,19.4),(40.55,19.4),(40.55,24.5),
                        (40.55,26.1),(44.62,26.1),(44.62,24.5),(46.45,24.5)]
    gate={'大宫门至殿前':[(279,-605),(279,-478)]}
    hall={}
    for sign,side in ((-1,'西'),(1,'东')):
        for name,dx,a,b in [('大宫门次间',4.32,-580,-552),('出入贤良次间',3.685,-508,-490),
            ('大宫门旁门',21,-570,-554),('二宫门罩门',33.85,-505,-489),
            ('顺山值房',20.77,-507,-493),('平桥',6.31 if sign<0 else 6.58,-523,-510)]:
            x=279+sign*dx
            gate[side+name]=[(x,a),(x,b)]
        for name,y,x in [('内朝房',-536.6,31.9),('外朝房',-586.8,25.4)]:
            gate[side+name]=[(279,y),(279+sign*x,y)]
        x=279+4.98*sign
        hall[side+'绕宝座']=[(279,-478),(279,-455),(x,-455),(x,-447.005),(279,-447.005),(279,-430)]
        hall[side+'配殿穿堂']=[(279+sign*24,-473.6),(279+sign*36,-473.6)]
    nine={
        '寿山西口至南大桥':[(279,-430),(250,-428),(223,-427),(207,-418),(206,-361),(206,-339.52)],
        '桥北至岛南':[(206,-339.52),(228,-341),(245,-346),(276,-346)],
        '前湖南阶岸':[(252,-428),(252,-420.25)],
        '前湖北阶岸':[(276,-354.75),(276,-346)],
        '门殿西次间至寝殿明间':[(276,-346),(276,-333.29),(272,-332.02),(272,-326.64),
                                    (276,-326.64),(276,-255.748)],
        '寝殿至后湖':[(276,-255.748),(276,-264.828),(264.04,-264.828),(264.04,-247.838),
                    (268.08,-241.078),(276,-240),(276,-233)]}
    isle={
        '前殿至正殿':[(1009,131),(1009,168)],
        '正殿至西北值房':[(1009,168),(1004.04,174.32),(999,174.32),(988.6,173.4),(983.9,173.4),
                   (978,179.2),(974,179.2),(969,184.6),(963,189),(961,198)],
        '前殿至瀛海仙山':[(1009,141),(1009,139.8),(1020,139.8),(1029.4,140.4),(1039.3,140.4),
                     (1043.9,145.3),(1048.7,145.3),(1051.4,148),(1062.3,148),(1062.3,151.9)]}
    jade={'南北踏跺':[(1458.69,-799.43),(1456,-778),(1453.31,-756.57)],
          '东西踏跺':[(1434.5,-780.70),(1456,-778),(1477.5,-775.30)]}
    fanghu={'迎薰亭至琼华楼':[(1242,506.24),(1242,608)],
            '宜春殿西梢间下段四级':[(1242,550.9),(1233.6,550.9),(1233.6,553.7)],
            '方一桥至西折廊':[(1172,530),(1172,560.75),(1211,560.75),(1211,545.5),(1242,545.5)],
            '月台至凝祥亭':[(1242,545.5),(1204,545.5),(1204,535)],
            '月台至集瑞亭':[(1242,545.5),(1276,545.5),(1276,548.2),(1280,548.2),(1280,535)]}
    tests={'jianbi':jade,'wanfang':water,'gate':gate,'zhengda':hall,'jiuzhou':nine,'penglai':isle,'fanghu':fanghu}

    local=literals('source/qichun.py','WALK')
    a=math.radians(7.7)
    tests['qichun']={'新宫门至中和堂':[(1595.5+x*math.cos(a)-y*math.sin(a),-880+x*math.sin(a)+y*math.cos(a)) for x,y in local]}
    tests['xing']={
        '万方东南桥至春雨轩':[(25.6,-18.9)]+literals('source/neighbour.py','WEST')+literals('source/neighbour.py','EAST')+[(106,-43.)],
        '春雨轩回廊':[(106,-69.3),(95.1,-69.3),(95.1,-57.9),(116.93,-57.9),(116.93,-69.3),(106,-69.3)],
        '杏花村南排':[(88,-80),(87,-73.29),(75.41,-73.29),(75.41,-83.91)]}
    court=tests['court']={}
    for s,d in ((1,'东'),(-1,'西')):
        court[d+'夹道门']=[(279+s*26,-564.80),(279+s*99,-564.80)]
        for dx,v,n in [(48.3,-553,'内北院门'),(87.4,-553,'外北院门'),(58.96,-579,'南院门')]:
            x=279+s*dx
            court[d+n]=[(x,-564.80),(x,v)]
        court[d+'御道过栅']=[(279,-638),(279+s*73,-638)]
    return tests

def specs():
    for name,origin,size,step,_ in literals('web/paths.py','YARDS'):
        yield name,origin,size,step
    tree=ast.parse((ROOT/'web/paths.py').read_text(encoding='utf8'))
    for n in ast.walk(tree):
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='field' and isinstance(n.args[0],ast.Constant):
            yield tuple(ast.literal_eval(v) for v in n.args[:4])
        if isinstance(n,ast.For) and isinstance(n.iter,ast.List) and isinstance(n.target,ast.Tuple):
            for row in n.iter.elts:
                if isinstance(row,ast.Tuple) and len(row.elts)==6 and isinstance(row.elts[1],ast.Constant):
                    yield tuple(ast.literal_eval(v) for v in row.elts[1:5])

def load(name,origin,size,spacing,bundle):
    dims=tuple(round(u/spacing) for u in size[::-1])
    tmp=Path(os.getenv('WALK_OUT',ROOT/'.work'))/('check'+name+'.npy')
    if not bundle and tmp.is_file():
        table=np.load(tmp,mmap_mode='r',allow_pickle=False)
        source=tmp.name
    else:
        package='axis' if name in ('court29','posts29') else name
        data=Path(os.getenv('WALK_OUT',ROOT/'web/data'))/(package+'.js')
        raw=gzip.decompress(base64.b64decode(data.read_bytes().split(b'"')[3],validate=True))
        h=struct.unpack('<I',raw[:4])[0]
        start=4+h
        for head in json.loads(raw[4:start]):
            if head[0]==name:break
            start+=(head[1]*head[2]*2+3)&~3
        else:raise ValueError(f'{data.name} 缺少 {name}')
        if head!=[name,*dims,*origin,spacing]:raise ValueError(f'{name} 碰撞场头部不匹配 {head}')
        table=np.frombuffer(raw,dtype='<i2',offset=start,count=math.prod(dims)).reshape(dims)
        source=data.name
    if table.shape!=dims or table.dtype!=np.dtype('<i2'):
        raise ValueError(f'{source} 数据有误 {table.shape} {table.dtype}')
    print(source,table.shape)
    return (*origin,spacing,table)

def sample(fields,x,y):
    # 对应 Math.round，重叠的西北山口以 walk_nine 优先。
    if len(fields)==2 and fields[1][:2]==(24,-108) and 26.8<x<52 and -32<=y<-16 and sample(fields[:1],30,-19)<75:
        return sample(fields[1:],x,y)
    for x0,y0,s,f in fields:
        i,j=math.floor((x-x0)/s+.5),math.floor((y-y0)/s+.5)
        if 0<=i<f.shape[1] and 0<=j<f.shape[0]:
            return int(f[j,i])
    raise ValueError(f'超出校验网格 {(x,y)}')

def check(fields,path):
    n=0;worst=0;issues=[]
    prev=sample(fields,*path[0])
    if prev<=75:issues.append((*path[0],prev,prev))
    for (x0,y0),(x1,y1) in zip(path,path[1:]):
        parts=max(1,math.ceil(math.hypot(x1-x0,y1-y0)/.04))
        oldy=y0
        for i in range(1,parts+1):
            x=x0+(x1-x0)*i/parts;y=y0+(y1-y0)*i/parts
            for yy in ((oldy,y) if y0!=y1 and x1!=x0 else (y,)):
                z=sample(fields,x,yy)
                n+=1
                if z<=75 or abs(z-prev)>=350:
                    issues.append((x,yy,prev,z))
                if z>75 and prev>75:worst=max(worst,abs(z-prev))
                prev=z
            oldy=y
    return n,worst,issues

def main():
    tests=routes()
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--only',choices=tests,action='append')
    a.add_argument('--bundle',action='store_true',help='直接读取网页压缩包里的碰撞场')
    a.add_argument('--verbose',action='store_true')
    a.add_argument('--controller',action='store_true',help='另用 Node 和 Three.js 实测多层与按键控制，需先执行 web/build.sh 安装依赖')
    args=a.parse_args()
    batches=args.only or list(tests)
    if not args.only and not (Path(os.environ.get('WALK_OUT',ROOT/'web/data'))/'walk_qichun.js').exists():
        batches.remove('qichun')
    want={'jianbi':['walk_jade'],'wanfang':['walk'],'gate':['axis'],'zhengda':['walk_nine','axis'],
          'jiuzhou':['walk_nine','axis'],'penglai':['walk_isle'],'fanghu':['walk_fanghu']}
    want['qichun']=['walk_qichun']
    want['court']=['axis','court29','posts29']
    want['xing']=['walk','walk_xing']
    if not args.only:
        folder=Path(os.environ.get('WALK_OUT',ROOT/'web/data'))
        if not (folder/'walk_xing.js').is_file():batches.remove('xing')
        axis=gzip.decompress(base64.b64decode((folder/'axis.js').read_bytes().split(b'"')[3]))
        if b'court29' not in axis[:512]:batches.remove('court')
    grid={row[0]:row for row in specs()}
    loaded={n:load(*grid[n],args.bundle) for n in dict.fromkeys(n for batch in batches for n in want[batch])}
    failed=0
    for key in batches:
        points=maximum=broken=0
        for name,path in tests[key].items():
            n,worst,issues=check([loaded[k] for k in want[key]],path)
            points+=n;maximum=max(maximum,worst)
            if issues:
                broken+=1
                x,y,p,z=issues[0]
                print(f'  FAIL {name}  首处 ({x:.3f}, {y:.3f})  {p} → {z} mm，共 {len(issues)} 点')
            elif args.verbose:
                print(f'  OK {name}  {n} 点，最大阶差 {worst} mm')
        print(f'{key}  {len(tests[key])-broken}/{len(tests[key])} 路，{points} 点，最大阶差 {maximum} mm')
        failed+=broken
    if args.controller:
        env={**os.environ,'NODE_PATH':os.pathsep.join([str(ROOT/'.work/web/node_modules'),os.environ.get('NODE_PATH','')])}
        if env.get('WALK_OUT'):env['WALK_OUT']=str(Path(env['WALK_OUT']).resolve())
        failed+=subprocess.run(['node','-'],input=CONTROLLER,encoding='utf8',cwd=ROOT,env=env).returncode
    if failed:raise SystemExit(1)

# Only the DOM event targets are substituted. The actual Three.js camera, movement
# logic, keyboard listeners and packed height data run without a graphics device.
CONTROLLER=r'''
const fs=require('fs'),zlib=require('zlib'),assert=require('assert/strict'),T=require('three')
const dir=process.env.WALK_OUT||'web/data'
const store={grids:{},boats:[]}
for(const file of ['walk','axis','walk_nine','walk_isle','walk_fanghu','walk_jade','walk_west','walk_moon','walk_qichun','walk_xing','walk_fan','walk_temple','beds']){
 const path=(file==='beds'?'web/data':dir)+'/'+file+'.js'
 if(['walk_qichun','walk_xing','walk_fan','walk_temple'].includes(file)&&!fs.existsSync(path))continue
 const blob=fs.readFileSync(path,'utf8').split('"')[3]
 const raw=zlib.gunzipSync(Buffer.from(blob,'base64')),size=raw.readUInt32LE(0)
 let start=size+4
 for(const [name,rows,cols,x,y,step] of JSON.parse(raw.subarray(4,start))){
   const data=new Int16Array(raw.buffer,raw.byteOffset+start,rows*cols)
   store.grids[name]={x,y,step,rows,cols,data}
   start+=((rows*cols*2+3)&~3)
 }
}
const win=global.window=new EventTarget()
global.KeyboardEvent=class extends Event{constructor(type,args){super(type,args);this.code=args.code}}
new Function('window',fs.readFileSync('web/data/world.js','utf8'))(win)
const raw=fs.readFileSync('web/motion.js','utf8').replace(/^import.*$/gm,'').replace(/^export /gm,'')
const {floorAt,controls,wet,destinations,landing}=new Function('T','store','YMY','window','document',raw+'\nreturn {floorAt,controls,wet,destinations,landing}')(T,store,win.YMY,win,{})
const cam=new T.PerspectiveCamera(),m=controls(cam,new EventTarget(),()=>{},()=>{})
const stops=destinations.filter(d=>d.id==='xing'?!!store.grids.walk_xing:!['qGate','yinghui'].includes(d.id)||store.grids.walk_qichun)
win.garden={m,store,stops,wet,floorAt}
const guide=fs.readFileSync('web/guide.js','utf8').replace(/^export /gm,'')
const {lanes,passage}=new Function(guide+'\nreturn {lanes,passage}')()
for(const id of Object.keys(lanes)){
  if(!stops.find(d=>d.id===id))continue
  const path=passage(id,floorAt)
  m.jump({...stops.find(d=>d.id===id),mode:'walk',view:path.view})
  m.trip=path
  let n=0,highest=0,turn=0
  while(m.trip&&n<Math.ceil(path.total*65)){
    const z=m.p.z,b=m.fa
    m.tick(1/60)
    highest=Math.max(highest,Math.abs(m.p.z-z))
    turn=Math.max(turn,Math.abs(m.fa-b))
    n++
  }
  const [x,y]=lanes[id][1].at(-1)
  assert(n<Math.ceil(path.total*65)&&highest<.045&&turn<.14&&Math.hypot(x-m.p.x,y-m.p.y)<.01&&m.mode==='walk',[id,n,highest,turn,m.mode])
  console.log(path.label,path.total.toFixed(1),'米',n,'帧，最大帧间高度变化',highest.toFixed(3),'米，最大转角',(turn*180/Math.PI).toFixed(2),'度')
}

const check=fs.readFileSync('web/verify.cjs','utf8')
const survey=new Function('window',check.slice(check.indexOf('function survey('),check.indexOf('async function main('))+'\nreturn survey()')(win)
for (const x of survey.summary)console.log(x)
for (const x of survey.errors)console.log('ERROR',x)
assert.deepEqual(survey.errors,[])
for(const key of ['level_moon2','level_moon3','level_moonA','level_moonB','level_fanghu','level_haiyan','level_yuanying'])
 assert(store.grids[key]?.step,'请重烘焙附层 '+key)
let dropped=0
function airborne(x,y,h){
 m.jump({id:'shore',mode:'fly',view:[x,y,h+1.58,x,y+1,h+1.58,55]})
 m.modeTo('walk');m.tick(.016)
}
for(const d of stops)if(d.mode==='walk'){
 const [x,y,z]=d.view
 airborne(x,y,z-1.58)
 assert.equal(m.mode,'walk','景目无法落地 '+d.name)
 assert(Math.hypot(m.p.x-x,m.p.y-y)<.01&&Math.abs(m.p.z-1.58-floorAt(x,y,z-1.58))<.001,'景目落地漂移 '+d.name)
 dropped++
}
const forbidden=[
 ['御座',279,-452,2.78],['值房茶案',43.1,24.3,1.05],
 ['海岳一层书案',1531.922,198.154,3.93],['海岳二层书案',1531.996,199.39,10.41],
 ['海岳三层书案',1530.922,204.715,15.45],['海岳二层隔扇',1533.76,202.67,10.41],
 ['海岳三层槛窗',1532.25,204,15.45],['方壶两座天桥之间',1242,574,6.99],
 ['福海水面',997,90,1.2]
]
for(const [name,x,y,z] of forbidden){
 airborne(x,y,z)
 assert.equal(m.mode,'fly',name+' 误判为可落地面')
 assert(Math.hypot(m.p.x-x,m.p.y-y,m.p.z-z-1.58)<.01,name+' 误落别处')
}
console.log('飞转步行，允许落地 '+dropped+' 处，拒绝 '+forbidden.length+' 处')
// Run into the actual windows and three tables at high speed and low frame rate.
// The camera must remain on the same floor and on the approach side of the solid.
const hits=[
 ['海岳三层东窗',1528,202,15.45,1532.25,202],
 ['海岳二层东窗',1528,202.67,10.41,1533.76,202.67],
 ['海岳下层案',1529,198.154,3.93,1531.922,198.154],
 ['海岳上层案',1528,204.715,15.45,1530.922,204.715],
 ['殿内宝座',279,-457.61,2.78,279,-452]
]
for(const [name,x,y,h,u,v] of hits){
 const dist=Math.hypot(u-x,v-y)
 m.jump({id:'shore',mode:'walk',view:[x,y,h+1.58,u,v,h+1.58,55]})
 assert.equal(m.mode,'walk',name+' 的测试起点无效')
 m.pace=3
 for(const code of ['KeyW','ShiftLeft'])win.dispatchEvent(new KeyboardEvent('keydown',{code}))
 for(let j=0;j<23;j++){
  m.tick(.07)
  assert(Math.abs(m.p.z-1.58-h)<.348,name+' 掉层')
 }
 const walked=Math.hypot(m.p.x-x,m.p.y-y)
 assert(walked>.20&&walked<dist-.05,name+' 未被正常截停 '+walked.toFixed(3))
 m.stop()
}
console.log('高速撞墙与家具 '+hits.length+' 项通过')
for(const a of [-1,1]){
 // The bridge axes pass through posts in the façade. Turn along the eave
 // gallery to the actual open central bay before crossing the middle hall.
 const x=1242+a*5.75,d=1242
 const way=[[x,560.84],[x,577.09],[d,577.09],[d,586.92],[x,586.92],[x,604.24],[d,604.24],[d,606.82]]
 let h=6.6
 for(let i=1;i<way.length;i++){
  const [x,y]=way[i-1],[u,v]=way[i],n=Math.ceil(Math.hypot(x-u,y-v)/.03)
  for(let j=1;j<=n;j++){
   const X=x+(u-x)*j/n,Y=y+(v-y)*j/n,now=floorAt(X,Y,h)
   assert(now>6.4&&Math.abs(now-h)<.35,'双桥通行受阻 '+X+','+Y+'  '+h+' → '+now)
   h=now
  }
 }
 assert(Math.abs(h-7.32)<.17)
}
console.log('方壶三殿上层东西双桥通过')
const key=(code,on=true)=>win.dispatchEvent(new KeyboardEvent(on?'keydown':'keyup',{code}))
const tick=(n,hz=60)=>{for(let i=0;i<n;i++)m.tick(1/hz)}
m.pace=1
// Compare braking from identical starting conditions at three display rates.
const stopsAt=[]
for(const hz of [20,60,120]){
 m.jump('gate');key('KeyW');tick(hz,hz);key('KeyW',false)
 const release=m.p.y
 tick(hz,hz)
 assert(m.p.y-release>.04&&m.p.y-release<.08)
 stopsAt.push(m.p.y+598)
}
const drift=Math.max(...stopsAt)-Math.min(...stopsAt)
assert(drift<.001,'步行制动距离随帧率漂移 '+drift)
console.log('20、60、120 帧步行制动终点差 '+(drift*1000).toFixed(3)+' mm')
// Actual western flight, including the first landing. Monitor transient eye
// elevation separately from the foot plane so smoothing cannot mask a drop.
for(const hz of [20,60,120]){
 m.jump('westStair')
 key('KeyW')
 let h=3.93,delta=0,over=0,last=m.p.z
 for(let j=0;j<3.25*hz;j++){
  tick(1,hz)
  const z=floorAt(m.p.x,m.p.y,h)
  assert(z>=h-.03&&z-h<.35,'梯段脚面不连续')
  delta=Math.max(delta,Math.abs(m.p.z-last));over=Math.max(over,Math.abs(z+1.58-m.p.z))
  h=z;last=m.p.z
 }
 key('KeyW',false);tick(hz/2,hz)
 assert(Math.abs(m.p.z-8.75)<.01&&over<.25&&delta<.166,'眼高波动异常 '+hz+' '+[m.p.z,over,delta])
 console.log('海岳首折 '+hz+' 帧，单帧最大升幅 '+(delta*1000).toFixed(1)+' mm')
}
// Validate physical routes across old and new map joins with the actual
// smoothing, held forward key and no position reset at waypoints.
function steer(title,way){
 const [x,y]=way[0]
 m.jump({id:'gate',mode:'walk',view:[x,y,floorAt(x,y)+1.58,x,y+1,2,50]})
 assert.equal(m.mode,'walk')
 for(const [a,b] of way.slice(1)){
  m.stop();m.fa=m.yaw=Math.atan2(a-m.p.x,b-m.p.y)
  key('KeyW')
  let d=Infinity
  for(let j=0;j<6000;j++){
   d=Math.hypot(a-m.p.x,b-m.p.y)
   if(d<.006)break
   m.tick(Math.min(1/38,d/1.61))
  }
  key('KeyW',false)
  assert(d<.006,title+' 卡在 '+m.p.toArray())
 }
 console.log(title+' 走通')
}
if(store.grids.court29)for(const k of [-1,1]){
 const p=279+k*26,q=279+k*87.4
 steer((k===1?'东':'西')+'夹道进北院',[[p,-564.8],[q,-564.8],[q,-553]])
 assert(landing(279+k*58.567,-681)<0)
}
if(store.grids.walk_xing){
 steer('东南桥接杏花春馆',[[25.6,-18.9],[26.81,-18.9],[30,-19],[33,-26],[34,-34],[33,-44.5],[36,-44.5],[50,-44.5],[54,-44.5],[61,-65],[63,-89],[83,-90],[88,-80],[92,-79.25],[106,-79.25],[106,-43]])
 assert(!wet(43,-44.5))
}
// The camera may cross the waterline, the hull must stay in sound water.
// Include pause, a second mode key, the return crossing and all handoff frames.
let longest=0,largest=0,rise=0,handoffs=0
const craft=new T.Group()
store.boats.push(craft)
function handoff(to,id){
 const here=m.p.clone(),yaw=m.fa
 m.modeTo(to)
 const c=m.crossing
 assert(c&&c.id===id,'换乘目标有误 '+m.id+' → '+id+' '+JSON.stringify(c))
 const distance=here.distanceTo(c.end)
 longest=Math.max(longest,distance)
 assert(distance<9.7&&wet(c.berth.x,c.berth.y))
 for(let n=0;n<245&&m.crossing;n++){
   const old=m.p.clone()
   if(n===17){
     m.modeTo('fly');assert.equal(m.crossing,c)
     m.active=false;tick(12);assert(m.p.equals(old));m.active=true
   }
   tick(1)
   largest=Math.max(largest,m.p.distanceTo(old))
   rise=Math.max(rise,Math.abs(old.z-m.p.z))
   assert(craft.visible&&Math.hypot(craft.position.x-c.berth.x,craft.position.y-c.berth.y)<.00001)
 }
 assert(!m.crossing&&m.mode===to&&m.id===id,'换乘中断 '+id)
 assert(Math.abs(yaw-m.fa)<.00001&&m.p.distanceTo(c.end)<.00001)
 assert(to==='boat'?wet(m.p.x,m.p.y):landing(m.p.x,m.p.y)>.075,id+' 端点落空')
 handoffs++
}
// Drive on each approach until the advance sounding and hull ring stop it.
// Test only water reachable in the exported terrain. The boat must still be
// close enough to transfer ashore via the standard mode change.
for(const [id,shore,x,y,r] of [
 ['pond','hallway',8.96,-28.6,4],['fuhai','isles',1009,126,12],
 ['moonBoat','moon',1528,148,8],['havenBoat','haven',1242,505,11],['cross','nine',276,-355,13],
 ['eastLake','fan',431,-915,3],['westLake','stele',171,-910,3]
]){
 m.jump(id);key('KeyW');key('ShiftLeft')
 for(let n=0;n<540;n++){
  m.tick(1/30)
  assert(wet(m.p.x,m.p.y)&&m.p.z===1.2,id+' 船位越界 '+m.p.toArray())
  if(!m.vel.lengthSq())break
 }
 key('KeyW',false);key('ShiftLeft',false);tick(24)
 assert(Math.hypot(m.p.x-x,m.p.y-y)<r,id+' 舟位未抵码头 '+m.p.toArray())
 handoff('walk',shore);handoff('boat',id)
}
m.jump('ferry');handoff('boat','cross');handoff('walk','ferry')
for(const station of [28,52,79,103,134]){
 for(const side of [-1,1]){
  const L=Math.hypot(85,162),an=162/L,at=85/L
  const x=462-at*station,y=-1033+an*station
  let d=8
  while(d<31&&!wet(x+an*side*d,y+at*side*d))d+=.25
  assert(d<31)
  const id=side<0?'westLake':'eastLake'
  const u=x+an*side*d,v=y+at*side*d
  m.jump({id,mode:'boat',view:[u,v,1.2,x,y,1.2,54]})
  handoff('walk','fan');handoff('boat',id)
 }
}
m.jump('fuhai');const offshore=m.p.clone()
m.modeTo('walk');tick(8)
assert(!m.crossing&&m.mode==='boat'&&m.p.equals(offshore),'深水误登岸')
m.jump('pond');m.modeTo('walk');tick(16);assert(m.crossing)
m.jump('gate');tick(10);assert(!m.crossing&&!m.moored&&m.id==='gate')
store.boats.pop()
console.log('七处连续行舟、六处码头及斜堤两岸，合计换乘',handoffs,'次，最长',longest.toFixed(3),'米，60 帧最大位移',largest.toFixed(4),'米，升降',rise.toFixed(4),'米')
assert.equal(handoffs,36)
assert(largest<.086&&rise<.051)
// A reversible mock is scoped to the isolated test window, without replacing
// the host navigator. Inputs pass through exactly the normal polling path.
const oldNav=Object.getOwnPropertyDescriptor(win,'navigator')
const axes=[0,0,0,0],buttons=Array.from({length:16},()=>({pressed:false,value:0}))
const pad={mapping:'standard',connected:true,buttons,axes}
const setButton=(i,value)=>{buttons[i].pressed=value>.5;buttons[i].value=value}
let actions=0
const countAction=e=>{if(e.code==='KeyF')actions++}
try{
 Object.defineProperty(win,'navigator',{configurable:true,value:{getGamepads:()=>[null,pad]}})
 win.addEventListener('keydown',countAction)
 m.jump('gate');tick(2)
 const start=m.p.clone(),yaw=m.fa
 axes.fill(.09);tick(30)
 assert(m.p.distanceTo(start)<.00001&&m.fa===yaw,'手柄中心漂移')
 axes.fill(0);axes[1]=-.53;tick(60)
 const fine=m.p.y-start.y
 assert(fine>.15&&fine<.6,'左摇杆小步失效')
 axes[1]=-1;setButton(5,1);tick(60)
 assert(m.p.y-start.y>3.8,'手柄加速失效')
 axes[1]=0;setButton(5,0);axes[2]=.81;axes[3]=-.55;tick(30)
 assert(m.fa-yaw>.4&&m.fp>.11,'右摇杆环顾失效')
 axes.fill(0);setButton(0,1);tick(30);setButton(0,0);tick(3)
 assert.equal(actions,1,'交互键重复触发')
 setButton(12,1);tick(2);assert.equal(m.mode,'fly')
 setButton(12,0);tick(2)
 const h=m.p.z
 setButton(7,1);tick(60);setButton(7,0)
 const top=m.p.z;assert(top>h+2.1,'上升扳机无效')
 setButton(6,1);tick(60);setButton(6,0);tick(60)
 assert(top-m.p.z>2.1&&m.p.z>h-.85,'下降扳机无效 '+m.p.z)
 setButton(14,1);tick(2);assert.equal(m.mode,'walk')
 setButton(14,0);tick(2)
 setButton(15,1);tick(2);assert.equal(m.mode,'boat')
 setButton(15,0);tick(2)
 win.dispatchEvent(new Event('blur'))
 const hold=m.p.clone()
 axes[1]=-1;tick(6);win.dispatchEvent(new Event('focus'));tick(6)
 assert(m.p.distanceTo(hold)<.0001,'失焦后未回中即继续前进')
 axes.fill(0);tick(2);axes[1]=1;tick(8)
 assert(m.p.distanceTo(hold)>.01,'回中后摇杆未恢复')
 pad.connected=false;win.dispatchEvent(new Event('gamepaddisconnected'))
 tick(120)
 assert(m.vel.lengthSq()<.0001,'断开手柄后仍在加速')
 console.log('标准手柄死区、慢行、加速、环顾、交互、升降、三模式、失焦和断开通过')
}finally{
 win.removeEventListener('keydown',countAction)
 if(oldNav)Object.defineProperty(win,'navigator',oldNav)
 else delete win.navigator
}

'''
if __name__=='__main__':main()
