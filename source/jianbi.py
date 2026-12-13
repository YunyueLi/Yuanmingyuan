# SPDX-License-Identifier: GPL-3.0-or-later
"""绮春园鉴碧亭。位置来自桥梁图上量取，构架和设色另见 research/鉴碧亭.md。"""
from craft import *
from math import tau
from random import Random
from penglai import _strip,_post,_stairs,_slab,_paint,_bracket,_lamp,_doors
from flora import groves

COL='18  绮春园  鉴碧亭'
X,Y,A=1456.,-778.,radians(7.15)
ISLE=1.24
FLOOR=1.89
rng=Random(1811)
old=material('鉴碧  瓦灰','625F52',.582,0,4.3,.0041,.612)
shadow=material('鉴碧  檐椽赭漆','652A1D',.436,0,18,.00031,.319,timber,.18)
lacquer=material('鉴碧  银朱','AB3A23',.391,0,16,.00027,.36,timber,.18)
greenblue=material('鉴碧  石青漆地','163D54',.422,0,11,.00035,.29)
paleblue=material('鉴碧  三青','648878',.512,0,24,.00017,.362)
brown=material('鉴碧  铜宝顶','867044',.43,.72,11,.00048,.476)
deep=material('鉴碧  深铜','594C32',.452,.64,13,.00067,.52)
turf=material('鉴碧  堤岸覆土','706E3E',.911,0,5.1,.013,.791)
waterstone=material('鉴碧  水蚀石','716C5D',.574,0,4.7,.014,.621)
def xy(x,y):return X+x*cos(A)-y*sin(A),Y+x*sin(A)+y*cos(A)
def put(m,name,z=0,repeat4=False):
    ob=place(m.finish(COL,name),X,Y,z,A)
    if repeat4:
        for i in range(1,4):place(ob,X,Y,z,A+pi*.5*i,True)
    return ob

def _pad():
    # Suppress ghost strokes of the name on the coarse map. The local island
    # is a separate editable mesh aligned to the projecting shore landings.
    ground=bpy.context.scene.objects.get('三园  地形与河床')
    if ground:
        for v in ground.data.vertices:
            x,y,z=v.co
            if abs(x-X)>27.3 or abs(y-Y)>30.01:continue
            d=hypot(x-X,y-Y)
            if d<29.74:
                w=min(1.,(29.74-d)/3.12)
                v.co.z=z+w*min(0.,-.77-z)
        ground.data.update()
    m=Mesh()
    # The archive symbol shows four broad landings on a roughly circular bank.
    m.spin(turf,0,0,[(-1.461,20.37),(-.23,19.718),(.474,19.489),(.997,18.766),(ISLE,17.21)],112,True)
    m.spin(waterstone,0,0,[(-1.142,19.846),(.51,19.521),(.711,19.314)],88,False)
    _slab(m,0,0,FLOOR,17.45,17.45,ISLE-.227,(flags[1],flags[0],flags[2]))
    _slab(m,0,0,FLOOR+.021,10.21,10.21,FLOOR-.31,(flags[1],flags[3]),False)
    put(m,'方亭  洲渚、石台与廊地')
    m=Mesh()
    _stairs(m,0,-10.18,ISLE,FLOOR,4.017,4,.371)
    _slab(m,0,-14.471,ISLE+.011,4.434,8.653,.168,(stones[1],stones[4]),False)
    _slab(m,0,-18.862,ISLE+.021,9.93,2.831,-.954,(stones[3],stones[4],limestone))
    for s in (-1,1):
        _slab(m,3.829*s,-21.147,ISLE+.023,2.285,2.388,-1.27,(stones[1],limestone))
        m.box(limestone,2.48*s,-21.148,.271,.384,2.365,1.877)
        m.tube(limestone,(s*2.509,-23.243,-.021),(s*2.509,-20.182,ISLE+.16),.155,8)
    _stairs(m,0,-23.261,-.278,ISLE+.021,4.647,9,.342)
    for s in (-1,1):
        for j in range(10):
            t=11.006+j*.613
            m.box(limestone,s*2.278,-t,ISLE+.041,.14,.608,.084)
    put(m,'四面登岸  泊舟踏跺及石路',repeat4=True)

