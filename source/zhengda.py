# SPDX-License-Identifier: GPL-3.0-or-later
"""正大光明殿与东西穿堂。米制，方位和用材依据见 research/正大光明.md。"""
from craft import *
from math import tau
from random import Random
from glob import glob
import os

COL='13  正大光明'
X,Y,GND=279.,-452.,1.50
FLOOR=GND+1.28
# 旧图，见刘敦桢书中第五图与第33页夹注。轴线以明间对称。
BEAMS=(-16.304,-11.888,-7.472,-2.608,2.608,7.472,11.888,16.304)
FRONT=(-18.224,)+BEAMS+(18.224,)
SIDE=(-8.,-6.08,-2.04,2.04,6.08,8.)
RNG=Random(1859)
white=material('正衙  细墁石地','B4AE9F',.39,0,5,.0009,.23)
wall=material('正衙  朱砂抹墙','994730',.72,0,3,.003,.22)
blue=material('正衙  靛蓝','103366',.34,0,24,.00029,.38)
sea=material('正衙  石青','236387',.42,0,16,.0004,.3)
lake=material('正衙  头绿','409676',.45,0,14,.00036,.21)
cinnabar=material('正衙  官红','9F3420',.34,0,20,.0004,.27,timber,.13)
agate=material('正衙  赤檀','521D16',.32,0,9,.0003,.33,timber,.13)
lin=material('正衙  团花缎','CA8C28',.48,.18,36,.00041,.3)
cu=material('正衙  大铜炉','715739',.38,.77,10,.00082,.47)
au=material('正衙  鎏金凸饰','F7B54D',.34,.62,15,.00036,.28)
jasper=material('正衙  翠釉','116958',.23,.23,13,.00011,.63,None,.36)
plume=material('点翠  翡蓝','1586A4',.27,.36,15,.00012,.44)
turquoise=material('点翠  孔雀绿','31A38B',.34,.33,21,.00016,.43)
midnight=material('点翠  靛紫','191837',.25,.42,22,.00013,.23)
coral=material('正衙  珊瑚钉','B5301F',.25,.35,17,.0001,.23,None,.33)

def part(m,name,x=0.,y=0.,z=0.,a=0.,b=0):
    return place(m.finish(COL,name,b),X+x,Y+y,FLOOR+z,a)

def clone(ob,x,y,z=0.,a=0.):
    return place(ob,X+x,Y+y,FLOOR+z,a,True)

def disk(m,col,x,y,z,r,n=12,d=.022):
    m.tube(col,(x,y+d/2,z),(x,y-d/2,z),r,n)

def lozenge(m,col,x,y,z,r,h):
    m.quad(col,(x-r,y,z),(x,y,z-h),(x+r,y,z),(x,y,z+h))

def bead(m,x,y,z,r,col=au):
    for i in range(8):
        a=i*pi/4
        def pt(t,d):return (x+r*d*cos(t),y,z+r*d*sin(t))
        m.quad(col,pt(a,.205),pt(a-.28,.55),pt(a,1),pt(a+.28,.55))
    disk(m,col,x,y,z,r*.22,10)

def base():
    m=Mesh(); p=Mesh(); g=Mesh()
    # 露台与殿身同宽。用面层和压沿掩合接缝。
    m.box(mortar,0,-6.72,-.72,38.98,31.94,1.31)
    for i in range(61):
        x=-19.52+.32+.64*i
        for j in range(50):
            y=-22.72+.32+.64*j
            mat=white if abs(x)<16.32 and -6.08<y<8 else RNG.choice(stones)
            p.quad(mat,(x-.318,y-.318,0),(x+.318,y-.318,0),(x+.318,y+.318,0),(x-.318,y+.318,0))
    # 墁地底层退至面砖下 18 毫米，避开压沿石上表面。
    m.box(flags[0],0,-6.72,-.056,39.04,32,.076)
    for x,y,a,length in [(0,-22.72,0,39.04),(0,9.28,pi,39.04),(19.52,-6.72,pi/2,32),(-19.52,-6.72,-pi/2,32)]:
        with m.at(x,y,0,a):
            for i,(z,d,h) in enumerate([(-1.20,.29,.19),(-1.065,.21,.089),(-.71,.13,.621),(-.364,.22,.078),(-.279,.273,.092),(-.116,.35,.223)]):
                n=round(length/1.5)
                for j in range(n):
                    m.box(RNG.choice(stones) if i==2 else limestone,(j+.5-n/2)*length/n,.043,z,length/n-.004,d,h)
    for y,w,a in [(-22.72,9.,0),(9.28,8.8,pi)]:
        with m.at(0,y,0,a):
            for i in range(8):
                h=(8-i)*.16
                # Carriages meet under the nosing. Even a 2 mm gap can drop a floor ray.
                m.box(limestone,0,-.18-.36*i,h/2-1.30,w,.364,h+.04)
                if a==0:
                    m.box(white,0,-.18-.36*i,h-1.276,2.08,.355,.016)
            for side in [-1,1]:
                x=(w/2+.16)*side
                m.tube(limestone,(x,-2.96,-1.17),(x,0,.13),.195,8)
                for i in range(8):
                    h=(8-i)*.16
                    # 两侧石与踏步相接，避免边缘覆盖踏面。
                    m.box(stones[3],x,-.18-.36*i,h/2-1.30,.32,.361,h+.03)
    # 大宫门模块铺地至 y=-452，向北衔接寿山方向。
    g.box(mortar,0,11,-1.375,80,22,.154)
    for i in range(100):
        x=(i-49.5)*.8
        for j in range(28):
            y=(j+.5)*22/28
            if abs(x)<19 and y<9:continue
            z=-1.28
            a,b=.398,11/28-.002
            g.quad(RNG.choice(flags),(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z))
    part(m,'台明  条石束腰及南北踏跺',b=.006)
    part(p,'月台  石面与殿内墁地')
    part(g,'朝院  北侧铺地')

