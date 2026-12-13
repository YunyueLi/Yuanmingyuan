# SPDX-License-Identifier: GPL-3.0-or-later
"""万字房内檐。局部 +Y 向北，坐标依据图廿九开间比例估读，详见 research/万方安和.md。

在工种模块 craft 初始化后调用 build()。模型不使用贴画和布尔改造，不改动现有对象。
"""
from math import asin, cos, pi, sin, sqrt
from random import Random

from craft import F, B, Mesh, material, bs, dark, red2, bronze, ochre, wood, teal, gauze as silk_mix

COL = '06  内檐  槅罩与观戏案'
MOON_Y = 5.35
FALSE_LOFT_Y = -8.025
WEST_Y = -.742
H = 1.16     # 圆心相对地坪
R = 1.275    # 净口半径，底部截在地坪，不设横槛
N = 112


def _place(m, name, x, y, source, bevel=0):
    ob = m.finish(COL, name, bevel)
    ob.location = (x, y, F)
    ob['史料定位'] = source
    ob['复原限度'] = '按开间比例估读安放，纹样、颜色和未注明尺寸为推演'
    return ob


def _frame(m, mat, x, y, z, w, h, r, depth):
    for s in (-1, 1):
        m.box(mat, x+s*(w-r)/2, y, z, r, depth, h)
        m.box(mat, x, y, z+s*(h-r)/2, w-2*r, depth, r)


def _arched_ring(m, profile):
    # 同一参数分别扫过各道线脚，弧端逐道截于水平地坪。
    seq = []
    for r, y, _ in profile:
        a = asin(H/r)
        seq.append([(r*cos(t), y, max(0., H+r*sin(t))) for t in
                    (-a + (pi + 2*a)*i/N for i in range(N+1))])
    k = len(seq)
    start = m.verts(p for col in zip(*seq) for p in col)
    for j in range(N):
        for i, (_, _, mat) in enumerate(profile):
            p = start + j*k+i
            q = start + j*k+(i+1) % k
            m.face(mat, (p, q, q+k, p+k))
    m.face(profile[0][2], tuple(reversed(range(start, start+k))))
    m.face(profile[0][2], tuple(range(start+N*k, start+(N+1)*k)))


