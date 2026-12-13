# SPDX-License-Identifier: GPL-3.0-or-later
"""绮春园宫门至中和堂。局部米制，图证与推演参见 research/绮春园新景.md。"""
from craft import *
from glob import glob
from math import tau
from random import Random
from os import environ, path
import gate as g
import jiuzhou as j
import zhengda as z
from penglai import _lamp
from flora import groves

COL='26  绮春园  新宫门与迎晖殿'
GARDEN='26  寿山  石山与庭树'
X,Y,A=1595.5,-880.,radians(7.7)
COSA,SINA=cos(A),sin(A)
G=1.50
R=Random(1809)
U=R.uniform
H=2.30
E=2.14
WALK=[(0,-55),(0,0),(0,24),(0,37),(0,46),(0,53),(0,60),(0,64),
      (-4,64),(-4,71.12),(0,71.12),(0,81),(0,92)]
ochrewall=material('绮春  围墙黄心','C7A361',.79,0,6.4,.0024,.34)
wall=material('绮春  粉墙','E0D0AE',.84,0,7,.0018,.22)
paperblue=material('绮春  月白缎','ACCAC5',.53,0,33,.00028,.27)
inkblue=material('绮春  宝蓝色缎','193B5B',.466,0,37,.00019,.37)
wax=material('绮春  脱胎朱漆','8C251D',.32,0,26,.00026,.23,timber,.18)
auburn=material('绮春  绛色漆木','5B2318',.32,0,19,.00025,.32,timber,.19)

def world(x,y,z):
    return X+x*COSA-y*SINA,Y+x*SINA+y*COSA,z

def local(x,y):
    return (x-X)*COSA+(y-Y)*SINA,(y-Y)*COSA-(x-X)*SINA

def put(m,title,x=0,y=0,z0=G,a=0,b=0):
    return place(m.finish(COL,'绮春  '+title,b),*world(x,y,z0),A+a)

def link(ob,x,y,z0=G,a=0):
    return place(ob,*world(x,y,z0),A+a,True)

def curve(x):
    t=min(1.,max(0.,(abs(x)-6.)/20.))
    return 24.+5.35*(3.-2*t)*t*t

def grade():
    """Keep the one continuous original terrain. Cut channels through the obscured labels."""
    ground=bpy.data.objects.get('三园  地形与河床')
    if ground:
        from atlas.localmesh import refine
        # The base terrain can span 17 m in one face. The arch is less than 5 m across.
        refine(ground.data,lambda u,w: (abs((u-X)*COSA+(w-Y)*SINA)<102)&(abs((w-Y)*COSA-(u-X)*SINA-26.)<15.),1.12)
        for v in ground.data.vertices:
            u,w,h=v.co
            if abs(u-X)>122 or abs(w-Y)>151: continue
            x,y=local(u,w)
            d=abs(x)
            width=46 if y<1 else 34.8
            t=min(1.,(width+8-d)/8,(y+99)/8,(110-y)/9)
            if t>0:h+=(G-.04-h)*t*t*(3-2*t)
            # Pass below both courtyard walls to the pre-existing water, west and east.
            d2=abs(y-curve(x))
            ext=93. if x<0 else 79.
            t=min(1.,(ext-d)/12,(8.2-d2)/3.0)
            if t>0:h+=min(0,-.87-h)*t*t*(3-2*t)
            v.co.z=h
        ground.data.update()
        # Test a strip under the arch and both approaches, including between mesh vertices.
        for i in range(-80,81):
            for offset in [-1.94,0.,1.94]:
                p=world(i*.5,curve(i*.5)+offset,15)
                hit,where,*_=ground.ray_cast(p,(0,0,-1))
                assert hit and where.z<-.19, (p,where)
        print('Moon channel: 483 bed probes passed',flush=True)
    woods=bpy.data.collections.get('14  绮春园  远中景林地')
    if woods:
        count=0
        for ob in list(woods.objects):
            x,y=local(*ob.location[:2])
            if ((-99<y<115 and abs(x)<(54 if y<0 else 46)) or
                (-92<x<73 and abs(y-curve(x))<8.3)):
                count+=int(ob.data.get('stem_count',0))
                woods.objects.unlink(ob)
        wood=bpy.data.collections.get('14  三园  林木')
        if wood and 'stems' in wood:wood['stems']=max(0,wood['stems']-count)

def paving(m,x,y,w,d,h,stone=None,step=.67):
    """Jointed stone skin on a continuous bed within seven millimetres of the surface."""
    stone=flags if stone is None else stone
    m.box(mortar,x,y,h-.056,w,d,.097)
    nx=max(1,round(w/step));ny=max(1,round(d/step))
    dx=w/nx;dy=d/ny
    for k in range(nx):
        l=x-w/2+k*dx+.002; r=l+dx-.004
        for i in range(ny):
            a=y-d/2+i*dy+.002;b=a+dy-.004
            m.quad(R.choice(stone),(l,a,h),(r,a,h),(r,b,h),(l,b,h))

def plinth(m,w,south,north,h,steps,span,back=True,front=True):
    mid=(north+south)/2; d=north-south
    m.box(j.brick,0,mid,h/2-.054,2*w-.08,d-.08,h+.038)
    for k in [-1,1]:
        for i in range(3):
            step=(h-.021)/3
            for length,move,a in [(2*w, (0,mid+k*d/2),0),(d,(k*w,mid),pi/2)]:
                n=round(length/1.311)+i%2
                with m.at(*move,0,a):
                    for col in range(n):
                        m.box(limestone if i==2 else R.choice(stones),length*((col+.5)/n-.5),0,
                              (i+.5)*step,length/n-.006,.16 if i==2 else .119,step-.004)
        m.box(limestone,0,mid+k*d/2,h-.024,2*w+.24,.232,.042)
        m.box(limestone,k*w,mid,h-.023,.23,d-.238,.043)
        if (k>0 and not back) or (k<0 and not front):continue
        y=south if k==-1 else north
        wid=span if k==-1 else min(5.04,span) if h>.75 else span
        run=.445
        for i in range(steps):
            level=h*(steps-i)/steps
            v=y+k*(.08+run*(i+.5))
            m.box(mortar,0,v-k*.019,level/2-.012,wid-.025,run+.052,level-.004)
            m.box(g.paving[i%4],0,v,level/2,1.706,run-.003,level)
            for sign in (-1,1):
                part=(wid-1.714)*.5
                m.box(g.paving[(i+sign)%4],sign*(.857+part*.5),v,level/2,part-.002,run-.003,level)
                m.box(limestone,sign*(wid/2+.127),v,level/2+.021,.25,run-.003,level+.042)
    paving(m,0,mid,2*w-.216,d-.222,h,step=.603)