def burner():
    # 台上四炉。三足、两耳、镂空顶和盖钮在各方向可见。
    m=Mesh()
    m.spin(limestone,0,0,[(0,.54),(.12,.54),(.14,.48),(.22,.43),(.26,.42),(.32,.34),(.59,.34),(.68,.43),(.721,.48),(.82,.51)],16)
    for z,r in [(.18,.463),(.3,.38),(.63,.39),(.76,.53)]:m.spin(stones[3],0,0,[(z,r),(z+.036,r)],16)
    for i in range(3):
        t=tau*i/3
        with m.at(a=t):
            m.tube(cu,(.32,0,.827),(.23,0,1.18),.043,10,.08)
            m.spin(au,.32,0,[(.815,.068),(.855,.067),(.89,.048)],10)
    m.spin(cu,0,0,[(1.04,.16),(1.08,.27),(1.185,.39),(1.336,.46),(1.485,.424),(1.558,.37),(1.629,.418)],24)
    for z,r in [(1.29,.457),(1.462,.45),(1.618,.455),(1.682,.408)]:
        m.spin(au,0,0,[(z,r),(z+.027,r)],24)
    for i in range(16):
        with m.at(a=tau*i/16):
            m.tube(cu,(.395,0,1.672),(.16,0,1.927),.032,6)
            m.tube(ochre,(.44,0,1.382),(.477,0,1.382),.039,8)
    for s in [-1,1]:
        m.line(cu,[(s*.41,0,1.35),(s*.62,0,1.49),(s*.66,0,1.797),(s*.46,0,1.827),(s*.4,0,1.59)],.048,10)
    m.spin(cu,0,0,[(1.917,.18),(1.963,.135),(2.01,.065),(2.06,.106),(2.132,.061),(2.206,.008)],16)
    o=part(m,'月台  铜炉与石座',-14.68,-20.62)
    for x in (-5.93,7.46,14.68):clone(o,x,-20.62)

def bracket():
    m=Mesh()
    # 分层坐斗及升，里外挑出。局部南为出跳方向。
    m.spin(teal,0,0,[(.008,.184),(.054,.19),(.145,.244),(.177,.244)],8,False)
    m.box(ink,0,0,.188,.355,.40,.094)
    for k in range(3):
        z=.218+.206*k
        y=-.205*k
        l=.34+.14*k
        m.box(blue if k%2==0 else teal,0,y,z,.162,.72+.325*k,.152)
        m.box(ochre,0,y-.36-.1625*k,z,.126,.036,.108)
        for s in (-1,1):
            y1=y+s*(.24+k*.09)
            m.box(teal if k%2==0 else blue,0,y1,z+.066,2*l,.152,.132)
            for t in [-1,1]:
                m.box(lake,t*l,y1,z+.14,.17,.184,.13)
                m.box(ochre,t*l,y1-.095,z+.128,.138,.018,.022)
                m.box(blue,t*l,y1,z+.193,.204,.222,.04)
                for v in [-1,1]:
                    lozenge(m,ochre,t*l,y1+.095*v,z+.071,.054,.027)
    for j in [0,1]:
        m.tube(cinnabar,(0,.37,.44+.19*j),(0,-.765-.32*j,.29+.18*j),.103,8,.082)
    m.box(ink,0,-.71,.897,.42,.74,.16)
    return m

def tie_end(m,w,h):
    # 透雕雀替的底线。额枋在局部坐标沿 X，檐外为负 Y。
    for s in (-1,1):
        with m.at(w*s/2,0,-h/2,pi if s==1 else 0):
            for face in (-1,1):
                path=[(.196,-.487),(.324,-.461),(.39,-.356),(.529,-.296),(.614,-.199),(.782,-.128),(.904,-.026)]
                for i,((x,z),(u,v)) in enumerate(zip(path,path[1:])):
                    y=.149*face
                    m.quad(teal,(x,y,z),(u,y,v),(u,y,.013),(x,y,.013))
                    m.quad(ochre,(x,y+.002*face,z),(u,y+.002*face,v),(u,y+.002*face,v+.022),(x,y+.002*face,z+.022))
                for x,z,r in [(.318,-.245,.095),(.48,-.155,.064),(.631,-.098,.04)]:
                    for i in range(8):
                        a=i*pi/4;b=(i+1)*pi/4
                        m.quad(au,(x+r*.59*cos(a),y+.004*face,z+r*.59*sin(a)),
                                 (x+r*cos(a),y+.004*face,z+r*sin(a)),(x+r*cos(b),y+.004*face,z+r*sin(b)),
                                 (x+r*.59*cos(b),y+.004*face,z+r*.59*sin(b)))

