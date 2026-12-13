# SPDX-License-Identifier: GPL-3.0-or-later
"""蓝调时刻。保留白昼世界与光源，傍晚场景共用建筑和植被，单独给灯纱换材质。"""
import bpy
from math import radians
from mathutils import Vector
TITLE='万方安和  上灯'
def mount(base):
    if bpy.data.scenes.get(TITLE):return bpy.data.scenes[TITLE]
    scene=base.copy()
    scene.use_fake_user=True
    scene.name=TITLE
    scene.world=base.world.copy()
    scene.world.name='薄暮  余光'
    n=scene.world.node_tree.nodes
    sky=next(o for o in n if o.type=='TEX_SKY')
    sky.sun_elevation=radians(-2.7);sky.sun_rotation=radians(291)
    if hasattr(sky,'sun_intensity'):sky.sun_intensity=.12
    if hasattr(sky,'aerosol_density'):sky.aerosol_density=1.45
    for o in n:
        if o.type=='MIX_RGB' and o.blend_type=='ADD':o.inputs[2].default_value=(.12,.127,.149,1.)
    bg=n.get('Background')
    bg.inputs[1].default_value=.181
    # A cool diffuse component prevents a black ground under the twilight sky.
    wire=scene.world.node_tree.links.new
    light=bg.inputs[0].links[0].from_socket
    add=n.new('ShaderNodeMixRGB');add.location=(40,-400);add.blend_type='ADD'
    add.inputs[0].default_value=1.;add.inputs[2].default_value=(.071,.134,.262,1)
    wire(light,add.inputs[1]);wire(add.outputs[0],bg.inputs[0])
    scene.camera=next(o for o in base.objects if o.type=='CAMERA' and o.name.startswith('24 '))
    scene.view_settings.exposure=0
    scene.cycles.film_exposure=2**3.55
    scene.render.filepath='//../.work/evening/'
    shell=bpy.data.materials['灯纱  蜜色'].copy()
    shell.name='灯纱  暮色下的暖光'
    nodes=shell.node_tree.nodes
    tree=shell.node_tree
    silk=next(m for m in nodes if m.type=='BSDF_PRINCIPLED')
    silk.inputs['Emission Color'].default_value=(1,.326,.078,1)
    silk.inputs['Emission Strength'].default_value=.73
    silk.inputs['Base Color'].default_value=(.8,.31,.04,1)
    path=nodes.new('ShaderNodeLightPath');path.location=(540,760)
    trans=nodes.new('ShaderNodeBsdfTransparent');trans.location=(720,450)
    trans.inputs[0].default_value=(.94,.794,.586,1)
    cross=nodes.new('ShaderNodeMixShader');cross.location=(950,153)
    tree.links.new(path.outputs['Is Shadow Ray'],cross.inputs[0])
    tree.links.new(silk.outputs[0],cross.inputs[1]);tree.links.new(trans.outputs[0],cross.inputs[2])
    output=next(m for m in nodes if m.type=='OUTPUT_MATERIAL')
    output.location=(1200,154);tree.links.new(cross.outputs[0],output.inputs[0])
    shared=scene.collection.children['04  内外檐装修']
    room=shared.copy();room.name='04  内外檐装修  薄暮'
    scene.collection.children.unlink(shared);scene.collection.children.link(room)
    lights=bpy.data.collections.new('11  纱灯  暮色')
    scene.collection.children.link(lights)
    boat=bpy.data.objects['汎舟  小艇'].copy()
    boat.name='南池  暮舟'
    boat.hide_render=False;boat.hide_viewport=False
    boat.location=(8.96,-28.6,0.)
    lights.objects.link(boat)
    j=0
    for obj in list(room.objects):
        if not obj.name.startswith('檐下  纱灯'):continue
        lamp=obj.copy();lamp.name='薄暮  灯罩'
        room.objects.unlink(obj);lights.objects.link(lamp)
        for slot in lamp.material_slots:
            if slot.material and slot.material.name=='灯纱  蜜色':
                slot.link='OBJECT';slot.material=shell
        point=bpy.data.lights.new('灯火  '+str(j+1),'POINT')
        point.energy=1.78*(5.2,6.18,5.65,6.72,5.49)[j%5]
        point.color=(1.,.445,.164)
        point.shadow_soft_size=.096
        ob=bpy.data.objects.new('灯火',point)
        ob.parent=lamp;ob.location=(0,0,-.539);lights.objects.link(ob)
        j+=1
    assert j==16,j
    for x,y in [(7.53,-18.92),(10.39,-18.92),(4.48,-17.50),(17.92,-17.72),(-.51,-17.92),
                (-17.8,-17.92),(-17.34,-13.44),(-18.12,-4.48),(-13.44,1.19),(-.8,2.94),
                (.8,-2.94),(-13.44,17.87),(17.92,13.44),(17.92,4.48),(17.92,.17),
                (-1.41,7.25),(1.41,7.25),(.97,4.94),(-1.15,-10.95)]:
        ceiling=lamp.copy()
        ceiling.location=(x,y,4.49)
        ceiling.scale=(.87,.87,.87)
        lights.objects.link(ceiling)
        flame=ob.copy();flame.parent=ceiling
        lights.objects.link(flame)
        j+=1
    print('DUSK',j,'lights',sky.sun_elevation,flush=True)
    scene['说明']='薄暮时的光照习作。灯罩按构件网格共享。火焰强度与布灯位置属艺术推演。'
    return scene


