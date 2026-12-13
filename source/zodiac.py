# SPDX-License-Identifier: GPL-3.0-or-later
"""海晏堂十二辰。局部造型单位为厘米，首部以口内水线起点为原点。
按研究图版重绘轮廓，形制和推演范围见 research/生肖水法.md。
"""
import bpy
from mathutils import Vector as V
from math import sin,cos,pi,tau,sqrt,exp
from random import Random
import xiyang as palace
from craft import Mesh,material,place,group,rgb,bs

COL='27  海晏堂  十二辰'
NAMES='子鼠 丑牛 寅虎 卯兔 辰龙 巳蛇 午马 未羊 申猴 酉鸡 戌狗 亥猪'.split()
PORT=V((0,-.304,1.115))
REF={0,1,2,3,6,8,11}
CU=material('辰首  磨铜','79513C',.39,.73,7,.00011,.54,None,.19)
HIGH=material('辰首  铜棱','916243',.35,.78,8,.00009,.38,None,.24)
DARK=material('辰首  铜地','4C3329',.40,.73,9,.00013,.55)
CUT=material('辰首  铜阴','352922',.48,.69,14,.00016,.47)
EYE=material('辰首  研磨红铜','77533D',.24,.82,20,.00004,.21,None,.36)
CORE=material('辰首  管内暗铜','1A1615',.62,.39,18,.00024,.77)
TEETH=material('辰首  铜牙','9B7957',.34,.74,17,.00008,.44)
PALE=material('石衣  白石','DBCDB5',.54,0,9,.00071,.21)
RIM=material('石衣  细磨石边','E4D9BF',.44,0,18,.00058,.17)
SHADE=material('石衣  阴刻石','B8AA94',.63,0,4,.00096,.35)
BASE=material('石衣  青石座','BCAE96',.57,0,6,.0015,.38)
BOTH=(-1,1)

def blend(a,b,t):
    return a+(b-a)*t

def spline(rows,t):
    i=min(int(t),len(rows)-2);f=t-i
    return tuple(b+.5*f*((c-a)+f*((2*a-5*b+4*c-d)+f*(3*(b-c)+d-a)))
                 for a,b,c,d in zip(rows[max(i-1,0)],rows[i],rows[i+1],rows[min(i+2,len(rows)-1)]))

def curve(rows,n=3):
    return [spline(rows,j/n) for j in range((len(rows)-1)*n+1)]

def surface(m,col,rows,flip=False,caps=True,closed=True):
    """Array of rings. Interpolate normals along each contiguous patch."""
    prev=None
    for ring in rows:
        n=len(ring)
        idx=m.verts(ring)
        if prev is None:
            if caps:m.face(col,tuple(range(idx,idx+n))[::1 if flip else -1])
        else:
            for i in range(n if closed else n-1):
                j=(i+1)%n
                face=(prev+i,prev+j,idx+j,idx+i)
                m.face(col,face[::-1] if flip else face,True)
        prev=idx
    if caps:m.face(col,tuple(range(idx,idx+n))[::-1 if flip else 1])

def stroke(m,col,pts,radii,n=6,res=3,aspect=1,axis=None):
    """Tapered stroke transported along the sculpted fold or lock."""
    if isinstance(radii,(float,int)):radii=[radii]*len(pts)
    assert len(pts)==len(radii)
    samples=curve([(*p,r) for p,r in zip(pts,radii)],res)
    p=[V(q[:3]) for q in samples];rows=[];u=V(axis) if axis else None
    for j,o in enumerate(p):
        w=(p[min(j+1,len(p)-1)]-p[max(0,j-1)]).normalized()
        if u is None or abs(u.dot(w))>.98:u=w.orthogonal().normalized()
        u=(u-w*u.dot(w)).normalized();v=w.cross(u)
        r=max(.007,samples[j][3])
        rows.append([o+r*(u*cos(i*tau/n)+v*aspect*sin(i*tau/n)) for i in range(n)])
    surface(m,col,rows)

def ell(m,col,o,a,b,c,n=16,lat=10,axes=None):
    x,y,z=axes or (V((1,0,0)),V((0,1,0)),V((0,0,1)))
    p=V(o)
    ring=[x*(a*cos(i*tau/n))+y*(b*sin(i*tau/n)) for i in range(n)]
    surface(m,col,[[p+z*(c*sin(t))+u*cos(t) for u in ring]
                   for t in [(j/lat-.5)*(pi-.024) for j in range(lat+1)]])

def oriented(normal):
    y=-V(normal).normalized()
    x=y.cross(V((0,0,1))).normalized()
    return x,y,x.cross(y)

def socket(m,p,normal,w,h,depth,lip=.22,col=CU,n=22):
    """Turned-in return, a dark recess and a rim. Mouth and nostrils are open at front."""
    u,v,z=oriented(normal);p=V(p)
    rows=[]
    for scale,y in [(1+lip*2/w,lip),(1+lip/w,-lip*.6),(1,-lip*.87),(.925,0),(.79,depth)]:
        rows.append([p+v*y+scale*(u*(w*cos(i*tau/n))+z*(h*sin(i*tau/n))) for i in range(n)])
    surface(m,col,rows[:4],False,False)
    surface(m,CORE,rows[3:],False,False)
    k=m.verts(rows[-1]);m.face(CORE,tuple(range(k,k+n)))