def beam(m,width,z,d=.34,h=.488):
    m.box(ink,0,0,z,width,d,h)
    m.box(blue,0,-d/2,z,width*.65,.024,h*.86)
    for t in (-1,1):
        m.box(teal,0,0,z+t*h*.459,width,d+.044,h*.128)
        m.box(ochre,0,-d/2-.028,z+t*h*.382,width,.022,.021)
        m.box(sea,t*width*.407,-d/2-.008,z,width*.156,.027,h*.7)
        for k in range(2):
            lozenge(m,au,t*(.334+.075*k)*width,-d/2-.034,z,.059,.103)
    for s in [0,-1,1]:
        x=s*width*.211
        lozenge(m,teal,x,-d/2-.041,z,width*.107,h*.34)
        bead(m,x,-d/2-.046,z,h*.26)
        if width>2.5:
            for side in (-1,1):
                for j in range(11):
                    def petal(t,offset):
                        return (x+width*(t-.5)*.209,-d/2-.052,z+side*(offset+h*(.28-.136*cos(t*tau))))
                    a=j/11;b=(j+1)/11
                    m.quad(ochre,petal(a,-.01),petal(b,-.01),petal(b,.006),petal(a,.006))
    if width>2.2:
        with m.at(z=z):tie_end(m,width,h)
        for s in (-1,1):
            for i,w in enumerate((.79,.599,.433,.317)):
                m.box([ink,teal,blue,ochre][i],s*(width/2-w/2),0,z-h/2-.058-i*.102,w,.245,.11)
            disk(m,ochre,s*(width/2-.362),-.136,z-h/2-.144,.086)

def frame():
    columns=Mesh();tim=Mesh(); dou=bracket()
    start=None
    positions=set()
    for y in (-8.,8.):
        positions.update((x,y) for x in FRONT)
    for x in (-18.224,18.224):
        positions.update((x,y) for y in SIDE)
    for x,y in sorted(positions):
        columns.spin(limestone,x,y,[(0,.38),(.13,.38),(.164,.332),(.202,.319),(.238,.265)],24)
        columns.spin(cinnabar,x,y,[(.238,.24),(5.124,.235)],28)
        columns.spin(bronze,x,y,[(.238,.247),(.294,.247)],20)
    for y in [-6.08,6.08]:
        for x in BEAMS:
            columns.spin(limestone,x,y,[(0,.35),(.176,.35),(.235,.263)],20)
            columns.spin(red,x,y,[(.235,.254),(6.525,.239)],24)
    for sx in (-1,1):
        for sy in (-1,1):
            # 角梁和仔角梁两道，承接转角飞椽。
            tim.tube(green,(sx*17.711,sy*7.487,6.23),(sx*19.997,sy*9.773,6.12),.132,10)
            tim.tube(red2,(sx*18.224,sy*8.,6.141),(sx*20.056,sy*9.872,6.319),.101,10)
            tim.tube(ochre,(sx*20.055,sy*9.87,6.319),(sx*20.082,sy*9.899,6.323),.089,10)
    for x,y,a,coords in [(0,-8,0,FRONT),(0,8,pi,FRONT),(18.224,0,pi/2,SIDE),(-18.224,0,-pi/2,SIDE)]:
        with tim.at(x,y,0,a):
            for u,v in zip(coords,coords[1:]):
                with tim.at((u+v)/2):beam(tim,v-u,4.83)
                for t in ([u] if v-u<3 else [u,(u+v)/2]):
                    p=x+t*cos(a);q=y+t*sin(a)
                    if start is None:start=part(dou,'斗栱  单翘双昂分层示意',p,q,5.115,a)
                    else:clone(start,p,q,5.115,a)
            for h,w,d,mat in [(5.12,.148,.49,teal),(6.07,.183,.43,red2)]:
                tim.box(mat,0,0,h,2*coords[-1]+.36,d,w)
            tim.box(green,0,-.86,6.06,2*coords[-1]+1.98,.251,.254)
            tim.box(ochre,0,-1.,6.037,2*coords[-1]+2.01,.03,.041)
    for x in BEAMS:
        for h,w in [(6.41,12.4),(7.58,8.24),(8.96,4.23),(10.425,1.57)]:
            tim.box(wood,x,0,h,.34,w,.36)
        for s in [-1,1]:
            for y,z,h in [(4.11,6.59,.84),(2.055,7.76,1.03),(.54,9.14,1.119)]:
                tim.box(red2,x,s*y,z+h/2,.295,.295,h)
            tim.box(ink,x,s*6.98,5.719,.27,2.12,.307)
    part(columns,'柱网  丹柱与柱顶石')
    part(tim,'额枋  金线彩画与抬梁')

