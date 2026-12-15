# SPDX-License-Identifier: GPL-3.0-or-later
from craft import Mesh,place,tile,ridge,rot,ink,green,teal,ochre,red2,material
from xuanzi import blue,gold,pale,white,yellow,vermilion
from math import pi,tau,sin,cos,sqrt
from random import Random
import bpy
C='12  大宫门'
def courses(m):
    # Fit each capping tile to both its pitch and the fan of the eaves.
    w,d,z,rise,head=12.325,6.945,5.385,3.08,9.64
    def width(t):return head+(w-head)*max(0.,2*t-1)
    def height(x,y,t):
        bend=max(0.,(abs(x)-w*.64)/(w*.36))**2*max(0.,abs(y)/d)**2.4
        return z+rise*(1.-(1.042*(sqrt(t*t+.013)-sqrt(.013))+.28*t-.21*t*t))+bend*.68
    rng=Random(186011)
    for q in range(4):
        side=q%2
        n=round(2*(d if side else w)/.235)
        def point(u,t,dz=0):
            x,y=rot(t*d*u if side else width(t)*u,-width(t) if side else -t*d,q)
            return (x,y,height(x,y,t)+dz)
        def ring(cx,t,dh):
            return m.verts(point(cx+(j/10-.5)*1.245/n,t,.008+.078*sin(pi*j/10)**.70+dh) for j in range(11))
        for i in range(n):
            u=-1+2*(i+.30)/n
            # half-cylinder skins, overlapping lips and end caps
            for k in range(11 if side else 22):
                t=.5+k/22 if side else k/22
                d1=rng.uniform(-.0018,.0018)
                c=tile[rng.choice((0,1,2,3,4,0,3))]
                prev=ring(u,t,-.002+d1)
                for offset,rise2 in ((.024,.003),(.0441,.007),(.04546,.0045),(.04547,-.010)):
                    cur=ring(u,t+offset,rise2+d1)
                    for j in range(10):
                        m.face(c,(prev+j,cur+j,cur+j+1,prev+j+1),offset<.04547)
                    prev=cur
            x,y,h=point(u,1,.008)
            with m.at(x,y,h,a=pi*q/2):
                m.tube(tile[i%5],(0,-.057,0),(0,-.071,0),.084,28,.081)
                # Relief ring and eight petals of the drip mould.
                A=m.verts((.074*cos(tau*j/24),-.071,.074*sin(tau*j/24)) for j in range(24))
                B=m.verts((.065*cos(tau*j/24),-.083,.065*sin(tau*j/24)) for j in range(24))
                for j in range(24):
                    k=(j+1)%24;m.face(tile[2],(A+j,A+k,B+k,B+j),True)
                m.tube(tile[3],(0,-.071,0),(0,-.079,0),.066,22)
                for j in range(8):
                    a=tau*j/8
                    def p(t,r,b):return (r*cos(t),b,r*sin(t))
                    m.quad(tile[2],p(a,.014,-.079),p(a-.34,.04,-.087),p(a,.062,-.079),p(a+.34,.04,-.087))
                m.tube(ridge,(0,-.079,0),(0,-.086,0),.017,10)
                # Intervening pan, tapered drip and a painted rafter nose.
                if i<n-1:
                    m.quad(tile[0],(.049,-.002,-.056),(.116,-.029,-.129),(.186,-.002,-.056),(.115,-.005,.002))
                m.box(teal,.045,-.008,-.245,.113,.046,.102)
                m.tube(red2,(.045,-.031,-.245),(.045,-.044,-.245),.044,18)
                m.tube(pale,(.045,-.044,-.245),(.045,-.052,-.245),.027,12)
                m.tube(blue,(.045,-.052,-.245),(.045,-.055,-.245),.012,12)