def _window(m,w,h,clear=False):
    # The central bay is open. The sandwiched lattice is visible on both faces.
    m.box(shadow,0,0,h+.037,w+.036,.166,.123)
    if clear:
        _doors(m,w,h+.786)
        return
    m.box(red2,0,0,.435,w,.12,.872)
    m.box(lacquer,0,0,.872,w,.204,.121)
    m.box(shadow,0,0,h-.051,w,.212,.099)
    for i in range(4):
        b=w*.25
        with m.at((i-1.5)*b):
            for s in (-1,1):
                m.box(red,s*(b/2-.033),0,.438,.062,.155,.813)
                m.box(ochre,s*(b/2-.098),0,.452,.014,.165,.542)
                m.box(gold,0,0,.452+s*.267,b-.181,.168,.011)
                m.box(lacquer,s*(b/2-.033),0,(h+.883)/2,.067,.137,h-.886)
            m.box(paper,0,.042,(h+.888)/2,b-.064,.0053,h-.902)
            for j in range(1,9):
                m.box(shadow,0,0,.901+j*(h-.911)/9,b,.061,.025)
            for k in (-1,0,1):
                m.box(shadow,b*k*.237,0,(h+.901)*.5,.024,.054,h-.904)
            for s in (-1,1):
                m.box(lacquer,0,0,(h+.901)*.5+(h-.968)*.389*s,b,.078,.041)
                for k in range(-2,3):
                    with m.at(k*b*.182,0,(h+.899)*.5+(h-.977)*.439*s):
                        m.line(ochre,[(-.07,-.039,0),(0,-.039,.064),(.07,-.039,0),(0,-.039,-.064),(-.07,-.039,0)],.007,4)

def _frieze(m,w):
    # Fret pattern below the outer beam. A full opening is left below the fret.
    for z in (0.,.175,.384):m.box(ink,0,0,z,w,.075,.039)
    n=round(w/.349)
    for j in range(n):
        with m.at((j+.5-n/2)*w/n):
            m.box(green,0,0,.204,.037,.047,.364)
            m.box(ochre,.08,0,.204,.016,.039,.166)
            m.box(teal,.098,0,.287,.179,.048,.031)
            m.box(teal,-.076,0,.085,.175,.048,.032)
            m.box(ochre,-.083,0,.144,.015,.038,.105)

def _frame():
    m=Mesh()
    # Three bays at the enclosure, with a continuous exterior gallery.
    xs=(-7.684,-5.103,-1.884,1.884,5.103,7.684)
    with m.at(0,-7.684):
        for x in xs[:-1]:
            _post(m,x,0,0,3.57,.171 if abs(x)<7 else .189,lacquer)
            _bracket(m,x,0,3.55,1.141)
            m.spin(ochre,x,0,[(2.704,.175),(2.738,.175)],14)
        for a,b in zip(xs,xs[1:]):
            with m.at((a+b)*.5):
                _paint(m,b-a,3.56)
                _bracket(m,0,0,3.539,1.097)
                with m.at(0,0,2.669):_frieze(m,b-a-.307)
                if a>=-1.9 and b<=1.9:continue
                m.box(red2,0,.034,.489,b-a-.221,.431,.121)
                m.box(red,0,.034,.398,b-a-.236,.331,.065)
                for side in (-1,1):
                    m.box(shadow,side*(b-a)*.303,.021,.211,.157,.284,.423)
                    m.box(ochre,side*(b-a)*.303,.021,.07,.166,.295,.045)
    with m.at(0,-5.103):
        for x in xs[1:-2]:
            _post(m,x,0,.018,6.027,.193,lacquer)
            _bracket(m,x,0,6.041,1.26)
        for index,(a,b) in enumerate(zip(xs[1:-2],xs[2:-1])):
            with m.at((a+b)*.5):
                _paint(m,b-a,3.8);_paint(m,b-a,6.034)
                _window(m,b-a-.23,3.251,index==1)
                m.box(lacquer,0,0,4.556,b-a,.147,1.66)
                for h in (4.165,4.817,5.414):
                    m.box(shadow,0,0,h,b-a,.193,.094)
                    m.box(ochre,0,0,h-.068,b-a,.186,.016)
                for t in (-1,1):
                    _bracket(m,t*(b-a)*.25,0,6.051,1.)
                for t in range(7):
                    m.box(teal,((b-a)/7)*(t-3),-.092,5.072,.042,.047,.431)
    # The gallery has exposed cross-beams and painted panels at all four corners.
    for x in xs[1:-1]:
        m.box(ink,x,-6.372,3.587,.204,3.276,.258)
        m.box(teal,x,-6.372,3.419,.136,3.278,.086)
    for j in range(21):
        m.box(wood,(j-10)*.514,-6.413,3.94,.151,3.159,.122)
    m.tube(ink,(-7.939,-7.939,3.634),(-5.059,-5.059,3.653),.177,8)
    for j in (-1,1):_lamp(m,j*3.503,-6.342,3.781)
    put(m,'红柱  回廊、倒挂楣子、坐凳和槛窗',FLOOR,True)
    m=Mesh()
    for j in range(9):
        m.box(teal,(j-4)*1.268,0,5.998,.16,10.222,.249)
        m.box(ink,0,(j-4)*1.268,5.991,10.229,.16,.252)
    for x in range(8):
        for y in range(8):
            with m.at((x-3.5)*1.268,(y-3.5)*1.268,6.032):
                m.box(greenblue,0,0,0,1.186,1.186,.113)
                for s in (-1,1):
                    m.box(ochre,0,.474*s,-.064,.976,.028,.019)
                    m.box(ochre,.474*s,0,-.064,.028,.976,.019)
                m.spin(teal,0,0,[(-.091,.318),(-.052,.366)],12)
                m.spin(ochre,0,0,[(-.108,.088),(-.087,.09)],10)
                for p in range(8):
                    with m.at(a=p*tau/8):
                        m.quad(paleblue,(.063,0,-.095),(.179,.054,-.095),(.299,0,-.095),(.179,-.054,-.095))
    put(m,'回字井口与团花天花',FLOOR)