def roof(A,B,G,z,small=False):
    """主坡按进深举架，梢坡按收山处标高转出。瓦垄的起点逐一截到戗脊。"""
    C=A-B; cut=G-C
    k=.68 if small else 1.
    thin=.75 if small else 1.
    def H(d):
        t=abs(d)/B
        return z+B*(.45*(1-t)+.16*max(0,.62-t)+.15*max(0,.414-t)+.15*max(0,.209-t)-.91*max(0,.056-t)**2/.112)
    def pt(j,d,t,b=0.):
        x,y=(t,-d) if j==0 else (C+d,t)
        corner=max(0.,1-hypot(A-abs(x),B-abs(y))/(3.8*k))
        return (x,y,H(d)+.687*k*corner**2.25+b)
    top=Mesh();timber=Mesh();trim=Mesh()
    def span(j,d):return (max(G,C+d) if j==0 else d)
    for j in [0,1]:
        # 双层望板、内檐与板瓦底。
        lo=0 if j==0 else cut
        levels=sorted(set([lo,B]+[a*B for a in (.056,.107,.209,.414,.62,.783,.884,.944) if lo<a*B<B]+[cut]))
        n=round(2*span(j,B)/.497)
        for h,ma in ((-.143*thin,dark),(0,tile[1])):
            for r,d in enumerate(levels):
                w=span(j,d)
                i=top.verts(pt(j,d,t,h) for t in repeat(-w,w,n))
                if not r:continue
                for l in range(i,i+n):
                    f=(l-n-1,l,l+1,l-n)
                    top.face(ma,f if h==0 else f[::-1])
        for h,r,ma in [(-.061,.1,red2),(-.17,.065,green),(-.233,.037,ochre)]:
            w=span(j,B)
            trim.line(ma,[pt(j,B,t,h*thin) for t in repeat(-w,w,round(3*w))],r*thin,10)
        for q in (.056,.209,.414,.62,.815):
            d=q*B
            if d<lo:continue
            w=span(j,d)
            timber.tube(wood,pt(j,d,-w,-.38*thin),pt(j,d,w,-.38*thin),.16*thin,12)
        w=span(j,B);n=round(2*w/(.30 if small else .254))
        for index,t in enumerate(repeat(-w+.089,w-.089,n)):
            d0=(0 if abs(t)<G else abs(t)-C) if j==0 else max(cut,abs(t))
            u=[d0]+[d for d in levels if d>d0+.0001]
            if len(u)<2: continue
            # Curved rows, with true half-round caps and transverse laps.
            m=RNG.choice(tile)
            steps=4 if small else 5
            for l,d in enumerate(u):
                i=top.verts(pt(j,d,t+.077*cos(a),.01+.082*sin(a)) for a in repeat(0,pi,steps))
                if not l:continue
                for b in range(i,i+steps):
                    top.face(m,(b-steps-1,b-steps,b+1,b),True)
            if not small:
                for d in u[2:-1:2]:
                    top.quad(tile[3],pt(j,d,t-.11,.018),pt(j,d+.022,t-.11,.01),pt(j,d+.022,t+.12,.01),pt(j,d,t+.12,.018))
            if index%2==0 or not small:
                d=max(d0,.588*B)
                if B-d>.04:
                    timber.tube(red2,pt(j,d,t,-.187*thin),pt(j,.825*B if d<.825*B else B,t,-.19*thin),.073*thin,8)
                    if d<.825*B:timber.tube(teal,pt(j,.825*B,t,-.19*thin),pt(j,B+.051,t,-.162*thin),.067*thin,8)
                    timber.tube(ochre,pt(j,B+.048,t,-.162*thin),pt(j,B+.069,t,-.162*thin),.05*thin,8)
            trim.tube(ridge,pt(j,B-.028,t,.011),pt(j,B+.058,t,.011),.086,10)
            if not small:
                trim.tube(tile[3],pt(j,B+.057,t,.011),pt(j,B+.067,t,.011),.062,10)
                trim.quad(ridge,pt(j,B+.013,t+.054,.019),pt(j,B+.013,t+.12,-.087),pt(j,B+.013,t+.157,-.087),pt(j,B+.013,t+.187,.019))
    # 山花板、博风板、排山脊。每端垂脊和戗脊在收山位置相接。
    for i in range(30):
        a=cut*(i/15-1);b=cut*((i+1)/15-1)
        x=G-.11
        trim.quad(red2,(x,a,H(cut)-.35),(x,b,H(cut)-.35),(x,b,H(b)),(x,a,H(a)))
    for ma,off,r in [(ridge,.083,.128),(teal,-.129,.10),(ochre,-.27,.039)]:
        trim.line(ma,[(G,y,H(y)+off*thin) for y in repeat(-cut,cut,40)],r*thin,10)
    for h,r,mat in [(-.07,.128,ink),(.08,.08,ridge)]:
        trim.tube(mat,(G,-cut,H(cut)+h),(G,cut,H(cut)+h),r,12)
    for y in repeat(-cut*.8,cut*.8,32):
        trim.tube(wood,(G-.1,y,H(cut)),(G-.1,y,H(y)-.1),.052,7)
    for s in (-1,1):
        for h,r in [(.101,.14),(.247,.085)]:
            trim.line(ridge,[pt(1,d,s*d,h*thin+.156*k*max(0,1-(B-d)/.66)**2) for d in repeat(cut,B,18)],r*thin,9)
        timber.tube(red2,pt(1,cut,s*cut,-.31),pt(1,B,s*B,-.27),.148*thin,8)
        for i in range(3 if small else 5):
            d=B-(.27+.329*i)*k;x,y,h=pt(1,d,s*d,.29*thin)
            trim.spin(ridge,x,y,[(h,.083*thin),(h+.154*k,.122*thin),(h+.251*k,.055*thin),(h+.289*k,.025*thin)],8)
            trim.tube(ridge,(x,y,h+.192*k),(x+.111*k,y+s*.112*k,h+.241*k),.078*k,7,.04*k)
        x,y,h=pt(1,cut,s*cut,.206*thin)
        trim.spin(ridge,x,y,[(h,.175*k),(h+.299*k,.144*k),(h+.47*k,.21*k),(h+.619*k,.109*k),(h+.72*k,.051*k)],10)
    return (top,timber,trim)

