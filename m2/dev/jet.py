# SPDX-License-Identifier: GPL-3.0-or-later
"""Single exposure of an aerated free jet, dimensions in metres.
p, q and h are shared with the 12 modelled stations of the site model.
The angular modes advect along each trajectory. The entrainment and breakup
are artistic estimates, not measured fountain pressure or a CFD simulation.
"""
from math import tau,pi,sqrt,cos,sin,exp
from mathutils import Vector as V
from random import Random
import os,bpy
from craft import Mesh
from xiyang import jets,COL

def water():
    m=bpy.data.materials.new('喷泉  无色水膜')
    m.use_nodes=True;nt=m.node_tree;n=nt.nodes;l=nt.links.new
    n.clear();p=n.new('ShaderNodeBsdfGlass');p.distribution='BECKMANN'
    p.inputs['Color'].default_value=(.989,.997,.999,1);p.inputs['Roughness'].default_value=.016;p.inputs['IOR'].default_value=1.333
    tc=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=553;t.inputs['Detail'].default_value=2.4
    l(tc.outputs['Object'],t.inputs[0]);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16
    b.inputs['Distance'].default_value=.00021;l(t.outputs[0],b.inputs['Height']);l(b.outputs[0],p.inputs['Normal'])
    # Let the transparent shadow approximate light focussed through the stream.
    lp=n.new('ShaderNodeLightPath');a=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
    l(lp.outputs['Is Shadow Ray'],mix.inputs[0]);l(p.outputs[0],mix.inputs[1]);l(a.outputs[0],mix.inputs[2])
    out=n.new('ShaderNodeOutputMaterial');l(mix.outputs[0],out.inputs[0]);return m