def channel():
    m=Mesh()
    for i in range(-44,44):
        a,b=curve(i),curve(i+1)
        for s in (-1,1):
            left,right=a+s*2.44,b+s*2.44
            ys=-.35 if s<0 else 36.99
            m.quad(g.grit,(i,left,-.024),(i+1,right,-.024),(i+1,ys,-.024),(i,ys,-.024)) if s>0 else m.quad(g.grit,(i,ys,-.024),(i+1,ys,-.024),(i+1,right,-.024),(i,left,-.024))
            with m.at(i+.5,(left+right)/2,0,atan2(b-a,1)):
                width=hypot(1,b-a)
                for k in range(6):
                    m.box(stones[(i+k)%5],0,0,-.322-.383*k,width+.017,.461,.38)
                m.box(limestone,0,0,-.079,width+.012,.54,.141)
                if abs(i+.5)>3.2:
                    m.box(stones[i%5],0,0,.102,width+.009,.32,.21)
                    m.box(limestone,0,0,.245,width+.005,.377,.083)
    # One broad stone deck as on 086-4, 097-2 and 100-3. Each voussoir is visible underneath.
    for i in range(15):
        def ring(t,f):return (24+2.246*cos(t),-.461-.994*(1-sin(t))+.24*f)
        a=pi*i/15;b=a+pi/15
        p=[ring(a,0),ring(a,1),ring(b,1),ring(b,0)]
        j0=m.verts([(x,y,h) for x in (-3.083,3.083) for y,h in p])
        for t in range(4):
            u=(t+1)%4;m.face(stones[(i+t)%5],(j0+t,j0+u,j0+u+4,j0+t+4))
        for side in (0,4):
            ids=[j0+side+p for p in range(4)]
            m.face(stones[i%5],ids if side else ids[::-1])
            x=-3.078 if not side else 3.078
            (u,h),(v,k)=p[1:3]
            pts=[(x,u,h),(x,v,k),(x,v,-.127),(x,u,-.127)]
            m.quad(stones[(i+3)%5],*(pts if not side else pts[::-1]))
    m.box(stones[1],0,24,-.145,6.24,5.55,.25)
    paving(m,0,24,5.934,5.55,.003,g.paving,.861)
    for s in (-1,1):
        x=s*2.947
        for a in range(5):
            y=21.104+1.448*a
            m.box(limestone,x,y,.404,.266,.266,.853)
            m.spin(limestone,x,y,[(.796,.181),(.839,.179),(.902,.115),(.944,.146),(1.027,.136),(1.104,.069),(1.136,.012)],12)
            if a==4:continue
            for height,w,d in ((.117,.196,.203),(.496,.113,.088),(.733,.15,.111)):
                m.box(limestone,x,y+.724,height,w,1.344,d)
            for k in range(5):
                m.spin(stones[1],x,y+.246+.24*k,[(.199,.071),(.235,.078),(.34,.047),(.411,.082),(.522,.069),(.628,.037),(.69,.065)],8)
    put(m,'弯河驳岸与单座御桥')
    m=Mesh()
    m.box(g.grit,0,-45.57,-.099,87,90.33,.15)
    m.box(g.grit,0,69.12,-.101,63.7,64.24,.15)
    for lo,hi in ((-86.,-7.3),(7.15,21.2),(26.8,30.5),(43.5,48.78),(75.25,84.2),(99.8,103.)):
        paving(m,0,(lo+hi)/2,2.472,hi-lo,0,g.paving,1.037)
        for s in (-1,1):
            m.box(stones[3],s*1.35,(lo+hi)*.5,-.069,.211,hi-lo,.132)
    for a,b,w in [(-15.,-7.29,15.),(7.29,15.,10.),(44.08,48.31,19.)]:
        for s in (-1,1):paving(m,s*(w+1.47)*.5,(a+b)*.5,w-1.47,b-a,-.009,flags,.826)
    for s in (-1,1):
        for y in (-33,53):
            paving(m,s*10.5,y,18,2.295,-.014,flags,.645)
    paving(m,0,-57,84.,4.625,-.019,g.paving,.889)
    for s in (-1,1):
        for x in (7.182,12.2,16.281):
            for i in range(12):
                y=-15.89+.78*i
                m.box(ridge,x*s,y,-.079,.122,.772,.147)
        for x in (17.731,):
            for y,d in ((-4.12,8.3),(4.254,8.45)):
                paving(m,x*s,y,1.81,d,-.008,flags,.601)

    put(m,'甬路与石砌庭院')

def inscription(text,x,y,z0,w=3.16,h=1.12):
    m=Mesh()
    g.plaque(m,0,0,0,w,h)
    for s in (-1,1):m.box(auburn,s*w*.32,0,h*.5,.085,.085,.289)
    put(m,text+'  额框',x,y,z0)
    fonts=[environ.get('YMY_FONT','')]+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')+glob('/System/Library/Fonts/Supplemental/Songti.ttc')
    f=next((i for i in fonts if path.isfile(i)),None)
    if not f:raise ValueError('绮春园额字需要楷体或宋体。请设置 YMY_FONT。')
    cu=bpy.data.curves.new('匾字','FONT');cu.font=bpy.data.fonts.load(f,check_existing=True)
    cu.body=text[::-1];cu.size=min(.652,(w-.55)/len(text));cu.align_x=cu.align_y='CENTER'
    cu.extrude=.011;cu.resolution_u=4;cu.space_character=1.087
    temp=bpy.data.objects.new('题字坯',cu);group(COL).objects.link(temp)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name='绮春  '+text+'额字';me.materials.append(z.au)
    ob=bpy.data.objects.new(me.name,me);group(COL).objects.link(ob)
    ob.location=world(x,y-.156,z0);ob.rotation_euler=(pi/2,0,A)
    bpy.data.objects.remove(temp,do_unlink=True);bpy.data.curves.remove(cu)

