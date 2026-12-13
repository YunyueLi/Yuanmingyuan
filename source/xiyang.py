# SPDX-License-Identifier: GPL-3.0-or-later
"""海晏堂和大水法。采水法运行、正午齐喷的展示状态。几何与喷水点同源。"""
from math import sin,cos,pi,tau,sqrt,hypot,atan2
from random import Random

COL='17  西洋楼  海晏堂与大水法'
HALL=(1661.,510.)
FONT=(1771.,517.)
LEVEL=1.72
STOREY=4.95
BEASTS='鼠牛虎兔龙蛇马羊猴鸡狗猪'
WATER=.32

def world(pt,hall=True):
    x,y,z=pt
    return (HALL[0]+y,HALL[1]-x,LEVEL+z) if hall else (FONT[0]+x,FONT[1]+y,LEVEL+z)

def frame(pt,yaw,x,y,z):
    a,b,c=pt
    return x+cos(yaw)*a-sin(yaw)*b,y+sin(yaw)*a+cos(yaw)*b,z+c

def animals():
    for i,name in enumerate(BEASTS):
        j=i//2
        s=-1 if i%2 else 1
        yield name,(-s*.705,s*(3.18+1.528*j),-11.12-j*1.248,1.14)

def dogs():
    for s in [-1,1]:
        for j in range(5):
            t=(j-2)*.499
            x=s*5.93*cos(t);y=3.42*sin(t)
            yield atan2(-x,y),x,y,.455

def horns():
    for s in [-1,1]:
        for i in range(4):
            u=i/3
            yield s*(.374+u*.387),-.614+.434*u,2.56+.17*sin(pi*u)+.21*u

def stair(t,s):
    return s*(3.94+10.26*sin(1.415*t)),-7.864-12.83*(1-cos(1.415*t)),STOREY*(1.-t)

def jets():
    """List of (source, endpoint, rise over chord, radius), in Blender metres.
    Point at phase t = lerp(source, endpoint, t) + (0,0,4*rise*t*(1-t)).
    Entries 0..11 are 鼠..猪, 12..21 hounds, 22..29 antler sprays.
    """
    lines=[]
    def add(p,q,h,r,hall=False):lines.append((world(p,hall),world(q,hall),h,r))
    for i,(name,pose) in enumerate(animals()):
        start=frame((0,-.304,1.115),*pose)
        add(start,(start[0]*.53,start[1]-2.53,WATER),1.34,.024,True)
    for pose in dogs():
        start=frame((0,-.749,.862),*pose)
        add(start,(pose[1]*.052,pose[2]*.07,1.26),.68,.027)
    for x,y,z in horns():
        add((x,y,z),(x*3.9,y*4.11,WATER),3.48,.023)
    for s in [-1,1]:
        for i in range(24):
            t=tau*i/24
            u,v=cos(t),sin(t)
            x=15.80*s
            add((x+3.39*u,-7.67+3.39*v,.435),(x+3.16*u,-7.67+3.16*v,WATER),1.73 if i%3==0 else .93,.021)
        for i in range(9):
            t=tau*i/9
            add((15.80*s,-7.67,8.056),(15.80*s+1.74*cos(t),-7.67+1.74*sin(t),WATER),3.44,.025)
    for i in range(9):
        x=(i-4)*.11
        add((x*.49,6.496,6.76),(x,5.753,5.22),.42,.028)
    for i in range(12):
        t=tau*i/12
        add((0,-19.27,1.542),(1.16*cos(t),-19.27+1.16*sin(t),WATER),1.36,.021,True)
    for s in [-1,1]:
        for i in range(12):
            t=(i+.4)/12
            x,y,z=stair(t,s)
            a,b,c=stair(t+.052,s)
            add((x-1.08*s*sin(1.415*t),y-1.08*cos(1.415*t),z+1.079),
                (a-1.08*s*sin(1.415*(t+.052)),b-1.08*cos(1.415*(t+.052)),c+1.042),.277,.012,True)
    return lines

# Geometry below is only imported by Blender. jets() above also runs under system Python.
try:
    import bpy
except ModuleNotFoundError:
    bpy=pale=chalk=stone=cast=relief=gild=None
if bpy:
    from craft import Mesh,Vector,material,group,place,bs,repeat,dark,flags,red2,wood,gold,bronze,limestone,stones,mortar
    chalk=material('洋楼  白理石','D8CCAF',.52,0,5.2,.0023,.27)
    pale=material('洋楼  汉白玉石','E6DFCA',.44,0,12,.0012,.22)
    stone=material('洋楼  砂岩石','B5A68C',.64,0,8,.0021,.34)
    relief=material('洋楼  雕花青白石','C6BEA9',.55,0,7,.0013,.26)
    plaster=material('洋楼  浅杏灰泥','BC9E77',.79,0,6,.0022,.36)
    earth=material('洋楼  砂面砖','877A62',.79,0,2,.0052,.53)
    floor=[material('洋楼  灰黄方砖 '+str(i),t,.59,0,2.8,.0031,.3) for i,t in enumerate(['9B907F','A09380','A49785','9C9487','978D7B'])]
    tile=material('洋楼  孔雀绿琉璃釉','226159',.29,0,6,.0016,.36,coat=.23)
    lapis=material('洋楼  孔雀蓝琉璃釉','1E4450',.34,0,8,.0006,.39,coat=.23)
    gild=material('洋楼  金黄釉','B78337',.33,.19,11,.0004,.31,coat=.19)
    cast=material('洋楼  红铜兽首','875036',.40,.69,11,.0009,.64)
    edge=material('洋楼  铜棱高光','AC754A',.32,.62,16,.0007,.57)
    ox=material('洋楼  铜绿积垢','305952',.63,.33,9,.0012,.60)
    black=material('洋楼  青铜阴部','392F26',.49,.56,14,.0009,.38)
    timber=material('洋楼  洋式窗木作','513828',.45,0,19,.00032,.24,(1.,1.,.1))
    glazed=material('洋楼  西洋玻璃','426266',.13,.09,0)
    bs(glazed).inputs['Transmission Weight'].default_value=.78
    bs(glazed).inputs['IOR'].default_value=1.49
    pool=material('洋楼  碧色积水','2E7771',.102,.095,3,.0017,.48)
    bs(pool).inputs['Transmission Weight'].default_value=.39;bs(pool).inputs['IOR'].default_value=1.333
    jet=material('洋楼  细泉积水','A6D0CD',.121,0,13,.0017,.4)
    bs(jet).inputs['Transmission Weight'].default_value=.58;bs(jet).inputs['IOR'].default_value=1.333
    silk=material('观水法  缃黄绸','DA9F29',.52,0,113,.00046,.31)
    bs(silk).inputs['Sheen Weight'].default_value=.43
    foliage=[material('洋楼  修剪冬青 '+str(i),c,.77,0,11,.021,.70) for i,c in enumerate(['335138','405938','30482A','667438'])]
rng=Random(1786)

def emit(m,name,hall=True,loc=(0,0,0),yaw=0):
    ob=m.finish(COL,name)
    return place(ob,*world(loc,hall),yaw+(-pi/2 if hall else 0))

def duplicate(ob,hall,loc,yaw=0):
    return place(ob,*world(loc,hall),yaw+(-pi/2 if hall else 0),True)

def linear(a,b,i,n):return a+(b-a)*i/n

def tube(m,mat,points,r,n=6):
    """Connected mouldings with an approximately parallel-transported frame."""
    vs=[Vector(p) for p in points]
    ex=None
    for j,p in enumerate(vs):
        axis=(vs[min(j+1,len(vs)-1)]-vs[max(0,j-1)]).normalized()
        if axis.length<.001:continue
        if ex is None:ex=axis.orthogonal().normalized()
        else:ex=(ex-axis*axis.dot(ex)).normalized()
        ey=axis.cross(ex)
        rad=r[j] if isinstance(r,(tuple,list)) else r
        k=m.verts(tuple(p+rad*(ex*cos(i*tau/n)+ey*sin(i*tau/n))) for i in range(n))
        if not j:m.face(mat,tuple(reversed(range(k,k+n))))
        else:
            for i in range(n):
                a=k+i;b=k+(i+1)%n
                m.face(mat,(a-n,b-n,b,a),True)
    m.face(mat,tuple(range(k,k+n)))

def egg(m,mat,x,y,z,a,b,c,n=10,lat=7,lean=0):
    last=None
    for j in range(lat+1):
        t=pi*(j/lat-.499)/1.002
        k=m.verts((x+a*cos(t)*cos(i*tau/n),y+b*cos(t)*sin(i*tau/n)+lean*sin(t),z+c*sin(t)) for i in range(n))
        if last is None:m.face(mat,tuple(reversed(range(k,k+n))))
        else:
            for i in range(n):
                u=k+i;v=k+(i+1)%n;m.face(mat,(u-n,v-n,v,u),True)
        last=k
    m.face(mat,tuple(range(k,k+n)))

def leaf(m,mat,base,angle,length,width):
    x,y,z=base
    def point(u,v):
        return x+length*cos(angle)*u-width*sin(angle)*v,y-(.13*abs(length) if not v and u==.44 else 0.),z+length*sin(angle)*u+width*cos(angle)*v
    m.quad(mat,point(0,0),point(.44,-1),point(1,0),point(.44,0))
    m.quad(mat,point(0,0),point(.44,0),point(1,0),point(.44,1))

def acanthus(m,x,y,z,r,count=7,mat=pale):
    for i in range(count):
        leaf(m,mat,(x,y,z),i*tau/count,r,.94*r/count*1.52)
    m.tube(chalk,(x,y,z),(x,y-r*.204,z),r*.24,8,r*.155)

def curl(m,x,y,z,r,side=1,mat=pale,ang=0):
    pts=[];radii=[]
    for i in range(19):
        t=i/18;u=t*tau*1.26-.5*pi+ang
        b=r*(1-.945*t)
        pts.append((x+side*b*cos(u),y-r*.062*t,z+b*sin(u)))
        radii.append(r*(.138-.061*t))
    tube(m,mat,pts,radii,6)
    egg(m,mat,x,y-r*.066,z,r*.113,r*.109,r*.113,7,5)

def urn(m,x,y,z,r=.245,mat=pale):
    p=[(0,.83),(.22,.89),(.34,.61),(.56,.41),(.92,.84),(1.52,.975),(1.86,.816),(2.01,.586),(2.22,.713),(2.37,.745),(2.52,.43),(2.68,.231),(2.91,.339),(3.27,.073)]
    m.spin(mat,x,y,[(z+h*r,w*r) for h,w in p],10)
    m.spin(gild,x,y,[(z+2.22*r,.721*r),(z+2.29*r,.81*r),(z+2.38*r,.77*r)],10)