# (longitudinal station, half breadth, chin or lip line, poll).
# Each species has independent muzzle, stop, cheeks and occiput.
PROFILES=[
[(-.5,1.6,3.5,5),(1,4,2.6,7),(5,5.5,1.8,9),(11,7.4,.1,13.2),(17,10.2,-2.4,18.3),(24,11.8,-4,20.2),(32,11.1,-4,18),(38,7.2,-1,13),(39.6,1.7,4,10)],
[(0,4,3.5,8),(1,8.6,2.7,10),(6,10.3,2.3,12.7),(12,11.2,.6,16.2),(19,14.2,-3.8,23.6),(26,15.4,-5.2,26.6),(34,14.7,-5,26.2),(41,10.4,-3,20),(44,2,1,12)],
[(-.4,3.5,4,7),(1,8,3.6,8.3),(5,9.6,2.9,10.6),(10,11.9,1.6,14.8),(15,14.2,-3.8,18.1),(21,15.1,-6.8,19.1),(28,13.3,-6.5,17.8),(34,9,-3,13),(36,2,0,6)],
[(0,2.8,3.2,5.7),(2,5.8,2,8.9),(6,8.2,1.4,12.1),(12,11.8,-1.6,19.6),(18,12.7,-3.5,22.1),(25,12,-4,21),(31,8,-3.2,16.6),(34,2,4,12)],
[(-.2,6,4,8),(2,9.6,3,11.5),(7,10.4,2,12),(13,11.2,0,15.4),(19,13.7,-4.8,21.5),(26,14.4,-6,22),(34,12.8,-4,19),(39,4,1,11)],
[(0,3,3.5,5),(2,7.1,3,9),(8,10.2,2.6,11),(15,12.2,1.1,13.4),(20,13.2,-2,14.1),(27,10.6,-3,13),(32,6,-2,9),(34,1,2,6)],
[(-1.48,.75,5.42,6.57),(.2,6.7,3.3,10),(5,8.8,2.3,13.5),(10,9,2.7,15.7),(19,9.5,1.5,19.3),(27,11.7,-.2,23.8),(34,13.5,-1.4,28.8),(41,13.8,-1.7,29.8),(49,10.6,1,25),(53,3,5,18)],
[(0,3.6,3.5,8),(3,6.2,2,10.1),(10,8.2,1.3,14),(17,10.7,-2.6,19.2),(24,12.5,-4.4,23.6),(32,11,-4,20.8),(38,6,2,14.7),(39,1,6,11)],
[(0,4,3.2,6),(1.8,7,3.1,8.7),(6,9.4,2.9,10.8),(11,11.2,.6,18.6),(16,13.4,-3.9,22.3),(22,13.8,-5.4,23.2),(30,11.3,-4.4,20.5),(35,7,-1,14),(36,2,2,7)],
[(-2,1.2,4,5),(2,3.7,2.6,7.4),(9,6.6,2.5,11.6),(14,9.6,-.3,16.3),(22,10.9,-4,18.6),(29,10.6,-3,17.5),(34,3,2,12)],
[(0,4,3,7),(2,6.5,3,9.4),(9,7.4,2.1,11.8),(15,10,1.3,14.7),(19,12.8,-2.4,20.4),(25,14.1,-4.9,22.6),(31,13.9,-3.2,20),(37,9,1,15),(38,3,6,11)],
[(0,5.8,4,9),(3,7.3,3,12.3),(7,8.7,2.8,12),(14,12.6,1.8,14.2),(20,15.4,-3,18.3),(26,15.7,-5.4,20.3),(33,13.4,-5,19.2),(38,7,-1,14),(39,2,2,12)]]

def coord(row,t):
    y,w,lo,hi=row
    return V((w*cos(t),y,.5*(lo+hi+(hi-lo)*sin(t))))

def skull(m,i):
    rows=PROFILES[i].copy()
    y,w,a,b=rows[0]
    rows[0]=(y,.61,(a+b)/2-.5,(a+b)/2+.5)
    surface(m,CU,[[coord(row,tau*n/44) for n in range(44)] for row in curve(rows,5)],True)
    # Cast hatching follows the surface of the cheek. The grooves turn with its swell.
    rnd=Random(i+451)
    for side in BOTH:
        for k in range(24 if i in REF else 9):
            u=k/24;t=.56-u*1.17+rnd.uniform(-.01,.01)
            a=3.75+u*.65+rnd.random()*.3
            path=[]
            for j in range(7):
                v=j/6
                p=coord(spline(rows,a+v*1.82),t-.31*v+.047*sin(5.6*v))
                p.x*=side;path.append(p)
            stroke(m,DARK,path,[.008,.036,.046,.039,.046,.035,.009],4,2)
    # The base of each cast neck sinks slightly into the robe at the collar.
    base=30 if i==6 else 25.4 if i in (0,1,4,7,10,11) else 23.2
    size=9.4 if i in (0,3,5,9) else 12
    end=38.5 if i==6 else base
    paths=[(-16,base,size*.78,size*.87),(-14,base,size*.92,size),(-8,base,size*1.01,size*1.1),(-1,end,size*1.09,size*1.2),(8,end,size*.78,size*.81),(10,end,size*.46,size*.40)]
    surface(m,CU,[[V((a*cos(t),y+b*sin(t),z)) for t in [tau*q/32 for q in range(32)]] for z,y,a,b in curve(paths)])

