# SPDX-License-Identifier: GPL-3.0-or-later
"""海岳开襟下檐一周。以毫米塑瓦，模印纹饰和素胎分开，旋转局部坐标至四面。"""
from craft import *
from math import tau
from haiyue import eave,blue,lac,COL,X,Y
from mathutils import Euler

def ornament():
    # Viewed straight onto the eave. x to camera right, y up, z raised towards viewer.
    m=Mesh()
    def line(mat,pts,z,r):
        m.line(mat,[(x,y,z) for x,y in pts],r,7)
    def spiral(mat,x,y,z,start,sweep,r,r1,cord,n=15):
        line(mat,[(x+cos(start+sweep*t)*(r+(r1-r)*t),y+sin(start+sweep*t)*(r+(r1-r)*t)) for t in [j/n for j in range(n+1)]],z,cord)
    def pearl(mat,x,y,z,r):
        m.spin(mat,x,y,[(z-r*.6,r*.77),(z,r),(z+r*.56,r*.85),(z+r*.86,r*.5),(z+r,.08)],10)
    # The circular edge frames a sinuous coiled positive relief. The glaze is continuous.
    mat=eave[2]
    m.spin(eave[1],0,0,[(22,68),(53,83),(60,84),(63,83.4),(64,81),(64.1,79),(60,72),(59.5,69),(60,67),(62,65),(62,63),(59,61),(58,57),(58,.5)],48)
    spiral(mat,0,0,58,-.6,5.32,53,43,6,36)
    spiral(mat,1,-9,58,4.81,5.36,34,24,6,22)
    line(mat,[(-1,-41),(-17,-42),(-29,-34),(-34,-19),(-31,-10),(-21,-1),(-7,4),(1,16)],58,6)
    pearl(mat,0,17,59,12)
    pearl(eave[3],0,10,63,8)
    for side in [-1,1]:
        line(mat,[(7*side,23),(15*side,31),(14*side,43)],59,3)
        line(mat,[(14*side,31),(25*side,38)],59,2.6)
        pearl(eave[0],6*side,19,67,3)
        line(eave[2],[(4*side,11),(13*side,14),(19*side,25),(30*side,23),(31*side,17),(26*side,15)],62,1.8)
        line(mat,[(21*side,-19),(31*side,-11),(37*side,3)],60,3.4)
        for a in [-1,0,1]:line(mat,[(35*side,1),((37+6*a)*side,10-3*abs(a))],59,1.8)
    for j in range(19):
        t=tau*j/19
        pearl(eave[j%3],72*cos(t),72*sin(t),60,2.5)
    pearl(eave[2],3,-13,59,9)
    return m

def pendant():
    m=Mesh()
    # Ruyi shaped drop, turned down from a shallow pan.
    points=[(-99,4),(-91,7),(-56,-3),(-23,-11),(0,-13),(23,-11),(56,-3),(91,7),(99,4),(92,-37),(86,-48),(75,-58),(59,-64),(50,-77),(40,-89),(22,-96),(0,-119),(-22,-96),(-40,-89),(-50,-77),(-59,-64),(-75,-58),(-86,-48),(-92,-37)]
    N=len(points);last=None
    for f,z in [(1,-12),(1,30),(.983,35),(.922,37),(.885,36),(.855,32),(.07,32)]:
        i=m.verts([(x*f,(y+47)*f-47,z-.115*y) for x,y in points])
        if last is None:m.face(eave[0],tuple(range(i,i+N)))
        else:
            for j in range(N):
                k=(j+1)%N
                m.face(eave[2] if z>=35 else eave[0],(last+k,last+j,i+j,i+k),True)
        last=i
    m.face(eave[0],tuple(reversed(range(i,i+N))))
    for sign in [-1,1]:
        for x,y,r in [(40,-42,20),(16,-69,13)]:
            arc=[(sign*(x+(r-1.05*j)*cos(j*.43)),y+(r-1.05*j)*sin(j*.43)) for j in range(14)]
            if x==40:arc=[(0,-82),(15,-56),(39,-33),(61,-24),*arc]
            m.line(eave[2],[(a,b,32-b*.115) for a,b in arc],3.4,7)
    m.spin(eave[2],0,-43,[(34,13),(39,13),(45,9),(48,3)],16)
    return m

def flower():
    m=Mesh()
    m.spin(blue,0,0,[(-82,56),(-4,56),(0,54),(.1,48)],28)
    m.spin(gold,0,0,[(0,46),(1,46)],28)
    m.spin(green,0,0,[(.9,42),(1.55,42)],28)
    for j in range(6):
        t=tau*j/6
        with m.at(0,0,1.65,t):
            for a,b,c,d,mat in [(23,13,10,1.7,paper),(23,10,7,2,teal)]:
                i=m.verts([(a+b*cos(tau*k/12),c*sin(tau*k/12),d) for k in range(12)])
                m.face(mat,tuple(range(i,i+12)))
    m.spin(gold,0,0,[(1,10),(4,10),(6,8)],16)
    return m

def build():
    roof=bpy.data.objects['海岳开襟  下檐']
    if roof.get('下檐瓦作'):return
    W=9.47;n=round(2*W/.234)
    for kind,proto in enumerate([ornament,pendant,flower]):
        m=proto()
        m.v=[(x*.001,-z*.001,y*.001) for x,y,z in m.v]
        ref=m.finish(COL,['海岳  云龙勾头','海岳  如意滴水','海岳  椽头栀花'][kind])
        for q in range(4):
            for j in range(n-(kind==1)):
                a=(j*2+[.61,1.61,1][kind])/n-1
                ob=ref if q==0 and j==0 else ref.copy()
                if ob!=ref:group(COL).objects.link(ob)
                x,y=rot(a*W,-W,q)
                ob.location=(X+x,Y+y,3.93+5.031+.683*abs(a)**6+[.01,.004,-.251][kind])
                ob.rotation_euler=Euler((0,-math.atan(6*.683*a**5/W) if kind==1 else 0,q*pi/2))
                if kind==2:
                    # The outer rafters are splayed. An unrotated end disk would bisect each one.
                    axis=rafter(a,q)
                    ob.rotation_euler=Vector((0,-1,0)).rotation_difference(axis).to_euler()
                    ob.location+=axis*.071
    roof['下檐瓦作']='绿琉璃勾头、如意滴水与椽头栀花。类比做法见 research/檐铃.md'

def rafter(a,q):
    run=.34*(9.47-5.61)
    lift=.683*abs(a)**6*(1-.66**2)-1.461*.34*(1-.421*.66)-.059
    return Vector((*rot(run*a,-run,q),lift)).normalized()
