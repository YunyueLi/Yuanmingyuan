# SPDX-License-Identifier: GPL-3.0-or-later
from math import hypot
"""海岳开襟  咸丰末年格局。米制，覆瓦、木作、装修、楼梯均为实体几何。"""
from math import tau
from glob import glob
from os import getenv
from craft import *
from gate import bracket,painted,post,plaque,rosette
from atlas.terrain import CONTROLS

COL='21  海岳开襟'
X,Y=CONTROLS['landmarks']['海岳开襟']
LOWER,UPPER=1.65,3.45
LEVELS=(3.93,10.41,15.45)
rand=random.Random(1858)
white=material('海岳  玉石','D5CDBB',.55,0,5,.0014,.22)
blue=material('海岳  藻青','154056',.44,0,10,.0007,.32,(.12,1,1),.09)
lac=material('海岳  朱漆','A03522',.36,0,14,.00036,.26,(1,1,.11),.21)
eave=[material('海岳  绿琉璃'+str(i),c,.287,.043,6,.0012,.29,coat=.344) for i,c in enumerate(['165546','105244','1C5740','114536'])]
amber=[material('海岳  黄琉璃'+str(i),c,.321,.026,5,.0012,.26,coat=.343) for i,c in enumerate(['AA6818','C38426','AC7620','BC7519'])]
paving=[material('海岳  石甬路'+str(i),c,.634,0,4,.0024,.23) for i,c in enumerate(['AE9E86','B3A895','A89D88','AC9B83'])]
woodfloor=material('海岳  地板','835938',.467,0,18,.00056,.44,(.031,1,1))
earth=material('海岳  松下壤','625C3B',.853,0,2,.008,.45)
reed=material('海岳  素幔','D5B47B',.73,0,44,.0004,.25)
bs(reed).inputs['Sheen Weight'].default_value=.32

def emit(m,name,x=0,y=0,z=0,a=0):
    return place(m.finish(COL,name),X+x,Y+y,z,a)

def copy(ob,x,y,z,a):
    return place(ob,X+x,Y+y,z,a,True)

def prepare():
    # The original hydrological map places an irregular bank under the measured round altar.
    g=bpy.context.scene.objects.get('三园  地形与河床')
    if not g:return
    for v in g.data.vertices:
        x,y,z=v.co
        if abs(x-X)<56 and abs(y-Y)<56 and hypot(x-X,y-Y)<55:
            v.co.z=min(z,-.748)
    g.data.update()

def rail(m,p,q,n,base=0,rise=0,wooden=False,shared=False):
    length=hypot(q[0]-p[0],q[1]-p[1])
    d=length/n
    W=red2 if wooden else white
    A=ochre if wooden else limestone
    with m.at(*p,base,atan2(q[1]-p[1],q[0]-p[0])):
        for j in range(n+1):
            h=rise*j/n
            x=j*d
            if shared and j==n:break
            m.box(W,x,0,h+.491,.176,.176,.994)
            m.box(A,x,0,h+.913,.222,.222,.146)
            m.spin(W,x,0,[(h+.977,.101),(h+1.042,.085),(h+1.103,.121),(h+1.186,.063),(h+1.216,.025)],7)
            if j==n:continue
            for hh,r in [(.851,.072),(.169,.087)]:
                m.tube(W,(x,0,h+hh),(x+d,0,h+hh+rise/n),r,7)
            if not wooden:
                m.tube(A,(x,0,h+.066),(x+d,0,h+.066+rise/n),.104,6)
            for i in range(1,5):
                dx=d*i/5;z=h+rise/n*i/5
                m.box(W,x+dx,0,z+.513,.081,.086,.66)
                m.box(A,x+dx,0,z+.386,.114,.128,.218)
            if not wooden:
                for i in range(3):
                    u=x+(i+1.5)*d/5
                    m.box(W,u,0,h+.341+rise/n*((u-x)/d),d*.219,.07,.196)

def tread(m,lo,hi,y0,y1,w,n):
    for i in range(n):
        t=(i+1)/n
        h=lo+(hi-lo)*t
        y=y0+(y1-y0)*(t-.5/n)
        m.box(limestone,0,y,(lo+h)/2-.084,w,(y1-y0)/n+.005,h-lo+.007)
        m.box(white,0,y,h-.044,w+.019,(y1-y0)/n+.018,.088)