def eye(m,i,side):
    step,angle,r=[
        (3.51,.39,1.17),(3.98,.39,2.06),(3.55,.37,1.82),(2.86,.18,1.83),
        (3.82,.38,2.21),(2.86,.41,1.49),(5.13,.31,2.28),(3.2,.39,1.76),
        (2.89,.35,1.62),(3.28,.41,1.81),(3.7,.25,1.9),(3.42,.26,1.48)
    ][i]
    def pt(u,a):
        p=coord(spline(PROFILES[i],u),a);p.x*=side;return p
    centre=pt(step,angle)
    tangent=pt(step+.02,angle)-pt(step-.02,angle)
    normal=(side*tangent.cross(pt(step,angle+.02)-pt(step,angle-.02))).normalized()
    axes=u,v,z=oriented(normal)
    def P(x,y,h):return centre+(x*u+y*v+h*z)*r
    ell(m,DARK,P(0,.22,0),r*1.49,r*.36,r*1.29,20,10,axes)
    ell(m,EYE,P(0,.21,0),r*1.04,r*.74,r*.97,24,12,axes)
    ell(m,DARK,P(0,-.47,.02),r*.43,r*.081,r*.43,18,8,axes)
    for k in BOTH:
        pts=[P(t,-.13-.29*(1-t*t),k*.92*(1-t*t)+side*t*.07) for t in [-1.24,-.73,0,.73,1.24]]
        stroke(m,HIGH if k<0 else CU,pts,[.09,.26,.34,.26,.085],7,4)
    pts=[P(t,.2-(.35 if i in (1,2,8,11) else .17)*(1-(t/1.95)**2),1.23-.207*t*t+.19*side*t) for t in (-2,-1,0,1,2)]
    stroke(m,CU,pts,[r*.12,r*.59,r*.6,r*.46,r*.1],9,4)
    if i in (1,2,6,8,11):
        for j in range(2):
            stroke(m,CU,[P(t,.115,.96-(j+1)*.28-.43*t*t) for t in (-1.89,-1.39,-.54,.39,1.39,1.89)],
                [.04,.18,.074,.075,.16,.04],5,3)

def mouth(m,i):
    w=[4.1,7.2,9,5.4,8.3,6.8,6.6,6,7.4,4.6,7,8.6][i]
    chin=5.9 if i in (6,7,9) else 3.7 if i==2 else 2.5
    # A continuous lower jaw, its inner side cupped up behind the cast lips.
    jaw=[(chin-1,1,-6,-4),(chin,w*.65,-7.5,-3.1),(chin+4,w,-8.5,-2.7),
         (11,w*1.09,-7.6,-2.1),(16,w*1.23,-7,2),(23,w*1.38,-6,8),(29,w*.92,-3,8)]
    if i==6:jaw[5:]=[(24,9.5,-5.6,7),(32,10.2,-2.14,10.8),(38,6,2,16)]
    surface(m,CU,[[coord(row,tau*n/28) for n in range(28)] for row in curve(jaw,3)],True)
    # The dark recess starts behind the lip, with a three-dimensional return to the throat.
    ell(m,CORE,(0,10,-.27),w*.76,3.10,4.1,20,12)
    socket(m,(0,1.85,-.27),(0,-1,.25),3.18,3.16,6,.35,DARK,28)
    for k in BOTH:
        stroke(m,CU,[(k*w*.29,1.71,4.16),(k*w*.86,4.12,3.78),(k*w*1.06,8.36,3.46),(k*w*1.04,12.62,.6)],
                   [.46,1.07,1.21,1.24],8,3)
        stroke(m,CU,[(0,chin-.41,-3.96),(k*w*.56,chin,-3.74),(k*w,7.86,-2.86),(k*w*1.23,11.2,-.5),(k*w*1.33,14,1)],
                  [.56,.73,.87,1.07,.41],8,4)
        if i not in (0,3,5,7,9):
            for j in range(3):
                x=k*(3.6+.82*j)
                ell(m,TEETH,(x,chin+1.85+j*.8,-3.26),.51,.59,.98,10,6)
        if i in (2,4,10,11):
            x=k*w*.81
            stroke(m,TEETH,[(x,4.36,4.68),(x*.98,4.76,2.53),(x*.95,5.13,.75),(x*.94,5.65,-.7)],
                    [1.04,.86,.47,.072],11)
            stroke(m,TEETH,[(x*.87,5.26,-4.1),(x*.87,5.34,-2.31),(x*.88,5.18,-1.02)],
                    [.71,.52,.06],10)
    if i in (2,4,10):
        for s in BOTH:
            ell(m,CU,(s*4.1,3.35,5.86),5.28,3.8,3.31,20,12)
            for j in range(4):
                for h in range(3):
                    x=1.8+1.07*j+.31*h
                    z=4.87+.87*h
                    y=3.35-3.8*sqrt(max(.01,1-((x-4.1)/5.28)**2-((z-5.86)/3.31)**2))
                    ell(m,DARK,(s*x,y,z),.144,.101,.135,6,4)
    if i==11:
        ell(m,HIGH,(0,0,8.12),7.14,2.63,4.76,26,16)
        for s in BOTH:
            socket(m,(s*2.48,-2.84,8.34),(.24*s,-1,.12),1.1,1.47,.18,.34,HIGH)
            for j in range(3):
                pts=[(s*7.11*cos(tau*k/15),1.54+.78*j-.54*sin(tau*k/15),8.26+4.27*sin(tau*k/15)) for k in range(16)]
                stroke(m,HIGH,pts,.22-.042*j,5,2)
    elif i in (0,2,3,4,7,8,10):
        w2=2.35 if i in (0,3) else 3.46 if i==8 else 4.45
        z=5.84 if i in (0,3) else 7.85
        ell(m,DARK,(0,.8,z),w2,2.13,1.87,18,10)
        for s in BOTH:
            stroke(m,HIGH,[(0,-1.1,z-.71),(s*.52*w2,-1.2,z-.06),(s*.78*w2,-.74,z+.46)],
                    [.091,.22,.058],6)
            ell(m,CUT,(s*.48*w2,-1.13,z+.18),.53,.3,.34,9,6)
            if i==3:ell(m,CU,(s*2.76,2.2,4.47),3.3,2.89,2.21,15,9)
    elif i in (1,6):
        for s in BOTH:
            p=(s*(5.13 if i==6 else 5.94),3.46 if i==6 else 2.23,10.61 if i==6 else 8.97)
            normal=V((s*.68,-.57 if i==6 else -.89,.92 if i==6 else .55)).normalized()
            axes=oriented(normal)
            ell(m,CU,p,3.33,1.65,3.93,19,11,axes)
            socket(m,V(p)+normal*1.98,normal,1.55,2.46,.248,.56,HIGH)
            stroke(m,HIGH,[(s*1.3,-.72,4.63),(s*4.92,.01,4.45),(s*7.55,2.3,4.88),(s*8.87,6.4,5.3)],
                   [.17,.86,.68,.041],7)
    else:
        for s in BOTH:ell(m,DARK,(s*2.92,3.12,7.64),.52,.73,.5,10,7)