def _wing(m, s, mat):
    # 洞边外侧独立左右两块板，拱顶之上续至上槛。
    r = R+.098
    a0 = -asin(H/r)
    rows = []
    for i in range(N//2+1):
        a = a0 + (.5*pi-a0)*2*i/N
        rows.append((r*cos(a), max(0., H+r*sin(a))))
    rows.append((0., 2.986))
    for row,(x,z) in enumerate(rows):
        lo,hi = (x,2.061) if s>0 else (-2.061,-x)
        k = m.verts(((lo,-.026,z),(hi,-.026,z),(hi,.026,z),(lo,.026,z)))
        if row==0:
            m.face(mat, (k+3,k+2,k+1,k))
        else:
            for i in range(4):
                p=k+i; q=k+(i+1)%4
                m.face(mat,(p-4,q-4,q,p))
    m.face(mat, (k,k+1,k+2,k+3))


def _brocade(m):
    # 浅嵌竹丝的龟背纹。每个网格边仅取一次，避免成对重合。
    a = .071
    def clear(x, z):
        return abs(x)<2.045 and .097<z<2.977 and x*x+(z-H)**2>(R+.094)**2
    for j in range(29):
        for i in range(-17,18):
            x=sqrt(3)*a*(i+.5*(j%2)); z=.071+1.5*j*a
            for step in range(3):
                t0=pi/6+step*pi/3
                t1=t0+pi/3
                u=x+a*cos(t0); v=z+a*sin(t0)
                U=x+a*cos(t1); V=z+a*sin(t1)
                if not (clear(u, v) and clear(U, V)): continue
                dx=(V-v)*.0018/a; dz=(u-U)*.0018/a
                for side in (-1,1):
                    y=side*.02685
                    p=((u+dx,y,v+dz),(U+dx,y,V+dz),(U-dx,y,V-dz),(u-dx,y,v-dz))
                    m.quad(wood, *(p if side<0 else p[::-1]))


def _bamboo(m, blade, side, sg, seed):
    # 竹节及劈篾形叶片浮雕。干、枝与叶的方向随扇面错开。
    rng=Random(seed)
    def ok(x,z):
        return abs(x)<2.038 and .099<z<2.967 and x*x+(z-H)**2>(R+.112)**2

    def sprig(x,z,dx,dz):
        y=side*.036
        tip=(x+dx,y,z+dz)
        if not ok(tip[0],tip[2]) or not ok(x+.5*dx,z+.5*dz):return
        m.tube(dark,(x,y,z),tip,.008,7,.003)
        for j in range(5):
            f=.27+j*.178
            X=x+dx*f; Z=z+dz*f
            u=rng.uniform(.065,.215)*(-1 if dx<0 else 1)
            v=rng.uniform(-.235,-.048) if j%2 else rng.uniform(-.056,.107)
            if not ok(X+u,Z+v):continue
            n=sqrt(u*u+v*v)
            w=rng.uniform(.012,.022)
            start=len(m.v)
            for k in range(6):
                t=k/5
                for b in (-1,0,1):
                    q=w*(.025+.975*sin(pi*t))*b
                    m.verts([(X+u*t-v*q/n,side*(.037+.004*sin(pi*t)*(2-abs(b))),Z+v*t+u*q/n+.031*sin(pi*t))])
            for k in range(5):
                for b in (0,1):
                    p=start+k*3+b
                    face=(p,p+3,p+4,p+1)
                    m.face(blade if j%3 else teal,face if side<0 else face[::-1],True)

    for n,(base,slope,high) in enumerate(((1.71,-.296,2.91),(1.89,-.087,2.61),(1.52,.021,2.18))):
        prev=(sg*base,side*.031,.083)
        for j in range(1,10):
            t=j/9
            end=(sg*(base+slope*t*t+.034*sin(4*t+n)),side*.031,.083+(high-.083)*t)
            if not ok(end[0],end[2]): break
            r=.015-.008*t
            m.tube(blade,prev,end,r,9,r*.93)
            m.tube(ochre,end,(end[0],end[1],end[2]+.005),r+.0025,10)
            if j>=3 and rng.random()<.86:
                sprig(end[0],end[2],sg*rng.choice((-1,1))*rng.uniform(.135,.325),rng.uniform(.108,.238))
            prev=end


def moon():
    doc='刘仁皓等，2016，图廿一、图廿九。竹丝龟背纹及竹叶取意于故宫内檐实物。'
    amber=material('隔罩  竹黄','AB7340',.49,.0,18,.00019,.22,(1.,1.,.067),.07)
    blade=material('隔罩  青竹嵌饰','355F50',.39,.0,22,.00014,.18,(1.,1.,.1),.19)
    base=Mesh()
    for s in (-1,1):
        _wing(base,s,amber)
        base.box(red2,s*2.124,0,1.547,.156,.137,3.094)
        base.box(dark,s*2.061,0,1.526,.023,.155,3.052)
        base.box(wood,s*1.387,0,.049,1.388,.082,.098)
    base.box(red2,0,0,3.029,4.116,.138,.13)
    base.box(wood,0,0,2.97,4.095,.145,.025)
    frame=Mesh()
    _arched_ring(frame,[
        (R,-.054,dark),(R+.009,-.066,wood),(R+.032,-.066,bronze),
        (R+.038,-.067,dark),(R+.046,-.055,red2),(R+.092,-.055,wood),
        (R+.101,-.061,red2),(R+.114,-.061,red2),(R+.12,-.052,red2),
        (R+.12,.052,red2),(R+.114,.061,red2),(R+.101,.061,wood),
        (R+.092,.055,red2),(R+.046,.055,dark),(R+.038,.067,bronze),
        (R+.032,.066,wood),(R+.009,.066,dark),(R,.054,dark)])
    pattern=Mesh()
    _brocade(pattern)
    for side in (-1,1):
        for sg in (-1,1):_bamboo(pattern,blade,side,sg,666+side*4+sg)
    return [_place(base,'四方宁静  圆光罩板心',0,MOON_Y,doc,.002),
            _place(frame,'四方宁静  紫檀圆光框',0,MOON_Y,doc),
            _place(pattern,'四方宁静  竹丝龟背纹与嵌竹',0,MOON_Y,doc)]


def _knot(m,x,z,w,h,depth):
    # 两道相向的回折棂芯，离开两侧槛框 8 毫米。
    for s in (-1,1):
        X=x+s*w*.236
        m.box(red2,X,0,z+s*h*.17,.018,depth,h*.66)
        m.box(red2,x+s*w*.121,0,z-s*h*.17,w*.274,depth,.018)
        m.box(wood,x,0,z+s*h*.235,.016,depth,.142*h)
        m.box(wood,x+s*w*.065,0,z+s*h*.304,.150*w,depth,.015)
        m.box(wood,x+s*w*.133,0,z+s*h*.407,.016,depth,.195*h)


def mezzanine():
    doc='刘仁皓等，2016，图二十、廿九。下柱以六尺五寸推演，上段楣板压低以适合本模型净高。'
    a=Mesh()
    b=Mesh()
    for s in (-1,1):
        # 下部落地罩，通口无横槛。
        for x in (.724,2.126):
            a.box(red2,s*x,0,1.548,.132,.15,3.096)
            a.box(dark,s*x,0,.105,.172,.178,.21)
            a.box(wood,s*x,0,.222,.165,.175,.024)
            for t in [-1,1]:
                a.box(ochre,s*(x-.042),t*.075,1.49,.006,.006,2.47)
        x=s*1.425
        a.box(red2,x,0,.232,1.279,.074,.444)
        for t in (-1,1):
            _frame(a,wood,x,t*.04,.24,1.22,.343,.029,.046)
            _frame(a,bronze,x,t*.044,.24,1.128,.249,.009,.018)
        a.box(dark,x,0,.466,1.287,.127,.074)
        # 侧扇透空格心
        for i in range(1,4):
            a.box(red2,x-.635+.3175*i,0,1.292,.03,.072,1.576)
        for j in range(5):
            z=.51+(j+.5)*.314
            if j:a.box(red2,x,0,z-.157,1.275,.075,.024)
            for i in range(4):_knot(b,x+(i-1.5)*.3175,z,.3175,.314,.041)
    # 中槛前后均作挑出，楼意来自内檐构件，不设虚假可登楼层。
    a.box(red2,0,0,2.138,4.4,.244,.116)
    a.box(wood,0,0,2.167,4.4,.276,.021)
    a.box(dark,0,0,2.224,4.4,.29,.051)
    a.box(ochre,0,0,2.201,4.39,.304,.009)
    for i in range(-3,4):
        x=i*.711
        b.box(red2,x,0,2.424,.062,.125,.374)
        b.spin(bronze,x,0,[(2.581,.039),(2.605,.032),(2.631,.021)],12)
    for i in range(6):
        x=(i-2.5)*.711
        _frame(a,red2,x,0,2.392,.661,.268,.026,.084)
        for k in (-1,0,1):_knot(b,x+k*.2,2.392,.206,.224,.046)
    a.box(red2,0,0,2.556,4.39,.144,.061)
    # 上部楣子和挑牙
    a.box(dark,0,0,3.048,4.386,.174,.096)
    a.box(wood,0,0,3.001,4.386,.185,.021)
    for i in range(-7,8):
        x=i*.285
        _frame(a,red2,x,0,2.885,.286,.234,.018,.072)
        b.box(wood,x,0,2.818,.035,.067,.135)
        b.box(wood,x,0,2.946,.18,.056,.019)
        for s in (-1,1):b.box(wood,x+.081*s,0,2.91,.018,.048,.073)
        b.tube(bronze,(x,-.045,2.854),(x,.045,2.854),.019,10)
    for s in (-1,1):
        for k in range(3):
            x=s*(.724+.092*k);z=2.786-.086*k
            a.box(red2,x,0,z,.108,.076,.23-.04*k)
        a.box(red2,s*.724,0,2.751,.166,.153,.076)
        for u in (-1,1):
            a.box(wood,s*.724,u*.066,2.715,.144,.038,.034)
    return [_place(a,'佳气迎人  落地罩与假仙楼中槛',0,FALSE_LOFT_Y,doc,.0021),
            _place(b,'佳气迎人  攒接棂心与楣子',0,FALSE_LOFT_Y,doc,.0011)]


def theatre():
    doc='刘仁皓等，2016，第33页注3、4。花梨木案面八尺七寸乘一尺二寸九分，茄花色猩猩毯。'
    gauze=material('观妙音  碧纱','768876',.72,0,51,.00007,.13,(1.,1.,1.))
    bs(gauze).inputs['Sheen Weight'].default_value=.18
    silk_mix(gauze,.38)
    felt=material('观妙音  茄花色猩猩毯','6F4D72',.84,0,92,.00036,.26,(1.,2.,1.))
    bs(felt).inputs['Sheen Weight'].default_value=.45
    pear=material('观妙音  花梨木','965438',.37,0,37,.00032,.46,(.071,1.,1.),.24)
    leg=material('观妙音  花梨立材','874528',.38,0,34,.00024,.49,(1.,1.,.067),.22)
    m=Mesh()
    for i in range(6):
        x=(i-2.5)*.584
        _frame(m,red2,x,0,1.548,.58,3.096,.045,.094)
        m.box(gauze,x,.006,1.963,.513,.004,2.158)
        m.box(wood,x,0,.428,.51,.042,.79)
        _frame(m,red2,x,0,.437,.48,.708,.031,.07)
        for k in (-1,1):m.box(wood,x+k*.118,0,1.964,.019,.055,2.158)
        for j in range(9):
            z=.877+.265*j
            m.box(red2,x,0,z,.51,.067,.023)
            if j%2==0 and j<8:_frame(m,wood,x,0,z,.135,.126,.015,.051)
    # 靠橱窄案。毯边包滚，两端露出花梨封边。
    w,d=8.7*.32,1.29*.32
    a=Mesh()
    y=d/2+.101
    a.box(pear,0,y,.852,w,d,.058)
    a.box(pear,0,y,.814,w-.03,d-.029,.018)
    a.box(dark,0,y,.795,w-.043,d-.032,.022)
    for s in (-1,1):
        a.box(pear,0,y+s*(d/2-.04),.746,w-.276,.046,.087)
        a.box(pear,0,y+s*(d/2-.019),.74,w-.261,.015,.017)
        x=s*(w/2-.291)
        for sg in (-1,1):
            yy=y+sg*.145
            a.box(leg,x,yy,.398,.079,.081,.796)
            a.box(dark,x,yy,.023,.09,.092,.046)
            a.box(leg,x,yy,.67,.101,.098,.09)
            for i in (0,1,2):
                dx=.094-.024*i
                a.box(leg,x,yy,.7-i*.029,2*dx,.064,.037)
        for z in (.234,.488,.785):
            a.box(pear,x,y,z,.068,.304,.051)
    textile=Mesh()
    textile.box(felt,0,y,.887,w-.063,d-.011,.012)
    for sy in (-1,1):
        textile.tube(felt,(-w/2+.031,y+sy*(d/2-.006),.887),(w/2-.031,y+sy*(d/2-.006),.887),.0066,10)
        textile.box(felt,0,y+sy*(d/2-.021),.8935,w-.093,.005,.002)
    return [_place(m,'观妙音  南侧碧纱橱',-3*B,WEST_Y,doc,.0017),
            _place(a,'观妙音  花梨木案',-3*B,WEST_Y,doc,.002),
            _place(textile,'观妙音  茄花色案毯',-3*B,WEST_Y,doc,.0008)]


def build():
    return moon()+mezzanine()+theatre()