def site():
    m=Mesh()
    for j,(r,z,b,gap,n) in enumerate([(39.,LOWER,-.81,9.45,25),(31.30,UPPER,LOWER,2.737,24)]):
        # Lithic plinths built up in projected radial courses. Recessed sandstone joints.
        m.spin(stones[2],0,0,[(b-.037,r-.09),(z-.048,r-.09)],192,False)
        for k in range(5):
            lo=b+(z-.128-b)*k/5
            hi=b+(z-.128-b)*(k+1)/5
            for i in range(122):
                a=(i+.5*(k%2))*tau/122
                with m.at(r*sin(a),-r*cos(a),0,a):
                    m.box(stones[(k+i)%5],0,.08,(lo+hi)/2,.996*tau*r/122,.18,hi-lo-.014)
        m.spin(white,0,0,[(z-.226,r+.017),(z-.13,r+.106),(z-.061,r+.082),(z-.034,r+.024)],192,False)
        m.spin(paving[0],0,0,[(z-.076,r-.659),(z-.009,r-.659)],168,False)
        # Paving sectors are independent strips of shortened trapezoidal flags.
        for f in range(7 if j==0 else 27):
            R=r-f*1.13
            nflag=4*max(5,round(R*pi/3.4))
            def pt(t,k):return ((R-k)*sin(t),(R-k)*cos(t),z)
            for i in range(nflag):
                a=tau*(i+.3*(f%2))/nflag+.006/R;a1=a+tau/nflag-.012/R
                m.quad(white if not f else rand.choice(paving),pt(a,.005),pt(a,1.126),pt(a1,1.126),pt(a1,.005))
        gapangle=math.asin(gap/(r-.366))
        for v in range(4):
            def edge(i):
                a=v*pi/2+gapangle+(pi/2-2*gapangle)*i/n
                return ((r-.366)*sin(a),-(r-.366)*cos(a))
            for k in range(n):
                rail(m,edge(k),edge(k+1),1,z,shared=(k<n-1))
    emit(m,'双重圆坛  白石栏与辐射铺地')
    m=Mesh()
    # No shore bridge is shown on the late-Qing-period ground plan.
    m.box(stones[0],0,-43.008,.267,19.682,10.614,2.554)
    m.box(limestone,0,-43.008,1.543,19.873,10.618,.166)
    for i in range(10):
        for j in range(6):
            m.box(paving[(i+2*j)%4],(i-4.5)*1.972,-39.812-.798*j,1.611,1.955,.788,.078)
    m.box(white,0,-46.238,1.573,19.78,4.34,.156)
    tread(m,.025,LOWER,-52.076,-48.293,6.36,10)
    tread(m,LOWER,UPPER,-35.341,-31.185,4.762,10)
    for s in [-1,1]:
        rail(m,(s*9.546,-47.965),(s*9.546,-37.445),6,LOWER)
        rail(m,(s*9.546,-47.965),(s*3.197,-47.965),4,LOWER)
        rail(m,(s*2.409,-35.341),(s*2.409,-31.185),3,LOWER+.124,1.683)
        m.box(stones[4],s*3.372,-50.147,.156,.399,4.101,.789)
        m.spin(white,s*3.372,-51.917,[(.534,.196),(.724,.158),(.831,.207),(.944,.163)],10)
        for j in range(4):
            z=.341+j*.372
            m.box(stones[(j+2)%4],s*3.372,-51.79+j*1.039,z-.19,.529,1.044,.46)
    ob=emit(m,'四面码头  台阶与御舟泊岸')
    for a in range(1,4):copy(ob,0,0,0,a*pi/2)

def ornament(m,x,y,z,r,mat):
    with m.at(x,y,z):
        m.spin(mat,0,0,[(-r,.7*r),(0.,r),(.65*r,r),(1.24*r,.57*r),(1.79*r,.225*r)],8)
        m.spin(gold,0,0,[(.19*r,r*1.029),(.359*r,r*.989)],8)

def glazed_ring(m,half_x,half_y,w,d,z,rise,bend=.513,hero=False):
    """Hip skirt around a clear rectangular opening for the next storey."""
    for q in range(4):
        W,D,u,v=(half_x,half_y,w,d) if q%2==0 else (half_y,half_x,d,w)
        def point(a,t,h=0):
            x=a*(u+(W-u)*t);y=-v-(D-v)*t
            z1=z+rise*(1-t)*(1.-.421*t)+bend*abs(a)**6*t*t
            return (*rot(x,y,q),z1+h)
        n=max(16,round(2*W/(.234 if hero else .278)))
        slope=[.0,.13,.29,.45,.62,.738,.839,.927,1.] if hero else [0.,.24,.47,.71,.853,1.]
        part=[(0,.014),(.158,.064),(.337,.079),(.526,.041),(.63,.011)] if hero else [(0,.011),(.279,.074),(.593,.011)]
        # Lapped ceramic tile courses. Slightly raised spouts cast a lip shadow on the next tile.
        courses=max(4,round(hypot(D-v,rise)/(.285 if hero else .335)))
        slope=[j/courses for j in range(courses+1)]
        rows=[(0.,0.)]
        for j in range(courses):
            rows.extend([((j+.969)/courses,.017),((j+1)/courses,.0)])
        prev=None
        for t,lip in rows:
            row=[point(-1.+(i+a)*2/n,t,h+lip) for i in range(n) for a,h in part]+[point(1,t,.014+lip)]
            start=m.verts(row)
            if prev!=None:
                for i in range(len(row)-1):
                    j=i//len(part)
                    mat=eave if t>.86 or j<3 or j>=n-3 else amber
                    m.face(mat[(q+j*7+int(t*courses)*13+(j*17+int(t*courses)*7)%13)%4],(prev+i,start+i,start+i+1,prev+i+1),True)
            prev=start
        for a,b in zip(slope,slope[1:]):
            for j in range(12):
                u0=j/6-1;u1=u0+1/6
                m.quad(red2,point(u0,a,-.113),point(u1,a,-.113),point(u1,b,-.113),point(u0,b,-.113))
        for j in range(n):
            a=j*2/n-1;b=a+2/n
            for mat,top,bottom in [(eave[0],.028,-.114),(blue,-.114,-.211),(ochre,-.211,-.238)]:
                m.quad(mat,point(a,1,top),point(a,1,bottom),point(b,1,bottom),point(b,1,top))
            p=point(a+.61/n,1,.01);dx,dy=rot(0,-1,q)
            pt=lambda d:(p[0]+d*dx,p[1]+d*dy,p[2])
            near=hero and abs(W-9.47)<.01
            m.tube(eave[(j+q)%4],p,pt(.048 if near else .064),.079 if near else .085,24 if near else 8)
            if hero and not near:m.tube(amber[2],pt(.064),pt(.073),.042,7)
            if hero or j%2==0:m.tube(lac,point((a+b)*.5,.66,-.192),point((a+b)*.5,1,-.251),.054,24 if near else 6)
        for h,r,mat in [(.127,.132,eave[1]),(.242,.072,eave[3])]:
            m.line(mat,[point(1.,t,h) for t in slope],r,8)
        for t in [.811,.884,.949,1.]:
            ornament(m,*point(1,t,.347),.106 if t==1 else .082,eave[0])
        m.tube(ochre,point(1,.963,-.197),point(1,.963,-.425),.014,5)
        x,y,h=point(1,.963,-.606)
        m.spin(bronze,x,y,[(h,.118),(h+.042,.102),(h+.141,.077),(h+.199,.031)],10)
        m.spin(gold,x,y,[(h-.156,.032),(h+.015,.012)],6)

