# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from mathutils import Vector as V
def light(name,pos,target,w,h,energy,color):
    data=bpy.data.lights.new(name,'AREA');data.shape='RECTANGLE';data.size=w;data.size_y=h
    data.energy=energy;data.color=color
    o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=pos
    o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    return o
def volume(center,size,density):
    if not density:return
    m=bpy.data.materials.new('晨间水汽');m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial')
    air=nt.nodes.new('ShaderNodeVolumeScatter')
    air.inputs['Density'].default_value=density;air.inputs['Anisotropy'].default_value=.36
    air.inputs['Color'].default_value=(.82,.885,1,1);nt.links.new(air.outputs[0],out.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    o=bpy.context.object;o.name='空气散射区';o.dimensions=size;o.data.materials.append(m)
def ground():
    for m in bpy.data.materials:
        if not m.name.startswith(('御路  长条石','御前墁砖')):continue
        nt=m.node_tree;n=nt.nodes;link=nt.links.new;p=n.get('Principled BSDF')
        if not p:continue
        # Capillary moisture shared across the paving. Each stone retains its own mineral grain.
        tex=n.new('ShaderNodeNewGeometry').outputs['Position']
        def noise(sc,d):
            t=n.new('ShaderNodeTexNoise');link(tex,t.inputs['Vector']);t.inputs['Scale'].default_value=sc
            t.inputs['Detail'].default_value=d;t.inputs['Roughness'].default_value=.668;return t.outputs[0]
        f=noise(.46,6);g=noise(162,3.8)
        k=n.new('ShaderNodeMapRange');link(f,k.inputs[0]);k.inputs[1].default_value=.398;k.inputs[2].default_value=.586
        k.inputs[3].default_value=.12;k.inputs[4].default_value=.74
        link(k.outputs[0],p.inputs['Roughness'])
        mx=n.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.93
        link(p.inputs['Base Color'].links[0].from_socket,mx.inputs[1])
        t=n.new('ShaderNodeMapRange');link(f,t.inputs[0]);t.inputs[1].default_value=.345;t.inputs[2].default_value=.65
        t.inputs[3].default_value=.46;t.inputs[4].default_value=1.15;link(t.outputs[0],mx.inputs[2])
        link(mx.outputs[0],p.inputs['Base Color'])
        b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00063;b.inputs['Strength'].default_value=.31
        link(p.inputs['Normal'].links[0].from_socket,b.inputs['Normal']);link(g,b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
        if m.name.startswith('御路'):
            b2=n.new('ShaderNodeBevel');b2.inputs[0].default_value=.006;b2.samples=4
            link(b.outputs[0],b2.inputs['Normal']);link(b2.outputs[0],p.inputs['Normal'])

def spray_light():
    """A low warm streak reflected and refracted across the descending sheets."""
    lamp=light('七叠水法  水帘逆光',(1774.75,522.82,9.52),(1770.9,517.3,4.3),
               5.1,.72,1830.,(1.,.897,.738))
    lamp.visible_camera=False
    lamp.visible_diffuse=False
    lamp.visible_volume_scatter=False
    # Link the glint to the water only. No new shadow or hotspot on the court.
    water=bpy.data.collections.new('大水法  逆光受光面')
    for ob in s.objects:
        if ob.type=='MESH' and ob.name.startswith(('水法  自由射流','水法  破碎及溅落','水线  大水法','大水法  七叠溢流')) and not ob.hide_render:
            water.objects.link(ob)
    assert len(water.objects)>=3, list(water.objects.keys())
    lamp.light_linking.receiver_collection=water
    print('RIM',water.objects.keys(),flush=True)
    return lamp