def _roof(high):
    m=Mesh();W=6.823 if high else 9.385
    k=.974 if high else .487
    z=8.444 if high else 6.004
    rise=3.468 if high else 1.674
    flare=.749 if high else .667
    steps=18 if high else 10
    def p(q,t,offset=0.):
        r=W*(1-k*t)
        h=z+rise*(.31*t+.69*t**1.84)+flare*abs(q)**3.471*(1-t)**1.769
        return q*r,-r,h+offset
    for col,dep,rev in ((old,-.021,False),(shadow,-.137,True)):
        _strip(m,col,([p(q,t,dep) for q in repeat(-1.,1.,32)] for t in repeat(0,1,steps)),rev)
    for col,dep,r in ((shadow,-.161,.118),(greenblue,-.226,.066),(teal,-.312,.041)):
        m.line(col,[p(q,0,dep) for q in repeat(-1,1,32)],r,8)
    n=round(2*W/.237)
    for j in range(n):
        q=(j+.5)*2/n-1
        def roll(t):
            return (p(q+a/W,t,b) for a,b in [(-.073,-.026),(-.046,.054),(0,.083),(.046,.054),(.073,-.026)])
        mc=rng.choice(tile+[old]*2)
        _strip(m,mc,(roll(t) for t in repeat(0.,1.,steps)))
        x,y,h=p(q,0.)
        m.tube(mc,(x,y-.163,h),(x,y+.152,h),.081,11)
        m.tube(ridge,(x,y-.176,h),(x,y-.161,h),.062,9)
        m.tube(old,(x,y-.182,h),(x,y-.173,h),.042,9)
        if j<n-1:
            xx=x+W/n
            m.quad(old,(xx-.068,y-.091,h-.011),(xx,y-.104,h-.124),(xx+.068,y-.091,h-.011),(xx,y-.103,h+.002))
        if not j%2:
            m.line(shadow,[p(q,t,-.247) for t in (0,.18,.39,.62,.881)],.08,7)
            m.tube(green,(x,y-.033,h-.254),(x,y+.047,h-.254),.08,8)
            m.tube(ochre,(x,y-.036,h-.254),(x,y-.028,h-.254),.049,8)
    for h,r,col in ((.137,.133,old),(.221,.086,ridge),(-.169,.185,shadow)):
        m.line(col,[p(1,t,h) for t in repeat(0,1,24)],r,8)
    for j in range(4):
        x,y,h=p(1,.027+j*.039,.269)
        m.spin(old,x,y,[(h,.115),(h+.112,.089),(h+.176,.121),(h+.265,.057)],8)
        m.tube(old,(x,y,h+.178),(x+.089,y-.092,h+.204),.054,7,.034)
    x,y,h=p(1,0,.191)
    m.line(old,[(x-.068,y+.067,h),(x+.145,y-.145,h+.146),(x+.237,y-.237,h+.407)],.108,8)
    m.tube(deep,(x,y,h-.256),(x,y,h-.737),.018,7)
    m.spin(brown,x,y,[(h-.889,.116),(h-.847,.098),(h-.766,.069),(h-.73,.019)],10)
    m.spin(gold,x,y,[(h-.981,.043),(h-.821,.019)],8)
    put(m,'攒尖  上檐灰筒瓦' if high else '翼角  下檐灰筒瓦',repeat4=True)
    if high:
        m=Mesh()
        m.spin(deep,0,0,[(11.638,.62),(11.939,.723),(12.156,.715),(12.311,.459),(12.451,.407),
                           (12.776,.554),(13.243,.643),(13.428,.607),(13.586,.249),(13.667,.078)],24)
        for h,r in ((11.969,.776),(12.179,.728),(12.441,.46),(13.273,.678),(13.405,.651)):
            m.spin(brown,0,0,[(h-.036,r-.039),(h,r),(h+.052,r-.022)],24)
        for i in range(12):
            with m.at(a=tau*i/12):
                m.line(brown,[(.446,0,12.468),(.645,0,13.266),(.578,0,13.447),(.173,0,13.584)],.022,6)
        put(m,'攒尖  宝顶与铜箍')