def crown(m,w,d,z,rise,cross=False):
    """Upper half of a hip-and-gable roof, or the four valleys of a cross ridge."""
    def profile(t):return z+rise*(1-t)*(.993-.231*t)
    # Each triangular face meets its neighbour on x=±y. No mutually penetrating roofs.
    for q in ([0,1,2,3] if cross else [0,2]):
        for k in [-1,1]:
            steps=13
            for j in range(steps):
                a=j/steps;b=(j+1)/steps
                def ps(t,x,h=0):
                    return (*rot(k*(-w+x*w*(1-t if cross else 1)),-t*d,q),profile(t)+h)
                for i in range(11):
                    A,B=i/11,(i+1)/11
                    vs=[ps(a,A),ps(b,A),ps(b,B),ps(a,B)]
                    if cross and j==steps-1:vs.pop(2)
                    if k<0:vs.reverse()
                    start=m.verts(vs)
                    m.face(eave[i%4] if j==steps-1 or i<2 else amber[i%4],tuple(range(start,start+len(vs))),True)
                if not cross:
                    p=lambda t,h:(*rot(-w*k,-d*t,q),h)
                    m.quad(lac,p(a,profile(a)),p(b,profile(b)),p(b,z-.082),p(a,z-.082))
            # Bargeboards and glazed vertical tile courses at the gable ends.
            pts=[ps(j/steps,0,.056) for j in range(steps+1)]
            m.line(eave[0],pts,.111,8)
            m.line(ochre,[(x,y,h-.123) for x,y,h in pts],.034,6)
            for i in range(1,15):
                a=i/15
                if cross:
                    def p(t):return (*rot(k*w*a,-d*t,q),profile(t)+.028)
                    m.line(amber[i%4] if a<.86 else eave[1],[p(a*j/5) for j in range(6)],.046,6)
                else:
                    m.line(amber[i%4] if a<.86 else eave[1],[ps(t,a,.03) for t in repeat(0,1,6)],.046,6)
            if cross:
                for i in range(10):
                    a=i/10;b=(i+1)/10
                    p=lambda t,h:(*rot(k*w,-d*t,q),h)
                    m.quad(lac,p(a,profile(a)),p(b,profile(b)),p(b,z-.054),p(a,z-.054))
        if cross or not q:
            x,y=rot(w,0,q)
            m.tube(eave[0],(0,0,profile(0)+.128),(x,y,profile(0)+.128),.188,10)
    for q in ([0,1,2,3] if cross else [0,2]):
        with m.at(a=q*pi/2):
            m.box(eave[1],w/2,0,profile(0)+.224,w,.354,.41)
            m.box(amber[0],w/2,0,profile(0)+.21,w,.369,.07)
            for j in range(8):
                x=w*(j+.5)/8
                m.tube(gold,(x,-.176,profile(0)+.225),(x,-.193,profile(0)+.225),.044,8)
            x=w-.162;h=profile(0)
            m.spin(eave[0],x,0,[(h-.05,.241),(h+.311,.283),(h+.695,.204),(h+.81,.076)],11)
            m.line(eave[1],[(x-.289,0,h+.366),(x-.459,0,h+.565),(x-.352,0,h+.719),(x,0,h+.817),(x+.164,0,h+1.061)],.082,8)
            with m.at(w+.028,0,z,pi/2):
                m.box(blue,0,0,rise*.457,.16,.13,.93*rise)
                ornament(m,0,0,-.06,.145,amber[0])
                for k in [-1,1]:
                    for j in range(1,9):
                        u=j/9
                        ht=profile(u)-z
                        m.box(red2,k*u*d,.012,.49*ht,.035,.062,ht)
                        if cross:
                            m.tube(teal,(k*u*d,-.014,ht-.123),(k*u*d,-.082,ht-.123),.086,7)
                            m.tube(ochre,(k*u*d,-.081,ht-.123),(k*u*d,-.098,ht-.123),.046,7)
                m.box(blue,0,0,.029,2*d,.136,.132)
                m.box(ochre,0,-.073,.063,2*d,.024,.039)
    if cross:
        h=profile(0)+.271
        m.spin(gold,0,0,[(h,.43),(h+.193,.463),(h+.366,.216),(h+.59,.343),(h+.84,.221),(h+1.133,.057)],19)

