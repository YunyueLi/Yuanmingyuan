"""Per-shot in-process Cycles renderer. Run in a fresh .blend per shot."""
import bpy,sys,math,time,os,json
from pathlib import Path
from mathutils import Vector as V
F=Path(__file__).resolve().parent
sys.path[:0]=[str(F),str(F.parent/'dev'),str(Path.cwd()/'source'),str(Path.cwd())]
import membership,device,stage,optics
e=os.environ;shot=int(e['TAKE']);mode=e.get('MODE','film')
edition=mode=='edition'
still=edition and e.get('STILL')=='1'
if edition:
    sys.path.insert(0,str(F.parent/'denoise_test/src'))
    import optics15,chime_test
    edit=shot
    shot=optics15.clip(edit).rig
    optics=optics15.bind(edit)
s=bpy.data.scenes['万方安和  三园'];bpy.context.window.scene=s;stage.s=s
for sc in list(bpy.data.scenes):
    if sc!=s:bpy.data.scenes.remove(sc)
s.timeline_markers.clear()
s.frame_set(98)
s.animation_data_clear()
sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
s.world.node_tree.animation_data_clear()
if shot==1 and mode=="test":
    sys.path.insert(0,str(F.parent/'denoise_test/src'))
    import chime_test
    optics.sample=lambda j,t:chime_test.pose(t)
    optics.sun=lambda j:chime_test.SUN
owner=membership.index();discard=optics.make_culler(shot)
bpy.context.view_layer.update()
bpy.data.batch_remove(ids=[o for o in s.objects if discard(o,owner[o])])
bpy.data.batch_remove(ids=[m for m in bpy.data.meshes if not m.users])
bpy.context.view_layer.update()
r=s.render;r.engine='CYCLES';c=s.cycles
device.choose(s)
if edition:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.metalrt='ON'
    prefs.kernel_optimization_level='FULL'
    print('TRACE',prefs.metalrt,prefs.kernel_optimization_level,[(q.name,q.type,q.use) for q in prefs.devices],flush=True)
    # The film only needs the active view layer, no extra view or VSE output.
    if len(s.view_layers)>1:
        for layer in list(s.view_layers)[1:]:s.view_layers.remove(layer)
    s.render.use_single_layer=True
    bpy.context.preferences.edit.use_global_undo=False


assert c.device=='GPU','Metal GPU unavailable'
r.use_persistent_data=False;r.use_sequencer=False;r.use_compositing=False
r.use_border=False;r.use_motion_blur=False;r.fps=24;r.fps_base=1.;r.film_transparent=False
r.resolution_percentage=100;r.resolution_x={'proof':768,'print':3840}.get(mode,1920);r.resolution_y=r.resolution_x*9//16
if still:r.resolution_x,r.resolution_y=3840,2160
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16' if mode!='proof' else '8'
r.image_settings.compression=10
c.film_exposure=1.;c.seed=837;c.use_animated_seed=False
test=F.parent/'denoise_test'
sys.path.insert(0,str(test/'src'))
import quality,orchard
quality.tune(s,shot,mode)
if edition:quality.edition(s,edit,e.get('CPU_OIDN')=='1')
if hasattr(c,'use_auto_tile'):c.use_auto_tile=mode=='print';c.tile_size=1024
c.max_bounces=8 if mode=='print' else 5;c.glossy_bounces=3 if mode=='print' else 2
c.diffuse_bounces=3 if shot in (8,10,11) or mode=='print' else 2
c.transmission_bounces=6 if mode=='print' else 4;c.volume_bounces=1
c.blur_glossy=.55;c.caustics_reflective=False;c.caustics_refractive=False
if still:
    c.samples=128
    c.adaptive_threshold=.012
    c.adaptive_min_samples=32
    c.use_auto_tile=True;c.tile_size=768
    c.max_bounces=8;c.glossy_bounces=3;c.diffuse_bounces=3;c.transmission_bounces=6
    print('PRINT',edit,c.samples,r.resolution_x,r.resolution_y,c.tile_size,flush=True)
cam=bpy.data.cameras.new('三园电影机');cam.sensor_width=36;cam.clip_start=.018;cam.clip_end=6500
cam.dof.use_dof=True;cam.dof.aperture_blades=9
o=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(o);s.camera=o
flow=None
if mode=='bank':
    orchard.add(s,['bank'])
elif shot==5:
    orchard.add(s,['gate'])
elif shot==8:
    orchard.add(s,['hall'])
if edition and shot in (2,7,19,20):
    orchard.add(s,[{2:'bank',7:'hall',19:'cascade',20:'lake'}[shot]])
if shot==1 and (mode=='test' or edition):
    chime_test.setup(s)
elif shot==1:
    base=V(optics.BELL)
    stage.light("檐下回光",base+V((-.44,.18,.15)),base+V((0,0,.12)),.15,.51,2.8,(1.,.842,.659))
if shot==2:
    stage.light("晓光水影",(11,-27,3.56),(9,-19,3.2),12,3,740,(.84,.876,1.))
if shot==15:
    stage.light('水房窗光',(1715.28,512.41,5.45),(1714.11,511.2,4.84),.63,.92,1.9,(.97,.79,.62))
if shot in (5,6,7):
    import entrance
    stage.ground();entrance.detail();entrance.court(s)
    stage.light('白石庭反射',(275,-581,4.7),(280,-568,6),16,6,1240,(1,.79,.59))
    stage.volume((279,-537,15),(175,157,45),.00156)
