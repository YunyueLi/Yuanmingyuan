# SPDX-License-Identifier: GPL-3.0-or-later
"""南轴两道门、御河和朝房。平面依据与取舍见 research/大宫门.md。"""
from craft import *
from glob import glob
from math import tau
from os import getenv

COL='12  大宫门'
X=279.
Y1,Y2=-564.,-500.
BASE=1.50
rnd=random.Random(1737)
plaster=material('门垣  苏土绛红','A94A35',.82,0,4,.002,.25)
lime=material('值房  白灰墙','D6CBB2',.86,0,5,.003,.20)
cinnabar=material('宫门  髹丹','A13D29',.37,0,12,.0003,.21,(1,1,.08),.16)
lapis=material('门额  群青','183551',.35,0,12,.0003,.18)
grit=material('御前广场  灰土','80725E',.84,0,2,.013,.37)
paving=[material('御路  长条石 '+str(i),c,.70,0,4.3,.004,.28) for i,c in enumerate(['AE9F87','B6A68F','AE9D88','ACA08B'])]
patina=material('狮座  烧古金铜','835E2A',.39,.75,15,.002,.61)
reed=material('狮鬃  沉铜','56381E',.42,.68,17,.0021,.46)
warm=material('狮纹  镀金','BF9045',.35,.74,29,.00071,.54)

def finish(m,title,x=0,y=0,z=BASE,a=0):
    return place(m.finish(COL,title),X+x,y,z,a)

def copy(obj,x,y,a=0):
    return place(obj,X+x,y,BASE,a,True)

def grade():
    """Local cut/fill within the entrance precinct. Do not alter archived survey data."""
    ground=bpy.context.scene.objects.get('三园  地形与河床')
    if not ground:return
    for v in ground.data.vertices:
        x,y,z=v.co
        x=abs(x-X)
        if y < -797 or y > -421 or x>107:continue
        w=88 if -668<=y<=-552 else (60 if -540<=y<=-500 else 51 if y>-552 else 38)
        t=min(1.,max(0.,(w+13-x)/13),(-421-y)/5,(y+797)/13)
        if t<=0:continue
        level=1.46
        # Reserve a submerged trough. The continuous masonry and paving above
        # it define the crescent banks, at much higher resolution than the DEM.
        if x<=41 and -526<=y<=-496:level=-.62
        v.co.z=z+(level-z)*t*t*(3-2*t)
    ground.data.update()

def river(x):
    t=min(1.,max(0.,(abs(x)-10.)/13.))
    return -516.+5.7*t*t*(3-2*t)