def plaque_text(words,x,y,z,angle,size):
    paths=([getenv('YMY_FONT')] if getenv('YMY_FONT') else [])+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')+glob('/System/Library/Fonts/Supplemental/Songti.ttc')
    if not paths:raise RuntimeError('请指定本地楷体路径 YMY_FONT')
    data=bpy.data.curves.new(words,'FONT')
    data.font=bpy.data.fonts.load(paths[0],check_existing=True)
    data.body=words[::-1];data.size=size
    data.align_x=data.align_y='CENTER'
    data.extrude=.009;data.resolution_u=4
    ob=bpy.data.objects.new(words,data);group(COL).objects.link(ob)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.append(gold)
    out=bpy.data.objects.new('额  '+words,me);group(COL).objects.link(out)
    out.location=(X+x,Y+y,z);out.rotation_euler=(pi/2,0,angle)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(data)

def panels(m,w,h,mode,rich=False):
    # Recessed sash with sill, paper infill, carved centre panels and opened leaves.
    n=6 if w>3.32 else 4
    pitch=(w-.186)/n
    for i in range(n):
        x=pitch*(i+.5-n/2)
        k=1 if x>0 else -1
        pivot=mode=='pass' and abs(x)<min(pitch*1.512,1.07)
        if mode=='view' and abs(x)<min(pitch*1.52,1.13):continue
        if pivot and abs(x)<pitch:continue
        with m.at(pitch*1.91*k,.48*pitch,0,k*pi/2) if pivot else m.at(x,0):
            m.box(lac,0,0,.528,pitch-.006,.087,1.017)
            m.box(red2,0,-.054,.52,pitch-.115,.055,.819)
            m.box(red,0,-.093,.52,pitch-.159,.023,.773)
            if rich:
                rosette(m,0,-.115,.526,.119)
                m.tube(bronze,(.286*pitch*k,-.072,1.036),(.286*pitch*k,-.15,1.036),.041,7)
            m.box(paper,0,.014,(h+1.02)/2,pitch-.01,.022,h-1.038)
            for c in [-1,1]:
                m.box(lac,c*(pitch-.046)/2,0,h*.5,.043,.087,h)
                m.box(red,c*pitch*.168,-.017,(h+1)/2,.021,.034,h-1.012)
            for z in [1.022,1.188,h-.137,h-.029]:
                m.box(lac,0,-.014,z,pitch-.004,.089,.064)
            for j in range(5):
                z=1.243+(h-1.48)*(j+.5)/5
                m.box(red2,0,-.012,z,pitch,.033,.023)
                if not rich:continue
                for s in [-1,1]:
                    m.box(lac,s*pitch*.103,-.043,z+.058,.017,.034,.139)
                    m.box(lac,s*pitch*.249,-.043,z+.123,pitch*.304,.036,.019)
    if mode=='view':
        m.box(lac,0,0,.147,w,.153,.227)
        m.box(lac,0,0,.924,w,.182,.119)
        for j in range(-3,4):
            x=.265*j
            m.spin(red,x,0,[(.171,.052),(.406,.072),(.634,.031),(.78,.072),(.924,.048)],8)
    for z in [h+.025,h+.264]:
        m.box(red2,0,.015,z,w,.236,.147)
    m.box(blue,0,.016,h+.144,w,.207,.152)
    for j in range(9):
        x=(j-4)*(w-.15)/9
        m.box(ochre,x,-.116,h+.153,.086,.052,.094)

def portal(m,w,d,grid_x,grid_y,h,r,ornate,open_sides=()):
    """Wall plane on each edge. Grid includes first and final column."""
    for q in range(4):
        grid=grid_x if not q%2 else grid_y
        depth=d if not q%2 else w
        with m.at(a=q*pi/2):
            for j,(a,b) in enumerate(zip(grid,grid[1:])):
                with m.at((a+b)/2,-depth):
                    mode='light'
                    if a<0<b and q in open_sides:mode='pass'
                    if a<0<b and 4+q in open_sides:mode='view'
                    panels(m,b-a,h-.535,mode,ornate)
                    painted(m,0,0,h-.133,b-a,False)
            for x in grid[:-1]:
                m.spin(lac,x,-depth,[(0,r),(.184,r*1.121),(.377,r),(h-.156,r*.959),(h,r)],10)
                m.spin(ochre,x,-depth,[(.207,r*1.139),(.269,r*1.146)],9)