def fountain():
    m=Mesh();m0=water();clock=float(os.getenv('WATER_T','.074'))
    def join(a,b,n):
        for i in range(n):
            j=(i+1)%n;m.face(m0,(a+i,a+j,b+j,b+i),True)
    def bead(pt,axis,r,stretch,n=7,k=5):
        u=axis.orthogonal().normalized();v=axis.cross(u)
        for j in range(k+1):
            phi=pi*(.018+.964*j/k-.5)
            base=pt+axis*(r*stretch*sin(phi))
            b=m.verts(base+(cos(tau*i/n)*u+sin(tau*i/n)*v)*(r*cos(phi)) for i in range(n))
            if j:join(b-n,b,n)
            else:m.face(m0,tuple(reversed(range(b,b+n))),True)
        m.face(m0,tuple(range(b,b+n)),True)
    for idx,(p,q,h,R) in enumerate(jets()[:12]):
        close=idx==6
        rng=Random(3101+idx);un=rng.uniform
        p=V(p);q=V(q)
        G=V((0,0,-9.81));tof=sqrt(8*h/9.81);v0=(q-p)/tof-G*tof*.5
        u=v0.cross(V((0,0,1))).normalized()
        def path(t):
            vel=v0+G*t;w=vel.normalized();v=w.cross(u)
            return p+v0*t+.5*G*t*t,w,v,vel.length
        modes=[(k,un(0,tau),un(143,690),un(.016,.058)) for k in range(2,13)]
        n=74 if close else 12
        times=([.00048*i-.0025 for i in range(460)]+[.22+(tof-.22)*i/162 for i in range(163)]) if close else [tof*j/85 for j in range(86)]
        for j,t in enumerate(times):
            pt,w,v,speed=path(t)
            age=max(0,t);d=t-clock;growth=1-exp(-age*47)
            core=R*sqrt(v0.length/speed)*(1.11-.484*growth)
            pt+=(u*.005*growth*sin(71*d)+v*.004*growth*sin(131*d))*max(0.,min(1.,(tof-t)*16.))
            section=[]
            for k in range(n):
                a=tau*k/n
                x=sum(scale*sin(order*a+d*freq+phase+.73*sin(98*d+phase)) for order,phase,freq,scale in modes)
                rad=core*(1+(.048+2.47*growth)*x+.15*growth*sin(184*d+5*a)+.045*growth*sin(240*d))
                section.append(pt+(cos(a)*u+sin(a)*v)*rad)
            b=m.verts(section)
            if j:join(b-n,b,n)
            else:m.face(m0,tuple(reversed(range(b,b+n))))
        m.face(m0,tuple(range(b,b+n)))
        # Local packets shed from the free surface, then follow the same
        # gravity field with a small transverse velocity and irregular breakup.
        for i in range(215 if close else 11):
            a=un(0,tau);birth=un(.009,.152 if close else .56)
            length=un(.003,.0185);spread=un(.29,1.58);rad=un(.00081,.00429)
            def shed(dt):
                pt,w,v,sp=path(birth+dt)
                theta=a+.09*sin(297*dt+i)
                return pt+(u*cos(theta)+v*sin(theta))*(.0175+dt*spread+.0018*sin(dt*211+i))
            if close:
                for j in range(17):
                    dt=j*length/16;pt=shed(dt)
                    w=(shed(dt+.0001)-shed(dt-.0001)).normalized()
                    f=w.orthogonal().normalized();g=w.cross(f)
                    r=rad*(.22+.78*sin(j*pi/16)**.49)*(.97+.26*sin(dt*750+i))
                    b=m.verts(pt+r*(cos(k*tau/8)*f+sin(k*tau/8)*g) for k in range(8))
                    if j:join(b-8,b,8)
                    else:m.face(m0,tuple(reversed(range(b,b+8))))
                m.face(m0,tuple(range(b,b+8)))
            for j in range(rng.randrange(6,17)):
                t=length+un(0,.106);center=shed(t)+V([un(-1,1) for _ in range(3)])*(.002+t*.29)
                size=un(.00036,.00139)+un(0,1)**5*.0023
                bead(center,path(birth+t)[1],size,un(1.02,2.14),8 if close else 5,5 if close else 3)
        if close:
            for _ in range(580):
                t=un(.005,.185);pt,w,v,_=path(t);a=un(0,tau)
                bead(pt+(.012+un(0,.024))*(cos(a)*u+sin(a)*v),w,un(.00046,.0023),un(1.02,2.2))
    # Meniscus where stray water follows the lower side of the casting.
    horse=bpy.data.objects['铜兽首  午马']
    from mathutils.bvhtree import BVHTree
    cast=BVHTree.FromObject(horse,bpy.context.evaluated_depsgraph_get())
    M=horse.matrix_world;down=V((0,0,-1))
    rng=Random(1208)
    for side in (-1,1):
        for j in range(96):
            x=side*rng.uniform(.002,.069);y=rng.uniform(-.30,-.19)
            pos,nor,_,_=cast.ray_cast(V((x,y,.94)),-down,.193)
            if pos is None:continue
            r=rng.uniform(.00039,.00174)
            bead(M@(pos+nor*(.14*r)),down,r,1+rng.uniform(0,.63))
    for k,(x,y) in enumerate(((.007,-.296),(.019,-.247),(-.022,-.238))):
        pos,nor,_,_=cast.ray_cast(V((x,y,.94)),-down,.193)
        if pos is None:continue
        pt=M@pos
        bead(pt+down*.0028,down,.00255,2.37,12,10)
        for d,r in [(0.027,.00225),(.046,.00068),(.094,.00124),(.178,.0022),(.239,.00151)]:
            ctr=pt+down*(d*rng.uniform(.73,1.22))+V((-.036,.007,0))*sqrt(d)
            bead(ctr,down,r*rng.uniform(.68,1.12),rng.uniform(1.04,1.49),12,7)
    # World-space path, recentered to preserve sub-mm shading derivatives.
    origin=V((1646,502,4));m.v=[V(co)-origin for co in m.v]
    ob=m.finish(COL,'辰首涌泉  水膜与飞沫');ob.location=origin
    print('JET',len(m.v),len(m.f),flush=True)