def mainroof():
    for mesh,n in zip(roof(20.04,9.816,16.986,5.805),('十檩  灰瓦卷棚歇山','承托  举架、檩与飞椽','戗脊  山花博风与瓦当')):
        o=part(mesh,n)
        clone(o,0,0,0,pi)

def shutter(w,h,light=False):
    # 每扇单造，可绕边梃转动。槅心上下各一层回纹边。
    m=Mesh()
    for s in [-1,1]:
        m.box(cinnabar,s*(w/2-.041),0,h/2,.082,.112,h)
    for z in [.071,h*.305,h*.383,h*.909,h-.064]:
        m.box(red,0,0,z,w-.104,.115,.119)
    for z,b in [(h*.16,h*.28),(h*.344,h*.058),(h*.949,h*.049)]:
        m.box(red2,0,0,z,w-.147,.065,b)
        for y in [-.046,.046]:
            for s in [-1,1]:
                m.box(ochre,0,y,z+s*(b/2-.051),w-.222,.019,.018)
                if b>.29:m.box(ochre,s*(w/2-.12),y,z,.021,.022,b-.093)
    for side in [-1,1]:
        with m.at(a=pi if side<0 else 0):
            bead(m,0,-.065,.166*h,.178*w)
            for s in [-1,1]:
                lozenge(m,ochre,s*w*.235,-.062,.344*h,.09,.043)
    l=.39*h;u=.904*h
    m.box(paper,0,.021,(l+u)/2,w-.142,.01,u-l)
    n=6 if light else 8
    for i in range(1,n):
        x=(i/n-.5)*(w-.14)
        m.box(red2,x,0,(l+u)/2,.022,.04,u-l)
    rows=9 if light else 13
    for j in range(1,rows):
        z=l+(u-l)*j/rows
        m.box(red2,0,0,z,w-.145,.038,.021)
        for i in range(1,n):
            if (j+i)%2 or (light and j%3):continue
            x=(i/n-.5)*(w-.14)
            lozenge(m,ochre,x,-.022,z,.049,.052)
            lozenge(m,red,x,-.025,z,.031,.032)
    disk(m,bronze,w*.32,-.072,h*.35,.047)
    return m

def envelope():
    hull=Mesh();frame=Mesh();leaves={}
    # 南金柱线七间，北檐只开三间。山墙连续封闭，廊道绕行。
    for s in (-1,1):
        hull.box(wall,s*16.31,.96,3.13,.436,14.08,6.26)
        hull.box(blue,s*16.31,.96,5.88,.466,14.08,.52)
        hull.box(flags[1],s*16.31,.96,.311,.5,14.08,.622)
    for y in (-6.08,8.):
        for i,(x0,x1) in enumerate(zip(BEAMS,BEAMS[1:])):
            x=(x0+x1)*.5;w=x1-x0
            if y>0 and i not in (2,3,4):
                hull.box(wall,x,y,2.41,w,.428,4.82)
                hull.box(flags[2],x,y,.31,w,.47,.62)
                continue
            with frame.at(x,y):
                frame.box(dark,0,0,.046,w,.27,.092)
                frame.box(red,0,0,3.99,w,.225,.177)
                for s in (-1,1):frame.box(red2,s*(w/2-.196),0,2.08,.104,.245,4.05)
                for j in range(4):
                    u=(j-1.5)*((w-.432)/4)
                    frame.box(ink,u,0,4.31,(w-.415)/4,.112,.495)
                    for side in [0,pi]:
                        with frame.at(u,0,0,side):bead(frame,0,-.076,4.313,.159,ochre)
                if y<0:
                    frame.box(blue,0,0,5.42,w,.184,1.815)
                    beam(frame,w,4.884)
            seg=(w-.437)/4; key=round(seg,4)
            if key not in leaves:
                leaves[key]=part(shutter(seg-.012,3.782),'朱髹槅扇  '+str(key))
                first=True
            else:first=False
            for side in [-1,1]:
                for order in (0,1):
                    opened=order==1 and (i in (2,3,4) or (i==1 and y<0))
                    a=side*(1 if y>0 else -1)*radians(85) if opened else 0.
                    u=x+side*seg*((1 if opened else .5) if order else 1.5)
                    if opened:u-=side*seg*.5*cos(a)
                    loc=(u,y-side*.5*seg*sin(a),.111,a)
                    if first:place(leaves[key],X+u,Y+loc[1],FLOOR+.111,a);first=False
                    else:clone(leaves[key],*loc)
    part(hull,'北廊封檐  抹红山墙与下碱')
    part(frame,'槛框  七间落地槅扇及横披')

def canopy():
    m=Mesh()
    m.box(ink,0,.96,6.239,32.62,14.39,.126)
    for x in BEAMS:
        m.box(teal,x,.96,5.98,.256,14.38,.405)
        m.box(ochre,x,.96,5.757,.144,14.38,.049)
    for i,(l,r) in enumerate(zip(BEAMS,BEAMS[1:])):
        for j in range(3):
            w=(r-l)/3
            x=l+(j+.5)*w
            m.box(teal,x-w*.5,.96,6.122,.092,14.21,.16)
            for k in range(9):
                y=-6.08+(k+.5)*14.08/9
                m.box([blue,sea][(j+k+i)%2],x,y,6.139,w-.101,1.468,.062)
                for s in [-1,1]:m.box(ochre,x,y+.691*s,6.093,w-.184,.036,.037)
                n=12
                for t in range(n):
                    a=tau*t/n
                    def point(b,r):return (x+r*cos(b),y+r*sin(b),6.098)
                    m.quad(lake if k%2 else ochre,point(a,.152),point(a+.177,.341),point(a,.562),point(a-.177,.341))
    for j in range(10):
        m.box(green,0,-6.08+j*14.08/9,6.118,32.71,.094,.14)
    for s in [-1,1]:
        for h in (4.644,5.498):
            m.box(blue,s*16.08,.96,h,.185,14.31,.384)
            m.box(ochre,s*15.979,.96,h-.133,.042,14.31,.042)
    part(m,'井口天花  二十一列团花')