def colonnade(m,grid_x,grid_y,h,r,hero=False):
    for q in range(4):
        grid=grid_x if not q%2 else grid_y
        dep=grid_y[-1] if not q%2 else grid_x[-1]
        with m.at(a=q*pi/2):
            for j,(a,b) in enumerate(zip(grid,grid[1:])):
                post(m,a,-dep,h-.462,r,lac)
                painted(m,(a+b)/2,-dep,h-.78,b-a,hero)
                bracket(m,a,-dep,h-.433,.844)
                if b-a>2.53:bracket(m,(a+b)/2,-dep,h-.44,.832)
                for k in [-1,1]:
                    with m.at((a+b)*.5+k*((b-a)*.5-r),-dep):
                        m.tube(blue,(0,0,h-1.404),(-k*.468,0,h-1.),.099,6)
                        m.tube(ochre,(0,-.086,h-1.404),(-k*.468,-.086,h-1.),.021,5)
                m.tube(lac,(a,-dep,h-.132),(b,-dep,h-.132),.156,9)
                if hero:
                    m.box(ink,(a+b)/2,-dep,h-.049,b-a,.241,.133)
                    for k in [-1,1]:m.box(ochre,(a+b)/2,-dep+k*.105,h-.085,b-a,.068,.034)
            m.box(red2,0,-dep+.755,h+.284,2*grid[-1],1.647,.101)

def stone_base(m,w,d,h,entries=(0,2),twidth=3.31):
    m.box(stones[3],0,0,-(h+.152)/2,2*w,2*d,h+.049)
    m.box(limestone,0,0,-.14,2*w+.151,2*d+.151,.241)
    nx,ny=round(2*w/.772),round(2*d/.772)
    for j in range(nx):
        for k in range(ny):
            u0,u1=2*j*w/nx-w+.004,2*(j+1)*w/nx-w-.004
            v0,v1=2*k*d/ny-d+.004,2*(k+1)*d/ny-d-.004
            m.quad(rand.choice(flags), (u0,v0,0),(u1,v0,0),(u1,v1,0),(u0,v1,0))
    for q in entries:
        dep=w if q%2 else d
        with m.at(a=q*pi/2):
            tread(m,-h,0,-dep-1.085,-dep+.033,twidth,3)
            for k in [-1,1]:
                x=k*twidth*.5
                m.tube(limestone,(x,-dep-1.06,-h+.129),(x,-dep-.023,.027),.131,6)

def suspended_floor(m,r):
    # Solid floor and ceiling grids cut around the stair void.
    def patch(x0,x1,y0,y1):
        w=x1-x0;d=y1-y0;cx=(x0+x1)*.5;cy=(y0+y1)*.5
        m.box(blue,cx,cy,-.177,w,d,.257)
        for i in range(round(d/.311)):
            dy=d/round(d/.311);y=y0+dy*(i+.5)
            m.box(woodfloor,cx,y,-.036,w,dy-.005,.072)
        for i in range(round(d/.859)+1):
            y=y0+d*i/round(d/.859)
            m.box(lac,cx,y,-.327,w,.07,.084)
        for i in range(max(1,round(.98*w))+1):
            x=x0+w*i/max(1,round(.98*w))
            m.box(ochre,x,cy,-.332,.048,d,.075)
    patch(-r,r,-r,-2.428)
    patch(-r,r,2.741,r)
    patch(-r,-3.948,-2.428,2.741)
    patch(-1.507,r,-2.428,2.741)
    for x in [-3.949,-1.506]:
        m.box(red2,x,.145,-.301,.127,5.319,.333)
    m.box(red2,-2.706,-2.473,-.25,2.441,.081,.234)
    for x in [-3.938,-1.509]:
        rail(m,(x,-2.428),(x,2.742),4,0,wooden=True)
    rail(m,(-3.933,2.742),(-1.514,2.742),2,0,wooden=True)

def stair(m,n):
    run=3.96;h=.18*n
    for j in range(2):
        x=-3.316 if not j else -2.139
        y=1.530 if j else -2.43
        sign=-1 if j else 1
        for i in range(n):
            z=j*h+.18*(i+1)
            y0=y+sign*run*(i+.5)/n
            m.box(wood,x,y0,z-.043,1.162,run/n+.038,.086)
            m.box(red2,x,y0-sign*run/n*.49,z-.108,1.141,.048,.168)
            m.box(ochre,x,y0-sign*run/n*.511,z-.041,1.147,.031,.012)
            if i%2==0:
                for k in [-1,1]:
                    a=x+k*.546
                    m.spin(lac,a,y0,[(z-.114,.043),(z+.45,.031),(z+.52,.052),(z+.756,.043)],7)
        for k in [-1,1]:
            xx=x+k*.556
            m.tube(red2,(xx,y,j*h-.06),(xx,y+run*sign,(j+1)*h-.06),.113,6)
            m.tube(lac,(xx,y,j*h+.879),(xx,y+run*sign,(j+1)*h+.879),.071,9)
    m.box(wood,-2.722,2.113,h-.095,2.406,1.213,.191)
    for y in [1.602,2.629]:
        for x in [-3.821,-1.603]:
            m.spin(red,x,y,[(0,.091),(h,.085)],9)
    rail(m,(-3.918,2.657),(-1.53,2.657),2,h,wooden=True)
    for x in [-3.919,-1.53]:rail(m,(x,1.495),(x,2.652),1,h,wooden=True)