def beamset(m,axes,d,h,high=True):
    for s in (-1,1):
        with m.at(a=0 if s<0 else pi):
            for l,r in zip(axes,axes[1:]):
                g.painted(m,(l+r)/2,-d,h-.29,r-l,high)
                if high:g.bracket(m,(l+r)/2,-d,h+.061,.958)
            for x in axes:
                g.post(m,x,-d,h,.213 if high else .162,g.cinnabar)
                g.bracket(m,x,-d,h+.054,.98 if high else .74)
            m.box(j.sky,0,-d-.357,h+.60,axes[-1]*2+1.36,.299,.22)
            m.box(ochre,0,-d-.507,h+.58,axes[-1]*2+1.34,.022,.032)
    for x in axes:
        m.box(ink,x,0,h+.06,.324,d*2+.36,.381)
        m.box(auburn,x,0,h+.758,.268,d*1.54,.334)
        for s in (-1,1):
            m.tube(j.warm,(x,s*d*.951,h+.11),(x,s*d*.529,h+.811),.103,8)
            m.box(j.warm,x,d*s*.58,h+.45,.233,.217,.725)
            m.box(ochre,x,d*s*.58,h+.261,.269,.247,.056)

def stud(m,x,y,z0,r):
    m.tube(bronze,(x,y,z0),(x,y-.018,z0),r,9)
    m.tube(g.warm,(x,y-.018,z0),(x,y-.039,z0),r*.812,9,.49*r)

def leaf(m,w,h):
    m.box(wax,w/2,0,h/2,w,.137,h)
    for i in range(7):
        m.box(g.cinnabar,w*(i+.5)/7,-.073,h*.5,w/7-.004,.018,h-.008)
        for k in range(9):stud(m,w*(i+.5)/7,-.076,h*(k+.6)/9.18,.043)
    for k in range(5):m.box(auburn,w/2,.084,h*(k+.59)/5.16,w,.083,.138)
    for z0 in (.15,h-.18):
        m.box(bronze,w*.122,0,z0,w*.24,.186,.115)
    x=w*.78
    m.tube(bronze,(x,-.074,1.364),(x,-.119,1.364),.152,18,.118)
    g.rosette(m,x,-.124,1.364,.107)
    m.line(g.patina,[(x+.093*cos(i*tau/18),-.174,1.281+.099*sin(i*tau/18)) for i in range(19)],.017,7)

def ridge_detail(m,w,d,zbase,rise,head):
    # Follow the four curved hips of gate.roof, separated from the end cap and its raised crest.
    def p(t):
        x=head+(w-head)*max(0.,2*t-1);v=t*d
        bend=max(0.,(x-w*.64)/(w*.36))**2*t**2.4
        curve=1.042*(sqrt(t*t+.013)-sqrt(.013))+.28*t-.21*t*t
        return x,v,zbase+rise*(1-curve)+bend*.68
    for s in (-1,1):
        for k in (-1,1):
            for i in range(9):
                x,y,h=p(.55+i*.052)
                m.spin(tile[(i+1)%5],s*x,k*y,[(h+.143,.115),(h+.233,.123),(h+.266,.078)],10)
            x,y,h=p(.991)
            # A turned clay scroll at the end, with an open spiral and moulded centre.
            with m.at(x*s,k*y,h+.205,atan2(k*d,s*2*(w-head))):
                m.line(ridge,[(.024+.11*t,0,.024+.033*t+.021*t*t) for t in (0.,.45,.9,1.35,1.8)],.051,8)
                pts=[]
                for j0 in range(18):
                    a=j0*tau/15
                    r=.16-.0066*j0
                    pts.append((.184+r*sin(a),0,.264-r*cos(a)))
                m.line(tile[1],pts,.033,7)
                m.tube(ridge,(.184,-.062,.262),(.184,.062,.262),.047,10)
            x,y,h=p(0)
            m.tube(tile[0],(s*(x-.116),0,h+.106),(s*(x+.115),0,h+.106),.161,12)
            m.tube(ridge,(s*(x+.115),0,h+.106),(s*(x+.145),0,h+.106),.086,9)
        # Separate drip tongues below the circular caps.
        n=round(w*2/.235)
        for i in range(n):
            x=w*((i+.74)*2/n-1)
            bend=max(0.,(abs(x)-w*.64)/(w*.36))**2
            h=zbase+rise*(1-(1.042*(sqrt(1.013)-sqrt(.013))+.07))+.68*bend
            y=s*(d+.017)
            m.quad(tile[i%5],(x-.093,y,h+.006),(x+.093,y,h+.006),(x+.064,y,h-.065),(x,y,h-.101))
            m.quad(tile[i%5],(x-.093,y,h+.006),(x,y,h-.101),(x-.059,y,h-.082),(x-.074,y,h-.05))