def ear(m,side,control):
    """Hollow, rolled pinna. Section data: centre, half-width, hollow depth."""
    curve1=curve(control,4);rings=[]
    for j,(x,y,z,r,d) in enumerate(curve1):
        v=V(curve1[min(j+1,len(curve1)-1)][:3])-V(curve1[max(j-1,0)][:3])
        u=V((v.z,0,-v.x)).normalized()
        # Fold the concha into the root and round both rims into the underside.
        def P(t,q):
            a=V((x,y+d*(q-.86*t*t),z))+u*(t*r);a.x*=side;return a
        rings.append([P(cos(t),sin(t)*.46) for t in [tau*k/24 for k in range(24)]])
    surface(m,CU,rings,side<0)
    for j in (0,12):stroke(m,HIGH,[q[j] for q in rings],.217,6,1)
    for h in (-.42,.15,.56):
        t=pi*1.5+h
        stroke(m,CU,[q[round(t*24/tau)] for q in rings[1:12]], [.03]+[.14]*9+[.03],5,1)

EARS={
 0:[(8,21,13,2,1.6),(10.4,20,16,3.8,4),(12.1,21,20,3,3.3),(12.7,22,23.3,.43,.29)],
 1:[(12,27,17,2,2.6),(18,27,18,4.7,5),(24.3,26.5,17.7,4,4.8),(28.5,25,16,.4,.4)],
 2:[(9,23,15,2,2),(12.6,23,17.3,4.6,3.8),(13.4,24.8,20.9,4.3,3.3),(13.5,26,22.8,.48,.2)],
 3:[(6,19,17,2,1.9),(8,19,23.6,5.1,6.8),(9.7,25,29.3,4.25,4.2),(10.5,29,34.1,2.6,3),(11,30,35.2,.37,.31)],
 4:[(10,23,13,2,2),(15,26,17,4,4),(19,30,20,2.9,3),(22,32,20,.24,.3)],
 6:[(10,35,24,2,2),(14,38,25.4,4.1,5.4),(19.4,42.7,24.4,3.7,4),(23.3,44.3,24.2,.45,.3)],
 7:[(10,22,16,1.7,1.3),(16,23,15,4,4.3),(20.3,23,10.3,3,5),(22.7,22,5.2,.47,.61)],
 8:[(10,21,10,2,2),(14,22,13,3.7,3.5),(15,24,16,3.6,3.1),(15.9,24,18,.45,.3)],
 10:[(9,26,14,2,2),(15,28,20,4.1,3.7),(17,30,12,5.4,3),(17.6,30,5,2,2),(17.2,29,4,.38,.4)],
 11:[(10,25,15,2,2),(17,26,17.5,4.6,4),(18.4,27,9,5.86,4.73),(18.3,27,0,3.53,3.1),(19.8,28,-5,.37,.54)]}

def horns(m,i):
    for s in BOTH:
        if i==1:
            pts=[(s*x,y,z) for x,y,z in [(8,26,22),(13,27.2,26),(19,26,29),(24,22.6,27.3),(28,19,23.7),(30.6,17.4,23.2),(32.2,16.8,24.8)]]
            stroke(m,DARK,pts,[4.16,4.12,3.4,3.04,2.79,2.02,.28],16,6)
            for j in range(6):
                p=V(pts[0]).lerp(V(pts[1]),.72+.074*j)
                v=(V(pts[1])-V(pts[0])).normalized()
                m.tube(CU,p-v*.104,p+v*.104,4.21-.01*j,20)
        if i==7:
            pts=[(s*(12+6*sin(.5+t*.5)),25+(11-1.06*t)*sin(t),14+(12-1.25*t)*cos(t)) for t in [j*.203 for j in range(30)]]
            stroke(m,CU,[(s*6,22,16),(s*8,20,21),(s*11.5,21,24.7),pts[0],pts[1]],[4.26,5.06,4.98,4.64,4.31],14,4)
            stroke(m,CU,pts,[4.6*(1-(j/30)**1.64) for j in range(30)],13,2)
            for j in range(1,28):
                p=V(pts[j]);v=(V(pts[j+1])-V(pts[j-1])).normalized()
                m.tube(HIGH,p-v*.18,p+v*.18,4.72*(1-(j/30)**1.64),13)
        if i==4:
            stroke(m,CU,[(s*8,25,17),(s*9,28,26),(s*12,32,32),(s*11,37,38)],[3.15,2.9,1.7,.21],12)
            stroke(m,CU,[(s*9,28,26),(s*15,25,30),(s*17,24,33)],[2.26,1.29,.18],10)
            stroke(m,CU,[(s*7.5,3,7),(s*13,1,8),(s*17,-1,3.6),(s*22,-1,4.1),(s*22,-1,8),(s*20,-1,6.4)],
                   [.98,.74,.61,.57,.5,.094],7,5)

