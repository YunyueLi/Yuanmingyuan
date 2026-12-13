# SPDX-License-Identifier: GPL-3.0-or-later
"""Water-level ride model. Metres, +Y forward, +Z up, pivot amidships.
Design assumptions and image evidence are recorded in research/小舟.md.
"""
from math import sin, cos, pi, tau, hypot
from mathutils import Vector
try:
    from .craft import Mesh, material
except ImportError:
    from craft import Mesh, material

NAME='汎舟  小艇'
L=1.95
EYE=(0.,0.,1.20)

def _breadth(y):
    # Half breadth at the upper strake. The bow is finer than the stern.
    t=abs(y/L)
    return .605-(.474 if y>=0 else .366)*t**2.3

def _sheer(y):
    t=abs(y/L)
    return .287+(.205 if y>=0 else .149)*t**3+.039*t**9

def _sole(y):
    return -.19+.224*abs(y/L)**3.7

def _outside(y,h):
    t=min(1,max(0,(h-_sole(y))/(_sheer(y)-_sole(y))))
    return _breadth(y)*(.674+.326*(1-(1-t)**1.45))

def _edge(x0,x1,z0,z1,b):
    """Small chamfers included directly in the geometry."""
    return [(x0+b,z0),(x1-b,z0),(x1,z0+b),(x1,z1-b),
            (x1-b,z1),(x0+b,z1),(x0,z1-b),(x0,z0+b)]