def palace_gate(second):
    title='二宫门' if second else '新宫门'
    y=37. if second else 0.
    axes=(-9.34,-5.82,-2.18,2.18,5.82,9.34) if second else (-6.56,-2.31,2.31,6.56)
    w=axes[-1]; d=3.08 if second else 3.74
    h=4.058 if second else 4.383
    u=4.33 if second else 5.153
    m=Mesh();plinth(m,w+1.031,-u,u,E-G,4,10.93 if second else 11.092)
    # Exposed stepped kerbs under the eaves and a sloping side capping to the stairs.
    for k in (-1,1):
        for t in (-1,1):
            x=t*(5.465 if second else 5.546)
            m.box(stones[0],x+t*.253,k*(u+1.006),.149,.287,1.924,.299)
            m.tube(limestone,(x+t*.261,k*(u+.109),.665),(x+t*.261,k*(u+1.873),.15),.126,8)
            m.spin(stones[1],x+t*.261,k*(u+1.859),[(0.,.208),(.151,.18),(.216,.136),(.241,.069)],12)
            m.spin(limestone,x+t*.261,k*(u+.12),[(.595,.171),(.692,.147),(.74,.174),(.818,.085)],12)
            start=5.92;end=w+1.071
            for ht,dy in ((.081,.141),(.469,.116),(.56,.144)):
                m.box(stones[1],t*(start+end)/2,k*(u+.048),ht,end-start,dy,.042)
    put(m,title+'  石台与四层踏跺',0,y,b=.0034)
    m=Mesh();beamset(m,axes,d,h)
    for x in axes:
        g.post(m,x,0,h+.365,.222,g.cinnabar)
        m.box(teal,x,0,h+.918,.252,.322,.922)
        m.box(auburn,x,0,h+1.341,.23,d,.345)
    for s in (-1,1):
        m.box(g.plaster,w*s,0,(h-.33)*.5,.48,d*1.81,h-.33)
        m.box(j.brick,w*s,0,.256,.575,d*1.84,.519)
        with m.at(w*s,0,0,s*pi/2):
            for t in (-1,1):g.painted(m,t*d*.5,0,h-.29,d)
            m.box(j.sky,0,-.279,h+.28,d*2,.371,.642)
        _lamp(m,s*(axes[-2] if second else 4.53),-d-.064,h-.501)
    for l,r in zip(axes,axes[1:]):
        width=r-l
        x=(l+r)/2
        g.painted(m,x,0,h-.311,width)
        if second and abs(x)>6:
            m.box(g.plaster,x,0,(h-.49)/2,width,.459,h-.49)
            m.box(stones[0],x,0,.381,width,.492,.762)
            continue
        m.box(auburn,x,0,h-.722,width,.291,.293)
        m.box(g.cinnabar,x,0,.027,width,.239,.054)
        for side in [-1,1]:
            p=x+side*(width/2-.369)
            m.box(auburn,p,0,(h-.76)/2,.139,.273,h-.76)
            with m.at(p-side*.078,.033,.055,pi/2+side*.036):leaf(m,(width-.899)/2,h-.959)
    put(m,title+'  金钉门扇与木构',0,y,E)
    m=Mesh();g.roof(m,w+1.704,d+1.58,h+.706,2.796 if second else 3.003,w+.384)
    ridge_detail(m,w+1.704,d+1.58,h+.706,2.796 if second else 3.003,w+.384)
    put(m,title+'  卷棚歇山',0,y,E)
    if not second:inscription('綺春園',0,y-d-.481,E+h-.663,3.14)

def screens():
    m=Mesh()
    for y,w,door in ((0,6.64,17.7),(37,9.37,21.6)):
        for s in (-1,1):
            for lo,hi in ((w,door-1.421),(door+1.421,31.12)):
                c=s*(lo+hi)/2
                g.wall(m,c,y,hi-lo,0,3.355)
                for k in (-1,1):
                    m.box(ochrewall,c,y+k*.323,1.855,hi-lo-.42,.034,2.315)
                    for t in (-1,1):
                        m.box(g.lime,c,y+k*.346,1.855+1.163*t,hi-lo-.414,.036,.076)
                        m.box(g.lime,c+t*((hi-lo)/2-.236),y+k*.345,1.855,.071,.036,2.302)
            with m.at(s*door,y):
                m.box(g.plaster,0,0,3.07,3.95,.772,.806)
                m.box(ink,0,-.338,2.725,3.477,.27,.276)
                for k in (-1,1):
                    m.box(g.plaster,1.479*k,0,1.397,.62,.747,2.799)
                    m.box(auburn,1.185*k,0,1.316,.138,.43,2.632)
                    m.box(wax,1.074*k,.487,1.287,.116,1.044,2.573)
                    for v in range(6):m.box(bronze,1.076*k,.487,.25+v*.414,.147,1.042,.049)
                g.roof(m,2.184,1.485,3.305,.794,1.793,False)
    for s in (-1,1):
        for lo,hi in ((0.,26.73),(31.988,68.63),(68.64,92.)):
            g.wall(m,31.035*s,(hi+lo)/2,hi-lo,pi/2,2.867)
        # Span the channel without stopping the water at the side wall.
        with m.at(31.035*s,29.35,0,pi/2):
            m.box(stones[4],0,0,.12,5.48,.785,.416)
            m.box(g.plaster,0,0,1.59,5.39,.623,2.582)
            m.box(tile[2],0,0,2.996,5.48,.97,.254)
        g.wall(m,s*39.04,-1.217,16.33,-s*.155,3.25)
        g.wall(m,s*22.13,92.,17.84,0,2.854)
    g.wall(m,0,-86.92,34.41,0,4.55)
    for s in (-1,1):
        m.box(ochrewall,0,-86.92+s*.318,2.44,33.52,.048,3.373)
        for k in (-1,1):
            m.box(g.lime,0,-86.92+s*.352,2.44+k*1.709,33.61,.074,.107)
            m.box(g.lime,16.801*k,-86.92+s*.354,2.44,.113,.071,3.405)
    put(m,'影壁、宫墙、左右门与内角门')