def lock(m,path,width,col=CU,n=4):
    """A flowing change of section with individual smaller chased ridges."""
    f=[.67,1.,.82,.61,.29,.042]
    stroke(m,col,path,[width*k for k in f],10,4,.77)
    for a in range(n):
        angle=(a+.37)*tau/n
        pts=[V(p)+width*k*V((.65*cos(angle),.44*sin(angle),.78*sin(angle))) for p,k in zip(path,f)]
        stroke(m,HIGH if a==1 else DARK,pts,[.026,.115,.144,.124,.084,.018],4,3)

def plumage(m,i):
    if i==6:
        # The mane hangs in overlapping engraved locks, with a copper brace at the back.
        stroke(m,DARK,[(0,47,6),(0,53,4),(0,56,1)],1.56,10)
        stroke(m,DARK,[(0,42,22),(0,48.5,15),(0,46.8,7.04),(0,50,1.69),(0,54.33,-2.64),(0,57.8,-6.16),(0,59,-9.1)],
               [7.3,8.7,8.31,7.72,7.64,8.62,5.44],17,4,.53,(1,0,0))
        for k in range(-6,7):
            w=abs(k)/6
            lock(m,[(1.37*k,40.1,27-w*.5),(1.44*k,37,31.4-1.51*w),
                    (1.29*k-1.34,33.5,31-2.06*w),(1.26*k,30.9,29.48-2.01*w),
                    (1.13*k+1.4,27.1,27.33-2*w),(1.24*k+.36,23+w*1.2,21.44-1.71*w+1.75*sin(1.73*k))],
                 1.64,CU if k%3 else DARK)
        for s in BOTH:
            for j in range(6):
                y=34.7+j*.99
                lock(m,[(s*1.5,y,29.1),(s*7.5,y-.2,31.39-j*.41),
                        (s*11.04,y-2.16,29.2-j*.16),(s*12.8,y-4.65,26.6),
                        (s*13.1,y-4.27,23.38),(s*13.7,y-3.,19.2-1.18*j)],1.33,DARK if j==1 else CU)
            for j in range(8):
                x=3.5+j*1.18
                lock(m,[(s*(x-1.62),40,25.91),(s*x,44.3,29.36-j*.73),
                        (s*(x+1),49.71-j*.81,23.65-j*.77),(s*(x+1.71),51.9-j*.71,15.51-j*.59),
                        (s*(x+1.41),51.3-j*.79,9.17-j*.67),(s*(x+.5),48.1-j*.8,3.51-j*.48)],
                      1.75,CU if j%2 else DARK)
        for k in range(-6,7):
            lock(m,[(k*1.35,43,3),(k*1.34,50,5),(k*1.07,51.48,2.1),(k*1.25,55.6,-2.18),
                    (k*1.81,58.67,-7.65),(k*1.84,61.47,-11.73+3*sin(k*3.73))],1.47)
    elif i==1:
        for k in range(-7,8):
            for j in range(4):
                x=1.19*k;y=22+j*1.72;z=26.8-.48*(j-2)**2-.059*x*x
                stroke(m,CU,[(x,y,z-.65),(x+.4,y+.85,z+.33),(x-.49,y+1.72,z+.35),(x,y+3,z-.55)],[.13,.7,.52,.041],6)
    elif i==2:
        for s in BOTH:
            for j in range(25):
                a=j/24*pi*.622-.375
                x=15.26*cos(a);z=3.82-13.62*sin(a)
                lock(m,[(s*x*.86,22,z*.85),(s*x,19.74,z),(s*x*1.059,17.73,z-1.45),
                        (s*x*1.023,15.76,z-2.77),(s*x*1.018,14.01,z-4.06),(s*x*.98,12.51,z-5+.62*sin(j*3.2))],
                        1.26,CU,2)
            for j in range(4):
                a=.47-j*.28
                pts=[coord(spline(PROFILES[2],4.02+k*.31),a+.22*sin(k*.43)) for k in range(8)]
                stroke(m,DARK,[(p.x*s,p.y,p.z) for p in pts],[.04,.17,.28,.29,.34,.23,.18,.03],6)
    elif i==8:
        for s in BOTH:
            pts=[(0,9.25,15.3),(s*3,9.13,16.65),(s*7.44,11.21,17.5),(s*10.27,12.63,14.89),
                 (s*11.3,12.48,9.63),(s*9.98,9.09,7.07),(s*9.12,6.83,3.08)]
            stroke(m,DARK,pts,[.5,.74,.76,.93,.8,.59,.15],8)
            stroke(m,CU,[(x*1.08,y+.24,z+.52) for x,y,z in pts],[.84,1.08,1.67,1.61,1.31,.77,.26],10)
    elif i==9:
        for j in range(6):
            y=14+j*3.11
            ell(m,CU,(0,y,17+3*sin(j*.81)),1.7,2.8,5.9-j*.23,14,11)
        for s in BOTH:
            ell(m,CU,(s*3.4,13,-5.84),2.38,3.89,6.06,14,11)
    elif i==7:
        for k in range(-3,4):
            lock(m,[(k*1.24,17,-3),(k*1.31,16.2,-6),(k*1.2,15,-8),(k,15.2,-11),(k,15.6,-13),(k*.72,14,-16)],1.25,CU,2)

