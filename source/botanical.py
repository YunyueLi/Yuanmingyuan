# SPDX-License-Identifier: GPL-3.0-or-later
"""Summer studies along Fan Lake, from a single lotus to the field shelter belts."""
from math import sin,cos,pi,exp,hypot,sqrt
from random import Random
import bpy
from flora import Mesh,Z,polar,mix,mul,groves
import fanflora,fanlake,reach
from mathutils import Vector

def bloom():
    # Keep the root, the original axis, and the receptacle, so the flowering
    # shoot can move with exactly the same flex field as the adjacent buds.
    m=Mesh();s=Random(98471)
    p=Z*.821
    fanflora._stem(m,p,s.uniform,True)
    d=Vector((s.uniform(-.19,.28),s.uniform(-.31,.114),1.)).normalized()
    rot=Z.rotation_difference(d)
    def point(v):return p+rot@v*.108
    def tube(a,r,c,n):m.tube([point(q) for q in a],[x*.108 for x in r],c,n)
    m.use('Floret')
    tube([Z*t for t in (-.063,0,.158,.251,.271,.275)],[.073,.092,.128,.164,.164,.156],(.94,.534,.033),60)
    u=s.uniform
    for j in range(21):
        a=polar(j*2.4)*.14*sqrt((j+.37)/21)+Z*.275
        tube([a-Z*.004,a+Z*.01,a+Z*.014,a+Z*.018],[.018,.015,.010,.004],(.972,.761,.058),9)
        tube([a+Z*.017,a+Z*.019],[.005,.004],(.234,.11,.039),7)
    for j in range(152):
        theta=2.4*j+u(-.08,.08);a=polar(theta);side=polar(theta+pi*.5)
        tip=a*u(.182,.31)+side*u(-.029,.029)+Z*u(.194,.345)
        stem=a*.101-Z*.014
        tube([stem,a*.141+Z*.065,tip*.77-a*.02,tip],[.005,.006,.004,.003],(.997,.613,.058),5)
        v=(Z+a*u(-.5,.6)+side*u(-.4,.4)).normalized()
        tube([tip-Z*.01,tip+v*.014,tip+v*.042,tip+v*.059],[.006,.010,.008,.003],(.954,u(.46,.71),.053),7)
        tube([tip+v*.052,tip+v*.066],[.0062,.0035],(.998,.887,.625),5)
    m.use('Petal')
    # Radial curvature, asymmetric fold, free-edge crimp and vascular streaks.
    for j in range(19):
        a=j*2.39996+u(-.118,.118);f=polar(a);g=polar(a+pi/2)
        tilt=u(-.083,.097)+.051*j
        length=u(.92,1.12)-.015*j
        width=u(.202,.323);skew=u(-.058,.058)
        curve=u(.06,.19);tint=u(.74,1.085)
        for k in range(39):
            t=k/38;row=[]
            edge=max(.003,sin(pi*t**1.17)**(.58+.16*t))
            reach=length*t;pitch=tilt+.213*t-.1+curve*sin(4*t+j)
            z=-.036+.0025*j+reach*sin(pitch)*(.72+.21*t)+.024*t**5
            rad=.054+reach*cos(pitch*.88)
            for l in range(34):
                v=l/16.5-1
                rib=cos(v*33+j+.87*t+.15*sin(t*12))+cos(47*v+1.9*t)
                vein=(.5+.5*sin(v*67+1.9*t+.13*sin(4*t+j)))**5
                curl=edge*(curve*v*v+skew*v+.0025*rib+.00072*vein)+.008*sin(5*v+j)*t**4*edge
                q=f*(rad-curl*sin(pitch))+g*(v*width*edge+skew*t*t)+Z*(z+curl*cos(pitch))
                blush=min(1.,tint*(.4*t**1.36+.41*t**5+.22*v**8+.099*vein*t+.08*t*sin(j+3*v)))
                c=mix((.992,.842,.753),(.76,.008,.122),blush)
                row.append(m.p(point(q),mul(c,.953+.018*rib-.045*vein)))
            if k:
                for i in range(33):m.face(last[i],row[i],row[i+1],last[i+1])
            last=row
    return m.done('Nelumbo.fan.studies')

def groundcover(ob,col):
    # At the grass/stone junction, root every blade at the local surface,
    # avoiding water and traffic. Use one mesh to avoid thousands of draw calls.
    r=Random(6328);u=r.uniform
    x0,y0=fanlake.MONUMENT
    m=Mesh();m.use('Sedge')
    for j in range(1280):
        a=u(0,pi*2);rr=.45+r.random()**1.57*5.58
        x=rr*cos(a);y=rr*sin(a)
        if abs(x)<.668 and abs(y)<1.21:continue
        if sin(2.1*x)*cos(1.7*y)+.27*sin(5*y)<-.57 and rr>2.:continue
        hit,h,normal,_=ob.ray_cast((x0+x,y0+y,13.),(0,0,-1),distance=16.)
        if not hit or h.z<.074 or normal.z<.83:continue
        size=u(.05,.163)*(.78+.26*sin(1.7*x-y))
        tint=mix((.036,.097,.017),(.223,.269,.045),u(.07,.89))
        for i in range(r.randint(3,8)):
            f=polar(a+i*2.401);g=polar(a+i*2.401+pi/2)
            p=Vector((x,y,h.z-1.316))+f*u(.006,.032)-Z*.021
            l=size*u(.68,1.28);bend=sin(i)*.35+.47
            w=g*u(.0014,.0053);color=mul(tint,u(.69,1.25))
            prev=None
            for n in range(4):
                t=n/3;q=p+Z*l*(t-.28*t*t*bend)+f*l*(t*.19+t*t*bend)
                wing=w*(1-.94*t*t);ink=mul(color,.45+.79*t)
                z=m.p(q+wing,ink);m.p(q-wing,mul(ink,.9))
                if n:m.face(z-2,z-1,z+1,z)
    patch=bpy.data.objects.new('前湖  石座草根',m.done('Fan.sward.stele'))
    col.objects.link(patch);patch.location=(x0,y0,1.316)

def build():
    sc=bpy.context.scene;co=bpy.data.collections[fanflora.LABEL]
    if co.get('莲与野草'):return
    center=Vector((441.28,-943.32))
    stem=min((o for o in co.objects if o.data and o.data.name.startswith('Nelumbo.fan.')),
             key=lambda o:(o.location.xy-center).length)
    assert (stem.location.xy-center).length<.002
    stem.data=bloom()
    groundcover(sc.objects['三园  地形与河床'],co)
    count=0
    for o in bpy.data.collections[reach.GROVES].objects:
        x,y,z=o.location
        if not (-1185<y<-692 and 38<x<673):continue
        # Retain original positions and height diversity along the field edge.
        # Replace the long-distance canopy volumes with jointed branches.
        if not o.data.name.startswith('郊树  '):continue
        species=o.data.name[len('郊树  '):]
        kind=species[0];index=int(species[1])%3
        if kind=='柳':continue
        o.data=groves._tree('pine' if kind in '柏松' else 'locust',index,1)
        o.scale.z*=1.29
        if kind=='柏':o.scale.x*=.69;o.scale.y*=.69
        count+=1
    co['莲与野草']=True
    print('Flower, meadow and belt trees',len(stem.data.vertices),count,flush=True)