def tower():
    m=Mesh()
    inner=[-5.7,-1.9,1.9,5.7]
    out=[-7.7,*inner,7.7]
    stone_base(m,8.375,8.375,.48,(0,1,2,3))
    colonnade(m,out,out,5.061,.201,True)
    portal(m,5.70,5.70,inner,inner,4.84,.165,True,[0,1,2,3])
    for x in [-1.332,1.923]:
        for y in [-1.9,1.9]:
            post(m,x,y,6.097,.163,red)
    for y in [-3.77,3.77]:
        m.box(red2,0,y,5.92,11.53,.285,.409)
    for y in [-1.9,1.9]:
        m.box(red2,.289,y,5.94,3.404,.317,.403)
        painted(m,.289,y,5.652,3.299,True)
    for x in [-1.034,1.034]:
        m.box(dark,x,1.729,5.63,.098,.324,.842)
    for q in range(4):
        with m.at(a=q*pi/2):
            m.box(blue,0,-5.708,5.567,11.42,.244,1.455)
            m.box(ochre,0,-5.833,5.192,11.41,.024,.052)
            m.box(ochre,0,-5.833,5.929,11.41,.024,.052)
            m.box(lac,0,-6.676,5.08,11.49,1.979,.116)
            for j in range(-5,6):rosette(m,j*.963,-5.859,5.582,.223)
    plaque(m,0,-7.964,3.89,3.208,1.113)
    plaque(m,0,1.578,5.325,3.139,1.018)
    emit(m,'海岳开襟  重台、五间外檐与中堂',0,0,LEVELS[0])
    plaque_text('海嶽開襟',0,-8.147,LEVELS[0]+3.89,0,.722)
    plaque_text('高明精粹',0,1.393,LEVELS[0]+5.325,0,.716)
    for i,z in enumerate(LEVELS[1:]):
        m=Mesh()
        r=5.75 if not i else 4.25
        h=5.04 if not i else 3.729
        grid=[-r,-1.916,1.916,r]
        suspended_floor(m,r+.087)
        portal(m,r,r,grid,grid,h-1.173 if not i else h-.35,.154,True,[4,5,6])
        for q in range(4):
            with m.at(a=q*pi/2):
                a=h-1.173 if not i else h-.35
                for x in grid[:-1]:bracket(m,x,-r,a+.129,.876)
                m.box(lac,0,-r,a+.277,r*2,.231,.624)
                m.box(blue,0,-r-.094,a-.044,r*2,.139,.143)
                for x in grid:m.spin(lac,x,-r,[(a-.013,.149),(a+.462,.157)],10)
                if not i:
                    m.box(lac,0,-r-.228,.213,r*2+.629,.474,.251)
                    m.box(lac,0,-r-.366,.952,r*2+.739,.14,.095)
                    for k in range(41):
                        x=r*(k/20-1.)
                        m.spin(lac,x,-r-.361,[(.211,.048),(.544,.071),(.729,.033),(.884,.066),(.962,.038)],7)
        if i:
            m.box(blue,0,0,h+.237,8.726,8.726,.224)
            for k in range(11):
                x=(k-5)*.852
                m.box(lac,x,0,h+.098,.064,8.573,.135)
                m.box(ochre,0,x,h+.101,8.573,.056,.102)
        emit(m,'海岳开襟  '+('二层琵琶栏' if not i else '三层高阁'),0,0,z)
    for i,n in enumerate([18,14]):
        m=Mesh();stair(m,n)
        emit(m,'西梯  '+('上二层' if not i else '上三层'),0,0,LEVELS[i])
    for r,u,z,dh,name in [(9.47,5.61,5.031,1.461,'下檐'),(7.532,4.135,10.482,1.653,'中檐'),(5.843,3.244,15.244,1.946,'十字脊')]:
        m=Mesh()
        glazed_ring(m,r,r,u,u,z,dh,.683,True)
        if name=='十字脊':crown(m,u,u,z+dh-.031,2.655,True)
        emit(m,'海岳开襟  '+name,0,0,LEVELS[0])