def robe(variant):
    m=Mesh()
    # Subtle flutes follow the weight of the crossed legs, dropping into the lower hem.
    profile=[(-1,38,31,1),(1,41,35,1),(4,42,36,1),(6,39,34,1),(8,38,33,1)]
    for s in (0,1):
        surface(m,BASE if s==0 else RIM,[[(w*cos(t),cy+d*sin(t),z) for t in [k*tau/40 for k in range(40)]]
                         for z,w,d,cy in (profile[:4] if s==0 else [(5.8,39,34,1),(7,40,35,1),(8.45,38.3,33.2,1)])])
    p=[(7,34,29,0),(10,39,34,-1.7),(14,43,35,-3.1),(19,41,32,-2.7),
       (25,37,27,-.5),(34,32,23,.3),(44,27.93,19.4,1.42),(53,26.26,18.7,2.34),
       (64,27.77,19.5,2.28),(74,30.3,19.8,1.41),(81,30.2,18.4,1.5),
       (85,25,16.14,1.2),(90,19.5,15.5,.15),(95,16,14.9,-1.3),(101.4,14.99,13.5,-2.65)]
    def garment(row,t):
        z,w,d,y=row
        fluting=(1.7*sin(17*t+.23*sin(.21*z+variant))+.82*cos(23*t+.51*sin(z*.15+variant))+.49*cos(33*t+z*.1))*(.06+1.15*exp(-((z-19)/15)**2))
        return ((w+fluting)*cos(t),y+(d+fluting)*sin(t),z)
    surface(m,PALE,[[garment(row,k*tau/104) for k in range(104)] for row in curve(p,3)])
    for s in BOTH:
        # Full sleeves, folded in over each other at the wrist. The folds turn under the elbow.
        t=s*variant
        axis=[(s*20,1.7,77.2),(s*27,-.85,73.6),(s*30,-4,61),(s*35,-11.2,50),
              (s*30,-19.6,47.5),(s*21,-24.65,52.4),(s*14,-27,58+t*1.42)]
        stroke(m,PALE,axis,[9.5,10.9,11.5,12.1,12.83,12.71,11.3],22,4,1.15)
        for j in range(4):
            stroke(m,PALE,[(s*(25+.72*j),-8.6,79.55-j*2),(s*(32+j*1.23),-10.8,73.9-j*2.99),
                    (s*(38.64+j*.81),-13.43,65.9-j*3.58),(s*(39.41+j*.71),-16.67,58-j*2.84),(s*36,-21,52-j*2)],
                    [.12,1.64,1.57,.93,.16],8,4)
        for j in range(4):
            x=31-j*3.29
            stroke(m,PALE,[(s*(x+6),-17.71,59+j*1.42),(s*(x+5),-25.9,56.87+j*1.81),
                    (s*x,-32.05-j*.91,49.58+j*2.1),(s*(x-4.14),-30.64-j*.66,41.25+j*1.66),
                    (s*(x-4.74),-23.52,36.55+j*1.37)],[.17,1.38,1.62,1.24,.4],8)
        q=V(axis[-1]);u=(q-V(axis[-2])).normalized()
        for r,z,col in [(12.73,-2,PALE),(12.94,-.87,RIM),(12.32,.11,PALE),(10.8,.24,SHADE)]:
            m.tube(col,q+u*(z-.59),q+u*(z+.59),r,26)
        ell(m,PALE,(s*8.2,-29.33,58.01+t*1.6),7.7,6.57,6.58)
        for j in range(4):
            z=56.33+j*1.97+t*1.72
            stroke(m,RIM,[(s*9.31,-32.2,z+.71),(s*6.46,-35.11,z-.22),(s*2.73,-35.92-.25*t,z-.39),(-s*1.34,-34.11-.91*t,z-.96)],
                   [.92,1.17,1.18,.81],8)
        stroke(m,RIM,[(s*9,-30.24,62.51+t*2),(s*6.67,-33.13,64.16+t*1.56),(s*3.22,-34.89,64+t*1.44),(s*.43,-34,63.4+t*1.87)],
            [1.41,1.72,1.61,1.02],9)
        # Crossed lapels and collar seam.
        def skin(x,z,lift=0):
            for h in range(len(p)-1):
                if p[h][0]<=z<=p[h+1][0]:
                    z0,w,d,y=spline(p,h+(z-p[h][0])/(p[h+1][0]-p[h][0]))
                    return (x,y-d*sqrt(max(0,1-(x/w)**2))-lift,z)
            raise ValueError(z)
        path=[(s*14.,94),(s*13.3,89.1),(s*10.2,84.9),(s*5.35,80.4),(0.,75.43),(-s*6,69.15),(-s*13,61.4)]
        if t<0:path=path[:5]+[(-s*2.38,73.8)]
        # Carve two ribbons into the curved front of the coat. Both returns are buried.
        rows=[];edges=[[],[]]
        for x,z in curve(path,5):
            def pt(u,h):return skin(x+s*u,z-u,h+(.17 if t>0 else -.12))
            rows.append([pt(u,h) for u,h in [(-2.55,-1.9),(-2.48,.73),(-2.14,1.2),(0,1.3),(2.14,1.2),(2.48,.73),(2.55,-1.9)]])
            for j,side in enumerate(BOTH):edges[j].append(pt(side*1.95,1.24))
        surface(m,PALE,rows,s<0)
        for row in edges:stroke(m,RIM,row,.27,7,1)
        for j in range(3):
            stroke(m,PALE,[skin(x*s,z-3.63*j) for x,z in [(8,73),(11,74.2),(17,77),(23,77.34)]],[.07,1.32,1.08,.15],8)
        # Cross-legged hem and bent, fluted knees.
        curve2=[(s*8,9,32),(s*23,-2,32),(s*32,-16,27.99),(s*28,-25,21),
                (s*15,-29,17.16),(-s*5,-31,14.19+variant*s*1.92),(-s*15,-30.9,13.3+variant*s*2)]
        stroke(m,PALE,curve2,[11,15.34,12.69,11.4,10.19,7.2,5.4],22,4)
        for j in range(4):
            stroke(m,PALE,[(s*(25+j*2.67),-6.47,44.84-j*1.18),(s*(25.47+j*3.05),-18.69,39.46-j*1.77),
                    (s*(25.17+j*2.68),-26.8,32.73-j*1.97),(s*(20.4+j*2.31),-35.25,26.06-j*2.09),
                    (s*10,-39.47,20.01-j*1.9),(-s*3,-36.9,15.03-j*1.58)],
                   [.36,1.22,1.5,1.28,.99,.34],8)
    collar=[(91.1,17.72),(92.46,18.97),(93.4,19.18),(94.2,18.86),(95.16,18.7),(97.25,18.7),(98.11,18.19),(99.48,17.89),(101.1,17.16),(102.39,16.82),(102.91,16.52),(102.96,15.72),(102.8,15.41)]
    m.spin(PALE,0,-1.8,collar,64)
    m.spin(RIM,0,-1.8,[(93.74,18.82),(94.16,19.11),(94.52,18.86)],64)
    m.spin(RIM,0,-1.8,[(97.4,18.53),(97.74,18.82),(98.02,18.56)],64)
    for s in BOTH:
        pts=[(18.72*cos(t),18.72*sin(t)-1.8,95.97+s*.78*sin(t*24)) for t in [tau*k/192 for k in range(193)]]
        stroke(m,RIM,pts,.212,5,1)
    return m