def post(m,x,y,z,h,r=.224,rich=True):
    for t in (0.,h-.25):m.box(chalk,x,y,z+t+.124,r*2.96,r*2.97,.249)
    m.spin(relief,x,y,[(z+.23,1.36*r),(z+.336,1.22*r),(z+.38,1.325*r),(z+.46,r),
        (z+h-.658,.886*r),(z+h-.60,1.028*r),(z+h-.526,.956*r),(z+h-.322,1.31*r),(z+h-.24,1.425*r)],16)
    if rich:
        for i in range(10):
            a=tau*i/10;u,v=cos(a),sin(a)
            m.tube(chalk,(x+.96*r*u,y+.96*r*v,z+.50),(x+.857*r*u,y+.857*r*v,z+h-.68),.034,6,.024)
        for s in [-1,1]:
            curl(m,x+r*.88*s,y-r,z+h-.347,r*.67,s)
            leaf(m,pale,(x,y-r*.957,z+h-.61),pi/2+s*.42,.35,.071)
        m.spin(gild,x,y,[(z+h-.606,1.07*r),(z+h-.579,1.07*r)],14)

def bal(m,a,b,count=None,h=1.03):
    x,y,z=a;u,v,w=b
    n=count or max(1,round(hypot(x-u,y-v)/1.45))
    def pt(t,l):return (x+(u-x)*t,y+(v-y)*t,z+(w-z)*t+l*h)
    for lift,r in [(.068,.081),(.892,.079),(.967,.096)]:
        m.tube(chalk,pt(0,lift),pt(1,lift),r*h,8)
    for j in range(n+1):
        p,q,l=pt(j/n,0)
        m.box(relief,p,q,l+h*.476,.208*h,.208*h,h*.957)
        m.box(pale,p,q,l+h*.971,.267*h,.268*h,h*.129)
        if j==n:continue
        for i in range(3):
            p,q,l=pt((j+(i+1)/4)/n,0)
            m.spin(chalk,p,q,[(l+h*dz,h*r) for dz,r in [(.117,.066),(.226,.089),(.369,.103),(.573,.047),(.717,.053),(.775,.082),(.885,.092)]],7)

def stairwell(m):
    m.box(plaster,0,-7.852,2.40,7.93,3.77,4.85)
    m.box(chalk,0,-7.85,4.881,8.00,3.832,.138)
    bal(m,(-3.98,-9.72,STOREY),(3.98,-9.72,STOREY),6)
    # Wedge treads sweep around the shell. Shared endpoints remove slivers on turns.
    for s in [-1,1]:
        def pt(t,k,h=None):
            x,y,z=stair(t,s)
            return x+s*k*sin(t*1.415),y+k*cos(t*1.415),z if h is None else h
        for j in range(32):
            a,b=j/32,(j+1)/32;h=STOREY*(1-a)
            L=1.24
            outline=[pt(a,-L,h),pt(b,-L,h),pt(b,L,h),pt(a,L,h)]
            if s<0:outline.reverse()
            k=m.verts(outline+[(x,y,-.036) for x,y,h0 in outline])
            m.face(chalk if j%3 else pale,(k,k+1,k+2,k+3))
            for i in range(4):
                u=k+i;v=k+(i+1)%4
                m.face(relief if i%2 else stone,(u,u+4,v+4,v))
            for c in [-1,1]:
                m.tube(pale,pt(a,c*L,h-.05),pt(b,c*L,h-.05),.064,7)
        for q in [-1,1]:
            for i in range(4):
                a=i/4;b=(i+1)/4
                bal(m,pt(a,1.085*q),pt(b,1.085*q),4)
                x,y,h=pt(b,1.085*q)
                urn(m,x,y,h+1.035,.143)
            x,y,h=pt(1.,1.085*q)
            m.box(stone,x,y-.221,.362,.69,.63,.754)
            m.box(chalk,x,y-.221,.764,.79,.73,.136)
            urn(m,x,y-.221,.831,.255)

