# SPDX-License-Identifier: GPL-3.0-or-later
"""The entrance court. Reversible conjectural finish on measured ground planes.
Metres, east/north/up. No alteration to the five bays, route or tread heights.
"""
from craft import Mesh, material, place, group
from math import sin,cos,pi,tau
import bpy,random

C='12  大宫门'
prefix='御门细作  '
def slab(m,col,x0,x1,y0,y1,level,cut):
    # Twelve millimetre bed, chipped arris, dark joint at the foot.
    def ring(k,h):
        return m.verts(((x0+k,y0+k,h),(x1-k,y0+k,h),(x1-k,y1-k,h),(x0+k,y1-k,h)))
    prev=ring(0,-.016)
    for inset,h in [(0,level-.004),(cut,level)]:
        i=ring(inset,h)
        for j in range(4):
            k=(j+1)%4;m.face(col,(prev+j,prev+k,i+k,i+j))
        prev=i
    m.face(col,(i,i+1,i+2,i+3))

def apron():
    m=Mesh();rng=random.Random(370)
    tiles=[material('御前墁砖  '+str(i),c,.78,0,6,.0023,.29) for i,c in enumerate(
            ['837C6C','766F60','7E796D','81796B','756F63','827A6D','807668','888073'])]
    # A centre strip of long stones already exists. Close the joints
    # against its outside edging without covering the reserved way.
    w=.433;step=.857
    for side in [-1,1]:
        for i in range(63):
            y=-5.751-i*w
            a=1.291
            x1=15.86
            while a<x1-.025:
                b=min(x1,a+step*(.5 if i%2 and a<1.30 else 1.))
                xa,xb=sorted([side*a,side*b])
                # Steps and the lion plinths are grounded below this bed.
                if y< -8.78 or a>6.52:
                    slab(m,rng.choice(tiles),xa+.003,xb-.003,y-w+.003,y-.003,
                         -.0022+rng.uniform(-.0016,.0009),rng.uniform(.003,.007))
                a=b
    return place(m.finish(C,prefix+'青灰砖海墁'),279,-564,1.50)

def cornice():
    lapis=material('额枋  石青漆','204460',.52,0,11,.00031,.18)
    az=material('额枋  二青','367485',.50,0,14,.00017,.23)
    jade=material('额枋  石绿','398574',.52,0,10,.00019,.19)
    chalk=material('额枋  粉线','D5C5A2',.77)
    leaf=material('额枋  沥粉贴金','BD9252',.36,.43,16,.00031,.43)
    deep=material('额枋  青黛油','112937',.57)
    amber=material('额枋  秋香','947547',.62)
    carmine=material('柱头  朱髹','8A3722',.42,0,11,.00034,.26)
    m=Mesh()
    def ribbon(col,points,thick=.007,y=-.196):
        for (a,b),(c,d) in zip(points,points[1:]):
            u,v=c-a,d-b;w=thick*.5/max(.0001,(u*u+v*v)**.5)
            m.quad(col,(a+v*w,y,b-u*w),(c+v*w,y,d-u*w),(c-v*w,y,d+u*w),(a-v*w,y,b+u*w))
    def wheel(x,z,r,sgn):
        m.tube(deep,(x,-.174,z),(x,-.195,z),r,28)
        for i in range(6):
            a=i*tau/6
            for n,(c,width) in enumerate([(jade,.019),(az,.014),(chalk,.0065)]):
                ps=[]
                for j in range(12):
                    f=j/11;t=a+sgn*(1.44*f+.19*n);rr=r*(.22+.69*f-.045*n)
                    ps.append((x+rr*cos(t),z+rr*sin(t)))
                ribbon(c,ps,width,-.197-.002*n)
        for f,c in [(.96,leaf),(.34,amber)]:
            ribbon(c,[(x+f*r*cos(tau*j/26),z+f*r*sin(tau*j/26)) for j in range(27)],.009,-.205)
        m.tube(leaf,(x,-.197,z),(x,-.21,z),.025,12,.019)
    axes=[-10.08,-6.24,-2.4,2.4,6.24,10.08]
    for side in [0,pi]:
        with m.at(a=side):
            for j,(l,h) in enumerate(zip(axes,axes[1:])):
                span=h-l
                with m.at((l+h)*.5,-4.83,4.526):
                    if j!=2:
                        # Interlocked bands wrap both ends of the panel. The
                        # spiral eyes project 1 cm above the grounds.
                        m.box(lapis,0,-.174,0,span-.265,.024,.425)
                        m.box(deep,0,-.187,0,span-.292,.005,.354)
                        for s in [-1,1]:
                            m.box(jade,0,-.19,s*.193,span-.3,.016,.023)
                            m.box(leaf,0,-.197,s*.173,span-.3,.008,.008)
                            for off,col,w in [(.19,leaf,.021),(.235,jade,.047),(.288,chalk,.011),(.319,leaf,.016)]:
                                m.box(col,s*(span*.5-off),-.194,0,w,.014,.392)
                            for k in range(3):
                                wheel(s*(span*.5-.503-.296*k),0,.137,-s if k%2 else s)
                            a=span*.5-1.241
                            for n,col in enumerate([leaf,az,chalk]):
                                b=a-.035*n
                                ribbon(col,[(-b,0),(-b+.086,s*.107),(-b+.178,s*.141-s*.016*n),(b-.178,s*.141-s*.016*n),(b-.086,s*.107),(b,0)],.013 if n==0 else .008,-.198-.002*n)
                            for k in range(2):
                                pts=[]
                                for t in range(29):
                                    u=t/28.;rad=.071*(1-u)
                                    pts.append((s*(.24+.132*k+rad*cos(t*.248)),rad*sin(t*.248)))
                                ribbon(leaf if k==0 else jade,pts,.012,-.202)
                        wheel(0,0,.102,1)
                    for k in range(3):
                        # Carved beam heads below the eave line.
                        with m.at(-span/2+span*k/3,-.587,.76):
                            m.box(jade,0,-.036,-.01,.171,.044,.084)
                            m.box(lapis,0,-.061,-.012,.15,.01,.067)
                            for s in [-1,1]:
                                ribbon(chalk,[(s*.054,-.028),(s*.028,.001),(s*.013,-.011)],.009,-.069)
                            m.tube(leaf,(0,-.062,-.011),(0,-.073,-.011),.015,8)
            for x in axes:
                with m.at(x,-4.83):
                    for z,r,hh,col in [(.278,.219,.018,leaf),(.318,.22,.015,amber),(4.185,.218,.036,carmine),(4.207,.22,.009,leaf),(4.289,.216,.116,jade),(4.366,.218,.015,amber)]:
                        m.spin(col,0,0,[(z-hh*.5,r),(z+hh*.5,r)],24)
            # Leaf and wave bands on the four mitred sides of the tablet.
            with m.at(0,-5.23,4.35):
                for side2 in [-1,1]:
                    for j in range(26):
                        x=(j-12.5)*.13
                        ribbon(leaf,[(x+.061*cos(t*pi/16),side2*(.566+.023*sin(3*t*pi/16))) for t in range(17)],.009,-.186)
    return place(m.finish(C,prefix+'旋花与沥粉'),279,-564,2.27)

def build():
    if group(C).objects.get(prefix+'旋花与沥粉'):return
    apron();cornice()
