# SPDX-License-Identifier: GPL-3.0-or-later
"""岸线以 atlas 为准。湖石、竹木与植丛按相对水位、岸坡和通行面配置。"""
from craft import *
from atlas import terrain
import studio, flora
from flora import groves
from mathutils import noise
from math import tau
from random import Random
H=terrain.height
rng=Random(1858)
u=rng.uniform
def rock_family():
    import bmesh
    mats=[material('叠石  '+str(i),col,.68,0,3.8,.019,.73) for i,col in enumerate(['756D61','777771','807A70','847969','847C67'])]
    templates=[]
    for i in range(14):
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.)
        offset=Vector((i*16.55,37-i,18.87*i))
        for v in bm.verts:
            x,y,z=v.co
            v.co=Vector([math.copysign(abs(c)**.72,c) for c in (x,y,z)])
            v.co*=.96+.286*noise.fractal(v.co*1.41+offset,.93,2.1,4)
            v.co.z+=.102*x+.044*y
            v.co.x+=.19*z
        for f in bm.faces:
            f.smooth=True
            f.material_index=int(f.calc_center_median().z>.33 and noise.noise(f.calc_center_median()*2+offset)>.2)
        me=bpy.data.meshes.new('水际叠石 '+str(i));me.materials.append(mats[i%5]);me.materials.append(wet)
        bm.normal_update();bm.to_mesh(me);bm.free();templates.append(me)
    def rock(x,y,z,l,w,h,ang=0):
        o=bpy.data.objects.new('湖石',rng.choice(templates));o.location=(x,y,z)
        o.scale=(l,w,h);o.rotation_euler=(u(-.15,.15),u(-.18,.18),ang)
        group('07  汀岸与叠石').objects.link(o)
    return rock
def banks():
    rock=rock_family()
    for i in range(3400):
        x=u(-57,46);y=u(-68,34)
        if (abs(x+L)<1.85 and y>20) or ((abs(y-L)<1.8 or abs(y+18.9)<1.68) and x>20):continue
        z=H(x,y)
        if not -.23<z<.48:continue
        dx=H(x+.48,y)-H(x-.48,y);dy=H(x,y+.48)-H(x,y-.48)
        a=atan2(dy,dx)
        for j in range(1+rng.randrange(4)):
            s=u(-1.18,1.18);xx=x+sin(a)*s;yy=y-cos(a)*s
            zz=H(xx,yy);r=u(.24,.78)
            if zz<-.48 or zz>.52:continue
            rock(xx,yy,zz-.15*r,r*u(.64,1.13),r*1.29,r*u(.58,1.1),a)
        for j in range(rng.randint(2,5)):
            xx=x+u(-1.8,1.8);yy=y+u(-1.8,1.8);zz=H(xx,yy)
            if -.14<zz<.42:flora.bank(xx,yy,zz-.04,seed=2*i+j,radius=u(.32,.61),height=u(.31,.99))
    for j in range(71):
        x=u(-53,-46.5);y=u(-3.5,6.2);z=H(x,y)
        if z<-.95:continue
        r=u(.39,1.62)
        rock(x,y,max(-.45,z)-.092,r,r*.87,r*u(.62,1.33),u(-.21,.19))
    for seed,(x,y,h) in enumerate([(28.4,-9.5,8.38),(32.,21.88,9.49),(-8.4,29,10.2),(-26,28.9,8.2),(-47,13,9.3),(25.3,-32,8.32),(15,29,8.7)]):
        # Snap near-tree roots to stable soil at the top of the bank.
        pts=[(x+i*.44,y+j*.44) for i in range(-10,11) for j in range(-10,11)]
        pts=[(a,b) for a,b in pts if min(H(a,b),H(a+.54,b),H(a-.54,b),H(a,b+.54),H(a,b-.54))>.31]
        if not pts:continue
        a,b=min(pts,key=lambda p:hypot(x-p[0],y-p[1]))
        flora.willow(a,b,H(a,b)-.112,seed=seed+29,height=h,weeping=seed in [1,5])
    if hasattr(flora,'bamboo'):
        for i in range(24):
            x,y=rng.choice([(34.8,22.4),(-13.5,29.7),(-49,16),(27.2,-13)])
            x+=u(-2,2);y+=u(-1.4,1.4)
            if H(x,y)>.52:flora.bamboo(x,y,H(x,y)-.146,seed=i,height=u(2.9,5.4))
def pads():
    # Close botanical study, growing within the same water plane as the south landing.
    flora.lotus(5.06,-25.52,seed=2,height=.69,radius=.116)
    flora.lotus(5.246,-25.484,seed=5,kind='pod',height=.657,radius=.102)
    flora.lotus(4.85,-25.37,seed=3,kind='bud',height=.75,radius=.1)
    flora.leaf(5.123,-25.777,seed=4,dew=True)
    flora.leaf(4.847,-25.64,seed=13)
    for i,(x,y,rx,ry) in enumerate([(4.7,-24.38,2.58,1.43),(-6.9,-19.1,1.78,3.25),(-12.42,9.8,2.27,1.06),(16.42,-27.1,3.5,1.65),(23.8,-13,1.2,2.4),(-22,-25.89,4.74,2.31),(7.64,12.85,3.11,1.17)]):
        flora.pond(x,y,rx,ry,seed=388+i,density=.84,flowers=(i!=0))
def paths():
    m=Mesh()
    for x0,y0,direction,length in [(28.8,L,0,15),(-L,26.7,pi/2,4),(25.6,-18.9,0,1.18)]:
        for i in range(round(length/.6)):
            for j in range(-1,2):
                x=x0+(i+.5)*.6*cos(direction)-.572*j*sin(direction)
                y=y0+(i+.5)*.6*sin(direction)+.572*j*cos(direction)
                h=H(x,y)
                if h<.46:continue
                with m.at(x,y,h,direction):m.box(R.choice(stones),0,0,-.039,.595,.566,.136)
    m.finish('07  汀岸与叠石','桥头  铺地',.004)
def build():
    ground,water=terrain.build()
    water.data.materials[0]=studio.watermat()
    print('ground',len(ground.data.polygons),flush=True)
    paths();pads();banks()
    groves.build(H)

