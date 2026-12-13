# SPDX-License-Identifier: GPL-3.0-or-later
"""庭柏的侧枝与叶扇。以有厚度的树干、弯曲分叉、扁平叶簇组成树冠。
直径与分枝按场景树龄推演，单个小扇表示鳞叶组成的末级枝，并非单枚叶。
"""
from math import sin,cos,pi
from random import Random
import bpy
from flora import Mesh, V, Z, polar, mix, mul
import temple

def juniper(k):
    name='Grove.cypress.0.'+str(k)
    if bpy.data.meshes.get(name):return bpy.data.meshes[name]
    m=Mesh();rng=Random(3443+k*241);u=rng.uniform
    bark=(.109,.061,.034)
    def stem(start,end,bend,r,n=6,sides=6):
        line=[start.lerp(end,i/n)+sin(pi*i/n)*bend for i in range(n+1)]
        m.use('Cortex')
        m.tube(line,[r*(1-.915*i/n)**.8 for i in range(n+1)],bark,sides,.85)
        return line
    # The lowest whorl has shed some limbs. The upper shoots turn upwards.
    H=u(8.1,9.98)
    main=stem(-Z*.49,Z*H+polar(k)*.48,polar(k+1.5)*.35,.318,24,16)
    for j in range(7):
        t=j*2.4
        stem(main[3],polar(t)*u(.38,.71)-Z*.33,polar(t)*.135,.13,5,6)
    for i in range(29):
        t=i/29;az=i*2.39996+u(-.34,.34);level=5+int(18.8*t)
        h=main[level];d=polar(az)
        span=(1.-t**1.8)*u(1.29,2.28)+.21
        rise=u(.52,1.87)+.36*t
        line=stem(h,h+d*span+Z*rise,-Z*u(.10,.48)+d*.125,.077*(1-.72*t),7,6)
        for j in range(6):
            p=line[2+j]
            a=az+(-1)**j*u(.46,1.21)
            w=polar(a);e=polar(a+pi*.5)
            tip=p+w*u(.31,.86)*(1-.47*t)+Z*u(.38,.83)
            b=stem(p,tip,-Z*.082+w*.052,.025,3,4)
            for side in (-1,1):
                for v in range(4):
                    src=b[1+v//2]
                    start=src.lerp(b[2+v//2],.44*(v%2)) if v<3 else tip
                    theta=a+side*u(.21,1.43)
                    f=polar(theta);g=polar(theta+pi/2)
                    target=start+f*u(.13,.5)*(1-.43*t)+Z*u(.16,.54)
                    base=mix((.014,.046,.026),(.111,.199,.052),u(.08,.44)+.24*t)
                    m.use('Salix')
                    z=m.p(start+g*.005,bark);m.p(start-g*.005,bark);m.p(target,bark);m.face(z,z+1,z+2)
                    # Tapered, alternating sprays fan out either side of each twig.
                    for j2 in range(7):
                        u0=(j2+u(.05,.48))/7
                        r=start.lerp(target,u0)
                        axis=(f*u(.04,.14)+g*((-1)**j2*u(.063,.176))+Z*u(.103,.271))
                        n=axis.cross(f+g*u(-.33,.33)).normalized()
                        wing=(axis.cross(n)).normalized()*u(.037,.086)
                        tone=mul(base,(.57+.77*u0)*u(.77,1.2))
                        mid=r+axis*.46
                        o=m.p(r,mul(tone,.58));m.p(mid+wing,tone);m.p(r+axis,mul(tone,1.31))
                        m.p(mid-wing,mul(tone,.92));m.p(mid+n*.03,mul(tone,.79))
                        m.face(o,o+3,o+2,o+4);m.face(o,o+4,o+2,o+1)
    return m.done(name)

def build():
    from flora import groves
    col=bpy.data.collections[temple.COL]
    if col.get('树冠补植'):return
    trees=sorted([o for o in col.objects if o.name.startswith('正觉  庭柏')],key=lambda o:tuple(o.location))
    assert len(trees)>=12
    for i,o in enumerate(trees):
        o.data=juniper(i%3)
        # Let the taller crowns flanking the halls break the straight ridge line.
        o.scale.z*=1.098
    for i,o in enumerate(sorted([o for o in col.objects if o.name.startswith('正觉  槐')],key=lambda o:tuple(o.location))):
        o.data=groves._tree('locust',i%3,0)
    col['树冠补植']=len(trees)
    print('Cypress, rooted foliage:',len(trees),flush=True)