def wing(big):
    # South and north have five bays, projecting three bays in front.
    # The side halls each have three bays inside the open colonnade.
    r=20.104 if big else 22.567
    iy=2.052 if big else 1.717
    grid=[-7.102,-4.515,-1.9,1.9,4.515,7.102] if big else [-5.052,-1.783,1.783,5.052]
    x=grid[-1];w=x+1.721;d=iy+1.815
    h=4.189 if big else 4.048
    m=Mesh()
    stone_base(m,w+.528,d+.543,.48,(2,) if big else (0,2))
    side=[-d,-iy,iy,d]
    cols=[-w,*grid,w]
    portal(m,x,iy,grid,[-iy,iy],h-.156,.15,False,[0,2])
    colonnade(m,cols,side,h,.154)
    m.box(red2,0,0,h+.206,2*(w+.023),2*d,.195)
    for i in range(12):
        m.box(ochre,(i-5.5)*(x-.085)*2/11,0,h+.08,.055,iy*2,.069)
    for i in range(5):
        m.box(blue,0,(i-2)*iy/2,h+.061,2*x,.073,.111)
    for k in (-1,1):
        for j in range(3):m.tube(red2,(k*x,-iy+j*iy,h-.168),(k*w,-iy+j*iy,h-.168),.089,8)
    if big:
        with m.at(0,-6.481):
            stone_base(m,4.984,2.072,.48,(0,),3.514)
            for k in [-1,1]:
                post(m,4.479*k,-1.673,h-.496,.143,lac)
                post(m,1.901*k,-1.673,h-.496,.151,lac)
                with m.at(a=k*pi/2):
                    painted(m,0,-4.479,h-.741,4.084,False)
                    bracket(m,0,-4.479,h-.411,.751)
                    bracket(m,-1.636*k,-4.479,h-.464,.761)
            for a,b in zip(grid[1:-2],grid[2:-1]):
                painted(m,(a+b)/2,-1.673,h-.771,b-a,True)
                bracket(m,(a+b)/2,-1.672,h-.414,.741)
                bracket(m,a,-1.668,h-.414,.741)
            m.box(red,0,.562,h+.021,9.191,4.938,.132)
            plaque(m,0,-1.919,3.236,3.11,.987)
    # The lower and upper rings stop short of the wall below the next eave.
    matw=x+.138
    glazed_ring(m,w+1.198,d+1.134,matw,iy+.141,h,1.62,.489,False)
    m.box(lac,0,0,h+1.823,2*matw+.038,2*(iy+.177),1.076)
    m.box(blue,0,0,h+2.164,2*matw+.241,2*(iy+.292),.25)
    for q in range(4):
        with m.at(a=q*pi/2):
            g=grid if not q%2 else [-iy,0,iy]
            dep=iy if not q%2 else x
            for u in g:bracket(m,u,-dep-.217,h+2.35,.863)
    up=h+2.788
    glazed_ring(m,matw+1.376,iy+1.584,x-.977,1.584,up,1.676,.415,False)
    crown(m,x-.977,1.584,up+1.627,1.471)
    if big:
        with m.at(y=-6.187):
            glazed_ring(m,5.683,3.117,3.391,1.265,h+.243,1.217,.398,False)
            crown(m,3.391,1.265,h+1.409,1.16)
    name='五间穿堂  三间抱厦' if big else '三间配殿  周廊'
    z=LEVELS[0]
    if big:
        ob=emit(m,name,0,-r,z)
        copy(ob,0,r,z,pi)
        for k,words in [(1,'林淵錦鏡'),(-1,'秀挹岑清')]:
            plaque_text(words,0,-k*(r+8.583),z+3.236,0 if k>0 else pi,.685)
    else:
        ob=emit(m,name,r,0,z,pi/2)
        copy(ob,-r,0,z,-pi/2)

