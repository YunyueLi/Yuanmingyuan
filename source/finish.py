# SPDX-License-Identifier: GPL-3.0-or-later
"""补足水线风化、局部木作细节与岸边林冠。"""
from craft import *
def damp(m):
    # Material follows height in world space, so the course is wet only at its foot.
    n=m.node_tree.nodes;link=m.node_tree.links.new;p=bs(m)
    old=p.inputs['Base Color'].links[0].from_socket
    def node(kind,x,y):
        t=n.new('ShaderNode'+kind);t.location=(x,y);return t
    xyz=node('NewGeometry',-1170,890).outputs['Position']
    a=node('SeparateXYZ',-950,890);link(xyz,a.inputs[0])
    rough=node('TexNoise',-940,670);rough.inputs['Scale'].default_value=6.1;rough.inputs['Detail'].default_value=6
    link(xyz,rough.inputs[0])
    h=node('Math',-650,920);h.operation='MULTIPLY_ADD';h.inputs[1].default_value=.225
    link(a.outputs['Z'],h.inputs[2]);link(rough.outputs['Fac'],h.inputs[0])
    k=node('MapRange',-442,874);k.inputs['From Min'].default_value=.206;k.inputs['From Max'].default_value=.396
    k.inputs['To Min'].default_value=1.;k.inputs['To Max'].default_value=0.
    link(h.outputs[0],k.inputs[0]);mix=node('MixRGB',20,596);mix.blend_type='MULTIPLY'
    mix.inputs[2].default_value=(.185,.219,.124,1)
    link(old,mix.inputs[1]);link(k.outputs[0],mix.inputs[0]);link(mix.outputs[0],p.inputs['Base Color'])
def canopy():
    from atlas.terrain import height
    from flora import groves,bank
    from random import Random
    rng=Random(1242);u=rng.uniform
    land=group('07  汀岸与叠石')
    def sprout(x,y,s,kind):
        z=height(x,y)
        if z<.29:return
        ob=bpy.data.objects.new('汀岸  '+kind,groves._tree(kind,rng.randrange(3),0))
        ob.location=(x,y,z-.117*s);ob.scale=(s*u(.89,1.1),s*u(.94,1.13),s*u(.92,1.12));ob.rotation_euler.z=u(0,6.28)
        land.objects.link(ob)
    for ob in bpy.data.collections['Grove'].all_objects:
        if ob.name.startswith(('油松','国槐','夏枫')):
            x,y,z=ob.location
            a=1.06+.17*(1+cos(.105*x+.182*y))+.19*u(-1,1)
            ob.scale*=a
    for x,y,s in [(-26.6,29,1.47),(-22,29.3,1.78),(-14,29,1.59),(-5.6,30,1.29),(3.62,30,1.75),(9,30.91,1.46),(19.2,32,1.53),(33,25.1,1.49),(42.4,20.68,1.9),(41,14.86,1.61),(-47.61,-18.82,1.81),(-47.63,-24,1.37),(-43,27,1.55),(27.16,-14.9,1.59),(32.63,-3.7,1.45)]:
        sprout(x,y,s,rng.choice(['locust','maple','pine']))
    for x,y in [(31,24),(37,11),(36,23),(29,-3),(26,-11),(24.6,-26),(6,27),(-32,26),(-25,27),(-45,-14),(-11,27),(-2,28),(13,30),(-46,4)]:
        for i in range(13):
            a=x+u(-4.5,4.5);b=y+u(-2.1,2.1)
            if abs(a+L)<1.8 or (a>20 and (abs(b-L)<2.1 or abs(b+18.9)<2.1)):continue
            sprout(a,b,u(.41,1.36),'shrub')
    # Lay emergent plants along the contour at different water depths.
    for i in range(96):
        t=i*.74-48
        for x in [25-.015*t,-47.8]:
            x+=u(-1.2,1.2)
            if x>0 and (abs(t+18.9)<2.2 or abs(t-L)<2.4):continue
            for j in range(12):
                z=height(x,t)
                if -.11<z<.28:
                    bank(x,t,z-.053,seed=i+82,height=u(.33,.95))
                    break
                x+=.34*(1 if (x>0)==(z<0) else -1)
def patina():
    for ma in [*stones,limestone,mortar]:damp(ma)
    # Physically mill a small bevel once on each prototype, leaving linked copies cheap.
    for o in [x for x in bpy.data.objects if x.name.startswith('隔扇  ') and '.' not in x.name]:
        import bmesh
        b=bmesh.new();b.from_mesh(o.data);b.normal_update()
        es=[e for e in b.edges if e.is_manifold and e.calc_face_angle(0)>1.45 and e.calc_length()>.084]
        if es:bmesh.ops.bevel(b,geom=es,offset=.0017,segments=1,affect='EDGES',clamp_overlap=True)
        b.normal_update();b.to_mesh(o.data);b.free();o.data.update()
def sky():
    # Physical daylight with a thin upper layer of spatially varying cirrus in the world shader.
    nt=bpy.context.scene.world.node_tree;n=nt.nodes;wire=nt.links.new
    bg=n.get('Background')
    sk=bg.inputs[0].links[0].from_socket
    def node(kind,x,y):
        t=n.new('ShaderNode'+kind);t.location=(x,y);return t
    tex=node('TexCoord',-1460,-430).outputs['Normal']
    v=node('VectorMath',-1240,-440);v.operation='MULTIPLY';v.inputs[1].default_value=(2.8,4.1,13.2);wire(tex,v.inputs[0])
    flow=node('TexNoise',-985,-480);wire(v.outputs[0],flow.inputs['Vector'])
    flow.inputs['Scale'].default_value=1.92;flow.inputs['Detail'].default_value=7.9;flow.inputs['Roughness'].default_value=.57;flow.inputs['Distortion'].default_value=.46
    r=node('MapRange',-735,-460);r.inputs[1].default_value=.497;r.inputs[2].default_value=.71;r.inputs[4].default_value=.345
    wire(flow.outputs[0],r.inputs[0]);mix=node('MixRGB',-235,-305);mix.blend_type='ADD'
    mix.inputs[2].default_value=(13.4,11.6,9.7,1)
    wire(r.outputs[0],mix.inputs[0]);wire(sk,mix.inputs[1]);wire(mix.outputs[0],bg.inputs[0])
def build():
    patina();canopy();sky()