def yard():
    m=Mesh()
    # Yard surface interrupted by a real channel. Top faces are walkable.
    for i in range(-45,45):
        a=river(i);b=river(i+1)
        def slab(p,q,r,s):
            m.quad(grit,(i,p,-.015),(i+1,q,-.015),(i+1,s,-.015),(i,r,-.015))
        if -32<=i<32:
            slab(-564,-564,a-1.48,b-1.48)
            slab(a+1.48,b+1.48,-452,-452)
            for k in [-1,1]:
                l=hypot(1,b-a)
                with m.at(i+.5,(a+b)*.5,0,atan2(b-a,1)):
                    for j in range(4):
                        m.box(stones[(i+j)%5],0,1.58*k,-.227-j*.43,l+.02,.59,.425)
                    m.box(limestone,0,1.60*k,-.091 if abs(i+.5)<8.5 else -.015,l+.04,.75,.14)
                    if abs(i+.5)>9.24:
                        m.box(stones[2],0,1.68*k,.219,l+.06,.217,.36)
                        m.box(limestone,0,1.68*k,.425,l+.06,.268,.071)
                        if i%2==0:
                            m.box(limestone,0,1.68*k,.302,.316,.316,.62)
                            m.spin(limestone,0,1.68*k,[(.60,.18),(.67,.13),(.72,.06)],8)
        else:slab(-564,-564,-452,-452)
    for k in [-1,1]:
        m.box(stones[2],k*32.,river(32.),-.85,.4,3.,1.7)
        # Stone foundations close the transverse service wings at each end of the arc.
        m.box(grit,k*52.0,-520.52,-.289,14.,10.2,.548)
        m.box(stones[2],k*44.86,-512.,-1.06,.28,49.,2.082)
        m.box(grit,k*49.,-512.,-.418,8.,43.,.787)
        m.box(grit,k*44.36,-453.,-.525,1.27,2.,1.019)
    m.box(grit,0,-605,-.107,164,82,.184)
    m.box(grit,0,-705.5,-.107,48,119,.184)
    # The edging stone and grey bricks both finish at -.002.  Set out the
    # bricks from the OUTSIDE of the edging, leaving a 5 mm mortar joint.
    path_width=2.48
    edge_center,edge_width=.117,.216
    brick_line=path_width/2+edge_center+edge_width/2
    for lo,hi,width in [(-558,-522,16),(-495,-452,40)]:
        for j in range(hi-lo):
            for k in [-1,1]:
                start=brick_line
                while start<width-.02:
                    w=min(1.6 if start>brick_line or j%2==0 else .8,width-start)
                    a,b=sorted((k*start,k*(start+w)))
                    m.quad(rnd.choice(flags),(a+.005,lo+j+.005,-.002),(b-.005,lo+j+.005,-.002),
                           (b-.005,lo+j+.995,-.002),(a+.005,lo+j+.995,-.002))
                    start+=w
    for lo,hi,w in [(-765,-569.665,2.10),(-558.335,-519.,path_width),(-513.,-452.,path_width)]:
        n=round((hi-lo)/.915)
        for i in range(n):
            m.box(rnd.choice(paving),0,lo+(i+.5)*(hi-lo)/n,-.077,w,(hi-lo)/n-.006,.154)
        for k in [-1,1]:
            for j in range(n//2):
                m.box(stones[j%5],(w/2+edge_center)*k,lo+(j+.5)*(hi-lo)/(n//2),-.072,edge_width,(hi-lo)/(n//2)-.006,.14)
    for x,w in [(-40.64,78.70),(40.64,78.70)]:
        for k in range(3):
            for j in range(50):
                m.box(rnd.choice(paving),x+w*((j+.5)/50-.5),-638+(k-1)*.78,-.072,w/50-.006,.773,.144)
    finish(m,'仪庭  御道与偃月河两岸')
    for x,width,name in [(0.,5.02,'中'),(-6.31,2.40,'西'),(6.58,3.03,'东')]:
        m=Mesh()
        m.box(mortar,0,0,-.155,width-.025,6.02,.284)
        for j in range(9):
            m.box(paving[j%4],0,(j-4)*.667,-.127,width,.661,.254)
        for k in [-1,1]:
            for i in range(3):
                u=width*(i-1)/3
                m.box(stones[i],u,1.37*k,-.42,width/3-.005,.48,.33)
            edge=k*(width/2-.11)
            for j in range(5):
                y=(j-2)*1.47
                m.box(limestone,edge,y,.404,.212,.212,.808)
                m.spin(limestone,edge,y,[(.795,.18),(.868,.145),(.912,.082),(.97,.13),(1.07,.098),(1.176,.02)],10)
                if j<4:
                    m.box(limestone,edge,y+.735,.12,.189,1.35,.177)
                    m.box(limestone,edge,y+.735,.742,.18,1.35,.134)
                    for h in (0.,.26,.52,.78,1.04):
                        m.spin(paving[0],edge,y+.215+h,[(.20,.068),(.31,.047),(.45,.081),(.565,.044),(.686,.061)],8)
        finish(m,'贤良平桥  '+name,x,-516)

def wall(m,x,y,length,angle,h=3.14):
    with m.at(x,y,0,angle):
        m.box(plaster,0,0,h*.5,length,.62,h)
        n=max(1,round(length/1.55))
        for i in range(n):
            for k in range(2):
                m.box(rnd.choice(stones),length*((i+.5)/n-.5),0,.117+k*.238,length/n-.006,.706,.234)
        m.box(lime,0,0,h-.076,length,.716,.17)
        m.box(mortar,0,0,h+.072,length,.90,.14)
        m.box(tile[2],0,0,h+.17,length,1.00,.09)
        n=max(1,round(length/.29))
        for i in range(n):
            u=length*((i+.5)/n-.5)
            for s in [-1,1]:
                m.tube(tile[i%5],(u,0,h+.336),(u,s*.52,h+.20),.062,6)
        m.box(ridge,0,0,h+.36,length,.20,.108)

def walls():
    m=Mesh()
    # Side passages to the outer office courts.
    for s in [-1,1]:
        for a,b in [(10.3,18.2),(23.8,31.5)]:
            wall(m,s*(a+b)/2,Y1+2.06,b-a,0)
        wall(m,s*35.6,Y1+.99,8.64,-s*.259)
        wall(m,s*40,-539.55,48.9,pi/2,2.61)
        wall(m,s*40,-470.5,77.0,pi/2,2.66)
        wall(m,s*38.1,Y2,4.2,0,2.81)
        wall(m,s*30.,Y2,3.4,0,2.81)
        wall(m,s*12.,Y2,3.,0,2.81)
        for x,y in [(s*21.,Y1+2.06),(s*33.85,Y2)]:
            with m.at(x,y):
                for k in [-1,1]:
                    m.box(plaster,k*2.19,0,1.56,1.21,1.15,3.12)
                    m.box(stones[3],k*2.19,0,.194,1.31,1.24,.412)
                    m.box(red2,k*1.61,0,1.44,.16,.67,2.88)
                    m.box(red,k*1.52,.74,1.386,.112,1.45,2.745)
                    for j in range(6):
                        m.box(ochre,k*1.46,.74,.27+j*.43,.041,1.43,.026)
                m.box(plaster,0,0,3.09,5.6,1.1,.60)
                m.box(ink,0,-.52,2.886,3.45,.31,.31)
                m.box(ochre,0,-.69,2.886,3.14,.06,.039)
                roof(m,3.12,1.86,3.36,.91,2.32,False)
    wall(m,0,-765.,41.6,0,5.35)
    for k in [-1,1]:
        side=20.6*k
        m.box(lime,side,-765.,2.57,.74,.84,5.26)
        m.box(lime,0,-765.+k*.327,2.76,39.5,.086,4.23)
    finish(m,'宫墙  左右门与南影壁')

def roof(m,w,d,z,rise,head,hero=True):
    """卷棚歇山。上段两坡绕过圆脊，下段四坡共用戗脊边线。"""
    shoulder=.50
    def width(t):return head+(w-head)*max(0.,(t-shoulder)/(1-shoulder))
    def height(x,y,t):
        bend=max(0.,(abs(x)-w*.64)/(w*.36))**2*max(0.,abs(y)/d)**2.4
        curve=(1.042*(sqrt(t*t+.013)-sqrt(.013))+.28*t-.21*t*t)
        return z+rise*(1.-curve)+bend*(.68 if hero else min(.38,rise*.18))
    # Rotations, in contour order, preserve upward normals on all patches.
    for q in range(4):
        side=q%2
        R=d if side else w
        slope=[.50,.60,.74,.86,1.] if hero else [.50,.72,1.]
        if not side:slope=([0.,.053,.12,.22,.35] if hero else [0.,.095,.25])+slope
        def point(u,t,dz=0):
            p=t*d*u if side else width(t)*u
            b=width(t) if side else t*d
            x,y=rot(p,-b,q)
            return (x,y,height(x,y,t)+dz)
        n=max(7,round(2*R/(.235 if hero else .294)))
        rings=[]
        # Sections through the barrel tiles and shallow pan channels.
        for t in slope:
            pts=[]
            for j in range(n):
                for a,h in [(.0,.006),(.17,.057),(.32,.077),(.49,.047),(.60,.004)] if hero else [(.0,.006),(.28,.057),(.54,.002)]:
                    pts.append(point(-1+2*(j+a)/n,t,h))
            pts.append(point(1.,t,.006))
            idx=m.verts(pts)
            if rings:
                k=rings[-1]
                for i in range(len(pts)-1):
                    col=tile[(i//(5 if hero else 3)+q)%5]
                    m.face(col,(k+i,idx+i,idx+i+1,k+i+1),True)
            rings.append(idx)
        for bottom,top in zip(slope,slope[1:]):
            # Independent underside paneling avoids back-facing tile sheets.
            for a,b in zip(repeat(-1,1,10),list(repeat(-1,1,10))[1:]):
                m.quad(dark,point(a,bottom,-.115),point(b,bottom,-.115),point(b,top,-.115),point(a,top,-.115))
        for i in range(n):
            a,b=-1+2*i/n,-1+2*(i+1)/n
            m.quad(tile[(i+3)%5],point(a,1,-.12),point(b,1,-.12),point(b,1,.014),point(a,1,.014))
            m.quad(teal,point(a,1,-.233),point(b,1,-.233),point(b,1,-.12),point(a,1,-.12))
            m.quad(ochre,point(a,1,-.219),point(b,1,-.219),point(b,1,-.193),point(a,1,-.193))
            if hero:
                # Moulded circular cap and the smaller exposed fly rafter.
                x,y,h=point(-1+2*(i+.30)/n,1,.008)
                ux,uy=rot(0,-1,q)
                m.tube(tile[(i+1)%5],(x,y,h),(x+ux*.062,y+uy*.062,h),.087,9,.084)
                m.tube(ridge,(x+ux*.062,y+uy*.062,h),(x+ux*.076,y+uy*.076,h),.044,8)
                m.tube(red2,point((a+b)/2,.732,-.232),point((a+b)/2,1,-.241),.053,6)
        if not side:
            if hero:
                for k in [-1,1]:
                    for t in [.05,.104,.161,.221,.283,.345,.406,.467]:
                        x,y0,h=point(k,t)
                        foot=height(head,d*shoulder,shoulder)-.123
                        m.box(dark,x+k*.021,y0,(h+foot)*.5,.068,.047,h-foot+.01)
                    # Gilded edge to the bargeboard and a drop below the apex.
                    m.line(ochre,[(p[0]+k*.05,p[1],p[2]-.097) for p in (point(k,t) for t in slope if t<=.50)],.026,6)
                    if not q:
                        x=k*(head+.069)
                        m.box(teal,x,0,z+rise*.64,.159,.167,rise*.694)
                        m.spin(gold,x,0,[(z+rise*.28,.048),(z+rise*.33,.112),(z+rise*.37,.069)],9)
            for sign in [-1,1]:
                pts=[point(sign,t,.107) for t in slope]
                m.line(ridge,pts,.134 if hero else .09,8)
                m.line(tile[2],[point(sign,t,.201 if hero else .145) for t in slope],.065,7)
                for lo,hi in zip(slope,slope[1:]):
                    if lo>=shoulder:continue
                    a,b=point(sign,lo),point(sign,hi)
                    f1=(a[0],a[1],height(head,d*shoulder,shoulder)-.13)
                    f2=(b[0],b[1],height(head,d*shoulder,shoulder)-.13)
                    ps=(a,f1,f2,b)
                    m.quad(red2,*(ps if sign<0 else ps[::-1]))
                if hero:
                    x,y,h=pts[-1]
                    m.spin(ridge,x,y,[(h-.08,.109),(h+.13,.122),(h+.29,.064),(h+.39,.017)],8)
                    for t in [.87,.79,.71]:
                        x,y,h=point(sign,t,.253)
                        m.spin(tile[1],x,y,[(h-.084,.084),(h,.108),(h+.14,.044)],8)
    # Eight horizontal purlins in the principal gates, mirrored around the crown.
    for t in ([.088,.33,.57,.78] if hero else [.105,.47,.767]):
        for s in [-1,1]:
            y=s*t*d;h=height(0.,y,t)
            l=width(t)-.073
            m.tube(red2,(-l,y,h-.258),(l,y,h-.258),.144 if hero else .092,12)
    if hero:
        for x in repeat(-head+.17,head-.17,38):
            for s in [-1,1]:
                pts=[(x,t*d*s,height(x,t*d,t)-.142) for t in [0.,.13,.38,.59,.815]]
                m.line(red,pts,.058,6)

def bracket(m,x,y,z,scale=1.):
    with m.at(x,y,z):
        for i,(a,b,c,d) in enumerate([(.0,.39,.36,.206),(.15,.74,.165,.163),(.26,.17,.56,.135),(.41,.92,.183,.165)]):
            m.box(ink if not i%2 else teal,0,-.084*i*scale,a*scale,b*scale,c*scale,d*scale)
        for k in [-1,1]:
            m.box(ochre,k*.27*scale,-.104*scale,.253*scale,.176*scale,.19*scale,.091*scale)
            m.box(teal,k*.38*scale,-.27*scale,.526*scale,.165*scale,.166*scale,.153*scale)
        m.tube(red2,(0,-.019,.05*scale),(0,-.61*scale,.302*scale),.087*scale,6)
        m.box(ochre,0,-.589*scale,.317*scale,.15*scale,.077*scale,.116*scale)

def painted(m,x,y,z,w,big=True):
    with m.at(x,y,z):
        h=.58 if big else .364
        m.box(ink,0,0,0,w,.288,h)
        for s in [-1,1]:
            m.box(teal,0,0,s*h*.427,w,.305,.052)
            m.box(ochre,0,-.157,s*h*.331,w,.017,.018)
            m.box(teal,s*.332*w,-.151,0,.234*w,.029,.49*h)
            if big:
                for j in range(3):
                    k=(j-1)*.074*w
                    m.tube(gold,(s*.333*w+k,-.167,0),(s*.333*w+k,-.182,0),h*.156,8)
        if big:
            for k in [-1,1]:
                m.line(ochre,[(-w*.223,-.159,0),(-w*.16,-.159,k*h*.222),(w*.16,-.159,k*h*.222),(w*.223,-.159,0)],.014,6)
                m.line(gold,[(-w*.092,-.164,0),(0,-.164,k*.087),(w*.092,-.164,0)],.012,6)
        m.box(red2,0,.003,-h*.54,w,.24,.092)

def post(m,x,y,h,r,col):
    m.box(limestone,x,y,.067,r*3.61,r*3.61,.134)
    m.spin(stones[3],x,y,[(.134,r*1.47),(.177,r*1.58),(.218,r*1.39),(.26,r*1.07)],12)
    m.spin(col,x,y,[(.254,r),(.65*h,r*.977),(h,r*.922)],16)
    m.spin(bronze,x,y,[(.25,r*1.037),(.32,r*1.037)],12)
    m.spin(teal,x,y,[(h-.67,r*1.026),(h-.50,r*1.026)],12)
    m.spin(ochre,x,y,[(h-.669,r*1.034),(h-.643,r*1.034)],12)

def rosette(m,x,y,z,r):
    m.tube(gold,(x,y,z),(x,y-.025,z),r*.25,9)
    for a in repeat(0,tau*7/8,7):
        def pt(angle,rad):return (x+r*rad*cos(angle),y-.018,z+r*rad*sin(angle))
        m.quad(ochre,pt(a,.185),pt(a-.34,.55),pt(a,1.),pt(a+.34,.55))

def plaque(m,x,y,z,w,h):
    m.box(dark,x,y,z,w,.205,h)
    m.box(lapis,x,y-.113,z,w-.105,.044,h-.105)
    for k in [-1,1]:
        for j in range(7):
            rosette(m,x+k*(w/2-.188),y-.159,z+(h-.382)*(j/6-.5),.069)
        for j in range(15):
            u=(j/14-.5)*(w-.71)
            m.tube(ochre,(x+u,y-.138,z+k*(h/2-.173)),(x+u,y-.181,z+k*(h/2-.173)),.035,8,.017)
    for i in range(2):
        for k in [-1,1]:
            m.box(gold,x,y-.146,z+k*(h/2-.064-i*.052),w-.103-i*.098,.033,.038-i*.023)
            m.box(gold,x+k*(w/2-.064-i*.052),y-.146,z,.041-i*.023,.033,h-.102-i*.098)

def script(text,x,y,z,size):
    paths=([getenv('YMY_FONT')] if getenv('YMY_FONT') else [])+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')+glob('/System/Library/Fonts/Supplemental/Songti.ttc')
    if not paths:raise RuntimeError('请把本机可用楷体字体路径设为 YMY_FONT')
    data=bpy.data.curves.new(text,'FONT')
    data.font=bpy.data.fonts.load(paths[0],check_existing=True)
    data.body=text;data.size=size;data.align_x=data.align_y='CENTER'
    data.extrude=.008;data.resolution_u=4
    ob=bpy.data.objects.new(text,data);group(COL).objects.link(ob)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.append(gold)
    obj=bpy.data.objects.new('御门  '+text,me);group(COL).objects.link(obj)
    obj.location=(X+x,y,BASE+z);obj.rotation_euler=(pi/2,0,0)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(data)

def gatehouse(second):
    name='出入贤良门' if second else '大宫门'
    y=Y2 if second else Y1
    a,b=(1.925,3.52) if second else (2.40,3.84)
    w,d,h=(10.57,4.95,.64) if second else (10.785,5.665,.77)
    p=d-.835
    colh=4.42 if second else 4.87
    axes=[-a-2*b,-a-b,-a,a,a+b,a+2*b]
    m=Mesh()
    m.box(mortar,0,0,h*.5-.029,2*w,2*d,h+.032)
    for i in range(2):
        with m.at(a=i*pi/2):
            u,v=(d,w) if i else (w,d)
            for k in [-1,1]:
                for row in range(3):
                    n=round(2*u/1.42)+row%2
                    for j in range(n):
                        m.box(limestone if row==2 else rnd.choice(stones),(j+.5)*2*u/n-u,k*v,h*(row+.5)/3,2*u/n-.006,.177,h/3-.005)
                m.box(limestone,0,k*(v+.055),h-.14,2*u,.165,.045)
    nx,ny=round(w/.315)|1,round(d/.315)
    for j in range(ny):
        for i in range(nx):
            x0=-w+(2*w*i)/nx;y0=-d+(2*d*j)/ny
            m.quad(rnd.choice(flags),(x0+.003,y0+.003,h),(x0+2*w/nx-.003,y0+.003,h),
                   (x0+2*w/nx-.003,y0+2*d/ny-.003,h),(x0+.003,y0+2*d/ny-.003,h))
    for s in [-1,1]:
        run=2.60 if second else (3.25 if s<0 else 2.75)
        span=11.8 if second else (13.10 if s<0 else 13.2)
        n=4 if second else 5
        for i in range(n):
            top=h*(n-i)/n
            v=s*(d+run*(i+.5)/n)
            # Continuous backing shifted towards the gate. The front of each
            # riser is solid stone, with mortar 36 mm behind the joint.
            m.box(mortar,0,v-s*.038,top*.5-.011,span-.014,run/n,top-.004)
            m.box(paving[1],0,v,top/2,2.13,run/n,top)
            for k in [-1,1]:
                length=(span-2.16)/2
                for j in range(3):
                    m.box(paving[(i+j)%4],k*(1.08+(j+.5)*length/3),v,top/2,length/3-.005,run/n-.004,top)
                m.box(limestone,k*(span/2+.123),v,top/2+.018,.244,run/n-.005,top+.036)
    finish(m,name+'  台明与踏跺',0,y)
    m=Mesh()
    for x in axes:
        for v in [-p,-p*.49,p*.49,p]:
            post(m,x,v,colh,.207 if abs(v)==p else .23,cinnabar)
        m.box(red2,x,0,colh+.068,.31,2*p+.54,.319)
        m.box(ink,x,0,colh+.672,.32,2*p*.84,.44)
        for k in [-1,1]:
            m.box(red2,x,k*p*.45,colh+.97,.327,.35,.61)
            m.tube(teal,(x,k*p*.945,colh+.18),(x,k*p*.59,colh+.764),.14,8)
            m.box(ochre,x,k*p*.94,colh+.008,.336,.28,.094)
        m.box(red2,x,0,colh+1.32,.266,p+.24,.29)
    for s in [-1,1]:
        with m.at(a=pi if s>0 else 0):
            for l,r in zip(axes,axes[1:]):
                painted(m,(l+r)/2,-p,colh-.344,r-l)
                for j in range(3):
                    bracket(m,l+j*(r-l)/3,-p,colh+.105,.957)
            bracket(m,axes[-1],-p,colh+.105)
            m.box(ink,0,-p-.304,colh+.68,axes[-1]*2+1.26,.287,.221)
            m.box(ochre,0,-p-.451,colh+.62,axes[-1]*2+1.27,.023,.025)
            # Opaque end bays with front and rear open eave aisles.
            m.box(plaster,axes[-1]-.066,0,colh*.47,.47,p*1.87,colh*.94)
            m.box(plaster,(axes[-1]+axes[-2])/2,0,colh*.47,b,.52,colh*.94)
            m.box(stones[2],(axes[-1]+axes[-2])/2,0,.35,b,.59,.70)
            m.box(dark,axes[-1],0,colh+.11,.34,p*2,.44)
            m.box(red2,axes[-1],0,colh-.373,.386,p*1.989,.57)
            with m.at(axes[-1]+.132,0,colh-.29,pi/2):
                for j in range(3):
                    painted(m,(j-1)*p*2/3,0,0,p*2/3)
                    bracket(m,(j-1)*p*2/3,.095,.357,.816)
            m.box(teal,axes[-1]+.077,0,colh+.302,.557,2*p,.461)
            m.box(ochre,axes[-1]+.342,0,colh+.266,.053,2*p,.031)
    for i in range(1,4):
        l,r=axes[i],axes[i+1]
        center=(l+r)/2
        gap=(r-l)-.65
        m.box(cinnabar,center,0,colh-.48,r-l,.62,.98)
        painted(m,center,-.243,colh-.47,r-l)
        for s in [-1,1]:
            xx=center+s*(gap/2+.117)
            m.box(red2,xx,0,(colh-1.)/2,.248,.43,colh-1.)
            with m.at(center+s*gap/2,.056,0,-s*.079):
                # Open doors: studs face the passage, braces toward the jambs.
                length=gap/2
                H=colh-1.066
                m.box(cinnabar,0,length/2,H/2+.03,.148,length,H)
                for j in range(9):
                    for k in range(9):
                        v=(.088+j*.103)*length;z=.15+k*(H-.24)/8
                        m.tube(gold,(-s*.071,v,z),(-s*.116,v,z),.047,7,.027)
                for j in range(5):
                    m.box(red2,s*.10,length*.5,.21+j*(H-.385)/4,.081,length,.128)
                m.box(bronze,-s*.09,length*.87,1.44,.058,.196,.274)
                for aa in repeat(0,tau*7/8,7):
                    m.tube(gold,(-s*.12,length*.87,1.495),(-s*.145,length*.87+.087*cos(aa),1.495+.079*sin(aa)),.037,6,.016)
                m.line(gold,[(-s*.16,length*.87+.081*cos(t),1.38+.091*sin(t)) for t in repeat(0,2*pi,10)],.016,6)
                m.box(limestone,s*.105,-.27,.234,.395,.58,.468)
    title='良賢入出' if second else '園明圓'
    plaque(m,0,-p-.40,colh-.52,3.46 if second else 3.86,1.18 if second else 1.395)
    script(title,0,y-p-.549,h+colh-.52,.724 if second else .911)
    finish(m,name+'  朱扉门钉与举架',0,y,BASE+h)
    m=Mesh()
    roof(m,w+1.54,d+1.28,colh+.515,2.67 if second else 3.08,axes[-1]-.44,True)
    finish(m,name+'  八檩卷棚歇山',0,y,BASE+h)

def lattice(m,x,y,w,h,T,openleaf=False):
    # 四扇一堂。明间留出两扇，两个侧扇分别开向室内。
    for j in range(4):
        bw=w/4
        corner=x+(j-1.5)*bw
        ajar=openleaf and j in [1,2]
        if ajar:
            k=1 if j==2 else -1
            frame=m.at(x+k*bw,y+bw*.49,0,k*pi/2)
        else:frame=m.at(corner,y)
        with frame:
            m.box(T,0,0,.50,bw-.024,.092,.93)
            m.box(ink,0,-.054,.49,bw-.127,.022,.639)
            m.box(T,0,-.073,.49,bw-.196,.017,.56)
            m.box(paper,0,.018,(h+.97)/2,bw-.05,.028,h-.986)
            for k in [-1,1]:
                m.box(T,k*(bw-.055)/2,0,h*.5,.055,.104,h)
            for z0 in (.97,1.10,h-.122):
                m.box(T,0,-.018,z0,bw-.009,.098,.071)
            for k in [-1,1]:
                m.box(T,k*bw*.184,-.038,(h+1.064)/2,.029,.045,h-1.064)
            for k in range(4):
                v=1.18+(h-1.4)*(k+.5)/4
                m.box(T,(-1)**k*bw*.135,-.04,v,.62*bw,.044,.028)

def offices():
    m=Mesh()
    m.box(mortar,0,0,.10,17.6,8.9,.21)
    m.box(stones[3],0,0,.22,17.54,8.86,.086)
    m.box(flags[2],0,0,.266,17.22,8.58,.032)
    for k in [-1,1]:
        m.box(limestone,0,k*4.63,.072,3.44,.412,.149)
    with m.at(z=.282):
        for k in [-1,1]:
            m.box(lime,k*8.018,0,1.58,.235,4.61,3.19)
            m.box(stones[0],k*8.018,0,.34,.271,4.64,.68)
            for j in range(6):
                x=(j-2.5)*3.2
                post(m,x,k*3.52,3.19,.129,green)
                post(m,x,k*2.24,3.21,.142,green)
                if j<5:
                    with m.at(x+1.6,k*3.52,0,pi if k>0 else 0):
                        painted(m,0,0,2.96,3.20,False)
                        bracket(m,0,0,3.157,.644)
                    with m.at(x+1.60,k*2.24,0,pi if k>0 else 0):
                        m.box(teal,0,0,2.789,3.2,.16,.255)
                        lattice(m,0,0,3.015,2.69,green,j==2)
                m.box(ink,x,0,3.266,.268,7.50,.193)
                m.box(red2,x,0,3.66,.254,5.31,.231)
        # Annexe furniture leaves the central reception aisle open.
        for j in [-2,-1,1,2]:
            xm=j*3.2
            m.box(wood,xm,.40,.784,1.86,.812,.068)
            m.box(red2,xm,.40,.706,1.758,.699,.11)
            for k in [-1,1]:
                for t in [-1,1]:
                    m.box(dark,xm+.78*k,.40+.316*t,.37,.083,.082,.756)
                m.tube(paper,(xm+.161*k,.18,.873),(xm+.161*k,.64,.873),.045,10)
                m.tube(dark,(xm+.161*k,.159,.873),(xm+.161*k,.661,.873),.018,9)
            m.box(wood,xm,1.24,.455,1.02,.385,.064)
            for k in [-1,1]:m.box(red2,xm+.42*k,1.24,.204,.087,.334,.431)
        roof(m,9.28,4.78,3.59,1.891,7.41,False)
    first=finish(m,'五楹  内东朝房',26.9,-536.6,BASE,-pi/2)
    for x,y,a,name in [(-26.9,-536.6,pi/2,'内西朝房'),(20.3,-586.8,-pi/2,'外东朝房'),(-20.3,-586.8,pi/2,'外西朝房'),
                       (20.77,Y2,0,'东顺山值房'),(-20.77,Y2,0,'西顺山值房')]:
        obj=copy(first,x,y,a);obj.name='五楹  '+name

def returns():
    # Outer 19 + 1 corner + 7 and inner 11 + 1 + 6. Door positions in the
    # shortened fronts follow the late plans where legible. Shared bay geometry.
    versions={}
    def bay(opened):
        m=Mesh()
        m.box(stones[1],0,0,.126,3.20,4.93,.258)
        m.box(lime,0,2.15,1.59,3.2,.21,2.88)
        m.box(stones[0],0,2.18,.384,3.2,.24,.603)
        m.box(ink,0,-2.10,2.92,3.20,.18,.291)
        m.box(ochre,0,-2.21,2.924,3.20,.024,.028)
        m.spin(green,-1.5,-2.10,[(.26,.103),(3.06,.096)],9)
        with m.at(z=.256):lattice(m,.095,-1.426,2.99,2.50,red2,opened)
        if opened:m.box(limestone,.096,-2.59,.073,1.94,.36,.145)
        for s in [-1,1]:
            with m.at(a=(pi if s>0 else 0)):
                m.box(teal,0,-2.68,3.071,3.2,.137,.14)
                for a,b in zip([0.,.12,.38,.72],[.12,.38,.72,1.]):
                    def pt(x,t,dz):return (x,-2.801*t,4.35-1.197*(sqrt(t*t+.010)-.10)-.114*t+dz)
                    m.quad(tile[2],pt(-1.60,a,0),pt(-1.60,b,0),pt(1.60,b,0),pt(1.60,a,0))
                    m.quad(dark,pt(-1.60,a,-.075),pt(1.60,a,-.075),pt(1.60,b,-.075),pt(-1.60,b,-.075))
                    for j in range(11):
                        x=(j+.5)/11*3.2-1.6
                        m.quad(tile[0],pt(x-.06,a,.003),pt(x-.06,b,.003),pt(x,b,.064),pt(x,a,.064))
                        m.quad(tile[4],pt(x,a,.064),pt(x,b,.064),pt(x+.06,b,.003),pt(x+.06,a,.003))
        return m
    def row(x,y,n,ang,doors,title):
        u,v=cos(ang),sin(ang)
        for i in range(n):
            at=(i-(n-1)/2)*3.20;key=i in doors
            a,b=x+u*at,y+v*at
            if key in versions:ob=copy(versions[key],a,b,ang)
            else:
                ob=finish(bay(key),title,a,b,BASE,ang);versions[key]=ob
            ob.name=title+' '+str(i+1).zfill(2)
        m=Mesh()
        for k in [-1,1]:
            xx=k*(1.60*n-.068)
            m.box(lime,xx,0,1.69,.165,4.62,2.886)
            m.box(tile[1],xx,0,3.043,.19,5.59,.254)
            for s in [-1,1]:
                m.quad(lime,(xx+.076*k,0,3.1),(xx+.076*k,s*2.44,3.1),(xx+.076*k,s*.967,3.91),(xx+.076*k,0,4.299))
                m.line(ridge,[(xx,2.8*t*s,4.43-1.203*t) for t in [0,.25,.65,1.]],.091,7)
        finish(m,title+'山墙',x,y,BASE,ang)
    for k,label in [(-1,'西'),(1,'东')]:
        row(k*34.,-598.,20,-k*pi/2,[1,4,7,10,13,16,19] if k>0 else [0,3,6,9,12,15,18],label+'外直廊')
        row(k*46.8,-627.6,7,pi,[1,4] if k>0 else [2,5],label+'外转角')
        row(k*35.4,-538.12,12,-k*pi/2,[1,4,7,10],label+'内直廊')
        row(k*46.6,-520.52,6,pi,[1,4],label+'内转角')

def oval(m,mat,x,y,z,a,b,c,n=9,r=7):
    pts=[]
    for i in range(r+1):
        h=pi*(-.497+.994*i/r)
        for j in range(n):
            t=j*tau/n
            pts.append((x+a*cos(t)*cos(h),y+b*sin(t)*cos(h),z+c*sin(h)))
    k=m.verts(pts)
    for i in range(r):
        for j in range(n):
            a0=k+i*n+j;a1=k+i*n+(j+1)%n
            m.face(mat,(a0,a1,a1+n,a0+n),True)

def spiral(m,x,y,z,theta,sense):
    # Cast spiral bosses on the lion's mane. Three-sided section, tapered at its heart.
    last=None
    for i in range(18):
        u=i/17
        t=sense*(1.57+8.97*u)
        rr=.12-.113*u
        rise=.059+sqrt(max(0.,.0138-rr*rr))
        r=.019-.009*u
        def pt(d,h):
            a=(rr+d)*cos(t);b=(rr+d)*sin(t)
            return (x+cos(theta)*a+sin(theta)*(rise+h),y-sin(theta)*a+cos(theta)*(rise+h),z+b)
        base=m.verts([pt(-r,0),pt(r,0),pt(0,r)])
        if last is not None:
            for j in range(3):
                f=(last+j,last+(j+1)%3,base+(j+1)%3,base+j)
                m.face(warm,f if sense<0 else f[::-1],True)
        last=base

def lions():
    # Sculptural studies of the post-1763 pair. Dimensions include paws and manes.
    for sign in [-1,1]:
        m=Mesh()
        for z,h,w,d,col in [(.072,.164,2.02,2.57,limestone),(.202,.10,1.88,2.40,stones[1]),(.385,.288,1.697,2.15,limestone),
                              (.565,.089,1.847,2.31,stones[3]),(.666,.134,1.96,2.44,limestone),(.75,.096,2.04,2.56,paving[0])]:
            m.box(col,0,0,z,w,d,h)
        for k in [-1,1]:
            for j in range(9):
                with m.at(x=(j-4)*.18,y=k*1.113,z=.36,a=pi/4):
                    m.box(stones[1],0,0,0,.114,.12,.182)
        with m.at(z=.80):
            def bulge(x,y,z,a,b,c,col=patina):oval(m,col,x,y,z,a,b,c,12,8)
            bulge(0,.25,.94,.586,.657,.824)
            bulge(0,-.12,1.284,.637,.56,.633)
            for s in [-1,1]:
                bulge(s*.491,.375,.526,.333,.48,.467)
                bulge(s*.521,.48,.154,.304,.429,.161)
                m.tube(patina,(s*.415,-.186,1.22),(s*.448,-.567,.228 if s==sign else .447),.220,11,.146)
                lift=0 if s==sign else .381
                bulge(s*.44,-.673,.155+lift,.238,.294,.146)
                for i in range(-2,3):bulge(s*.445+i*.071,-.894,.122+lift,.059,.099,.092)
                for i in range(7):
                    bulge(s*.60,-.319+i*.14,.882+.094*sin(i*.91),.086,.122,.146,bronze)
            if sign>0:
                bulge(-.44,-.69,.22,.24,.247,.22,bronze)
                for i in range(6):
                    with m.at(-.44,-.69,.22,a=pi*i/6):
                        m.line(patina,[(0,.247*cos(t),.226*sin(t)) for t in repeat(0,tau,12)],.013,5)
            else:
                bulge(.435,-.701,.251,.211,.218,.229)
                bulge(.482,-.892,.181,.175,.154,.16,bronze)
            bulge(0,-.278,1.848,.529,.492,.487)
            for j in range(5):
                h=1.61+j*.148
                for t in repeat(-2.18+j*.14,2.18-j*.14,12):
                    a=.606-.041*abs(j-2)
                    b=.532-.037*abs(j-2)
                    x=sin(t)*a;y=-.204+cos(t)*b
                    oval(m,reed,x,y,h,.147,.141,.144,8,6)
                    oval(m,patina,x+sin(t)*.063,y+cos(t)*.063,h+.007,.118,.117,.12,8,6)
                    spiral(m,x,y,h,t,1 if t>0 else -1)
            for s in [-1,1]:
                bulge(.491*s,-.497,2.116,.19,.164,.208)
                bulge(.471*s,-.586,2.112,.129,.11,.131,reed)
                spiral(m,s*.474,-.518,2.119,2.69*s,s)
                for j in range(4):
                    m.line(warm,[(s*(.052+.39*t),-.786+.135*t*t,2.106+.029*j+.066*sin(4.2*t)-t*.062) for t in repeat(0,1,7)],.016,5)
                    m.line(warm,[(s*(.251+.251*t),-.931+.235*t*t,1.818-.031*j-.066*sin(3.4*t)+t*.094) for t in repeat(0,1,6)],.014,5)
                bulge(s*.217,-.711,1.97,.166,.117,.112,bronze)
                bulge(s*.224,-.796,1.97,.091,.073,.084,patina)
                bulge(s*.223,-.852,1.977,.048,.028,.047,dark)
                bulge(s*.259,-.712,2.071,.221,.088,.073)
                bulge(s*.197,-.812,1.806,.206,.147,.144)
                m.tube(paving[2],(s*.221,-.868,1.744),(s*.193,-.873,1.598),.041,7,.003)
                bulge(s*.398,-.628,1.707,.125,.126,.197)
                bulge(.074*s,-.953,1.868,.044,.026,.031,reed)
                bulge(.25*s,-.735,1.50,.131,.094,.067,patina)
                bulge(s*.09,-.978,1.889,.029,.023,.013,warm)
                for i in range(5):
                    x=.112+.05*i
                    bulge(s*x,-.937+.022*cos(i*2.1),1.826+i*.008,.015,.012,.014,reed)
                # Relief follows the tapered foreleg instead of a separate straight overlay.
                start=Vector((s*.415,-.186,1.22))
                limb=Vector((s*.448,-.567,.228 if s==sign else .447))-start
                normal=limb.cross(Vector((1,0,0))).normalized()
                tangent=normal.cross(limb).normalized()
                for j in range(4):
                    def mark(t):
                        a=s*(.21+.161*j+.129*sin(10.4*t))
                        return tuple(start+limb*t+(normal*cos(a)+tangent*sin(a))*(.215-.074*t))
                    m.line(warm,[mark(t) for t in repeat(.094,.82,9)],.011,5)
            bulge(0,-.844,1.875,.156,.12,.097,bronze)
            bulge(0,-.85,1.608,.172,.078,.038,reed)
            bulge(0,-.749,1.669,.323,.152,.159,dark)
            bulge(0,-.782,1.555,.337,.147,.103)
            for i in range(9):
                t=(i-4)*.195
                bulge(.64*sin(t),-.127-.592*cos(t),1.439-.164*cos(t),.062,.068,.073)
            m.spin(reed,0,-.746,[(.894,.031),(.99,.141),(1.14,.089),(1.21,.035)],10)
            for z,r in [(.981,.131),(1.018,.136),(1.106,.107)]:m.spin(warm,0,-.746,[(z-.011,r),(z+.012,r)],12)
            for t in repeat(0,tau,9):
                x=.079*cos(t);y=-.746+.079*sin(t)
                m.line(warm,[(x,y,1.187),(x*1.8,y+(y+.746)*.75,1.01),(x*.79,y,.932)],.012,5)
            m.line(patina,[(.36*sin(t),.91-.089*cos(t),.76+.364*cos(t)) for t in repeat(0,1.87*pi,18)],.108,8)
        finish(m,'烧古铜狮  '+('东' if sign>0 else '西'),sign*8.34,Y1-7.47)

def build():
    rnd.seed(1737)
    grade();yard();gatehouse(False);gatehouse(True);walls();offices();returns();lions()
    return group(COL)