def furnishing():
    m=Mesh()
    # Freestanding hardwood console with two low stools and a set of rolled paper.
    m.box(wood,0,0,.801,2.219,.779,.083)
    m.box(red2,0,0,.744,2.163,.739,.042)
    m.box(ochre,0,0,.718,2.179,.748,.016)
    for k in [-1,1]:
        m.box(wood,0,k*.279,.654,1.961,.081,.126)
        m.box(wood,0,k*.279,.252,1.961,.074,.072)
        for i in [-1,1]:
            m.box(wood,i*.937,k*.272,.382,.084,.086,.712)
            m.box(red2,i*.937,k*.272,.055,.127,.127,.11)
            m.tube(wood,(i*.942,k*.272,.368),(i*.657,k*.29,.633),.042,7)
        m.box(wood,k*.937,0,.251,.077,.585,.069)
    for i in range(3):
        y=i*.136-.16;u=i*.08
        m.tube(paper,(u-.467,y,.91),(u+.427,y,.91),.06,12)
        m.tube(dark,(u-.525,y,.91),(u+.49,y,.91),.019,8)
        m.tube(red,(u-.105,y,.91),(u-.067,y,.91),.063,12)
    for k in [-1,1]:
        with m.at(k*.639,-.83):
            m.box(wood,0,0,.386,.377,.383,.075)
            m.box(reed,0,0,.433,.329,.327,.039)
            for i in [-1,1]:
                for j in [-1,1]:
                    m.box(wood,i*.144,j*.144,.179,.043,.042,.358)
                m.box(red2,0,.144*i,.089,.312,.045,.052)
    m.spin(porcelain,-.829,0,[(.842,.143),(.891,.149),(1.181,.226),(1.31,.17),(1.45,.078),(1.58,.111)],15)
    m.spin(gold,-.829,0,[(1.569,.112),(1.595,.117)],16)
    m.spin(ink,.895,0,[(.842,.117),(1.037,.126)],14)
    for i in range(8):
        t=i*pi/4
        m.tube(wood,(.895,0,.878),(.895+.168*cos(t),.167*sin(t),1.264+.09*sin(1.7*t)),.013,6)
    ob=emit(m,'陈设  楠木案与笔札',3.922,-3.846,3.93,pi)
    for x,y,z,t in [(3.94,4.427,3.93,0.),(3.996,-2.61,10.41,pi/2),(2.922,2.715,15.45,-.324),
                     (-4.826,-19.511,3.93,0.),(4.67,19.512,3.93,pi),(22.892,3.229,3.93,-pi/2),(-22.714,-3.414,3.93,pi/2)]:
        copy(ob,x,y,z,t)
    m=Mesh()
    m.tube(bronze,(0,0,-.438),(0,0,.091),.021,7)
    m.spin(silk,0,0,[(-1.262,.154),(-1.21,.248),(-1.081,.338),(-.649,.338),(-.521,.224),(-.482,.114)],14)
    for h in [-1.291,-.453]:m.spin(bronze,0,0,[(h-.055,.192),(h+.055,.186)],12)
    m.spin(red,0,0,[(-1.683,.046),(-1.424,.037),(-1.323,.064)],9)
    for i in range(7):
        t=tau*i/7
        m.line(ochre,[(.181*cos(t),.181*sin(t),-1.252),(.339*cos(t),.339*sin(t),-1.096),(.339*cos(t),.339*sin(t),-.624),(.183*cos(t),.183*sin(t),-.52)],.008,5)
    ob=emit(m,'陈设  宫灯',2.929,2.646,9.964)
    for x,y,z in [(2.93,-2.635,9.964),(-2.872,-4.325,9.964),(3.253,-2.49,15.08),(-2.716,21.266,8.1),(2.716,-21.266,8.1)]:
        copy(ob,x,y,z,0)

def rock(m,x,y,z,w,d,h):
    # The four garden beds take their positions from the irregular outlines on the island plan.
    prev=None;n=13
    angle=rand.uniform(0,pi)
    for j,(e,s) in enumerate([(0.,.81),(.186,1.094),(.43,.84),(.707,.925),(.94,.642),(1.,.293)]):
        def pt(i):
            a=i*tau/n
            r=s*(.91+.167*cos(a*3+angle)+rand.uniform(-.144,.11))
            return (x+w*(r*cos(a)+e*.269),y+d*(r*sin(a)+e*.042),z+h*e*rand.uniform(.918,1.031))
        base=m.verts(pt(i) for i in range(n))
        if prev!=None:
            for i in range(n):
                k=(i+1)%n
                m.face(stones[(j+i//4)%5],(prev+i,prev+k,base+k,base+i),True)
        else:m.face(stones[3],tuple(reversed(range(base,base+n))))
        prev=base
    m.face(stones[2],tuple(range(prev,prev+n)))

def orchard():
    m=Mesh()
    # White-bark pines in varied groups and sporadic stones along each inner corner.
    for q in range(4):
        with m.at(a=q*pi/2):
            for i in range(28):
                a=rand.uniform(.501,1.01)
                r=rand.uniform(18.851,26.62)
                x=r*cos(a);y=r*sin(a)
                if x<11.25 or y<10.45:continue
                w=rand.uniform(.32,.952)
                rock(m,x,y,UPPER-.155,w,w*.831,w*rand.uniform(.947,2.43))
                if i%3==0:rock(m,x-.726,y-.717,UPPER-.23,.38,.52,.74)
            for i in range(32):
                a=.551+i*.0145;r=23.54+1.42*cos(a*17+q*.73)
                x,y=r*cos(a),r*sin(a)
                if x<11.25 or y<10.45:continue
                m.spin(earth,x,y,[(UPPER-.08,1.68),(UPPER+.061,1.87),(UPPER+.214,1.661)],10)
    emit(m,'四隅  盆景湖石与植床')
    from woodland import _Geometry,_material
    mat=_material()
    trees=[]
    for i in range(3):
        geom=_Geometry();geom.tree(0,0,'松',.804,17951*i+1846,False)
        me=geom.finish('海岳  湖石间白皮松 '+str(i),mat)
        ob=bpy.data.objects.new('海岳  湖石间白皮松 '+str(i),me)
        group(COL).objects.link(ob);trees.append(ob)
    for k in range(4):
        for j,(x,y) in enumerate([(13.02,19.84),(18.221,14.82),(17.92,19.11),(24.815,14.106),(14.021,24.79),(19.09,9.755)]):
            xx,yy=rot(x+rand.uniform(-.381,.381),y+rand.uniform(-.427,.427),k)
            ob=place(trees[j%3],X+xx,Y+yy,UPPER+.054,rand.uniform(0,tau),k!=0 or j>=3)
            f=rand.uniform(.79,1.23)
            ob.scale=(f*.807,f*.807,f)
    return trees

def build():
    rand.seed(1858)
    prepare();site();tower();wing(True);wing(False)
    furnishing();orchard()
    return group(COL)