def inscription():
    m=Mesh()
    h=4.884
    y=2.687
    m.box(agate,0,y,h,3.95,.184,1.296)
    m.box(blue,0,y-.105,h,3.772,.044,1.109)
    for s in [-1,1]:
        m.box(agate,s*1.537,y,5.774,.089,.109,.801)
        for i,w in enumerate((.057,.027)):
            m.box(au,0,y-.147,h+(.559-.059*i)*s,3.755-.129*i,.062,w)
            m.box(au,(1.855-.071*i)*s,y-.147,h,w,.062,1.10-.119*i)
        for t in [-1,1]:bead(m,s*1.679,y-.148,h+t*.344,.125,au)
    part(m,'明间内额  漆地金边')
    ff=os.environ.get("YMY_FONT")
    if not ff:return
    cu=bpy.data.curves.new('御题内额','FONT');cu.font=bpy.data.fonts.load(ff,check_existing=True)
    cu.body='明光大正';cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.786
    cu.space_character=1.04;cu.extrude=.011;cu.bevel_depth=.0016;cu.bevel_resolution=1;cu.resolution_u=5
    ob=bpy.data.objects.new('匾字坯',cu);group(COL).objects.link(ob)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.append(gold)
    me.name='正大光明  代用楷书'
    label=bpy.data.objects.new(me.name,me);group(COL).objects.link(label)
    label.location=(X,Y+y-.144,FLOOR+h);label.rotation_euler=(pi/2,0,0)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cu)

def inlay(m,mat,x,y,z,w,h,lean=0):
    # 略鼓的羽眼或珠花，沿纵轴偏心。羽端窄，腹部宽。
    n=14
    i=m.verts([(x,y-.013,z)]+[(x+w*cos(a)*(1-.16*sin(a))+lean*h*sin(a),y,z+h*sin(a)) for a in (j*tau/n for j in range(n))])
    for j in range(n):m.face(mat,(i,i+j+1,i+(j+1)%n+1),True)

def feather(m,x,z,p,h,lean):
    # 一枝孔雀翎的中轴为二次曲线，侧枝由两段折向羽端。
    def stem(t):return (x+lean*t*t*h,z+h*t)
    for i in range(4):
        a,b=stem(i/4),stem((i+1)/4)
        m.tube(ochre,(a[0],p,a[1]),(b[0],p,b[1]),.006,5,.004)
    for i in range(15):
        t=i/15*.855+.082
        w=(.078+.022*sin(t*pi))*min(1.,t*3.4)
        for s in [-1,1]:
            v=min(1.21,t+.184+.01*cos(3*i))
            a,b=stem(t),stem(v)
            w1=w*s
            col=[teal,turquoise,jasper,plume,teal][(i+s)%5]
            m.quad(col,(a[0],p-.002,a[1]),(a[0]+.47*w1,p-.006,a[1]+h*.061),(b[0]+w1,p-.003,b[1]),(a[0],p-.002,a[1]+.024))
    a,b=stem(1)
    for j,(w,k,dy,mat) in enumerate([(.088,.137,0,turquoise),(.073,.114,-.003,cu),(.065,.093,-.006,au),(.053,.077,-.013,plume),(.033,.057,-.025,midnight)]):
        inlay(m,mat,a,p-.013-j*.008,b+dy,w,k,lean)
    disk(m,coral,a,p-.061,b-.018,.013,8,.011)

def cloud(m,x,y,z,scale,col=au):
    # 以双勾如意云头做团花转折。两侧曲线在收尾处扣合。
    for side in (-1,1):
        pts=[(x+side*u*scale,y,z+v*scale) for u,v in [(0,-.85),(.4,-.451),(.86,-.245),(.967,.046),(.86,.312),(.569,.377),(.423,.67),(.18,.79),(0,.861)]]
        m.line(col,pts,.067*scale,6)
        m.line(col,[(x+side*(.52+.296*cos(a))*scale,y,z+(.012+.25*sin(a))*scale) for a in repeat(pi*.43,pi*1.68,7)],.057*scale,6)
    disk(m,coral,x,y-.009,z+.16*scale,.19*scale,10,.02)

def carving(m,x,y,z,r):
    for d,t,col in [(r,.009,au),(.874*r,.008,cu)]:
        m.line(col,[(x+d*cos(a),y,z+d*sin(a)) for a in repeat(0,tau,30)],t,6)
    for j in range(12):
        a=j*pi/6
        m.tube(au,(x+.87*r*cos(a),y,z+.87*r*sin(a)),(x+r*cos(a),y,z+r*sin(a)),.011,6)
    for j in range(6):
        a=j*pi/3;u=x+.629*r*cos(a);v=z+.629*r*sin(a)
        m.line(au,[(u+r*(.297-.016*i)*cos(a+t),y-.021,v+r*(.297-.016*i)*sin(a+t)) for i,t in enumerate(repeat(.75*pi,2.71*pi,12))],.009,6)
    cloud(m,x,y-.034,z,r*.461)