def _lerp(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

def build():
    g=Mesh()
    grain=(1.0,.068,1.0)
    across=(.066,1.,1.)
    oak=[material('小艇  舷板 %s'%i,h,.463,0,21,.00047,.41,grain,.122)
         for i,h in enumerate(['80502F','915E39','795036','99623A','71452B'])]
    trim=material('小艇  舷缘硬木','5F3925',.354,0,27,.00029,.42,grain,.208)
    deck=material('小艇  横铺板','A77C51',.553,0,21,.00051,.455,across,.063)
    seat=material('小艇  坐板','92603D',.439,0,21,.00039,.41,across,.11)
    ribs=material('小艇  肋木','613820',.504,0,19,.00057,.41,(1.,1.,.1),.084)
    seam=material('小艇  艌缝','271E16',.819,0,84,.00031,.52)
    iron=material('小艇  锻钉','453930',.522,.71,61,.00017,.32)
    wet=material('小艇  水线下','433528',.317,0,24,.0005,.35,grain,.28)
    hemp=material('小艇  麻索','AE8959',.77,0,221,.00038,.52)
    tar=material('小艇  湿麻','80603E',.672,0,207,.00033,.45)
    parts=[]
    def mark(name):
        parts.append((name,len(g.v)))
    def sweep(mat,sections,flip=False,smooth=False):
        # Each section is wound outwards when viewed from its starting point.
        for j,section in enumerate(sections):
            ring=list(section)
            if flip:ring.reverse()
            n=len(ring);start=g.verts(ring)
            if not j:g.face(mat,tuple(range(start,start+n)))
            else:
                for i in range(n):
                    p=start+i;q=start+(i+1)%n
                    g.face(mat,(p-n,p,q,q-n),smooth)
        g.face(mat,tuple(range(start+n-1,start-1,-1)))
    def yplank(mat,ys,shape,flip=False,smooth=False):
        sweep(mat,([(x,y,z) for x,z in shape(y)] for y in ys),flip,smooth)
    def peg(x,y,z,r=.0051):
        g.spin(iron,x,y,[(z-.005,r*.86),(z+.0005,r),(z+.0016,r*.69)],8)
    ys=_lerp(-L,L,64)

    mark('01  底壳与艌缝')
    # A closed flat sole ties both chines together. Five separate side strakes
    # meet over dark bedding; the small recessed gaps are real mesh edges.
    yplank(wet,ys,lambda y:_edge(-_breadth(y)*.679,_breadth(y)*.679,_sole(y),_sole(y)+.039,.003))
    def plank(y,q0,q1,out,inside):
        low=_sole(y)+.005
        span=_sheer(y)-low
        lo=low+span*q0;hi=low+span*q1
        a=_outside(y,lo);b=_outside(y,hi)
        e=.00135
        return [(a-inside,lo),(a+out-e,lo),(a+out,lo+e),
                (b+out,hi-e),(b+out-e,hi),(b-inside,hi)]
    for side in (-1,1):
        def mirrored(section):return [(side*x,z) for x,z in section]
        for j in range(5):
            yplank(wet if j==0 else oak[j],ys,
                   lambda y:mirrored(plank(y,j*.2+.002,(j+1)*.2-.002,0,.029)),side<0)
            if j:
                yplank(seam,ys,lambda y:mirrored(plank(y,j*.2-.006,j*.2+.006,-.002,.026)),side<0)
        yplank(trim,ys,lambda y:mirrored(_edge(_breadth(y)-.044,_breadth(y)+.030,_sheer(y)-.016,_sheer(y)+.031,.006)),side<0)
        yplank(oak[1],ys,lambda y:mirrored(_edge(_breadth(y)-.008,_breadth(y)+.022,_sheer(y)-.077,_sheer(y)-.054,.003)),side<0)

    mark('02  艏艉封板')
    for end in (-1,1):
        stations=sorted([end*(L-.045),end*L])
        def transom(y):
            a=_sole(y)+.014;b=_sheer(y)
            return ([(-_outside(y,a)+.011,a)]+
                [(_outside(y,h)-.011,h) for h in _lerp(a,b,7)]+
                [(-_outside(y,h)+.011,h) for h in _lerp(b,a,7)[:-1]])
        yplank(seat,stations,transom)
        yplank(trim,stations,lambda y:_edge(-_breadth(y)+.036,_breadth(y)-.036,
                                          _sheer(y)-.02,_sheer(y)+.031,.004))
        for x in (-1,1):
            peg(x*(_breadth(end*1.924)-.054),end*1.924,_sheer(end*1.924)+.031)

    mark('03  横撑与肋木')
    for y in (-1.66,-1.32,-.94,-.48,0,.46,.925,1.31,1.66):
        foot=_sole(y)+.027
        w=_outside(y,foot)-.044
        g.box(ribs,0,y,foot+.033,2*w,.061,.066)
        for side in (-1,1):
            def rib(v):
                levels=_lerp(_sole(v)+.038,_sheer(v)-.014,7)
                return ([(side*(_outside(v,h)-.027),h) for h in levels]+
                        [(side*(_outside(v,h)-.066),h) for h in reversed(levels)])
            yplank(ribs,[y-.029,y+.029],rib,side<0)
            peg(side*(_breadth(y)-.009),y,_sheer(y)+.031,.0057)
            for q in (.43,.75):
                z=_sole(y)+q*(_sheer(y)-_sole(y))
                x=_outside(y,z)
                g.tube(iron,(side*(x-.008),y,z),(side*(x+.002),y,z),.0056,8,.0048)
    # Raised boards keep the walking surface above the uninterrupted water mesh.
    mark('04  舱底铺板')
    def clear(y,h):return _outside(y,h)-.028
    yplank(seam,ys[2:-2],lambda y:_edge(-clear(y,.028),clear(y,.028),.009,.029,.001))
    for i in range(7):
        def bottom(y):
            w=clear(y,.043)-.008
            return _edge(w*(-1+2*i/7)+.0017,w*(-1+2*(i+1)/7)-.0017,.027,.057,.0021)
        yplank(oak[(3*i+1)%5],_lerp(-1.54,1.535,44),bottom)
        for y in (-1.29,-.47,.45,1.26):
            peg((clear(y,.043)-.008)*(-1+(2*i+1)/7),y,.057,.00345)

    mark('05  前后甲板')
    def deck_z(y):
        return .312+.125*(abs(y)-1.22)
    for end in (-1,1):
        for i in range(6):
            a,b=sorted([end*(1.22+i*.114+.0014),end*(1.22+(i+1)*.114-.0014)])
            yplank(deck,[a,(a+b)/2,b],lambda y:_edge(-clear(y,deck_z(y)),clear(y,deck_z(y)),
                                                   deck_z(y)-.035,deck_z(y),.003))
            y=(a+b)/2
            for side in (-1,1):peg(side*(clear(y,deck_z(y))-.036),y,deck_z(y))
        y=end*1.235
        def partition(y):
            zs=_lerp(.056,deck_z(y)-.034,7)
            return [(clear(y,z),z) for z in zs]+[(-clear(y,z),z) for z in reversed(zs)]
        yplank(seat,[y-.014,y+.014],partition)
        # A through-deck post with a carved shoulder and gently domed head.
        y=1.733*end; z=deck_z(y)
        g.spin(ribs,0,y,[(.014,.036),(z-.01,.036),(z+.012,.045),(z+.021,.043),
                         (z+.03,.031),(z+.145,.031),(z+.159,.047),(z+.172,.047),
                         (z+.183,.041),(z+.187,.019)],16)
    mark('06  横座')
    for y in (-.92,0.,.92):
        for side in (-1,1):
            x=clear(y,.202)-.055
            g.box(ribs,side*x,y,.186,.082,.221,.048)
            g.box(ribs,side*(x-.026),y,.119,.035,.153,.128)
        for j in (-1,1):
            yy=y+.059*j
            yplank(seat,[yy-.0575,yy+.0575],lambda v:_edge(-clear(v,.237),clear(v,.237),.209,.246,.004))
            for side in (-1,1):peg(side*(clear(yy,.237)-.066),yy,.246)

    mark('07  收置木桨')
    x=.301;z=.266
    def stem(y,r):
        return [(x+r*cos(i*tau/14),z+r*sin(i*tau/14)) for i in range(14)]
    sections=[(-1.157,.018),(-1.151,.023),(-1.129,.023),(-1.111,.018),
              (-.96,.017),(-.89,.02),(.35,.02),(.51,.023),(.625,.018)]
    sweep(oak[3],([(a,y,b) for a,b in stem(y,r)] for y,r in sections),smooth=True)
    blade=[(.492,.02,.017),(.551,.034,.016),(.628,.055,.014),(.89,.072,.012),
           (1.061,.069,.011),(1.135,.058,.008),(1.169,.031,.007),(1.18,.008,.006)]
    def foil(w,h):
        return [(x-w,z-.002),(x-w*.8,z-h*.6),(x,z-h),(x+w*.8,z-h*.6),
                (x+w,z-.002),(x+w,z+.002),(x+.84*w,z+h*.5),(x,z+h*1.29),
                (x-.84*w,z+h*.5),(x-w,z+.002)]
    sweep(oak[1],([(a,y,b) for a,b in foil(w,h)] for y,w,h in blade),smooth=True)
    g.tube(trim,(x,.46,z+.016),(x,.97,z+.013),.006,9,.0023)
    for i in range(14):
        yy=-.864+i*.0046
        sweep(tar,([(a,v,b) for a,b in stem(v,.0223)] for v in (yy,yy+.0038)),smooth=True)

    mark('08  盘缆')
    # Continuous three-strand lay. Parallel transport avoids twists as the
    # rope leaves the level coil and climbs the bow post.
    pts=[]
    for j in range(481):
        t=j/480;angle=tau*5.5*t
        r=.041+t*.094
        x=r*cos(angle)-.022;y=1.453+r*sin(angle)
        pts.append(Vector((x,y,deck_z(y)+.0086)))
    def cubic(b,c,d,n):
        a=pts[-1];b,c,d=map(Vector,(b,c,d))
        for i in range(1,n+1):
            t=i/n;v=1-t
            pts.append(a*v**3+b*(3*v*v*t)+c*(3*v*t*t)+d*t**3)
    cubic((-.158,1.386,.341),(-.234,1.521,.371),(-.153,1.613,.371),42)
    cubic((-.105,1.683,.381),(-.039,1.644,.422),(-.039,1.733,.421),31)
    for j in range(1,131):
        t=j/130;a=pi-2.22*tau*t
        pts.append(Vector((.039*cos(a),1.733+.039*sin(a),.421+.043*t)))
    cubic((.071,1.748,.472),(.057,1.638,.412),(.082,1.627,.374),33)
    cubic((.117,1.616,.368),(.132,1.544,.362),(.158,1.518,.36),23)
    frame=Vector((0,0,1));distance=0.; strands=[[],[],[]]
    for i,p in enumerate(pts):
        if i:distance+=(p-pts[i-1]).length
        direction=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        cross=direction.cross(frame).normalized()
        frame=cross.cross(direction).normalized()
        for strand in range(3):
            angle=tau*(distance/.055+strand/3)
            center=p+.00352*(frame*cos(angle)+cross*sin(angle))
            strands[strand].append([center+.00404*(frame*cos(k*tau/5)+cross*sin(k*tau/5)) for k in range(5)])
    for i,rows in enumerate(strands):
        sweep(tar if i==2 else hemp,rows,True,True)

    radius=max(hypot(px,py) for px,py,pz in g.v)
    assert radius<=2.03 and min(v[2] for v in g.v)>=-.190001
    ob=g.finish('10  游具',NAME)
    parts.append(('',len(g.v)))
    for (part,a),(_,b) in zip(parts,parts[1:]):
        ob.vertex_groups.new(name=part).add(list(range(a,b)),1.,'REPLACE')
    ob['eye_local']=list(EYE)
    ob['waterline_z']=0.
    ob['turn_radius_m']=radius
    ob['provenance']='research/小舟.md'
    ob.hide_render=True;ob.hide_viewport=True
    return ob