def _plaque():
    import os
    from inscription import face
    paths=[os.getenv('YMY_FONT',''),'/System/Library/Fonts/STHeiti Medium.ttc',
           'C:/Windows/Fonts/simsun.ttc','/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc']
    path=next((p for p in paths if os.path.isfile(p)),None) or face()
    if not path:raise RuntimeError('鉴碧亭额字需要中文字体，请将 YMY_FONT 设为本机繁体楷书字体文件路径。')
    m=Mesh()
    with m.at(0,-7.921,5.087):
        m.box(ochre,0,0,0,2.681,.111,.92)
        m.box(greenblue,0,-.067,0,2.577,.052,.806)
        for k in (-1,1):
            m.box(gold,0,-.096,.353*k,2.485,.013,.021)
            m.box(gold,1.23*k,-.096,0,.02,.014,.71)
            m.tube(ochre,(k*.694,0,.418),(k*.694,0,.793),.027,7)
    put(m,'外檐  鉴碧亭匾')
    c=group(COL);txt=bpy.data.curves.new('匾字轮廓','FONT');txt.body='亭碧鑑'
    txt.font=bpy.data.fonts.load(path,check_existing=True);txt.align_x='CENTER';txt.align_y='CENTER';txt.extrude=.009;txt.size=.709
    work=bpy.data.objects.new('匾刻',txt);c.objects.link(work)
    me=bpy.data.meshes.new_from_object(work.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(work,do_unlink=True);bpy.data.curves.remove(txt)
    me.materials.append(gold);me.name='外檐  匾字'
    o=bpy.data.objects.new('鉴碧亭  字',me);c.objects.link(o)
    o.location=(*xy(0,-8.026),5.087);o.rotation_euler=(pi/2,0,A)

def _garden():
    import bmesh
    from mathutils import noise
    u=rng.uniform
    co=group(COL+'  石山与庭树')
    def obj(me,name,x,y,z,scale,angle):
        o=bpy.data.objects.new(name,me);co.objects.link(o)
        o.location=(*xy(x,y),z);o.rotation_euler.z=angle;o.scale=scale
        return o
    rocks=[]
    for i in range(8):
        me=bpy.data.meshes.get('蓬洲  湖石 %02d'%i)
        if me is None:
            bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1.)
            offset=Vector((i*8.7,i*9.31,.713*i))
            for v in bm.verts:
                v.co=Vector([math.copysign(abs(t)**.74,t) for t in v.co])
                v.co*=.964+.234*noise.fractal(v.co*1.74+offset,.935,2.04,4)
            for f in bm.faces:f.smooth=True
            bm.normal_update();me=bpy.data.meshes.new('鉴碧湖石 %02d'%i)
            me.materials.append(stones[i%5]);bm.to_mesh(me);bm.free()
        rocks.append(me)
    for i in range(318):
        a=i*tau/318;r=u(18.396,20.322)
        x=r*cos(a);y=r*sin(a)
        if min(abs(x),abs(y))<5.245:continue
        z=.331+min(1.,max(0.,(r-18.396)*.6))*(-.374)
        w=u(.372,1.036)
        b=obj(rng.choice(rocks),'方岛叠石',x,y,z,(w*1.2,w*1.668,w*u(.743,1.195)),a)
        b.rotation_euler.x=u(-.39,.23);b.rotation_euler.y=u(-.09,.314)
    for i,(x,y,k,r) in enumerate([(-13.75,-8.6,'locust',.928),(-9.46,-13.432,'pine',.675),
                                  (-10.04,12.35,'pine',.819),(12.4,11.29,'locust',1.08),
                                  (14.424,7.63,'pine',.764),(11.78,-11.6,'locust',.803)]):
        obj(groves._tree(k,i%3,1),'庭树',x,y,1.196,(r,r,r),u(0,tau))
        for j in range(6):
            a=u(0,tau);d=u(1.43,3.33);xx=x+d*cos(a);yy=y+d*sin(a)
            if hypot(xx,yy)>17.71 or min(abs(xx),abs(yy))<4.29:continue
            obj(groves._tree('shrub',j%3,1),'叶丛',xx,yy,1.167,(u(.68,1.33),u(.751,1.22),u(.51,1.114)),a)

def build():
    rng.seed(1811)
    _pad();_frame();_roof(False);_roof(True);_plaque();_garden()
    c=group(COL)
    c['依据']='嘉庆年间重檐方亭、四面三间及廊。尺度参考1993年重建，细节为推演。'
    c['台面']=(X,Y,FLOOR)
    return c