def head(i):
    m=Mesh()
    skull(m,i);mouth(m,i)
    for s in BOTH:
        eye(m,i,s)
        if i in EARS:ear(m,s,EARS[i])
    horns(m,i);plumage(m,i)
    # Keep the outlet fixed when fitting the surviving dimensions.
    scaleH=[30,44,32,46.5,49,35,53,46,40,41,41,43][i]
    scaleL={0:40,3:35}.get(i)
    L=min(x[1] for x in m.v);R=max(x[1] for x in m.v)
    H=max(x[2] for x in m.v)-min(x[2] for x in m.v)
    sy=scaleL/(R-L) if scaleL else 1
    # The collar is a reconstructed, recessed socket. Preserve a full water opening.
    # Tapered neck seating keeps the join below the top of the collar.
    m.v=[(x*.01,y*.01*sy-.304,z*.01*scaleH/H+1.115) for x,y,z in m.v]
    # A rotated bronze return follows the first tangent of the water, bridging
    # the inclined jet to the horizontal throat while keeping its centre unchanged.
    p,q,h,r=palace.jets()[i]
    yaw=list(palace.animals())[i][1][0]-pi/2
    x,y,z=V(q)-V(p)
    axis=V((x*cos(yaw)+y*sin(yaw),-x*sin(yaw)+y*cos(yaw),z+4*h)).normalized()
    u=axis.orthogonal().normalized();v=axis.cross(u)
    rows=[]
    for depth,radius in [(-.027,.037),(-.008,.036),(.004,.0348),(.006,.0332),(.0055,.030),(.003,.029),(-.016,.028)]:
        rows.append([PORT+axis*depth+radius*(u*cos(tau*k/32)+v*sin(tau*k/32)) for k in range(32)])
    surface(m,DARK,rows,caps=False)
    return m

def pigment(ob):
    """Vertex patina for smooth shading of the same geometry in the web renderer."""
    import numpy as np
    me=ob.data;n=len(me.vertices)
    co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co)
    x,y,z=co.reshape(-1,3).T
    tab=np.array([mat.diffuse_color[:] for mat in me.materials],'f4')
    idx=np.zeros(len(me.polygons),'i4');me.polygons.foreach_get('material_index',idx)
    lens=np.empty(len(idx),'i4');me.polygons.foreach_get('loop_total',lens)
    v=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',v)
    arr=np.ones((n,4),'f4');arr[v]=tab[np.repeat(idx,lens)]
    g=.084*np.sin(y*54+x*21+np.sin(z*64))+.096*np.sin(x*49-z*32+np.cos(33*y))+.037*np.sin(y*309+z*213)
    arr[:,:3]*=(.983+g[:,None])
    if ob.name.startswith('铜兽首'):
        pat=np.clip((np.sin(x*147+y*63+np.sin(z*306))+np.cos(z*106-y*57)+np.sin(144*y+94*x+48*z)-1.9)*.38,0,.26)[:,None]
        arr[:,:3]=arr[:,:3]*(1-pat)+pat*np.array(rgb('385D55'),'f4')
    attr=me.color_attributes.new(name='Pigment',domain='POINT',type='BYTE_COLOR')
    attr.data.foreach_set('color',arr.ravel())
    me.update()