def blocks(m):
    axes=(-10.08,-6.24,-2.4,2.4,6.24,10.08)
    def shoe(x,y,z,w,d,h):
        with m.at(x,y,z):
            m.box(ink,0,0,.008,w*.52,d,.028)
            m.box(blue,0,0,.026,w*.69,d,.019)
            m.box(green,0,0,h-.039,w,d,.083)
            m.box(pale,0,-d*.5,h-.022,w,.006,.009)
            m.box(yellow,0,-d*.5,h-.054,w-.012,.008,.009)
    for side in (0,pi):
        with m.at(a=side):
            for x in axes:
                with m.at(x,-4.83):
                    for z,r,h,c in [(.29,.219,.018,ochre),(.314,.22,.015,yellow),(4.185,.218,.036,red2),(4.207,.22,.009,ochre),(4.289,.216,.116,teal),(4.366,.218,.015,gold)]:
                        m.spin(c,0,0,[(z-h*.5,r),(z+h*.5,r)],36)
            for x in [l+(r-l)*j/3 for l,r in zip(axes,axes[1:]) for j in range(3)]+[axes[-1]]:
                with m.at(x,-4.83,4.975):
                    shoe(0,-.121,-.103,.421,.206,.137)
                    for k in (-1,1):
                        shoe(k*.279,-.167,.207,.183,.234,.122)
                        shoe(k*.375,-.291,.435,.191,.202,.126)
                        for off,col in ((0,pale),(.037,blue),(.059,yellow)):
                            m.line(col,[(k*(.082+.108*t/7),-.307,.104+off+.068*(t/7)**1.7) for t in range(8)],.009,5)
                        m.box(blue,k*.273,-.355,.395,.286,.019,.092)
                        m.box(pale,k*.273,-.369,.412,.252,.012,.009)
                    m.box(vermilion,0,-.636,.303,.131,.021,.089)
                    m.tube(ochre,(0,-.646,.303),(0,-.654,.303),.034,16,.031)
                    m.tube(ink,(0,-.654,.303),(0,-.656,.303),.018,16)
                    # Timber support between the purlin and the flying rafters.
                    m.tube(teal,(0,-.354,.511),(0,-1.15,.182),.074,10)
                    m.box(ink,0,-1.10,.181,.18,.204,.13)
                    m.tube(teal,(0,-.604,.522),(0,-1.087,.563),.088,10)
                    m.box(red2,0,-1.089,.415,.16,.194,.339)
                    m.box(blue,0,-1.08,.618,.25,.23,.195)
                    m.box(ochre,0,-1.20,.19,.164,.012,.024)
            m.box(red2,0,-5.92,5.244,20.85,.191,.173)
            m.box(ink,0,-6.003,5.241,20.86,.057,.13)
            for z in (5.208,5.282):
                m.box(ochre,0,-6.037,z,20.88,.014,.009)
def detail():
    m=Mesh();courses(m)
    ob=place(m.finish(C,'局部精修  筒瓦搭接与滴水'),279,-564,2.27)
    m=Mesh();blocks(m)
    place(m.finish(C,'局部精修  斗口与柱箍'),279,-564,2.27)
    print('CORNICE',len(ob.data.polygons),flush=True)

def court(s):
    import cast
    cast.refine()
    # Two shallow pockets of shade beyond the north side of the red wall.
    # Botanical placement is a conjecture. No tree is on the processional way.
    from locust import foliage
    proto={name:[o for o in s.objects if o.type=='MESH' and o.name.startswith(name) and 5<o.dimensions.z<19] for name in ['山松','岸槐']}
    print('WOOD',[(k,len(v)) for k,v in proto.items()],flush=True)
    for i,(name,x,y,h,t) in enumerate([('岸槐',262.8,-552.9,11.61,.72),('岸槐',258.18,-556.35,11.2,1.92),('岸槐',266.25,-546,9.8,3.3),('岸槐',295.7,-552.4,9.4,5.07),('岸槐',301.7,-553.92,11.36,2.3)]):
        candidates=sorted(proto[name],key=lambda o:-len(o.data.polygons))
        if not candidates:continue
        origin=candidates[0]
        ob=bpy.data.objects.new('内垣  '+name,foliage(candidates[0].data))
        bpy.data.collections[C].objects.link(ob)
        ob.location=(x,y,1.39);ob.scale=origin.scale*(h/origin.dimensions.z);ob.rotation_euler.z=t
    for mat in bpy.data.materials:
        if not mat.name.startswith('宫狮  '):continue
        stone=mat.name in ('宫狮  青石','宫狮  灰石')
        nt=mat.node_tree;link=nt.links.new;n=nt.nodes;bs=n.get('Principled BSDF')
        def cloud(sc,d):
            t=n.new('ShaderNodeTexNoise')
            link(n.new('ShaderNodeTexCoord').outputs['Object'],t.inputs[0])
            t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=d;t.inputs['Roughness'].default_value=.67
            return t.outputs[0]
        g=cloud(6.3 if stone else 24,6);f=cloud(154 if stone else 295,3)
        def ramp(a,lo,hi):
            t=n.new('ShaderNodeMapRange');link(a,t.inputs[0])
            t.inputs[1].default_value=.28;t.inputs[2].default_value=.728
            t.inputs[3].default_value=lo;t.inputs[4].default_value=hi;return t.outputs[0]
        k=n.new('ShaderNodeMixRGB');k.blend_type='MULTIPLY';k.inputs[0].default_value=.95
        link(n['宫狮烘色'].outputs['Color'],k.inputs[1]);link(ramp(g,.39 if stone else .54,1.085 if stone else 1.02),k.inputs[2])
        link(k.outputs[0],bs.inputs['Base Color'])
        if not stone:
            link(ramp(g,.301,.527),bs.inputs['Roughness'])
            link(ramp(f,.671,.903),bs.inputs['Metallic'])
        bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00133 if stone else .00024;bump.inputs['Strength'].default_value=.42
        link(f,bump.inputs['Height']);link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
        link(bump.outputs[0],bs.inputs['Normal'])