def panel(m,w,h,screen=False):
    """Stacked rail, waist board, criss-cross sash and paper backing."""
    rail=g.cinnabar if screen else auburn
    a=.846 if not screen else .221
    m.box(j.brick if not screen else wax,0,0,a/2,w,.27 if not screen else .125,a)
    m.box(limestone if not screen else j.tan,0,0,a,w,.295 if not screen else .136,.112)
    k=.909 if screen else a+.089
    if screen:
        m.box(auburn,0,0,.586,w,.101,.723)
        j.frame(m,0,-.058,.56,w-.133,.574,ochre,.019)
        z.bead(m,0,-.079,.56,.193,ochre)
    m.box(paper,0,.023,(k+h)/2,w-.055,.008,h-k-.025)
    for s in (-1,1):
        m.box(rail,s*(w/2-.036),0,h/2,.072,.143,h)
    for y in (k,k+.469,h-.402,h):
        m.box(rail,0,0,y,w,.113,.071)
    n=round(w/.212)
    for i in range(1,n):
        m.box(rail,(i/n-.5)*w,0,(k+h)/2,.021,.046,h-k)
    for i in range(7):
        m.box(rail,0,0,k+.46+(h-k-.86)*i/7,w,.044,.029)
    for zz in (k+.231,h-.199):
        for i in range(n):
            x=(i+.5-n/2)*w/n
            m.line(ochre,[(x,-.032,zz-.139),(x+.085,-.032,zz),(x,-.032,zz+.139),
                          (x-.085,-.032,zz),(x,-.032,zz-.139)],.011,4)
    if screen:
        m.tube(bronze,(w/2-.096,-.057,1.052),(w/2-.096,-.108,1.052),.045,9,.024)

def partition(m,w,h,opening):
    if opening:
        for s in [-1,1]:
            # Fold paired leaves against the inner faces of the jambs.
            for i in range(2):
                with m.at(s*(w*.5-.242-.139*i),.438,.015,pi/2):
                    panel(m,w*.241,h-.015,True)
        m.box(auburn,0,0,.026,w,.173,.052)
    else:
        for i in range(4):
            with m.at((i-1.5)*(w-.224)/4,0):
                panel(m,(w-.224)/4,h)
    m.box(ink,0,0,h+.089,w,.223,.182)

def hall(north=False):
    name='中和堂' if north else '迎晖殿'
    y=92 if north else 66
    grid=(-12.95,-9.35,-5.75,-2.15,2.15,5.75,9.35,12.95) if north else (-10.48,-6.32,-2.16,2.16,6.32,10.48)
    outer=grid if north else (-12.56,)+grid+(12.56,)
    width=outer[-1]
    D=5.32 if north else 6.11
    d=3.78 if north else 4.02
    p=6.078 if north else 7.132
    h=4.296 if north else 4.879
    m=Mesh()
    plinth(m,width+.937,-p,p,H-G,5,5.125 if north else 8.216,front=north)
    put(m,name+'  花岗石台明',0,y)
    if not north:
        m=Mesh()
        # Extend the main platform forward as the rectangular open terrace on the plan.
        m.box(j.brick,0,0,.357,22.38,8.317,.774)
        m.box(mortar,0,-4.191,.711,8.311,.333,.154)
        paving(m,0,0,22.473,8.399,.8,flags,.804)
        for s in (-1,1):
            m.box(limestone,s*11.279,0,.646,.255,8.412,.286)
            m.box(limestone,s*7.68,-4.206,.646,7.381,.261,.285)
        for i in range(5):
            v=-4.265-.465*(i+.5)
            ht=.16*(5-i)
            m.box(mortar,0,v+.024,ht/2-.017,8.27,.521,ht+.005)
            for s in [-1,1]:
                m.box(g.paving[i%4],s*2.563,v,ht/2,3.059,.459,ht)
                m.box(limestone,s*4.201,v,ht/2+.039,.216,.458,ht+.078)
            m.box(limestone,0,v,ht*.5,2.052,.461,ht)
        put(m,name+'  前月台',0,y-p-4.177)
    m=Mesh()
    beamset(m,outer,D,h)
    for s in (-1,1):
        with m.at(a=pi if s>0 else 0):
            for x in grid:g.post(m,x,-d,h+.418,.207,z.cinnabar)
            doorcount=1 if north else 3
            for l,r in zip(grid,grid[1:]):
                w=r-l
                x=(l+r)/2
                with m.at(x,-d):
                    opening=abs(x)<1 or (abs(x)<5 and doorcount==3)
                    if opening:partition(m,w,3.33 if north else 3.701,True)
                    else:
                        # The closed casements are instanced separately.
                        m.box(j.brick,0,0,.41,w,.214,.812)
                    b=3.33 if north else 3.701
                    m.box(wall,0,0,(b+h+.326)*.5,w,.173,h-b+.1)
                    j.lintel(m,w,b+.218,north)
                    m.box(wax,0,0,h-.053,w,.246,.138)
            for x in ((-5.75,5.75) if north else (-6.32,6.32)):
                _lamp(m,x,-D+.871,h+.01)
        x=grid[-1]*s
        m.box(j.brick,x,0,(h+.454)*.5,.384,d*2,h+.454)
        m.box(wall,x-.181*s,0,(h+.717)*.5,.045,d*2,h-.467)
        m.box(auburn,x-.181*s,0,.49,.071,d*2,.978)
        # Clear aisle around the five-bay reception hall.
        if not north:
            for v in (-d,0,d):
                g.post(m,s*width,v,h,.19,g.cinnabar)
        with m.at(s*width,0,0,s*pi/2):
            for a,b in zip((-D,-d,0,d),(-d,0,d,D)):
                g.painted(m,(a+b)/2,0,h-.285,b-a)
                g.bracket(m,a,0,h+.051)
            m.box(j.sky,0,-.362,h+.56,D*2+.86,.317,.202)
    for x in grid:
        m.box(j.warm,x,0,h+.779,.327,d*2+.21,.422)
        m.box(auburn,x,0,h+1.904,.303,d+.649,.37)
        for s in (-1,1):
            m.box(j.warm,x,s*d*.521,h+1.342,.274,.243,1.11)
            m.tube(red2,(x,s*d*.97,h+.833),(x,s*d*.52,h+1.754),.116,8)
    put(m,name+'  外廊柱网、槛窗与开启隔扇',0,y,H)
    m=Mesh()
    partition(m,3.60 if north else 4.16,3.33 if north else 3.701,False)
    closed=put(m,name+'  槛窗',-(11.15 if north else 8.4),y-d,H)
    for s in (-1,1):
        for x in ((-11.15,-7.55,-3.95,3.95,7.55,11.15) if north else (-8.4,8.4)):
            if s<0 and x==(-11.15 if north else -8.4):continue
            link(closed,x,y+s*d,H,pi if s>0 else 0)
    m=Mesh()
    # Recessed ceiling runs over the interior only.
    n=24 if north else 20
    w=2*grid[-1]/n
    m.box(j.sky,0,0,h+.412,2*grid[-1],2*d,.109)
    for i in range(n+1):
        m.box(ink,i*w-grid[-1],0,h+.278,.107,d*2,.182)
        m.box(ochre,i*w-grid[-1],0,h+.18,.046,d*2,.017)
    for k in range(9):
        m.box(j.lazuli,0,d*(k*.25-1),h+.257,grid[-1]*2,.081,.183)
        m.box(ochre,0,d*(k*.25-1),h+.16,grid[-1]*2,.033,.015)
    for i in range(n):
        for k in range(8):
            x=grid[-1]*((i+.5)*2/n-1);v=d*((k+.5)/4-1)
            m.spin(teal,x,v,[(h+.305,.244),(h+.371,.32)],8)
            m.spin(j.tan,x,v,[(h+.283,.116),(h+.31,.146)],8)
    put(m,name+'  井口团花天花',0,y,H)
    m=Mesh()
    g.roof(m,width+1.618,D+1.60,h+.717,3.284 if north else 3.865,width-.308 if north else width-.939)
    ridge_detail(m,width+1.618,D+1.60,h+.717,3.284 if north else 3.865,width-.308 if north else width-.939)
    put(m,name+'  曲面覆瓦与椽檩',0,y,H)
    inscription('中和堂' if north else '迎暉殿',0,y-D-.384,H+h-.626)