def endings(scene):
    if scene.objects.get('水殿  夕照机'):return
    data=bpy.data.cameras.new('水殿  夕照机')
    data.lens=30;data.clip_start=.014;data.clip_end=6500
    data.dof.use_dof=True;data.dof.aperture_fstop=8.;data.dof.aperture_blades=9
    cam=bpy.data.objects.new('水殿  夕照机',data)
    scene.collection.objects.link(cam)
    scene.camera=cam
    scene.frame_end=456;scene.frame_start=361
    scene.render.fps=24
    scene.render.use_motion_blur=True;scene.render.motion_blur_shutter=.9
    scene.timeline_markers.new('06  上灯',frame=361)
    for i in range(96):
        t=i/95
        # Ease in under the willow without crossing the nearby leaves.
        t=.44*t+.56*t*t*(3-2*t)
        cam.location=(19.48+1.98*t,-35.1+.98*t-.76*t*(1-t),1.76+.38*t)
        delta=Vector((6.98-.47*t,-17.92,2.26+.145*t))-cam.location
        cam.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
        data.dof.focus_distance=delta.length
        cam.keyframe_insert('location',frame=361+i)
        cam.keyframe_insert('rotation_euler',frame=361+i)
        data.dof.keyframe_insert('focus_distance',frame=361+i)
    mat=bpy.data.materials['夏水  短波与长涌']
    for node in mat.node_tree.nodes:
        if node.bl_idname=='ShaderNodeVectorMath' and node.operation=='ADD':
            v=node.inputs[1]
            v.default_value=(.00251*455,(.00115 if node.location.y<0 else -.0019)*455,0.)
            v.keyframe_insert('default_value',frame=456)
    scene.frame_set(361)
    scene.render.use_persistent_data=True
    scene.render.filepath='//../.work/frames/'
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'

def cut(day,evening):
    """Editable sequence contains only linked Blender scene strips, no baked media."""
    title='水殿  全片'
    if title in bpy.data.scenes:return bpy.data.scenes[title]
    s=bpy.data.scenes.new(title)
    s.use_fake_user=True;s.frame_start=1;s.frame_end=456;s.render.fps=24
    s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
    s.render.filepath='//../.work/full/'
    s.view_settings.view_transform=day.view_settings.view_transform
    s.view_settings.look=day.view_settings.look
    seq=s.sequence_editor_create()
    strips=seq.strips if hasattr(seq,'strips') else seq.sequences
    for k,label,source in [(1,'01–05　昼',day),(361,'06　暮',evening)]:
        shot=strips.new_scene(label,source,1,k)
        assert shot.left_handle==k and shot.right_handle==source.frame_end+1
    for m in list(day.timeline_markers)+list(evening.timeline_markers):
        s.timeline_markers.new(m.name,frame=m.frame)
    return s

def soundtrack():
    from pathlib import Path
    path=Path(__file__).resolve().parents[1]/'.work'/'mix.wav'
    if not path.exists():
        print('未发现临时混音文件。此轮只生成画面，声音重建见 sound/README.md')
        return
    scene=bpy.data.scenes['水殿  全片']
    strips=scene.sequence_editor.strips
    if any(x.type=='SOUND' for x in strips):return
    strip=strips.new_sound('林蝉与水  环境声',str(path),2,1)
    assert strip.left_handle==1 and strip.right_handle==457
    strip.sound.pack()
    assert strip.sound.packed_file
    strip.sound.name='林蝉与水  19 秒'
    strip.sound.filepath='//../sound/林蝉与水.wav'

def prepare(base,day):
    room=mount(base)
    endings(room)
    cut(day,room)
    soundtrack()
    if bpy.context.window:
        bpy.context.window.scene=room
        room.frame_set(361)
        assert abs(room.camera.location.x-19.48)<.001
        bpy.context.window.scene=base
        base.frame_set(1)
    return room

