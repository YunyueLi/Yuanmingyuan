# SPDX-License-Identifier: GPL-3.0-or-later
"""大水法七叠水盘。用原石盘半径与高程构建越堰的薄水层。"""
from math import pi, sin, cos, sqrt
from random import Random
import bpy, bmesh
from craft import Mesh,place
import xiyang
NAME='大水法  七叠溢流'

def install():
    if bpy.data.objects.get(NAME):return bpy.data.objects[NAME]
    old=bpy.data.objects['大水法  石龛、狮口与七叠水盘']
    mesh=old.data
    # The old 19 rigid rods per tray were made from disjoint jet-only vertices.
    slots=[i for i,m in enumerate(mesh.materials) if m.name.startswith('洋楼  细泉积水')]
    water=bpy.data.materials['洋楼  细泉积水']
    if slots:
        bm=bmesh.new();bm.from_mesh(mesh)
        points=[v for v in bm.verts if v.link_faces and all(f.material_index in slots for f in v.link_faces)]
        if points:bmesh.ops.delete(bm,geom=points,context='VERTS')
        bm.to_mesh(mesh);bm.free();mesh.update()
    rng=Random(178611);u=rng.uniform
    m=Mesh()
    for i in range(7):
        z=5.22-i*.729+.042
        centre=5.753-.308*i
        radius=1.066+.083*i
        # The lowest tray is above the reflecting pool, the rest feed the next lip.
        fall=.741 if i<6 else z-.314
        segments=27+i*2
        cuts=[0.]+[(j+u(-.31,.31))/segments for j in range(1,segments)]+[1.]
        for j in range(segments):
            theta=pi*(1.112+.776*cuts[j])
            step=pi*.776*(cuts[j+1]-cuts[j])
            phase=u(0,6.28)
            speed=u(.46,.77)
            thinning=u(.02,.42)
            n=11
            for k in range(17):
                t=k/16
                angle=theta+step*(.5+.112*t*sin(phase+t*6))
                depth=fall*t*t
                # At the rim the water is almost horizontal. Further down,
                # horizontal travel is proportional to sqrt(fall distance).
                push=speed*t*sqrt(2*fall/9.81)
                r=radius*(.915+.088*min(1,t*11))+push
                start=len(m.v)
                for a in range(n):
                    q=a*2*pi/n
                    b=angle+.509*step*cos(q)*(1.-thinning*t)
                    taper=.0095+.012*(1.-t)**3
                    corr=sin(q)*taper+.007*sin(q*2+phase+k*.9)+.005*sin(23*b-k*1.63)
                    w=r+corr
                    m.verts([(w*cos(b),centre+w*sin(b),z-depth+.004*sin(q*3+phase))])
                for a in range(n):
                    v=start+a;w=start+(a+1)%n
                    if k:m.face(water,(v-n,w-n,w,v),True)
                if k in (0,16):
                    ids=tuple(range(start,start+n))
                    m.face(water,ids if k==0 else ids[::-1],True)
    ob=place(m.finish(xiyang.COL,NAME),*xiyang.world((0,0,0),False))
    ob['说明']='以石盘边缘为起点的分股薄层。视觉推演。'
    return ob