def gallery():
    m=Mesh()
    l=13.4
    m.box(stones[3],0,0,.334,2.696,l,.739)
    paving(m,0,0,2.703,l,.801)
    for s in (-1,1):
        for a in range(5):
            v=(a-2)*l/5
            with m.at(z=.799):g.post(m,s*1.029,v,3.096,.131,z.cinnabar)
            with m.at(s*1.029,v,.801,s*pi/2):
                g.bracket(m,0,0,3.111,.703)
        for i in range(6):
            with m.at(s*1.029,(i-2.5)*l/5,3.714,s*pi/2):
                g.painted(m,0,0,0,l/5,False)
                for x in (-.918,.918):m.box(ochre,x,0,-.286,.068,.101,.254)
    with m.at(a=pi/2):g.roof(m,7.183,1.84,4.399,1.013,6.389,False)
    o=put(m,'中和堂前  两庑游廊',11.48,79.5)
    link(o,-11.48,79.5)

def side_rooms():
    m=Mesh()
    plinth(m,9.487,-4.066,4.06,.48,3,3.53,False)
    # Five small rooms sharing an open front porch, with a single entrance.
    with m.at(z=.48):
        axes=(-8.9,-5.403,-1.9,1.9,5.403,8.9)
        beamset(m,axes,3.163,3.297,False)
        for l,r in zip(axes,axes[1:]):
            with m.at((l+r)*.5,-1.799):
                partition(m,r-l,2.71,l<0<r)
                m.box(wall,0,0,3.166,r-l,.214,.591)
        for x in axes:g.post(m,x,-1.799,3.42,.169,g.cinnabar)
        for k in [-1,1]:
            m.box(j.brick,8.869*k,0,1.897,.344,6.207,3.804)
            m.box(wall,8.869*k,0,2.291,.36,6.21,2.816)
        m.box(wall,0,2.982,1.834,17.678,.328,3.664)
        m.box(j.brick,0,2.988,.417,17.708,.363,.841)
        m.box(j.warm,0,.591,3.449,17.54,4.733,.14)
        for x in (-6.87,-3.65,3.65,6.87):
            with m.at(x,1.33):j.table(m,1.851,.767,.773)
            for sign in [-1,1]:
                with m.at(x+sign*.602,.627):j.table(m,.421,.417,.46)
        g.roof(m,10.17,4.379,3.909,2.146,9.042,False)
    ob=put(m,'东西朝房与内院配房',30.141,-35.61,G,-pi/2)
    link(ob,-30.141,-35.61,G,pi/2)
    for s in (-1,1):link(ob,s*25.366,52.66,G,-s*pi/2)

def bird(m,x,y,z0,facing):
    """A small paired bird and branch in split mother-of-pearl on the screen."""
    def pos(a,b):return x+facing*a,y,z0+b
    def petal(c,x0,z1,a,b):
        m.quad(c,pos(x0,z1),pos(x0+.5*a-.036*b,z1+.5*b+.036*a),pos(x0+a,z1+b),pos(x0+.5*a+.036*b,z1+.5*b-.036*a))
    m.line(j.tan,[pos(-.291,-.61),pos(-.164,-.28),pos(.136,-.16),pos(.251,.167)],.012,6)
    for k in range(8):
        t=k/8
        a=-.142+.318*t;b=-.27+.23*t
        petal(j.jade,a,b,.105-.087*t,-.179)
        petal(j.tan,a,b,.018-.162*t,.088)
    for u,v in ((-.159,-.271),(.191,.044),(.219,.16)):
        z.bead(m,*pos(u,v),.078,paperblue)
    # Arched neck, tapered tail, inlaid flight feathers and small yellow eye.
    def fan(points,centre,depth,col):
        def v(t):
            a,b,c=pos(*t)
            return (a,b-depth,c)
        for a,b in zip(points,points[1:]+points[:1]):
            idx=m.verts((v(centre),v(a),v(b)))
            m.face(col,(idx,idx+1,idx+2))
    fan([(-.174,.213),(-.128,.25),(-.081,.241),(-.071,.194),(-.042,.169),
         (.071,.165),(.139,.098),(.111,.063),(.03,.044),(-.068,.051),(-.147,.089),(-.159,.131)],(-.094,.132),.005,paperblue)
    for i in range(6):
        t=i/5
        x0=-.058+.028*t;z1=.161-.071*t
        fan([(x0,z1),(.058,.173-.06*t),(.159,.194-.117*t),(.11,.143-.066*t),(.02,.124-.058*t)],
            (.038,.146-.067*t),.009+.002*i,porcelain if i%2 else j.sky)
    for u in (-.058,.006):m.line(ochre,[pos(u,.065),pos(u+.023,-.009),pos(u-.029,-.079)],.006,5)
    z.disk(m,paperblue,*pos(-.112,.215),.063)
    z.disk(m,inkblue,x+facing*(-.137),y-.018,z0+.235,.011)
    for t in range(4):
        petal(j.tan,.105,.119,.117+.024*t,-.11*t)
    m.quad(ochre,pos(-.152,.209),pos(-.217,.19),pos(-.144,.242),pos(-.112,.24))