def arch(m,x,y,z,r,thick,depth=0.28,n=15,mat=chalk):
    # voussoirs with recessed joints. Spring line z, opening radius r.
    for i in range(n):
        a=i*pi/n+.0025;b=(i+1)*pi/n-.0025
        h=thick*(1.45 if i==n//2 else 1.)
        def pt(t,u,d):return x+cos(t)*u,y+d,z+sin(t)*u
        k=m.verts([pt(t,u,d) for d in [-depth/2,depth/2] for t,u in [(a,r),(a,r+h),(b,r+h),(b,r)]])
        m.face(mat,(k,k+1,k+2,k+3))
        m.face(relief,(k+7,k+6,k+5,k+4))
        for j in range(4):
            u=k+j;v=k+(j+1)%4
            m.face(mat,(u,u+4,v+4,v))

def glazing(m,x,y,z,w,h,n=4,rows=6):
    m.box(glazed,x,y,z+h/2,w,.016,h)
    for i in range(n+1):
        m.box(timber,x+w*(i/n-.5),y-.018,z+h/2,.057 if i in (0,n,n//2) else .029,.082,h)
    for i in range(rows+1):
        m.box(timber,x,y-.018,z+h*i/rows,w,.071,.044 if not i%rows else .026)
    for s in [-1,1]:
        m.box(chalk,x+s*(w/2+.066),y-.063,z+h*.5,.12,.18,h+.18)
        m.box(chalk,x,y-.096,z+(h+.143 if s>0 else -.088),w+.59,.289,.152)

def opening(m,w,H,style,detail=1):
    """Full-thickness wall with a real open door or an inset multi-pane window."""
    door=style=='door'
    width=1.989 if door else min(1.45,w*.552)
    sill=0. if door else .691
    head=H-(1.32 if door else 1.39)
    for k in [-1,1]:
        m.box(plaster,k*(w+width)/4,0,H/2,(w-width)*.5,.395,H)
    if sill:m.box(stone,0,0,sill*.5,width,.396,sill)
    m.box(plaster,0,0,(H+head)/2,width,.396,H-head)
    if door:
        for s in [-1,1]:
            m.box(timber,s*(width/2-.089),.48,(head-.025)/2,.094,.967,head-.02)
            for j in range(3):
                m.box(red2,s*(width/2-.143),.478,(j+.5)*(head-.05)/3,.043,.725,(head-.371)/3)
            m.box(chalk,s*(width/2+.105),-.222,head/2,.214,.217,head+.066)
        m.box(relief,0,-.254,head+.067,width+.44,.26,.157)
    else:
        glazing(m,0,-.146,sill,width,head-sill)
    if detail:
        r=width/2+.084
        arch(m,0,-.245,head+.09,r,.146,.21,13)
        for k in [-1,1]:
            curl(m,k*r*.72,-.378,head+.369,.236,k,gild)
        acanthus(m,0,-.403,head+.54,.349,9,pale)
    elif not door:
        for s in [-1,1]:
            for i in range(3):
                m.box(relief,s*(width/2+.157),-.209,sill+.424+i*.552,.171,.166,.16)
        m.tube(chalk,(-width*.62,-.274,head+.175),(0,-.274,head+.446),.082,7)
        m.tube(chalk,(0,-.274,head+.446),(width*.62,-.274,head+.175),.082,7)
        acanthus(m,0,-.315,head+.715,.225)

def cornice(m,w,y,z):
    for h,d,sz,mat in [(-.169,.46,.268,relief),(-.068,.587,.092,chalk),(.029,.664,.099,pale),(.107,.713,.065,stone)]:
        m.box(mat,0,y,z+h,w+.12,d,sz)

def roof(m,w,d,z,rise,ridge=0.,rich=False):
    # Chinese coloured glazed hips. Projecting corner curves and barrel rolls.
    for q in range(4):
        with m.at(a=q*pi/2):
            a,b=(d,w) if q%2 else (w,d)
            top=.032 if q%2 else max(.032,ridge)
            def pt(u,t,h=0):
                return (u*(a-(a-top)*t),-b*(1-t),z+rise*(.61*t+.39*t*t)+min(.285,rise*.141)*(1-t)**3*abs(u)**4+h)
            n=round(2*a/(.214 if rich else .289))
            for i in range(n):
                u=-1+2*i/n;v=u+2/n
                for j in range(4):
                    l=j/4;k=(j+1)/4
                    m.quad(tile,pt(u,l),pt(v,l),pt(v,k),pt(u,k))
                    r=.061*(1-.6*l)
                    m.tube(lapis,pt(u,l,.036),pt(u,k,.036),r,6,r-.009)
                m.quad(gild,pt(u,0,-.107),pt(v,0,-.107),pt(v,0,.038),pt(u,0,.038))
            tube(m,gild,[pt(1,i/8,.065) for i in range(9)],.093,7)
            x,y,h=pt(1,0,.101)
            urn(m,x,y,h,.127,gild)
    if ridge:m.tube(gild,(-ridge,0,z+rise),(ridge,0,z+rise),.128,10)
    else:urn(m,0,0,z+rise,.251,gild)

def crown(m,z,span):
    # Flanking scrolls and pierced crown around the upper portal.
    m.box(plaster,0,0,z+.644,span*1.82,.391,1.341)
    m.box(chalk,0,0,z+.099,span*2,.531,.218)
    for k in [-1,1]:
        for f in [.43,.71,.932]:
            x=span*f*k
            m.box(chalk,x,-.193,z+.77,.228,.273,1.368)
            urn(m,x,-.13,z+1.411,.163)
        pts=[]
        for j in range(21):
            t=j/20
            pts.append((k*span*t,-.262,z+1.32+1.39*max(0,1-2.3*t)**2.4+.29*sin(3*pi*t)**4))
        tube(m,pale,pts,.112,8)
        tube(m,gild,[(x,y-.07,w-.136) for x,y,w in pts],.038,6)
        for f in [.576,.804]:
            curl(m,k*span*f,-.30,z+.76,.36,k)
        curl(m,k*.49,-.354,z+.859,.569,k,gild)
    arch(m,0,-.16,z+1.22,.748,.246,.33,15)
    acanthus(m,0,-.567,z+1.488,.657,12)
    urn(m,0,-.261,z+2.706,.162,gild)

def facade():
    pitch=3.72
    m=Mesh()
    for j in range(-5,6):
        x=j*pitch
        front=-6.042 if abs(j)<=1 else (-5.69 if abs(j)>=4 else -4.88)
        h0=.307
        depth=5.61-front
        center=(5.61+front)/2
        m.box(stone,x,center,.069,pitch,depth+.11,.411)
        m.box(floor[(j+5)%5],x,center,h0-.039,pitch-.003,depth+.08,.078)
        m.box(wood,x,center,STOREY-.166,pitch,depth,.261)
        m.box(flags[(j+5)%4],x,center,STOREY-.042,pitch-.006,depth,.084)
        m.box(stone,x,center,10.064,pitch+.02,depth+.195,.25)
        for s in [-1,1]:
            y=front if s<0 else 5.61
            with m.at(x,y,0,pi if s>0 else 0):
                for level,top in [(h0,STOREY-.21),(STOREY,10.08)]:
                    accessible=(s<0 and j==0 and level==STOREY) or (s>0 and j==0 and level==h0)
                    with m.at(z=level):
                        opening(m,pitch,top-level,'door' if accessible else 'light',abs(j)<=3 and s<0)
                cornice(m,pitch,0,STOREY-.08)
                cornice(m,pitch,0,10.104)
                for k in [-1,1]:
                    u=k*(pitch/2-.206)
                    m.box(relief,u,-.233,2.441,.358,.313,4.604)
                    for h in range(7):m.box(chalk,u,-.247,.604+.594*h,.413,.388,.547)
                    if abs(j)<=1 and s<0:
                        post(m,u,-.386,4.917,5.11,.211)
                    else:
                        m.box(chalk,u,-.253,7.469,.304,.279,5.03)
                        for h in range(6):m.box(relief,u,-.34,5.44+h*.704,.325,.183,.532)
                        if s<0:curl(m,u,-.407,9.606,.158,k)
                if abs(j) in (1,4) and s<0:
                    with m.at((1 if abs(j)==1 else -1)*(1 if j>0 else -1)*pitch/2,.539):
                        m.box(plaster,0,0,5.10,.285,1.21,9.854)
                        for z in [STOREY-.12,10.10]:m.box(chalk,0,0,z,.475,1.23,.191)
        m.box(timber,x,0,STOREY-.32,.204,depth-.11,.278)
        if j in (-4,-2,2,4):
            for s in [-1,1]:
                with m.at(x,s*2.723,.305):
                    m.box(wood,0,0,.739,1.806,.714,.075)
                    m.box(timber,0,0,.601,1.71,.628,.201)
                    for u in [-1,1]:
                        for t in [-1,1]:
                            m.spin(timber,u*.743,t*.25,[(0,.054),(.141,.039),(.486,.07),(.691,.063)],8)
                    urn(m,.48,0,.781,.177,lapis)
    width=5.5*pitch
    for s in [-1,1]:
        with m.at(s*width,0.,0.,s*pi/2):
            for j in [-1,0,1]:
                with m.at(x=3.734*j):
                    with m.at(z=.307):opening(m,3.736,STOREY-.526,'door' if not j else 'light',False)
                    with m.at(z=STOREY):opening(m,3.736,5.13,'light',False)
            cornice(m,pitch*3.032,0,4.87)
            cornice(m,pitch*3.032,0,10.1)
            m.box(chalk,0,-.398,.079,2.792,.911,.159)
        with m.at(s*4.47*pitch,0):
            roof(m,pitch*1.129,6.055,10.346,2.681)
        with m.at(s*4.514*pitch,-6.268,0):
            m.box(stone,0,0,4.832,pitch*1.97,1.73,.239)
            bal(m,(-3.6,-.853,4.95),(3.6,-.853,4.95),5)
            for k in [-1,1]:
                post(m,k*3.35,-.444,.019,4.81,.184,False)
                bal(m,(3.6*k,-.853,4.95),(3.6*k,.423,4.95),1)
                m.box(chalk,3.615*k,.012,4.832,.347,1.783,.27)
    roof(m,pitch*3.506,5.959,10.299,1.865,10.61,True)
    with m.at(y=-6.021):crown(m,10.22,5.568)
    emit(m,'海晏堂  十一楹正楼')
    m=Mesh();stairwell(m);emit(m,'海晏堂  双跑曲阶与逐级水槽')

def reservoir():
    m=Mesh()
    # Transverse water-wheel houses connected by an elevated rectangular cistern.
    # The overall longitudinal spacing is taken from the surviving 13-bay elevation.
    Y=33.40;bay=3.914;half=bay*6.5;rise=7.28
    with m.at(0,Y):
        m.box(stone,0,0,3.052,7.43,27.46,6.164)
        m.box(black,0,0,6.147,5.81,27.4,.051)
        for k in [-1,1]:
            m.box(relief,k*3.029,0,6.885,.333,27.474,1.453)
            m.box(relief,0,k*13.807,6.885,5.79,.255,1.453)
            m.box(black,k*2.862,0,6.885,.028,27.415,1.434)
            m.box(chalk,k*4.48,0,6.725,2.96,27.46,.272)
            m.box(floor[1],k*4.77,0,.126,2.2,27.46,.356)
            for side in [-1,1]:
                m.box(chalk,k*4.79,side*13.56,.211,2.07,.521,.189)
        m.box(pool,0,0,7.290,5.699,27.337,.074)
        for s in [-1,1]:
            for j in range(-6,7):
                depth=8.185 if abs(j)>=4 else 5.782
                with m.at(s*depth,j*bay,0,s*pi/2):
                    with m.at(z=.304):
                        opening(m,bay,5.312,'door' if j in [0,-5,5] else 'light',j in [0,-5,5])
                    m.box(stone,0,0,.125,bay,.619,.382)
                    if j in [0,-5,5]:m.box(chalk,0,-.565,.069,2.954,.87,.171)
                    m.box(plaster,0,0,6.12,bay,.431,1.21)
                    m.box(chalk,-bay*.5,0,3.39,.243,.682,6.926)
                    if j not in [0,-5,5]:
                        m.tube(black,(0,-.237,5.86),(0,-.286,5.86),.304,12)
                        for t in repeat(0,pi*1.5,3):
                            m.tube(chalk,(0,-.291,5.86),(.31*cos(t),-.291,5.86+.27*sin(t)),.022,6)
                    cornice(m,bay,0,6.722)
                    bal(m,(-bay/2,-.062,6.867),(bay/2,-.062,6.867),2,.806)
                    urn(m,-bay/2,-.05,7.74,.140)
            with m.at(0,s*5*bay):
                # Clear the two working wells and the risers through the stone decks.
                for mat,width,z,thick,a,b,off in ((floor[1],16.442,.168,.279,1.29,.77,0.),(chalk,16.52,6.725,.272,.15,.15,-s*.47)):
                    for side in (-1,1):
                        span=width/2-3.85-a
                        m.box(mat,side*(width/2-span/2),0,z,span,bay*3,thick)
                        for k in (-1,1):
                            length=1.5*bay-b-k*off
                            m.box(mat,side*3.85,k*(1.5*bay-length/2),z,2*a,length,thick)
                    m.box(mat,0,0,z,7.70-2*a,3*bay,thick)
                for k in [-1,1]:
                    with m.at(0,k*1.5*bay,0,pi if k>0 else 0):
                        for j in [-2,-1,0,1,2]:
                            with m.at(x=j*3.272,z=.288):opening(m,3.272,6.354,'door' if not j else 'light',False)
                # Enclosed pump-room storey with a Chinese hipped cap.
                for k in [-1,1]:
                    m.box(plaster,k*5.68,0,8.13,.306,6.245,2.555)
                    for j in [-1,0,1]:
                        with m.at(3.764*j,k*3.067,6.824,pi if k>0 else 0):
                            if j==0 and k==s:
                                for u in [-1,1]:m.box(plaster,u*1.431,0,1.319,.919,.375,2.638)
                                m.box(chalk,0,0,2.449,2.052,.573,.38)
                            else:opening(m,3.786,2.638,'light',False)
                roof(m,6.18,3.55,9.429,1.968,3.177)
                for k in [-1,1]:
                    m.box(plaster,k*6.796,-s*1.5*bay,3.33,2.725,.376,6.46)
                    m.box(stone,k*6.796,-s*1.5*bay,.285,2.832,.485,.625)
    # Arcade to the west hall, and paired eastern stair flights around the lower door.
    m.box(stone,0,6.82,.078,5.10,2.398,.48)
    m.box(tile,0,6.82,4.102,5.46,2.363,.32)
    for k in [-1,1]:
        for j in range(2):post(m,k*2.266,6.04+1.365*j,.315,3.638,.157,False)
    for k in [-1,1]:
        for i in range(42):
            t=(i+.5)/42
            h=6.86*(i+1)/42
            ang=(1-t)*pi*.52
            x=k*(2.884+7.527*sin(ang));y=Y+half+1.231+7.527*(1-cos(ang))
            with m.at(x,y,0,k*ang):
                m.box(chalk,0,0,h*.5,.377,1.97,h)
                for s in [-1,1]:
                    m.box(relief,0,s*.92,h+.195,.376,.156,.43)
                    m.box(pale,0,s*.92,h+.487,.376,.21,.141)
        m.box(stone,k*2.743,Y+half+1.212,3.422,1.017,2.25,6.865)
        m.box(chalk,0,Y+k*half+k*.486,.069,2.822,1.061,.171)
    m.box(chalk,0,Y+half+.988,6.692,5.781,2.367,.338)
    bal(m,(-2.934,Y+half+2.087,6.862),(2.934,Y+half+2.087,6.862),4)
    emit(m,'锡海  十三间蓄水楼与东梯')

def basin(m,ring,center,wall=.396):
    # Ordered CCW. Each point carries an outer radius and a real coping.
    x0,y0=center
    for a,b in zip(ring,ring[1:]+ring[:1]):
        x,y=a;u,v=b
        k=m.verts([(x0,y0,WATER),(x,y,WATER),(u,v,WATER)])
        m.face(pool,(k,k+1,k+2))
        dx=u-x;dy=v-y
        with m.at((x+u)/2,(y+v)/2,0,atan2(dy,dx)):
            ar=hypot(dx,dy)
            m.box(stone,0,0,wall/2,ar+.038,.292,wall)
            m.box(pale,0,0,wall,.0+ar+.044,.391,.092)
            m.box(relief,0,0,.066,ar+.032,.409,.15)

def ellipse(a,b,x=0,y=0,n=64,flutes=0):
    return [(x+a*cos(t)*(1+.051*cos(t*flutes) if flutes else 1.),y+b*sin(t)*(1+.051*cos(t*flutes) if flutes else 1.)) for t in [j*tau/n for j in range(n)]]

def shell(m,x,y,z,w,h):
    # A fluted fan shell with deep ribs. Its edges curl toward the viewer.
    for i in range(73):
        u=i/72;theta=pi*(u-.5)*.914
        r=.878+.076*cos(18*pi*u)+.038*cos(36*pi*u)
        pts=[]
        for j in range(10):
            t=j/9
            dx=(.099+.901*t)*sin(theta)
            dy=-.711*(t**1.45)*dx*dx-.428*(1-t)**3+.049*cos(18*pi*u)*t
            dz=t*(.491+.509*cos(theta))*r
            pts.append((x+w*dx*(.974+.027*cos(18*pi*u)),y+dy,z+h*dz))
        k=m.verts(pts)
        if i:
            for j in range(9):
                a=k+j
                m.face(pale if i%8<4 else chalk,(a-10,a,a+1,a-9),True)
        if i%8==4:tube(m,pale,[(a,b-.046,c) for a,b,c in pts],.046,6)
    for k in [-1,1]:
        curl(m,x+k*w*.692,y-.688,z+h*.264,.349,k,relief)
    m.spin(stone,x,y-.077,[(z-.30,.69),(z-.187,.783),(z,.45),(z+.171,.351)],14)

def west_pool():
    return [(-2.801,-10.23),(-11.918,-17.681)]+[(12.02*cos(t),-17.691+4.513*sin(t)*(1+.034*cos(8*t))) for t in repeat(pi,tau,44)]+[(11.918,-17.681),(2.801,-10.23)]
def basin_profiles():
    """Continuous world-space contour rings for the planar reflections."""
    def move(ring,hall=True):
        return [world((x,y,WATER),hall) for x,y in ring]
    out=[move(west_pool()),move(ellipse(7.81,4.68,n=144,flutes=10),False)]
    for k in [-1,1]:
        out.append(move(ellipse(4.56,4.56,k*15.8,-7.67,n=96,flutes=8),False))
        for j in [-1,1]:
            out.append(move(ellipse(2.317,2.317,k*17.51,33.4+j*16.355,8)))
        out.append(move(ellipse(2.66,2.66,k*15.4,33.4,18)))
    tank=[(1694.4+u*13.6685,510+v*2.8495,LEVEL+7.327) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return [out,[tank]]
def pools():
    m=Mesh()
    basin(m,west_pool(),(0,-15.26))
    shell(m,0,-9.932,.976,2.446,3.43)
    for j in range(31):
        t=j*pi/30
        x=1.928*cos(t);y=-10.611-.55*sin(t)
        h=.319+.47*sin(t)+rng.uniform(-.23,.17)
        egg(m,stones[j%5],x,y,.431,.366,.445,h,7,5)
    for k in [-1,1]:
        a=(k*2.393,-10.49);b=(k*11.574,-18.023)
        with m.at((a[0]+b[0])/2,(a[1]+b[1])/2,0,atan2(b[1]-a[1],b[0]-a[0])):
            m.box(stone,0,0,.541,11.886,1.279,1.08)
            m.box(chalk,0,0,1.062,11.981,1.44,.145)
            for j in range(6):
                x=(j-2.5)*1.984
                m.box(relief,x,0,.571,1.758,1.323,.821)
                with m.at(x,-.672*k,.571,pi if k<0 else 0):acanthus(m,0,0,0,.321,9)
        for i in range(4):
            curl(m,k*(7.43+i*1.303),-21.16+.535*i,.491,.292,k)
        with m.at(15.82*k,-18.58):
            m.spin(stone,0,0,[(0,.658),(.198,.794),(.324,.705),(1.18,.581),(1.38,.721)],8,False)
            urn(m,0,0,1.393,.382)
    m.spin(cast,0,-19.27,[(.289,.702),(.467,.879),(.571,.751),(.93,.349),(1.046,.647),(1.172,.746),(1.31,.531),(1.442,.18),(1.548,.133)],24)
    for k in [-1,1]:
        for j in [-1,1]:
            xx=17.51*k;yy=33.4+j*16.355
            basin(m,ellipse(2.317,2.317,xx,yy,8),(xx,yy))
            urn(m,xx,yy,.328,.403,cast)
        basin(m,ellipse(2.66,2.66,k*15.40,33.4,18),(k*15.40,33.4))
        urn(m,k*15.40,33.4,.328,.395,cast)
    emit(m,'海晏堂  贝壳番花、八字石座与东西池',True)

def zodiac():
    for i,(name,pose) in enumerate(animals()):
        yaw,x,y,z=pose
        m=Mesh()
        m.spin(stone,0,.096,[(0,.38),(.069,.406),(.095,.362),(.255,.264),(.562,.219),(.801,.282),(.913,.15)],12)
        for k in [-1,1]:
            egg(m,chalk,.191*k,-.176,.339,.166,.231,.15)
            egg(m,chalk,.151*k,-.366,.099,.116,.143,.074)
            m.tube(chalk,(.217*k,0,.787),(.333*k,-.145,.49),.124,10,.143)
            m.tube(relief,(.332*k,-.134,.475),(.104*k,-.293,.594),.149,10,.113)
            egg(m,pale,.088*k,-.294,.605,.079,.073,.059)
            for j in range(3):
                tube(m,pale,[(k*(.195-.06*j),-.121,.84-.08*j),(k*.084,-.159,.704-.067*j),(k*.066,-.17,.592-.067*j)],.014,5)
            tube(m,pale,[(k*.162,-.078,.433),(k*.264,-.147,.341),(k*.257,-.247,.178),(k*.226,-.324,.071)],.024,6)
        m.spin(chalk,0,.018,[(.811,.21),(.885,.177),(.971,.195),(1.051,.109)],12)
        m.spin(relief,0,.018,[(.955,.19),(.997,.203)],12)
        for side in [-1,1]:
            tube(m,pale,[(side*.153,-.103,.89),(side*.054,-.141,.778),(-side*.071,-.164,.652)],.023,5)
            for j in range(4):
                u=(j-1.5)*.025
                tube(m,pale,[(side*.113,-.361,.635+u),(.062*side,-.369,.608+u),(side*.024,-.349,.596+u)],.012,5)
            for j in range(4):
                t=.18*j
                tube(m,relief,[(side*.172,-.151,.753-t*.036),(side*.238,-.219,.638-t*.036),(side*.332,-.177,.517-t*.021)],.014,5)
            for j in range(4):
                u=side*(.093+j*.041)
                tube(m,relief,[(u,-.22,.353),(1.135*u,-.288,.212),(1.131*u,-.275,.148)],.012,6)
        # All 12 mouth ferrules end at (0,-.304,1.115), shared with jets().
        wide=[.157,.228,.223,.153,.191,.15,.162,.165,.179,.137,.187,.201][i]
        egg(m,cast,0,.0,1.222,wide,.194,.205,14,11,.039)
        egg(m,cast,0,-.17,1.151,wide*.731,.108,.092,12,8,.04)
        egg(m,cast,0,-.237,1.169,.093,.068,.047,10)
        m.tube(cast,(0,-.233,1.115),(0,-.303,1.115),.062,10,.047)
        m.tube(black,(0,-.304,1.115),(0,-.309,1.115),.034,9)
        for k in [-1,1]:
            if i not in (5,9):
                ear=[.119,.151,.101,.318,.18,.0,.166,.161,.091,.0,.151,.132][i]
                if i in (0,2,8):
                    egg(m,cast,k*wide*.941,.017,1.339,.082,.058,.083)
                    egg(m,black,k*wide*.967,-.017,1.339,.058,.034,.059)
                else:
                    end=(wide*k*(1.158 if i!=3 else .912),.067,1.317+ear)
                    tube(m,cast,[(wide*.682*k,.026,1.303),(wide*.94*k,.037,1.32+ear*.60),end],[.062,.053,.012],7)
            egg(m,edge,k*wide*.64,-.142,1.243,.051,.044,.037)
            egg(m,black,k*wide*.64,-.166,1.243,.031,.032,.029)
            tube(m,cast,[(k*.043,-.179,1.261),(k*wide*.735,-.154,1.31),(k*wide*.941,-.094,1.295)],.022,6)
            if i==1:
                tube(m,edge,[(k*.161,.039,1.335),(k*.269,.04,1.389),(k*.348,.024,1.456),(k*.354,.0,1.562)],[.064,.059,.034,.004],9)
            if i==7:
                tube(m,cast,[(k*(.158+.097*sin(t)),.043+.111*sin(t),1.371+.137*cos(t)) for t in repeat(-.73,4.53,12)],
                     [linear(.054,.009,j,12) for j in range(13)])
            if i==4:
                tube(m,edge,[(k*.095,0,1.358),(k*.181,.072,1.449),(k*.172,.155,1.57)],[.036,.031,.005])
                tube(m,edge,[(k*.17,.055,1.453),(k*.237,.109,1.516)],[.029,.005])
                curl(m,k*.163,-.241,1.126,.09,k,cast)
            if i==2:
                for j in range(4):
                    tube(m,black,[(k*.19,-.101,1.304-.04*j),(k*.213,-.071,1.288-.04*j),(k*.192,.025,1.264-.04*j)],.008,5)
            if i in [0,2,3,6,10,11]:
                egg(m,black,k*.047,-.296,1.187,.014,.009,.011,6,5)
            if i==11:
                m.tube(edge,(k*.088,-.198,1.118),(k*.105,-.282,1.181),.029,7,.007)
        if i==9:
            for j in range(5):egg(m,cast,0.,j*.053-.105,1.416+.041*sin(j*.651),.044,.056,.078)
            m.tube(edge,(0,-.194,1.226),(0,-.321,1.161),.079,7,.009)
        if i==6:
            for j in range(11):
                t=j/10
                tube(m,black,[(0,.037+t*.146,1.404-t*.256),(.033,.091+t*.149,1.469-t*.256),(-.055,.195+t*.119,1.405-t*.202)],.033)
        if i==5:
            for j in range(5):
                m.spin(edge,0,0,[(1.309+.018*j,.149-.012*j),(1.316+.018*j,.139-.011*j)],10)
        emit(m,'水力钟  '+str(i+1).zfill(2)+' '+name,True,(x,y,z),yaw)

def wildlife(*,mesh_only=False,materials=None):
    """Stag and water hounds. Keep all nozzle coordinates in fountain space."""
    from bronzes import Skin,sweep,ear,boss
    if materials is None:
        bronze_cast,patina,highlight,plinth=cast,black,edge,stone
    else:
        bronze_cast,patina,highlight,plinth=(materials['洋楼  '+n] for n in ('红铜兽首','青铜阴部','铜棱高光','砂岩石'))
    # The large plates of the shoulder, rib cage and haunch overlap and
    # share one continuous skin. Smaller cast details sit on this surface.
    m=Mesh()
    deer=Skin(.0142)
    sculpt=deer.muscle
    sculpt((0,-.638,1.245),(0,.365,1.285),.211,.270,.085)
    sculpt((0,-.342,1.339),(0,.585,1.331),.198,.191,.071)
    sculpt((0,-.425,1.184),(0,.49,1.254),.183,.182,.092)
    sculpt((0,.096,1.261),(0,.601,1.253),.231,.249,.095)
    sculpt((0,-.373,1.012),(0,-.295,1.59),.195,.239,.098)
    # Withers into nuchal crest, throat and larynx.
    sculpt((0,-.257,1.16),(0,-.562,1.996),.148,.182,.100)
    sculpt((0,-.44,1.35),(0,-.603,2.10),.116,.136,.074)
    sculpt((0,-.556,1.245),(0,-.678,1.887),.076,.071,.064)
    sculpt((0,-.479,2.01),(0,-.827,2.004),.148,.176,.047)
    sculpt((0,-.624,1.97),(0,-.987,1.941),.084,.096,.046)
    sculpt((0,-.688,2.054),(0,-.952,1.983),.071,.062,.035)
    sculpt((0,-.611,1.904),(0,-.982,1.891),.072,.048,.026)
    sculpt((0,.465,1.382),(.029,.683,1.176),.065,.071,.034)
    for s in (-1,1):
        x=.146*s
        # Forequarter. The humerus slopes back to the elbow, the narrow
        # cannon bends through the fetlock. Feet stay on the historic plinth.
        shift=.044*s
        sculpt((s*.119,-.205,1.505),(s*.173,-.480,1.059),.098,.139,.066)
        sculpt((s*.144,-.459,1.283),(s*.154,-.307,.910),.097,.106,.062)
        sculpt((s*.12,-.457,1.445),(s*.078,-.642,1.891),.058,.074,.044)
        sculpt((x,-.362,1.02),(x,-.396+shift,.657),.049,.058,.034)
        sculpt((x,-.394+shift,.745),(x,-.392+shift,.633),.046,.051,.028)
        sculpt((x,-.398+shift,.715),(x,-.396,.488),.034,.039,.020)
        sculpt((x,-.392,.545),(x,-.430,.434),.041,.046,.018)
        # Hindquarter. Offset stifles, high hocks, Achilles and pasterns.
        sculpt((s*.108,.406,1.461),(s*.169,.197,.943),.121,.169,.076)
        sculpt((s*.128,.423,1.394),(s*.143,.409,.951),.110,.116,.060)
        sculpt((s*.169,.224,1.014),(x,.470+shift,.680),.062,.071,.039)
        sculpt((s*.147,.403,1.076),(x,.475+shift,.704),.049,.053,.028)
        sculpt((x,.462+shift,.795),(x,.469+shift,.665),.051,.047,.029)
        sculpt((x,.465+shift,.734),(x,.416,.488),.034,.036,.021)
        sculpt((x,.417,.57),(x,.376,.429),.040,.046,.024)
        # Jowl, superciliary arch, eye socket and nasal bridge.
        sculpt((s*.08,-.574,1.996),(s*.083,-.747,1.873),.066,.076,.032)
        sculpt((s*.126,-.635,2.07),(s*.116,-.799,2.031),.037,.033,.015)
    for s in (-1,1):
        sculpt((s*.138,-.692,2.013),(s*.118,-.792,2.006),.031,.033,.008,True)
    deer.build(m,bronze_cast)
    boss(m,patina,0,-.977,1.954,.080,.061,.045,22,12)
    for s in (-1,1):
        x=.146*s
        # Each hoof is cloven. The bottom and toe centres remain aligned to
        # the original 0.407 m sole and +/-0.412 m contact stations.
        for t in (-1,1):
            y=t*.412-.032
            for k in (-1,1):
                with m.at(x+k*.022,y,0,k*.068):
                    # Swept wall of the hoof with a forward-pointing toe.
                    for j,(z,r,d,off) in enumerate([(.407,.021,.063,-.009),(.416,.024,.077,-.009),(.438,.024,.071,-.006),(.476,.022,.046,.014),(.488,.018,.038,.019)]):
                        a=m.verts((r*cos(i*tau/16),off+d*sin(i*tau/16),z) for i in range(16))
                        if not j:m.face(patina,tuple(range(a+15,a-1,-1)))
                        else:
                            for i in range(16):
                                u=a+i;v=a+(i+1)%16
                                m.face(patina,(u-16,v-16,v,u),True)
                    m.face(patina,tuple(range(a,a+16)))
                boss(m,patina,x+k*.023,y+.066,.504,.011,.014,.022,10,6)
        ear(m,bronze_cast,s)
        boss(m,patina,s*.128,-.736,2.011,.023,.038,.023,20,10)
        boss(m,bronze_cast,s*.148,-.747,2.016,.004,.007,.005,10,6)
        sweep(m,bronze_cast,[(s*.136,-.696,2.000,.006),(s*.151,-.731,2.036,.009),(s*.135,-.761,2.030,.008),(s*.107,-.797,2.002,.003)],10)
        sweep(m,patina,[(s*.060,-.996,1.916,.003),(s*.078,-.936,1.907,.005),(s*.079,-.868,1.913,.004),(s*.075,-.830,1.921,.002)],8)
        sweep(m,bronze_cast,[(s*.066,-1.008,1.942,.004),(s*.057,-1.024,1.965,.006),(s*.032,-1.030,1.971,.004)],9)
        # Cast antler beams, ridged burrs, bez and crown tines. Each socket
        # mouth is centred exactly on the matching start in horns().
        beam=[(s*.084,-.568,2.088,.048),(s*.134,-.556,2.171,.046),
              (s*.216,-.492,2.256,.042),(s*.346,-.405,2.333,.038),
              (s*.497,-.307,2.373,.034),(s*.637,-.219,2.425,.026)]
        sweep(m,highlight,beam,18,5)
        for dz,r in ((0,.061),(.021,.058)):
            sweep(m,bronze_cast,[(s*(.114+dz*.56),-.564,2.139+dz,r*.84),
                     (s*(.119+dz*.56),-.561,2.147+dz,r),
                     (s*(.125+dz*.56),-.558,2.154+dz,r*.85)],16,2)
        for j,(xx,yy,zz) in enumerate(p for p in horns() if p[0]*s>0):
            px,py,pz,_=beam[j+2]
            tip=Vector((xx,yy,zz))
            axis=Vector((xx*2.9,yy*3.11,WATER-zz+4*3.48)).normalized()
            def end(d,r):return (*tuple(tip-axis*d),r)
            sweep(m,highlight,[(px,py,pz,.035-j*.002),
                 (px+(xx-px)*.52,py+.024,pz+.056,.031-j*.001),
                 (xx-s*.039,yy+.061,zz-.132,.024),end(.054,.018),end(.017,.018),end(.005,.024)],14,4)
            sweep(m,patina,[end(.006,.019),end(.0003,.017)],14,2)
        sweep(m,highlight,[(s*.169,-.526,2.205,.032),(s*.217,-.613,2.267,.025),
              (s*.244,-.739,2.342,.015),(s*.253,-.781,2.431,.002)],13,4)
        sweep(m,highlight,[(s*.433,-.349,2.356,.026),(s*.474,-.276,2.481,.02),
              (s*.499,-.190,2.557,.012),(s*.522,-.176,2.608,.001)],12,4)
    m.spin(plinth,0,0,[(.20,.794),(.395,.696),(.411,.679),(.438,.621)],48)
    stag=m
    m=Mesh()
    m.spin(plinth,0,.04,[(-.15,.554),(-.018,.504),(0,.49)],36)
    dog=Skin(.0122)
    sculpt=dog.muscle
    # Sighthound silhouette: keel below the elbow, tucked waist and a
    # spring through the lumbar spine. Head raised at the water outlet.
    sculpt((0,-.378,.492),(0,.135,.536),.128,.183,.048)
    sculpt((0,-.114,.519),(0,.401,.541),.091,.092,.054)
    sculpt((0,.076,.55),(0,.436,.509),.119,.135,.035)
    sculpt((0,-.26,.368),(0,-.215,.681),.121,.134,.067)
    sculpt((0,-.177,.446),(0,-.417,.851),.084,.104,.067)
    sculpt((0,-.267,.548),(0,-.482,.862),.079,.080,.047)
    sculpt((0,-.372,.822),(0,-.603,.846),.099,.104,.044)
    sculpt((0,-.481,.837),(0,-.723,.885),.059,.056,.035)
    sculpt((0,-.49,.805),(0,-.718,.813),.054,.036,.018)
    for s in (-1,1):
        x=s*.115
        # Front legs in opposing phases, bent carpi and compact paws.
        elbow=-.178+.048*s
        wrist=-.313-.047*s
        sculpt((s*.085,-.143,.641),(s*.107,-.294,.414),.064,.089,.049)
        sculpt((s*.107,-.307,.514),(x,elbow,.288),.058,.061,.033)
        sculpt((x,elbow,.361),(x,wrist,.136),.034,.043,.024)
        sculpt((x,wrist,.18),(x,wrist,.112),.03,.033,.018)
        sculpt((x,wrist,.161),(x,-.369,.045),.023,.025,.017)
        knee=.132-.059*s
        hock=.360-.034*s
        sculpt((s*.081,.328,.652),(x,knee,.313),.078,.100,.045)
        sculpt((s*.101,.304,.607),(x,.303,.357),.074,.089,.043)
        sculpt((x,knee,.361),(x,hock,.162),.042,.051,.028)
        sculpt((x,.282,.445),(x,hock,.175),.029,.034,.025)
        sculpt((x,hock,.213),(x,hock,.134),.028,.033,.017)
        sculpt((x,hock,.175),(x,.346,.042),.022,.025,.018)
        for k in (-1,1):
            y=k*.355-.035
            sculpt((x,y+.063,.062),(x,y-.034,.035),.039,.036,.018)
        sculpt((s*.052,-.439,.845),(s*.058,-.557,.778),.041,.043,.023)
        sculpt((s*.081,-.481,.897),(s*.074,-.584,.881),.019,.021,.010)
    for s in (-1,1):
        sculpt((s*.084,-.517,.871),(s*.068,-.587,.856),.017,.019,.007,True)
    dog.build(m,bronze_cast)
    # Nose, lower jaw and the narrow dark lip of the spout.
    boss(m,patina,0,-.717,.903,.047,.037,.027,16,9)
    boss(m,bronze_cast,0,-.674,.824,.052,.060,.025,18,9)
    sweep(m,patina,[(0,-.654,.855,.033),(0,-.703,.858,.035),
          (0,-.729,.86,.036),(0,-.749,.862,.031)],16,3)
    for s in (-1,1):
        ear(m,bronze_cast,s,True)
        boss(m,patina,s*.076,-.552,.861,.015,.020,.013,16,8)
        boss(m,bronze_cast,s*.088,-.558,.865,.003,.004,.003,9,5)
        sweep(m,bronze_cast,[(s*.087,-.528,.860,.003),(s*.088,-.546,.874,.005),
            (s*.079,-.569,.875,.004),(s*.066,-.581,.858,.002)],8,3)
        sweep(m,patina,[(s*.033,-.721,.851,.005),(s*.052,-.663,.837,.005),
             (s*.056,-.608,.831,.004),(s*.061,-.57,.835,.002)],9,3)
        sweep(m,bronze_cast,[(s*.037,-.730,.895,.003),(s*.029,-.743,.905,.004),
                            (s*.012,-.750,.909,.002)],8,3)
        for k in (-1,1):
            y=k*.355-.035
            for toe in (-1,0,1):
                boss(m,bronze_cast,s*.115+toe*.021,y-.027+.008*abs(toe),.031,.017,.039,.0308,12,7)
                boss(m,patina,s*.115+toe*.021,y-.061+.008*abs(toe),.019,.007,.012,.007,8,5)
    sweep(m,bronze_cast,[(0,.332,.591,.045),(.044,.443,.543,.035),
          (.083,.562,.481,.026),(.098,.669,.497,.020),
          (.088,.744,.584,.014),(.055,.765,.676,.009),(.021,.742,.719,.002)],14,5)
    if mesh_only:return stag,m
    emit(stag,'大水法  逐鹿与八道角泉',False)
    for j,(yaw,x,y,z) in enumerate(dogs()):
        if not j:dog=emit(m,'水猎  铜犬',False,(x,y,z),yaw)
        else:duplicate(dog,False,(x,y,z),yaw)

def towers():
    m=Mesh()
    basin(m,ellipse(4.56,4.56,n=96,flutes=8),(0,0))
    for w,z,h,mat in [(2.8,.481,.429,stone),(2.63,.803,.281,pale),(2.263,1.422,1.,chalk),(2.461,2.,.222,stone)]:
        m.box(mat,0,0,z,w,w,h)
    for i in range(4):
        with m.at(a=i*pi/2):
            m.box(relief,0,-1.13,1.406,1.848,.069,.753)
            for s in [-1,1]:
                post(m,s*1.061,-1.094,.92,.991,.083,False)
                curl(m,s*.54,-1.176,1.44,.264,s)
            acanthus(m,0,-1.205,1.411,.32)
    for j in range(13):
        w=2.083-.142*j;h=2.09+j*.443
        m.box(stone,0,0,h+.211,w,w,.466)
        m.box(pale,0,0,h+.427,w+.13,w+.13,.083)
        for i in range(4):
            with m.at(a=i*pi/2):
                m.box(relief,0,-w/2-.016,h+.23,w*.8,.052,.265)
                m.box(chalk,w*.472,-w*.483,h+.203,.08,.094,.429)
    m.spin(gild,0,0,[(7.80,.139),(7.887,.15),(8.06,.061)],9)
    for j in range(24):
        t=j*tau/24
        m.spin(cast,3.39*cos(t),3.39*sin(t),[(.223,.062),(.36,.043),(.435,.061)],8)
    first=emit(m,'大水法  十三级喷水塔',False,(-15.80,-7.67,0))
    duplicate(first,False,(15.80,-7.67,0))

def grotto():
    m=Mesh()
    basin(m,ellipse(7.81,4.68,n=144,flutes=10),(0,0))
    # Seven successively wider cascade trays below the lion spout.
    for i in range(7):
        top=5.22-i*.729
        v=5.753-.308*i
        width=1.066+.083*i
        m.box(relief,0,v+.801,top*.5-.038,width*1.686,1.743,top-.042)
        m.spin(chalk,0,v,[(top-.29,width*.49),(top-.148,width*.857),(top-.064,width),(top+.023,width*.967)],22)
        m.spin(pool,0,v,[(top+.024,width*.944),(top+.042,width*.921)],22)
        for j in range(19):
            t=pi*1.113+j/18*pi*.774
            x=width*cos(t);y=v+width*sin(t)
            tube(m,jet,[(x*.93,y+.067,top+.043),(x,y-.071,top-.065),(x*1.037,y-.183,top-.29),(x*1.058,y-.257,top-.811 if i<6 else .31)],.034,5)
    # Concave rear of the central niche with an axial opening, curved surround and pediments.
    for i in range(16):
        a,b=i*pi/16,(i+1)*pi/16
        x=1.74*(cos(a)+cos(b))/2;y=7.72+.79*(sin(a)+sin(b))/2
        with m.at(x,y,0,atan2(.79*(sin(b)-sin(a)),1.74*(cos(b)-cos(a)))):
            m.box(stone,0,0,4.055,hypot(1.74*(cos(b)-cos(a)),.79*(sin(b)-sin(a)))+.051,.494,8.11)
    arch(m,0,7.257,7.212,1.559,.961,1.38,23)
    for z,r in [(7.251,1.57),(7.211,2.18),(7.277,2.46)]:
        tube(m,pale,[(r*cos(t),6.527,z+r*sin(t)) for t in repeat(0,pi,32)],.086,8)
    shell(m,0,6.49,9.155,1.28,2.327)
    for s in [-1,1]:
        curl(m,s*.590,6.392,9.704,.773,s)
        tube(m,pale,[(s*(1.98-.87*t),6.36,8.698+1.551*sin(t*pi/2)) for t in repeat(0,1,17)],.115,6)
    acanthus(m,0,6.199,9.371,.713,13)
    for i in range(25):
        t=i*pi/24
        m.tube(pale,(2.365*cos(t),6.542,7.22+2.365*sin(t)),(2.39*cos(t),6.412,7.22+2.39*sin(t)),.097,8,.072)
    for s in [-1,1]:
        with m.at(0,0,0):
            m.box(relief,s*2.026,7.481,3.628,1.036,1.76,7.3)
            post(m,s*1.695,6.788,1.162,6.218,.219)
            post(m,s*2.31,6.818,1.24,5.926,.205)
            m.box(chalk,s*2.05,6.992,7.244,1.391,1.176,.341)
            m.box(plaster,s*4.095,8.011,3.069,3.47,.99,6.138)
            m.box(chalk,s*4.144,7.583,5.963,3.33,.362,.271)
            m.box(relief,s*6.025,7.851,3.391,1.646,1.644,6.71)
            m.box(stone,s*6.025,7.028,3.836,1.184,.11,3.994)
            post(m,s*6.025,6.911,2.319,3.99,.273,True)
            for h,w in [(1.,1.924),(1.394,1.668),(6.324,1.846),(6.703,2.042)]:
                m.box(chalk,s*6.025,7.819,h,w,w,.235)
            urn(m,s*6.025,7.819,6.85,.394,pale)
            for i in range(3):
                curl(m,s*(3.217+i*.944),7.196,3.312+i*.142,.517,s)
                acanthus(m,s*(3.231+i*.976),7.173,4.729,.376)
            curl(m,s*3.589,7.166,6.459,.659,-s)
            curl(m,s*2.188,6.375,7.516,.589,s)
            for i in range(11):
                t=i/10;wx=s*(6.847+t*4.12)
                ht=4.93*(1-t*t)+.808
                m.box(relief,wx,8.153,ht/2,.469,.846,ht)
                m.box(chalk,wx,8.153,ht,.511,1.01,.242)
            curl(m,s*7.815,7.449,4.878,1.098,s)
            curl(m,s*9.04,7.403,2.773,.777,-s)
            tube(m,pale,[(s*(6.778+4.38*t),7.516,5.786-4.93*t*t) for t in repeat(0,1,19)],.164,8)
            m.box(chalk,s*5.813,7.91,.622,8.487,2.742,1.253)
    for j in range(15):
        t=tau*j/15
        egg(m,relief,.55*cos(t),6.991,7.016+.562*sin(t),.199,.264,.213,9,6)
        curl(m,.586*cos(t),6.759,7.05+.543*sin(t),.126,1)
    egg(m,chalk,0,6.895,7.005,.525,.402,.531)
    for s in [-1,1]:
        egg(m,stone,s*.225,6.555,7.083,.097,.074,.081)
        egg(m,chalk,s*.131,6.519,6.911,.181,.129,.122)
    m.tube(black,(0,6.611,6.76),(0,6.488,6.76),.163,12)
    emit(m,'大水法  石龛、狮口与七叠水盘',False)

def upper_hall():
    # A recessed triple bay between two projecting clock pavilions.
    m=Mesh()
    for k in [-1,1]:
        m.box(stone,k*14.533,36.873,2.081,8.587,18.301,4.016)
    m.box(chalk,0,27.39,1.91,37.905,37.168,3.957)
    for j in range(40):
        for k in range(19):
            xx=(j-19.5)*.94;y=9.28+.97*(k+.5)
            m.quad(floor[(k+3*j)%5],(xx-.466,y-.479,4.),(xx+.466,y-.479,4.),(xx+.466,y+.479,4.),(xx-.466,y+.479,4.))
    m.box(stone,0,27.39,3.906,37.89,37.172,.154)
    for s in [-1,1]:
        for j in range(25):
            h=(j+1)*.16
            y=8.781+j*.367
            m.box(chalk,s*21.273,y,h*.5,4.854,.368,h)
            for k in [-1,1]:
                m.box(relief,s*21.273+k*2.343,y,h*.5+.061,.217,.379,h+.127)
        for k in [-1,1]:
            bal(m,(s*21.273+k*2.313,8.59,.14),(s*21.273+k*2.313,17.732,4.),9)
        m.box(plaster,s*21.298,20.568,1.927,4.823,5.62,4.039)
        m.box(chalk,s*21.298,20.568,3.966,4.852,5.641,.109)
        m.box(chalk,s*18.76,20.58,3.926,.244,5.81,.146)
        bal(m,(s*18.69,8.861,4.),(s*18.69,17.732,4.),7)
        bal(m,(s*18.69,23.38,4.),(s*18.69,45.72,4.),14)
        bal(m,(s*23.512,17.862,4.),(s*23.512,23.366,4.),4)
        bal(m,(s*18.869,23.33,4.),(s*23.541,23.33,4.),3)
    bal(m,(-18.75,8.96,4.),(18.75,8.96,4.),25)
    m.box(plaster,0,8.81,2.026,38.14,.37,3.836)
    for k in [-1,1]:
        for i in range(3):
            with m.at(k*(11.44+i*2.784),8.62):
                m.box(stone,0,0,1.902,2.531,.218,2.998)
                acanthus(m,0,-.139,2.08,.621,9)
    emit(m,'远瀛观  石台、栏列与双梯',False)
    m=Mesh()
    with m.at(0,38,4):
        for j in [-2,-1,0,1,2]:
            wing=abs(j)==2
            x=j*4.848
            y=-9.93 if wing else -5.995
            m.box(stone,x,(y+6.963)/2,.17,4.846,6.944-y,.319)
            m.box(wood,x,(y+6.963)/2,6.593,4.846,6.944-y,.23)
            for s in [-1,1]:
                with m.at(x,y if s<0 else 6.808,.314,pi if s>0 else 0):
                    opening(m,4.848,6.242,'light' if j else 'door',True)
                    for k in [-1,1]:
                        post(m,k*1.971,-.278,0,6.18,.244,True)
                        curl(m,k*.836,-.52,4.69,.46,k,gild)
                    cornice(m,4.853,0,6.143)
                    if not j:m.box(chalk,0,-.382,-.231,3.21,1.183,.161)
            if wing:
                s=j/2
                with m.at(s*7.15,-7.974,.318,-s*pi/2):
                    opening(m,3.994,6.209,'light')
                with m.at(x,-1.459,6.662):
                    roof(m,2.929,8.88,0,1.741)
                with m.at(x,-7.328,7.40):
                    m.box(relief,0,0,1.287,3.138,3.186,2.584)
                    for t in range(4):
                        with m.at(a=pi*t/2):
                            m.tube(lapis,(0,-1.589,1.496),(0,-1.726,1.496),.649,24)
                            for a in repeat(0,11*pi/6,11):
                                m.tube(gold,(.468*cos(a),-1.75,1.496+.468*sin(a)),(.569*cos(a),-1.75,1.496+.569*sin(a)),.021,6)
                            m.tube(gold,(0,-1.758,1.496),(.27,-1.758,1.325),.038,6)
                            m.tube(gold,(0,-1.758,1.496),(0,-1.758,1.963),.027,6)
                            m.box(chalk,1.461,-1.571,1.373,.256,.246,2.42)
                    roof(m,1.912,1.912,2.457,1.471)
        for k in [-1,1]:
            for j in range(4):
                with m.at(12.06*k,-7.836+j*4.181,.313,k*pi/2):
                    opening(m,4.18,6.252,'light' if j!=2 else 'door',False)
                    cornice(m,4.182,0,6.197)
                    if j==2:m.box(chalk,0,-.401,-.236,2.437,.914,.152)
            for j in range(4):
                x=k*(j+1)*2.398
                m.box(timber,x,0,6.038,.24,12.36,.319)
            post(m,k*4.664,0,.287,6.165,.257,True)
        m.box(relief,0,.312,7.717,10.644,9.795,2.291)
        roof(m,7.933,6.896,6.674,2.057,1.239,True)
        roof(m,6.128,5.617,8.881,3.637,.19,True)
        with m.at(y=-6.133):crown(m,6.38,3.377)
        m.spin(gild,0,0,[(12.44,.851),(12.68,.659),(12.989,.329),(13.18,.374),(13.45,.157)],18)
    emit(m,'远瀛观  凹字楼与双钟亭',False)

def cranes(m):
    # A pair of cast cranes hold the outer edge of the imperial silk shade.
    front,rear=-23.817,-25.078
    for s in (-1,1):
        with m.at(s*1.638,front):
            m.spin(black,0,0,[(.889,.33),(1.014,.332),(1.035,.286),(1.097,.233)],12)
            for k in (-1,1):
                x=.081*k
                tube(m,cast,[(x,0,1.061),(x,-.016,1.411),(x,.009,1.493),(x,0,1.924)],[.047,.031,.035,.041],8)
                for i in (-1,0,1):m.tube(edge,(x,0,1.097),(x+.061*i,.145,1.081),.019,6,.005)
            egg(m,cast,0,-.095,2.018,.209,.343,.273,14,9,.126)
            for k in (-1,1):
                tube(m,cast,[(.147*k,-.042,2.082),(.334*k,-.072,2.304),(.443*k,-.185,2.46),(.583*k,-.273,2.623)],[.111,.085,.073,.024],9)
                for j in range(11):
                    t=j/10
                    u=k*(.184+.365*t)
                    tube(m,cast if j%2 else edge,[(u,-.061-.202*t,2.084+.476*t),(u+.083*k,-.351-.012*t,1.99+.351*t),(u+.185*k,-.489-.141*t,1.803+.37*t)],[.052,.066,.009],6)
            for t in range(-2,3):m.tube(black,(.037*t,-.268,1.948),(.093*t,-.653,1.673+.027*t),.061,7,.01)
            tube(m,cast,[(0,.085,2.122),(-s*.072,.139,2.284),(-s*.092,.156,2.423),(-s*.054,.107,2.61),
                         (0,.019,2.811),(-s*.01,-.022,3.),(-s*.096,-.02,3.16),(-s*.187,0,3.231)],
                        [.132,.091,.073,.065,.066,.061,.068,.082],12)
            egg(m,cast,-s*.234,0,3.238,.137,.096,.091,12)
            egg(m,edge,-s*.224,0,3.319,.076,.054,.029)
            for k in (-1,1):
                egg(m,black,-s*.263,k*.091,3.251,.016,.011,.018,8,4)
                m.tube(edge,(-s*.336,0,3.228+.025*k),(-s*.567,0,3.217+.012*k),.031,8,.01)
        m.spin(gild,s*.936,rear,[(2.638,.054),(3.35,.043),(3.453,.061)],10)
    m.tube(gild,(-1.106,front,3.217),(1.106,front,3.217),.027,9)
    m.tube(gild,(-1.036,rear,3.438),(1.036,rear,3.438),.039,9)
    def cloth(i,j):
        t=i/64;u=j/12
        return 2.053*(t-.5),rear+u*(front-rear),3.454-.223*u+(.021*sin(t*16*tau)-.09)*sin(pi*u)
    for i in range(64):
        for j in range(12):
            m.quad(silk,cloth(i,j),cloth(i+1,j),cloth(i+1,j+1),cloth(i,j+1))
        if i%2:continue
        x=-1.+i/31
        m.tube(gold,(x,front,3.21),(x,front,3.163),.009,6)
        m.spin([lapis,tile,red2,gild,pale][(i//2)%5],x,front,[(3.02,.005),(3.058,.029),(3.143,.022),(3.174,.01)],6,False)

def throne():
    m=Mesh()
    # Five bent stone leaves and stepped throne platform facing the fountain.
    for j in range(6):
        w=5.847-j*.342
        m.spin(stone if j%2 else chalk,0,-25.35,[(.153*j,w),(.153*j+.15,w)],10,False)
    for j in range(-2,3):
        a=j*.208;xx=14.61*sin(a);yy=-28.61+14.61*(1-cos(a))
        with m.at(xx,yy,0,a+pi):
            m.box(chalk,0,0,3.846,3.107,.543,7.681)
            m.box(stone,0,0,7.842,3.16,.823,.171)
            m.box(chalk,0,0,7.984,3.184,.774,.149)
            for j in range(9):
                m.box(pale,(j-4)*.34,-.358,7.702,.127,.277,.241)
            m.box(stone,0,-.245,3.804,2.245,.157,5.996)
            m.box(relief,0,-.30,3.818,1.922,.106,5.711)
            m.box(pale,0,0,7.472,3.319,.96,.194)
            m.box(chalk,0,0,.694,3.201,.852,.969)
            post(m,1.457,-.336,.64,6.753,.126,True)
            urn(m,1.452,-.026,7.625,.309)
            for k in [-1,1]:
                for i in range(3):
                    curl(m,k*.333,-.419,2.26+i*1.47,.351,k,stone)
                    leaf(m,pale,(0,-.412,1.78+1.47*i),pi/2+.611*k,.867,.189)
            tube(m,pale,[(0,-.414,z) for z in repeat(1.175,6.278,5)],.041)
    for s in [-1,1]:
        with m.at(s*11.321,-24.869,0,pi+s*.38):
            for k in [-1,1]:
                m.box(stone,k*1.587,0,1.646,.932,.872,3.379)
                post(m,k*1.682,-.533,0,3.649,.201)
            arch(m,0,0,3.135,1.159,.828,1.124,21)
            curl(m,1.353,-.644,4.188,.475,1)
            curl(m,-1.353,-.644,4.188,.475,-1)
            urn(m,0,0,5.079,.222)
        urn(m,s*5.15,-23.675,0,.481)
    m.box(gild,0,-24.618,1.473,1.944,1.066,.195)
    m.box(wood,0,-24.997,2.02,1.957,.161,1.318)
    for s in [-1,1]:
        m.box(gild,s*.953,-24.668,1.711,.131,1.09,.346)
        for t in [-1,1]:m.spin(gild,s*.864,-24.60+t*.427,[(.897,.076),(1.11,.145),(1.447,.075)],9)
    cranes(m)
    m.box(gild,0,-24.927,2.731,2.023,.217,.092)
    m.box(wood,0,-24.68,1.104,1.607,.974,.327)
    for s in [-1,1]:
        with m.at(x=s*.477,y=-24.871,z=2.189,a=pi):
            acanthus(m,0,0,0,.361,10,gild)
        for i in range(3):
            m.box(gild,0,-24.67,1.161+.111*i,1.669,.989,.028)
    emit(m,'观水法  五折屏、石门与御座',False)

def site():
    ground=bpy.context.scene.objects.get('三园  地形与河床')
    if ground:
        for v in ground.data.vertices:
            x,y,z=v.co
            if x<1594 or x>1824 or y<462 or y>580:continue
            ymax=543 if x<1728 else 568
            t=min(1.,(x-1594)/12,(1824-x)/12,(y-462)/14,(ymax+9-y)/9)
            if t>0 and z>.058:v.co.z=z+(LEVEL-.058-z)*t*t*(3-2*t)
        ground.data.update()
    m=Mesh()
    # Paths under the western flight, the side gardens, east axis and both basins.
    m.box(earth,0,0,-.252,67.2,112.,.45)
    m.box(earth,0,58.,-.256,67.2,8.,.449)
    for j in range(34):
        y=-35.91+j*.895
        for i in range(34):
            x=(i-16.5)*1.076
            m.quad(rng.choice(floor),(x-.533,y-.444,-.004),(x+.533,y-.444,-.004),
                   (x+.533,y+.444,-.004),(x-.533,y+.444,-.004))
    for s in [-1,1]:
        m.box(stone,s*23.835,19.287,-.064,2.604,84.905,.126)
        m.box(stone,s*13.164,33.38,-.076,2.554,57.514,.141)
        m.box(stone,s*18.866,8.49,-.076,11.341,2.454,.141)
        m.box(stone,s*18.866,54.986,-.076,11.341,2.454,.141)
    emit(m,'海晏堂  十字甬道与石庭')
    m=Mesh()
    m.box(earth,0,3.111,-.288,66.,75.778,.491)
    m.box(earth,0,46.59,-.263,65.995,11.234,.431)
    m.box(earth,-40.5,-6.,-.279,15.6,67.,.476)
    for i in range(46):
        for j in range(31):
            x=(i-22.5)*1.116;y=(j-18)*1.037
            m.quad(rng.choice(floor),(x-.551,y-.51,-.004),(x+.551,y-.51,-.004),
                   (x+.551,y+.51,-.004),(x-.551,y+.51,-.004))
    for s in [-1,1]:
        m.box(stone,s*9.147,0,-.037,1.697,36.558,.071)
        m.box(stone,s*16.221,-17.09,-.038,13.811,1.793,.072)
        m.box(stone,s*24.052,-9.,-.038,1.744,18.021,.071)
    m.box(chalk,-36.3,-7.00,-.066,25.05,2.64,.13)
    emit(m,'西洋园  观水法石庭与通路',False)

def water_lines():
    """Moving jets in the browser, free-surface still exposure in Cycles."""
    m=Mesh()
    rand=Random(1787)
    # Smooth dielectric boundary, almost clear at 2 cm. Allow transmitted sunlight
    # on shadow rays instead of dark, opaque silhouettes on the coping.
    nt=jet.node_tree
    shader=bs(jet)
    for label,value in [('Base Color',(.91,.976,.984,1)),('Roughness',.035),('Transmission Weight',1.),('IOR',1.333)]:
        sock=shader.inputs[label]
        for link in list(sock.links):nt.links.remove(link)
        sock.default_value=value
    for link in list(shader.inputs['Normal'].links):nt.links.remove(link)
    # Fine capillary breakup: noise is evaluated in metres on the refractive surface.
    coord=nt.nodes.new('ShaderNodeTexCoord');coord.location=(-890,-480)
    ripples=nt.nodes.new('ShaderNodeTexNoise');ripples.location=(-647,-480)
    ripples.inputs['Scale'].default_value=81.;ripples.inputs['Detail'].default_value=2.1
    ripples.inputs['Roughness'].default_value=.47
    bump=nt.nodes.new('ShaderNodeBump');bump.location=(-370,-480)
    bump.inputs['Distance'].default_value=.0023;bump.inputs['Strength'].default_value=.52
    nt.links.new(coord.outputs['Object'],ripples.inputs['Vector'])
    nt.links.new(ripples.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    shadow=nt.nodes.new('ShaderNodeLightPath')
    clear=nt.nodes.new('ShaderNodeBsdfTransparent')
    mix=nt.nodes.new('ShaderNodeMixShader')
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    shadow.location=(270,520);clear.location=(620,400);mix.location=(860,200);out.location=(1120,220)
    nt.links.new(shadow.outputs['Is Shadow Ray'],mix.inputs[0])
    nt.links.new(shader.outputs[0],mix.inputs[1]);nt.links.new(clear.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])
    def bead(p,a,q=1.35):
        x,y,z=p
        k=m.verts([(x,y,z-a*q),(x,y,z+a*q)]+[(x+a*cos(j*tau/5),y+a*sin(j*tau/5),z) for j in range(5)])
        for j in range(5):
            u,v=k+2+j,k+2+(j+1)%5
            m.face(jet,(k,v,u),True);m.face(jet,(k+1,u,v),True)
    for num,(p,q,h,r) in enumerate(jets()):
        a=Vector((p[0]-1700,p[1]-510,p[2]))
        b=Vector((q[0]-1700,q[1]-510,q[2]))
        up=Vector((0,0,1));v=b-a;side=v.cross(up).normalized()
        def point(t):return a.lerp(b,t)+up*(4*h*t*(1-t))
        n=24 if num<12 else 8
        samples=344 if num<12 else 43
        # Extend inside the metal ferrule and keep the first few centimetres
        # smooth. Concentrate samples in the contracting throat.
        axial=(v+up*4*h).length
        for j in range(samples+1):
            t=j/samples
            bore=num<12
            if bore:t=(t**1.42)*(1+.014/axial)-.014/axial
            c=point(t)
            vel=v+up*(4*h*(1-2*t))
            binormal=side.cross(vel).normalized()
            a0=r*min(1.26,sqrt((v+up*4*h).length/vel.length))
            a0*=1.-.31*t**2
            if bore:
                # 28 mm outlet, 24 mm stream. Breakup grows downstream.
                d=max(0.,t*axial)
                a0*=1.+.16/(1.+(d/.048)**2)
                growth=d/(.172+d)
            c+=side*(r*.101*sin(47*t+num)*t)+binormal*(r*.157*sin(62*t+num)*t)
            ring=[]
            for k in range(n):
                u=tau*k/n
                w=a0*(.92+(.224+.311*t)*(.56*sin(67*t+3*u+num)+.26*cos(150*t+u*4)+.42*rand.uniform(-1.,1.)))
                if bore:
                    ripple=(.089*sin(67*t+3*u+num)+.044*cos(130*t+u*4)+.049*sin(u*7-218*t+num)+.074*sin(174*t-u*2)+.022*cos(u*5+369*t))
                    w=a0*(1.+growth*(1.+1.3*t)*ripple+.063*growth*rand.uniform(-1.,1.))
                ring.append(c+(cos(u)*side+sin(u)*binormal)*w)
            index=m.verts(ring)
            for k in range(n):
                u=index+k;w=index+(k+1)%n
                if j:m.face(jet,(u-n,u,w,w-n),True)
            if j==0:m.face(jet,tuple(range(index,index+n)))
        m.face(jet,tuple(reversed(range(index,index+n))))
        for j in range(809 if num<12 else 32):
            t=rand.random()**1.22;u=tau*rand.random()
            off=.003+t*rand.uniform(.02,.11)+r*rand.uniform(.9,1.22)
            if bore:
                # Shedding starts downstream, with very fine drops near the lip.
                t=.009+.991*t**.89
                vel=v+up*(4*h*(1-2*t))
                width=r*min(1.26,sqrt(axial/vel.length))*(1.-.31*t*t)
                off=width+rand.uniform(.001,.009)+t**.94*rand.uniform(.002,.148)
                pos=point(t)+(side*cos(u)+side.cross(vel).normalized()*sin(u))*off
                bead(pos,rand.uniform(.00054,.0026+.0028*t),rand.uniform(1.,2.15))
            else:bead(point(t)+(side*cos(u)+up*sin(u))*off,rand.uniform(.00095,.0053),rand.uniform(1.,2.6))
        if abs(b.z-2.04)<.02:
            for j in range(112 if num<12 else 26):
                u=tau*rand.random();t=rand.random()
                bead(b+Vector((cos(u)*t*.29,sin(u)*t*.29,rand.uniform(.004,.56)*t*(1-t))),rand.uniform(.0011,.0059))
            if num<12:
                for j in range(4):
                    radius=.064+.069*j
                    pts=[b+Vector((cos(t)*radius,sin(t)*radius,.0018*sin(7*t+j)-.0006)) for t in repeat(0,tau,32)]
                    tube(m,jet,pts,.0044-.00065*j,5)
    return place(m.finish(COL,'水线  正午齐喷'),1700,510,0)

def build():
    rng.seed(1786)
    site();facade();reservoir();pools();zodiac()
    wildlife();towers();grotto();upper_hall();throne();water_lines();parterres()
    return group(COL)

def parterres():
    # Clipped topiary and stepped hillside beds follow the copperplate silhouettes.
    templates={}
    def tree(hall,x,y,kind='tier',z=0.,size=1.):
        if kind in templates:
            ob=duplicate(templates[kind],hall,(x,y,z),rng.random()*tau)
        else:
            m=Mesh()
            if kind=='crown':
                r,n=1.341,9
                m.spin(timber,0,0,[(0,.137),(1.,.104),(9.191,.051)],9)
                levels=[(1.129+i*1.011,r*(1.-i*.091),.399 if i<8 else .753) for i in range(n)]
            elif kind=='torch':
                m.spin(timber,0,0,[(0,.107),(.945,.081),(3.612,.045)],8)
                levels=[(1.711,.996,.873),(2.739,.819,.746),(3.549,.536,.657)]
            elif kind=='hedge':
                m.spin(timber,0,0,[(-.068,.068),(.321,.051)],7)
                levels=[(.436,.533,.417)]
            else:
                m.spin(timber,0,0,[(-.217,.097),(.928,.066),(2.613,.048)],7)
                levels=[(.898,.791,.367),(1.493,.858,.384),(2.304,.691,.742)]
            for j,(height,w,h) in enumerate(levels):
                n=13
                for i in range(6):
                    t=i/5
                    def ray(k):
                        a=k*tau/n
                        radius=w*(.254+.746*sin(t*pi)**.69)*rng.uniform(.927,1.075)*(1.146-.272*t)
                        return (radius*cos(a),radius*sin(a),height+h*(2*t-1)+rng.uniform(-.044,.044))
                    base=m.verts(ray(k) for k in range(n))
                    if not i:m.face(foliage[2],tuple(reversed(range(base,base+n))))
                    else:
                        for k in range(n):
                            a=base+k;b=base+(k+1)%n
                            m.face(foliage[1 if i>3 else 0],(a-n,b-n,b,a),True)
                    if i==5:m.face(foliage[1],tuple(range(base,base+n)))
                for i in range(28):
                    t=rng.uniform(.12,.88);a=rng.uniform(0,tau)
                    rr=w*(.254+.746*sin(t*pi)**.69)*(1.146-.272*t)
                    x0=rr*cos(a);y0=rr*sin(a);z0=height+h*(t*2-1)
                    for u in [-1,1]:
                        k=m.verts([(x0,y0,z0+.146),(x0+.118*cos(a+.74*u),y0+.118*sin(a+.74*u),z0),(x0-.076*cos(a),y0-.076*sin(a),z0-.091)])
                        m.face(foliage[(i+j)%3],(k,k+1,k+2))
            ob=emit(m,'西洋园  '+{'crown':'层伞塔树','tier':'三叠修剪','torch':'柱柏','hedge':'黄杨篱'}[kind],hall,(x,y,z))
            templates[kind]=ob
        ob.scale=(size,size,size)
    for k in [-1,1]:
        for yy in [-21.,-10.,3.,13.,22.,33.,46.,54.]:
            tree(True,k*26.29,yy,'torch',size=rng.uniform(.976,1.28))
        for xx in [22.095,28.818]:
            for yy in range(13,56,5):tree(True,k*xx,float(yy),size=rng.uniform(.908,1.089))
        for j in range(5):
            tree(True,k*18.181,-14.732+j*.873,'hedge',size=.934)
        for xx in [18.717,25.038]:
            for yy in [-34.2,-30.1,-26.6]:tree(True,k*xx,yy,'torch',size=rng.uniform(.94,1.12))
        tree(False,k*6.187,-12.427,'crown')
        for xx in [26.732,30.727]:
            for j in range(12):
                tree(False,k*xx,-22.3+j*5.764,'torch',size=rng.uniform(1.01,1.52))
        for yy in [13.774,24.857,33.992,41.583]:
            tree(False,k*16.12,yy,'tier',4.,1.21)
        for yy in [-1.,3.6]:tree(False,k*13.315,yy,'tier',size=1.13)
        for j in range(16):tree(False,k*(11.836+.831*j),-14.641,'hedge')
        for j in range(22):tree(False,k*22.64,-19.285+.916*j,'hedge',size=1.20)
        for i in range(9):
            tree(False,k*(2.734+.612*i),-10.48,'hedge',size=.658)
            tree(False,k*(2.734+.612*i),-14.386,'hedge',size=.658)
        for t in [-1,1]:
            for j in range(7):tree(False,k*(5.196+t*2.512),-13.989+j*.564,'hedge',size=.63)
    m=Mesh()
    for s in [-1,1]:
        for x,y,w,d in [(5.229,-12.433,5.711,4.531),(16.031,16.136,3.646,13.31),(16.031,36.692,3.45,16.325)]:
            z=4. if y>0 else 0.
            m.box(foliage[1],s*x,y,z+.053,w,d,.103)
            for k in [-1,1]:
                m.box(chalk,s*x+k*w/2,y,z+.065,.131,d,.141)
                m.box(chalk,s*x,y+k*d/2,z+.065,w,.135,.141)
    emit(m,'西洋园  石界花畦',False)