def viewpos(index,local):
    return palace.world(palace.frame(local,*list(palace.animals())[index][1]))

def cameras(collection):
    shots=[
     ('午马',viewpos(6,(1.45,-.79,1.38)),viewpos(6,(0,-.014,1.144)),47,9,1.01),
     ('丑牛',viewpos(1,(-.99,-1.64,1.41)),viewpos(1,(0,-.07,1.116)),55,9,1.71),
     ('水力钟',(1640.28,505.22,4.28),(1648.74,503.7,4.31),22,11,.73)]
    for name,p,q,mm,f,ev in shots:
        key='巡景  '+name
        obj=bpy.data.objects.get(key)
        if not obj:
            camera=bpy.data.cameras.new(name)
            obj=bpy.data.objects.new(key,camera);collection.objects.link(obj)
        cam=obj.data;cam.lens=mm;cam.clip_start=.021;cam.clip_end=14000
        obj.location=p;vec=V(q)-V(p)
        obj.rotation_euler=vec.to_track_quat('-Z','Y').to_euler()
        cam.dof.use_dof=True;cam.dof.focus_distance=vec.length
        cam.dof.aperture_fstop=f;cam.dof.aperture_blades=9
        obj['exposure']=ev
        obj['朝向目标']=list(q)

def patina():
    for mat in (CU,HIGH,DARK,CUT):
        nt=mat.node_tree
        if nt.nodes.get('Patina'):continue
        def node(kind,pos):
            val=nt.nodes.new('ShaderNode'+kind);val.location=pos;return val
        link=nt.links.new
        tc=next(n for n in nt.nodes if n.type=='TEX_COORD')
        base=bs(mat).inputs['Base Color']
        color=base.links[0].from_socket
        def noise(scale,y,rough):
            n=node('TexNoise',(-1060,y));link(tc.outputs['Object'],n.inputs['Vector'])
            n.inputs['Scale'].default_value=scale;n.inputs['Roughness'].default_value=rough
            n.inputs['Detail'].default_value=6.2;return n.outputs[0]
        spots=noise(43,820,.77)
        var=node('ValToRGB',(-735,804))
        var.color_ramp.elements[0].position=.523
        var.color_ramp.elements[1].position=.678
        var.color_ramp.elements[1].color=(.84,.84,.84,1)
        link(spots,var.inputs[0])
        mix=node('MixRGB',(-172,884));mix.name='Patina'
        link(var.outputs[0],mix.inputs[0]);link(color,mix.inputs[1])
        mix.inputs[2].default_value=(*rgb('3A554B'),1)
        link(mix.outputs[0],base)
        bias=node('MapRange',(-365,690));link(var.outputs[0],bias.inputs[0])
        bias.inputs[3].default_value=.79;bias.inputs[4].default_value=.24
        link(bias.outputs[0],bs(mat).inputs['Metallic'])
        fine=noise(587,-660,.73)
        bump=node('Bump',(115,-518));bump.inputs['Strength'].default_value=.35
        bump.inputs['Distance'].default_value=.00027
        nm=bs(mat).inputs['Normal'];link(nm.links[0].from_socket,bump.inputs['Normal'])
        link(fine,bump.inputs['Height']);link(bump.outputs[0],nm)

def build():
    patina()
    col=group(COL)
    old=bpy.data.collections.get(palace.COL)
    scenes=[s for s in bpy.data.scenes if old and s.collection.children.get(old.name)]
    for scene in scenes:
        if not scene.collection.children.get(COL):scene.collection.children.link(col)
    jets=palace.jets()
    if not col.get('完成'):
        robes=[]
        for i,(name,(yaw,x,y,z)) in enumerate(palace.animals()):
            pos=palace.world((x,y,z));a=yaw-pi/2
            bodyname='石衣  '+NAMES[i]
            if i<2:
                m=robe(1-2*i)
                m.v=[(p*.01,q*.01,h*.01) for p,q,h in m.v]
                body=m.finish(COL,bodyname);pigment(body);robes.append(body)
            else:
                body=robes[i%2].copy();body.name=bodyname;col.objects.link(body)
            place(body,*pos,a)
            ob=head(i).finish(COL,'铜兽首  '+NAMES[i])
            place(ob,*pos,a);pigment(ob)
            ob['水线序号']=i
            ob['喷口坐标']=list(jets[i][0])
            ob['参考等级']='有馆藏照片，依图塑造' if i in REF else '生肖属相与配对有据，面貌推演'
        col['完成']=True
    # Replace only the 12 previous sculptures. Keep the basin, jets and water untouched.
    if old:
        for i,name in enumerate(palace.BEASTS):
            ob=old.objects.get(f'水力钟  {i+1:02d} {name}')
            if ob is not None and ob.type=='MESH':
                me=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
                if not me.users:bpy.data.meshes.remove(me)
    cameras(col)
    bpy.context.view_layer.update()
    for i,title in enumerate(NAMES):
        ob=col.objects.get('铜兽首  '+title)
        assert ob and (ob.matrix_world@PORT-V(jets[i][0])).length<.00025,title
    return col