def furniture():
    m=Mesh();seat=Mesh();orn=Mesh()
    # 周边陈设有意避开北门至两侧廊道的通行线。
    for j in range(3):
        m.box(agate,0,1.979,.079+j*.148,6.62-j*.184,4.51-.208*j,.159)
        m.box(ochre,0,1.979,.124+j*.148,6.64-j*.184,4.532-.208*j,.016)
        m.box(red2,0,-.599+.28*j,.078+j*.148,2.481-.097*j,.698,.154)
    m.box(lin,0,2.016,.465,3.832,3.288,.021)
    for s in [-1,1]:
        m.box(agate,2.996*s,2.05,.784,.082,3.768,.096)
        m.box(lin,2.996*s,2.05,.788,.087,3.768,.014)
        m.box(red2,2.996*s,2.05,.548,.076,3.768,.058)
        for k in range(6):
            with m.at(2.996*s,.506+k*.611,.666,pi/2):
                for t in [-1,1]:
                    m.box(red2,.153*t,0,0,.031,.054,.205)
                    lozenge(m,au,t*.153,-.029,0,.064,.066)
                cloud(m,0,0,0,.112,agate)
        for j in range(7):
            y=.201+j*.611
            m.spin(agate,s*2.996,y,[(.44,.069),(.894,.07),(.976,.053)],8)
            m.spin(au,s*2.996,y,[(.927,.054),(.964,.075),(1.01,.021)],8)
    # 五扇折屏，两侧斜扇内收。用蓝、绿、金三色羽眼做翎饰。
    for i in range(-2,3):
        w=1.075 if i else 1.128
        h=3.374-.137*abs(i)
        x=1.041*i;y=3.523-.174*i*i
        if i:x+=.044*(i/abs(i))
        with orn.at(x,y,.456,-.274*i):
            orn.box(agate,0,0,h/2,w+.111,.145,h)
            for s in [-1,1]:
                orn.spin(agate,s*w/2,0,[(0,.089),(h+.055,.088),(h+.116,.05)],10)
                orn.spin(au,s*w/2,0,[(h+.105,.062),(h+.154,.067),(h+.276,.008)],10)
            for side in (0,pi):
                with orn.at(a=side):
                    orn.box(blue,0,-.085,h*.553,w-.111,.033,h*.777)
                    for s in [-1,1]:
                        orn.box(au,w*.426*s,-.114,h*.552,.028,.031,h*.77)
                        orn.box(au,0,-.113,h*(.555+.382*s),w-.111,.032,.027)
                    for z1 in [.275,h-.09]:
                        for f in [-.282,0,.282]:cloud(orn,f,-.106,z1,.109 if f else .149)
                    for s in [-1,1]:
                        orn.box(ochre,w*.394*s,-.112,h*.552,.012,.022,h*.71)
                        orn.box(ochre,0,-.111,h*(.555+.354*s),w-.207,.022,.014)
                        for t in (-1,1):
                            bead(orn,.333*s,-.126,h*(.555+.326*t),.071)
                    for row in range(3):
                        count=4 if row==1 else 5
                        for j in range(count):
                            a=(j-(count-1)/2)
                            f=a*.168
                            z1=(.237+.17*row)*h
                            h1=h*(.213+.063*cos(a*1.21)+.012*sin(i*.8+j))
                            span=f*(.69 if row==1 else .81)
                            feather(orn,f-span,z1,-.141+row*.004,h1,span/h1)
                    for s in [-1,1]:
                        for j in range(3):
                            orn.line(lake,[(s*(.025+.267*t),-.163,.695+.069*j+.346*t-.103*j*t+.068*sin(pi*t)) for t in repeat(0,1,7)],.009,5)
    with seat.at(0,1.894,.472):
        for s in [-1,1]:
            for t in [-1,1]:
                x=s*.819;y=t*.366
                seat.line(agate,[(x,y,.036),(x-.094*s,y,.143),(x+.049*s,y,.336),(x,y,.475)],.074,10)
                seat.spin(au,x,y,[(0,.098),(.061,.093),(.09,.065)],12)
            seat.box(agate,s*.858,0,.737,.154,.891,.385)
            seat.box(au,s*.859,0,.92,.155,.919,.029)
            seat.box(agate,s*.858,0,.984,.177,.962,.086)
            seat.spin(au,s*.859,-.395,[(1.025,.079),(1.112,.073),(1.187,.019)],10)
        for w,d,z,h,mat in [(1.96,1.054,.049,.074,agate),(1.791,.845,.389,.101,agate),(1.834,.918,.455,.039,au),(1.937,1.003,.511,.099,agate),(1.654,.842,.591,.069,lin)]:
            seat.box(mat,0,0,z,w,d,h)
        for i in (-1,0,1):
            z1=1.438-.159*abs(i)
            seat.box(agate,.59*i,.438,(z1+.497)/2,.617,.112,z1-.497)
            seat.box(au,.59*i,.438,z1,.624,.138,.026)
            for side in (-1,1):
                seat.box(ochre,.59*i+side*.257,.369,(.592+z1)/2,.015,.034,z1-.634)
                cloud(seat,.59*i+.2*side,.353,z1-.107,.054)
            carving(seat,.59*i,.365,.927+.073*(1-abs(i)),.224)
            contour=[(.59*i+.299*t,.423,z1+.049+.117*(1-abs(t))+.022*cos(3*pi*t)) for t in repeat(-1,1,16)]
            seat.line(agate,contour,.062,10)
            seat.line(au,[(u,v-.061,w) for u,v,w in contour],.009,7)
            cloud(seat,.59*i,.359,z1+.053,.074)
        for j in range(11):disk(seat,au,(j-5)*.148,-.507,.495,.018,8)
    part(m,'三层地平  牙条、踏步与红漆栏杆',b=.005)
    part(seat,'紫檀宝座  托泥曲腿与绣垫',b=.006)
    part(orn,'翠羽折屏  蓝绿雀翎与鎏金纹边')
    t=Mesh()
    for s in [-1,1]:
        for k in [-1,1]:
            t.box(agate,s*.965,k*.311,.392,.067,.066,.786)
            t.box(au,s*.965,k*.311,.046,.073,.071,.061)
        t.box(red2,0,s*.309,.697,1.944,.056,.157)
        t.box(au,0,s*.344,.642,1.944,.029,.021)
    t.box(agate,0,0,.831,2.176,.797,.11)
    for x,mat in [(-.67,porcelain),(.67,jasper)]:
        t.spin(mat,x,0,[(.89,.13),(.934,.108),(1.046,.166),(1.216,.187),(1.329,.149),(1.432,.064),(1.64,.056),(1.71,.092),(1.715,.068),(1.63,.044)],20)
        for z,r in [(.903,.133),(1.324,.154),(1.65,.066)]:t.spin(au,x,0,[(z,r),(z+.016,r)],20)
    t.spin(jasper,0,-.07,[(.888,.075),(.921,.067),(1.029,.192),(1.072,.196),(1.076,.185),(.987,.112),(.931,.031)],24)
    o=part(t,'周壁案  玉碗、瓷瓶',-15.46,-3.34,0,pi/2,b=.003)
    for s in [-1,1]:
        for y in (-3.34,.67,4.431):
            if s==-1 and y<0:continue
            clone(o,s*15.46,y,0,-s*pi/2)
        for x in [9.65,13.99]:clone(o,s*x,7.23)

