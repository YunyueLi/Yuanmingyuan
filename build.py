"""Generate one editable, local, metre-scale Blender study at a time."""
import argparse
from pathlib import Path
import sys
import math
import bpy
from mathutils import Vector
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'source'),str(ROOT)]
OPTIONS=('bronze','wanfang','hall','bell','lotus','traveller','pump','boat')
args=argparse.ArgumentParser()
args.add_argument('sample',choices=OPTIONS,nargs='?',default='bronze')
args.add_argument('--check',action='store_true',help='Construct and validate without saving')
args.add_argument('--render',action='store_true',help='Also render a landscape PNG')
opt=args.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError('Use Blender in background mode with --factory-startup, without a loaded file.')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def camera(name,p,q,lens=46):
    data=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.location=p
    ob.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    data.lens=lens
    data.clip_start=.01
    data.clip_end=500.
    scene.camera=ob
    return ob

def stage(center,radius,z=None):
    """Portable lighting rig. The plain floor is a display plinth."""
    x,y,h=center
    world=bpy.data.worlds.new('天光')
    world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.34,.41,.53,1.)
    world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.64
    scene.world=world
    for name,dx,dy,dz,watts,color in (
        ('西窗',-.73,-1.15,1.5,66,(1,.82,.64)),('天井',1.15,.85,1,53,(.70,.82,1.))):
        data=bpy.data.lights.new(name,'AREA')
        data.color=color
        data.energy=watts*radius**2
        data.shape='DISK'
        data.size=radius*.94
        ob=bpy.data.objects.new(name,data)
        scene.collection.objects.link(ob)
        ob.location=(x+radius*dx,y+radius*dy,h+radius*dz)
        ob.rotation_euler=(Vector(center)-ob.location).to_track_quat('-Z','Y').to_euler()
    if z is not None:
        from craft import Mesh,material
        m=Mesh()
        m.box(material('陈列基座','47463F',.55,0,5,.001,.05),x,y,z-.12,radius*7,radius*7,.24)
        m.finish('展台','素台')

def make():
    global scene
    if opt.sample=='bronze':
        import xiyang as f
        f.wildlife()
        # Eighteen centre lines follow the same nozzles as the sculptures.
        m=f.Mesh()
        for a,b,rise,radius in f.jets()[12:30]:
            a=Vector(a)-Vector((*f.FONT,0))
            b=Vector(b)-Vector((*f.FONT,0))
            points=[a.lerp(b,u)+Vector((0,0,4*rise*u*(1-u))) for u in f.repeat(0.,1.,46)]
            f.tube(m,f.jet,points,radius*.62,9)
        f.place(m.finish('出水路径','十犬与八道角泉'),*f.FONT,0)
        assert len([o for o in scene.objects if o.data==bpy.data.objects['水猎  铜犬'].data])==10
        stage((1771,517,3.4),8,1.92)
        camera('水池全景',(1779,497,10),(1771,517,4.32),43)
        camera('铜鹿',(1774.1,513.7,3.89),(1771,517,3.27),31)
    elif opt.sample=='wanfang':
        import podium,roof,joinery,chamber,partitions,footings
        for module in (podium,roof,joinery,footings,chamber,partitions):
            module.build()
        stage((0,0,3),34)
        camera('南明间',(8.55,-21.6,2.48),(8.98,-17.65,2.42),23)
        camera('水殿俯视',(-42,-58,40),(0,0,2),42)
    elif opt.sample=='hall':
        import zhengda
        zhengda.build()
        stage((279,-452,7),31,1.47)
        camera('御座',(279,-457.6,4.39),(279,-450,5.19),20)
        camera('正殿',(273,-496,4.4),(279,-452,7.5),27)
    elif opt.sample=='bell':
        import chime
        col=bpy.data.collections.new(chime.COL)
        scene.collection.children.link(col)
        materials=chime.palette()
        for part in chime.parts():chime.attach(part,col,materials)
        assert len(col.objects)==7
        stage(chime.MOUTH,1.15)
        scene.camera=chime.cameras([scene])[0]
    elif opt.sample=='lotus':
        import jadeleaf
        col=jadeleaf.build()
        stage(jadeleaf.BLOOM,1.1)
        scene.camera=next(o for o in col.objects if o.type=='CAMERA' and '荷汀并影' in o.name)
    elif opt.sample=='pump':
        import hydraulic
        hydraulic.build()
        stage((1714,512,4.9),6)
        camera('轮轴',(1715.92,512.67,5.27),(1713.98,511.24,4.72),44)
        assert any(o.animation_data for o in scene.objects)
    elif opt.sample=='boat':
        import skiff
        skiff.build()
        bpy.context.view_layer.update()
        points=[o.matrix_world@Vector(v) for o in scene.objects if o.type=='MESH' for v in o.bound_box]
        a=Vector([min(p[j] for p in points) for j in range(3)])
        b=Vector([max(p[j] for p in points) for j in range(3)])
        c=(a+b)/2
        length=(b-a).length
        stage(c,length)
        camera('小舟',c+Vector((1.31,-.63,.73))*length,c,42)
    elif opt.sample=='traveller':
        import traveller
        old=scene
        scene=traveller.build()
        bpy.context.window.scene=scene
        bpy.data.scenes.remove(old)
        assert any(o.type=='ARMATURE' for o in scene.objects)
    scene.unit_settings.system='METRIC'
    scene.render.engine='CYCLES'
    scene.cycles.samples=16
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1920
    scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene.render.fps=24
    scene.render.image_settings.file_format='PNG'
    scene.render.use_stamp=False
    scene.render.filepath='//'+opt.sample+'.png'
    bpy.context.view_layer.update()
    assert scene.camera and any(o.type=='MESH' for o in scene.objects)
    assert not [i for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
    assert all(math.isfinite(x) for o in scene.objects for x in o.location)
    print('CHECK',opt.sample,'objects',len(scene.objects),'meshes',len(bpy.data.meshes),'camera',scene.camera.name,flush=True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.overlay.show_overlays=False
                view.region_3d.view_perspective='CAMERA'
    if not opt.check:
        folder=ROOT/'out'
        folder.mkdir(exist_ok=True)
        target=folder/(opt.sample+'.blend')
        if target.exists() or (opt.render and target.with_suffix('.png').exists()):
            raise FileExistsError('Move the earlier output first: '+str(target))
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
        if opt.render:bpy.ops.render.render(write_still=True)
make()