if shot in (8,9):
    stage.light('朱窗漏光',(279.35,-457.6,5.9),(279.35,-450.17,6.63),3.8,3.8,70,(1,.806,.594))
    stage.volume((279,-450.4,6),(46,26,15),.0092 if shot==8 else .0035)
if shot in (16,17,18,19):
    if shot in (16,17,18):
        import horse_sculpt
        head,body=horse_sculpt.enhance();bpy.context.view_layer.update()
        if shot==16 or (edition and shot==17):
            M=head.matrix_world
            stage.light('侧庭天光',M@V((.27,1.7,2.56)),M@V((0,0,1.24)),.47,1.58,131,(1,.823,.62))
            stage.light('水面反射',M@V((1.86,-.48,1.71)),M@V((0,0,1.2)),1.2,.8,22,(.73,.845,1))
    for obj in s.objects:
        if obj.name.startswith('水线  正午齐喷'):obj.hide_render=True
    from plumes import Flow
    flow=Flow(shot)
    stage.volume((1649 if shot!=19 else 1771,510,8),(60,65,24),.003 if shot==16 else .0014)
if shot in (2,4,12,13,14,20,21,22):
    eye=V(optics.sample(shot,.5)['eye'])
    stage.volume((eye.x,eye.y,9),(223,241,40),.00176 if shot in (2,4) else .00094)
if shot==19:stage.spray_light()
if shot in (7,18):
    import courts
    courts.apply(s,shot)
if shot in (7,9):
    import beam_detail
    beam_detail.apply(s)
if shot==22:
    boat=bpy.data.objects['汎舟  小艇'];boat.animation_data_clear();boat.hide_render=False;boat.rotation_euler=(0,0,0)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
count=optics.FRAMES[shot-1]
path=(test/'frames'/('bank' if mode=='bank' else f'{shot:02d}')) if mode in ('bank','test') else F/'hq'/mode/f'{shot:02d}';path.mkdir(parents=True,exist_ok=True)
if edition:
    path=F.parent/'edition'/'plates'/f'{edit:02}' if still else F.parent/'edition'/({'1':'trial','2':'metal'}.get(e.get('TRIAL'),'frames'))/f'{edit:02}'
    path.mkdir(parents=True,exist_ok=True)
frames=range(count) if (mode=='film' or edition) and not still else [count//2]
if mode=='test':
    assert shot in (1,5,8)
    frames=range(48) if shot==1 else range(24,72)
if e.get('INDICES'):frames=[int(v) for v in e['INDICES'].split(',')]
print('DIRECT',shot,mode,len(s.objects),count,c.samples,flush=True)
lit=False
for i in frames:
    file=path/f'{i:04d}.png'
    if file.exists() and not e.get('FORCE'):continue
    if mode=='test' or edition or i%4==0:
        import subprocess
        pressure=subprocess.check_output(["sysctl","-n","kern.memorystatus_vm_pressure_level"]).strip()
        if pressure!=b"1":
            print("MEMORY",pressure,flush=True)
            for attempt in range(9):
                time.sleep(1)
                if subprocess.check_output(['sysctl','-n','kern.memorystatus_vm_pressure_level']).strip()==b'1':break
            if subprocess.check_output(["sysctl","-n","kern.memorystatus_vm_pressure_level"]).strip()!=b"1":
                raise RuntimeError("MEMORY_REOPEN")
    # Avoid reusing Metal session state across long sequences on unified memory.
    # Paving and the backlit translucent stones proved sensitive to old state.
    r.use_persistent_data=mode=='film' and shot not in (2,3,4,5,6,7,9,10,11,18,19) and i%8!=7
    if edition:
        r.use_persistent_data=not still and shot not in (2,4,5,7,10,17,19) and e.get('PERSIST','1')=='1'
        print('FRAME15',edit,shot,i,'persistent',r.use_persistent_data,flush=True)
    start=time.monotonic()
    t=i/(count-1) if mode in ('test','film','edition') or e.get('INDICES') else .5
    if mode=='test' and shot==1:t=i/47
    if still:t=.5
    pose=optics.sample(shot,t)
    if mode=='bank':pose.update(eye=(12.2,-45.6,2.25),aim=(20.9,-20.4,4.51),focus=(25.6,-26.4,4.7),ev=.46,el=15.,az=246.,lens=27.,stop=7.1)
    s.frame_set(98+i);s.camera=o
    s.view_settings.exposure=pose['ev'];c.film_exposure=1.
    if not lit:
        lit=True
        sky.sun_elevation=math.radians(pose['el']);sky.sun_rotation=math.radians(pose['az'])
        sun,disc=optics.sun(shot);sky.sun_intensity=sun;sky.sun_size=math.radians(disc)
    if flow:flow.update(i/24+.074)
    if shot==22:boat.location=optics.boat(t)
    eye,aim,focus=(V(pose[x]) for x in ('eye','aim','focus'))
    o.location=eye;o.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler()
    cam.lens=pose['lens'];cam.dof.focus_distance=(focus-eye).dot((aim-eye).normalized());cam.dof.aperture_fstop=pose['stop']
    r.filepath=str(file.with_suffix('.part.png'));bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True,scene=s.name)
    Path(r.filepath).replace(file)
    print('DONE',shot,i,round(time.monotonic()-start,3),flush=True)