def furniture():
    m=Mesh()
    j.carpeted(m,0,.92,5.02,3.7,inkblue)
    for dep,w,d,c in [(.062,4.195,2.22,auburn),(.135,4.085,2.156,j.warm),(.201,4.245,2.242,j.tan),(.239,4.21,2.23,auburn)]:
        m.box(c,0,1.589,dep,w,d,.069)
    for k in range(-2,3):
        with m.at(k*.708,2.45-.123*max(0,abs(k)-1),.27,-.33*int(k/2)):
            h=2.74-abs(k)*.142
            m.box(auburn,0,0,h/2,.733,.113,h)
            m.box(inkblue,0,-.062,h*.5,.635,.02,h-.139)
            j.frame(m,0,-.084,h*.5,.636,h-.141,ochre,.022)
            j.frame(m,0,-.081,h*.533,.592,h-1.01,j.tan,.027)
            bird(m,0,-.104,h*.582,1 if k%2 else -1)
            for v in (.119,.882):j.carved(m,0,-.109,h*v,.174)
            z.cloud(m,0,-.112,h-.043,.197)
            m.spin(ochre,0,0,[(h,.081),(h+.097,.116),(h+.156,.05)],12)
    with m.at(0,1.58,.274):
        j.table(m,1.968,.896,.584)
        m.box(j.brocade,0,0,.634,1.819,.856,.141)
        for s in [-1,1]:
            m.box(j.warm,s*.873,0,.838,.144,.865,.461)
            m.box(j.tan,s*.873,0,1.073,.154,.89,.031)
            m.tube(inkblue,(s*.685,-.346,.813),(s*.685,.338,.813),.132,18)
            for k in range(5):
                z.bead(m,s*(.537+.068*k),-.362,.815,.035,ochre)
        m.box(auburn,0,.358,1.02,1.793,.138,1.021)
        j.frame(m,0,.271,1.069,1.402,.693,ochre)
        j.carved(m,0,.244,1.068,.278)
        for s in (-1,1):
            z.cloud(m,s*.486,.231,1.069,.167)
            for t in (-1,1):
                if s<0:j.frame(m,0,.243,1.071,1.488+.048*t,.757+.048*t,bronze,.014)
                z.bead(m,.661*s,.218,1.071+.29*t,.041,j.brocade)
    for s in (-1,1):
        with m.at(s*1.568,1.317,.267):
            j.table(m,.677,.731,.841)
            j.vase(m,0,0,.843,1.111)
        with m.at(s*1.934,.509,.265):
            m.spin(z.cu,0,0,[(0,.105),(.056,.116),(.155,.061),(.235,.073),(.401,.034),(.486,.115),(.504,.124),(.54,.036)],16)
            m.spin(ochre,0,0,[(.311,.048),(.331,.064),(.354,.044)],16)
            m.spin(j.pearl,0,0,[(.524,.032),(.698,.028)],12)
        for x in (2.69,5.806):
            j.curtain(m,s*x,2.968,4.975,1.001,inkblue if x<4 else paperblue)
        with m.at(s*7.995,1.277):
            j.table(m,2.436,.873,.898)
            j.vase(m,.572,0,.901,1.356)
            with m.at(-.56,0,.899):j.setting(m)
            j.carpeted(m,0,0,3.09,1.361,j.velvet)
    put(m,'迎晖殿  地平、花鸟座屏与帷幔',0,66,H,b=.002)
    m=Mesh()
    for s in (-1,1):
        x=6.99*s
        j.carpeted(m,x,.257,4.746,4.581,j.carpet)
        with m.at(x,1.06,.022):
            j.table(m,3.304,1.741,.549)
            m.box(paperblue,0,0,.601,3.104,1.623,.102)
            m.box(auburn,0,.79,.788,3.364,.09,.522)
            for u in (-1,1):
                m.box(j.warm,u*1.579,0,.764,.122,1.592,.451)
                m.tube(j.brocade,(u*1.324,-.639,.807),(u*1.324,.618,.807),.171,16)
            with m.at(0,0,.659):
                j.table(m,1.112,.703,.379)
                with m.at(-.168,0,.382):j.setting(m)
        for u in (-1,1):j.curtain(m,x+u*1.815,2.236,4.401,1.442,j.brocade)
        with m.at(s*11.74,0,.017,s*pi/2):
            j.table(m,3.83,.713,.92)
            for u in (-1,1):j.vase(m,u*1.192,0,.925,1.231)
            for u in range(5):m.box(j.lazuli,0,0,.944+.041*u,.471,.31,.036)
    put(m,'中和堂  东西榻与茶案',0,92,H,b=.002)