def flanking():
    # 图2-5显示月台东西各一座穿堂配殿，主轴与大殿正交。
    stone=Mesh();m=Mesh();w=Mesh()
    q=(-8.16,-4.96,-1.76,1.76,4.96,8.16)
    # 台身止于压顶石下，原底面标高保持不变。
    stone.box(stones[3],0,0,-.39025,17.32,5.41,.5125)
    stone.box(limestone,0,0,-.067,17.514,5.56,.134)
    for s in [-1,1]:
        for j in range(4):
            h=.16*(4-j)
            stone.box(limestone,0,s*(2.907+j*.32),h/2-.651,3.392,.323,h+.018)
        for i,x in enumerate(q):
            m.spin(limestone,x,2.24*s,[(0,.248),(.103,.251),(.178,.186)],16)
            m.spin(red,x,2.24*s,[(.174,.157),(4.807,.149)],18)
            m.box(red2,x,0,4.73,.206,5.49,.251)
        for j,(l,r) in enumerate(zip(q,q[1:])):
            with m.at((l+r)/2,2.24*s,0,pi if s==1 else 0):beam(m,r-l,4.505,.273,.439)
        m.box(ink,0,s*2.24,4.797,16.78,.41,.135)
        w.box(wall,s*8.16,0,2.437,.277,2.04,4.874)
        for i,(l,r) in enumerate(zip(q,q[1:])):
            x=(l+r)/2
            with w.at(x,s*.96,0,pi if s==1 else 0):
                w.box(red2,0,0,4.012,r-l,.235,.178)
                w.box(ink,0,0,4.457,r-l,.185,.751)
                for side in [-1,1]:
                    w.box(red,side*((r-l)/2-.073),0,2.077,.118,.207,4.154)
                if i==2:continue
                w.box(wall,0,0,.524,r-l,.168,1.04)
                w.box(paper,0,0,2.461,r-l,.023,2.868)
                for j in range(1,16):
                    w.box(red2,(r-l)*(j/16-.5),0,2.473,.063 if j%4==0 else .029,.095,2.88)
                for j in range(14):
                    w.box(red,0,0,1.044+j*.216,r-l,.093,.048 if j else .104)
    m.box(red2,0,0,4.928,16.54,4.71,.115)
    for mesh,name in [(stone,'配殿  南北墀头与前后阶'),(m,'配殿  五间灰瓦穿堂梁柱'),(w,'配殿  前后廊槛窗')]:
        o=part(mesh,name,30.,-21.6,-.64,-pi/2)
        clone(o,-30.,-21.6,-.64,pi/2)
    for mesh,name in zip(roof(9.32,3.26,8.16,4.877,True),('瓦作','檩椽','博风')):
        o=part(mesh,'配殿  '+name,30.,-21.6,-.64,-pi/2)
        for s in (-1,1):
            for a in (-pi/2,pi/2):
                if s==1 and a<0:continue
                clone(o,30*s,-21.6,-.64,a)

def build():
    RNG.seed(1859)
    base();burner();frame();mainroof();envelope();canopy();inscription();furniture();flanking()
    col=group(COL)
    col['年代']='旧图及道咸改建后的门窗。详见 research/正大光明.md'
    col['原点']=(X,Y,FLOOR)
    return col