def outer_grove():
    """Retain mapped stem positions and replace coarse crowns beyond the two courtyards."""
    import woodland
    from foreground import bank_mesh
    woods=bpy.data.collections.get('14  绮春园  远中景林地')
    if not woods:return
    graph=bpy.context.evaluated_depsgraph_get()
    terrain=bpy.context.scene.objects['三园  地形与河床'].evaluated_get(graph)
    trees=group(GARDEN)
    rng=Random(1860421)
    for ob in list(woods.objects):
        if ob.hide_render or not ob.data.name.startswith('Woodland.'):continue
        x,y=local(*ob.location[:2])
        if abs(x)>127 or y>155 or y< -118:continue
        poses=woodland._pattern(*map(int,ob.data.name.split('.')[1:3]))
        for dx,dy,species,scale,_ in poses:
            wx,wy,_=ob.matrix_world@Vector((dx,dy,0))
            ok,q,*_=terrain.ray_cast((wx,wy,45),(0,0,-1),depsgraph=graph)
            if not ok or q.z<.19:continue
            a,b=local(wx,wy)
            if (abs(a)<43.6 and -89<b<110) or abs(b-curve(a))<4:continue
            tree=bpy.data.objects.new('绮春  隔墙林梢',bank_mesh(species,rng.randrange(2)))
            trees.objects.link(tree);tree.location=q-Vector((0,0,.08));tree.rotation_euler.z=rng.uniform(0,tau)
            w=scale*ob.scale.x*{'柏':.791,'松':1.139,'槐':1.167,'桃':.829,'柳':1.112}[species]
            h=scale*ob.scale.z*{'柏':1.159,'松':1.362,'槐':1.239,'桃':.817,'柳':1.107}[species]
            tree.scale=(w,w*rng.uniform(.89,1.09),h)
        ob.hide_render=ob.hide_viewport=True
    bpy.context.view_layer.update()

def planting():
    garden=group(GARDEN)
    def tree(kind,x,y,scale=1,alt=1.419):
        # Reuse the same local botanical mesh library as the island pavilion.
        me=groves._tree(kind,R.randrange(3),1)
        ob=bpy.data.objects.new('绮春  '+{'locust':'庭槐','pine':'坡松','shrub':'低灌'}[kind],me)
        garden.objects.link(ob)
        ob.location=world(x,y,alt);ob.rotation_euler.z=U(0,tau)
        ob.scale=(scale,scale,scale*U(.907,1.09))
    for s in (-1,1):
        for y in (-81,-72,-64,-47,-37,-27,-14):
            tree('pine',s*U(38.93,40.21),y,U(1.47,1.852))
        for y in (-73,-39,-26,-15.61,-7.76):
            tree('pine',s*U(18.,20.271),y,U(1.09,1.367))
        for x,y in ((9.81,11.198),(25.07,17.071),(16.548,20.),(15.218,56.44),
                    (19.644,72.93),(25.811,81.751),(16.371,98.696)):
            tree('locust' if y<37 else 'pine',x*s,y,U(.843,1.291))
            for a in range(4):
                v=U(0,tau);r=U(.941,2.20)
                tree('shrub',x*s+cos(v)*r,y+sin(v)*r,U(.424,.883))
    # Low ridge north of Zhonghetang. Uneven profiles close the court without a view card.
    m=Mesh()
    turf=material('绮春  坡地覆土','637043',.897,0,4,.018,.84)
    for k in range(3):
        x=(k-1)*17.8;y=111.2+U(-2,1.3)
        w=U(15.,22.);d=U(9.2,11.75);h=U(3.047,4.578)
        for i in range(15):
            t=i/14;r=1-t*.999
            ring=m.verts((x+w*r*cos(a)+1.71*t,y+d*r*sin(a),-.67+h*(1-r**1.75)+r*(.41*sin(7*a+t*3.141)+.224*cos(11*a))) for a in (tau*i/68 for i in range(68)))
            if i:
                for l in range(68):
                    nxt=(l+1)%68
                    m.face(turf,
                           (last+l,last+nxt,ring+nxt,ring+l),True)
            last=ring
        m.face(stones[2],tuple(range(last,last+68)),True)
        for a in range(5):
            v=a*2.418;r=U(.131,.558)
            tree('pine',x+w*r*cos(v)+1.3,y+d*r*sin(v),U(.808,1.401),G-.73+h*(1-r**1.75))
    put(m,'中和堂后  寿山')

VIEWS=(
    ('绮春园宫门',(-9.183,-29.438,3.23),(.934,.05,5.151),35,.23),
    ('迎晖殿',(2.195,40.578,3.793),(.169,64.183,5.573),19,.34),
    ('月牙河',(-15.86,23.22,2.57),(1.24,28.956,3.52),26,.39),
    ('堂内',(-.593,61.327,3.754),(.027,67.96,3.798),30,2.75),
)

def cameras():
    from mathutils import Vector
    col=group('09  三园取景')
    for label,eye,target,lens,ev in VIEWS:
        if col.objects.get('巡景  '+label):continue
        data=bpy.data.cameras.new(label)
        data.lens=lens;data.clip_start=.017;data.clip_end=7800
        ob=bpy.data.objects.new('巡景  '+label,data)
        ob.location=world(*eye)
        ob.rotation_euler=(Vector(world(*target))-Vector(ob.location)).to_track_quat('-Z','Y').to_euler()
        ob['exposure']=ev
        ob['朝向目标']=list(world(*target))
        if label in ('堂内','月牙河'):
            data.dof.use_dof=True;data.dof.aperture_fstop=7.1;data.dof.aperture_blades=9
            data.dof.focus_distance=(Vector(world(*target))-Vector(ob.location)).length
        col.objects.link(ob)

def build():
    c=group(COL)
    if c.get('宫门区建成'):return c
    R.seed(1809)
    grade()
    channel()
    palace_gate(False);palace_gate(True)
    screens();side_rooms()
    hall();hall(True);gallery();furniture()
    planting();outer_grove();cameras()
    for scene in bpy.data.scenes:
        if not scene.objects.get('三园  地形与河床'):continue
        for col in (c,group(GARDEN),group('09  三园取景')):
            if col.name not in scene.collection.children:scene.collection.children.link(col)
    c['宫门区建成']=True
    c['定位']='绮春园宫门地盘，样式雷 086-4、097-2、100-3 与 100-1-1 互校。推演详见 research/绮春园新景.md。'
    c['桥位']='月牙河中央采用一座石桥，100-1-1 另有三桥布置。'
    bpy.context.view_layer.update()
    return c
