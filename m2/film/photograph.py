# SPDX-License-Identifier: GPL-3.0-or-later
"""Per-shot in-process Cycles renderer. Run in a fresh .blend per shot."""
import bpy,sys,math,time,os,json
from pathlib import Path
from mathutils import Vector as V
F=Path(__file__).resolve().parent
sys.path[:0]=[str(F),str(F.parent/'dev'),str(Path.cwd()/'source'),str(Path.cwd())]
import membership,device,stage,optics
e=os.environ;shot=int(e['TAKE']);mode=e.get('MODE','film')
s=bpy.data.scenes['万方安和  三园'];bpy.context.window.scene=s;stage.s=s
for sc in list(bpy.data.scenes):
    if sc!=s:bpy.data.scenes.remove(sc)
s.timeline_markers.clear()
s.frame_set(98)
s.animation_data_clear()
sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
s.world.node_tree.animation_data_clear()
owner=membership.index();discard=optics.make_culler(shot)
bpy.context.view_layer.update()
bpy.data.batch_remove(ids=[o for o in s.objects if discard(o,owner[o])])
bpy.data.batch_remove(ids=[m for m in bpy.data.meshes if not m.users])
bpy.context.view_layer.update()
r=s.render;r.engine='CYCLES';c=s.cycles
device.choose(s)
if c.device != 'GPU' and e.get('YMY_ALLOW_CPU')!='1':
    raise RuntimeError('No Metal device. Set YMY_ALLOW_CPU=1 to enable CPU rendering.')
r.use_persistent_data=False;r.use_sequencer=False;r.use_compositing=False
r.use_border=False;r.use_motion_blur=False;r.fps=24;r.fps_base=1.;r.film_transparent=False
r.resolution_percentage=100;r.resolution_x={'proof':768,'print':3840}.get(mode,1920);r.resolution_y=r.resolution_x*9//16
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16' if mode!='proof' else '8'
r.image_settings.compression=10
c.film_exposure=1.;c.seed=837;c.use_animated_seed=False
c.samples=int(e.get('SPP') or (5 if mode=='proof' else 92 if mode=='print' else {1:16,3:8,5:10,8:9,10:8,15:7,16:9,17:8,18:8,19:8,20:8,21:8,22:8}.get(shot,6)))
c.use_adaptive_sampling=True;c.adaptive_threshold=.014 if mode=='print' else .092
c.adaptive_min_samples=3 if mode=='proof' else 3 if mode=='film' else 12
c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST' if mode=='film' and shot not in (1,5) else 'ACCURATE'
if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=c.device=='GPU' and mode=='film' and shot in (8,16,17,18,19,20,21,22)
if hasattr(c,'use_auto_tile'):c.use_auto_tile=mode=='print';c.tile_size=1024
c.max_bounces=8 if mode=='print' else 5;c.glossy_bounces=3 if mode=='print' else 2
c.diffuse_bounces=3 if shot in (8,10,11) or mode=='print' else 2
c.transmission_bounces=6 if mode=='print' else 4;c.volume_bounces=1
c.sample_clamp_indirect=5.5;c.blur_glossy=.55;c.caustics_reflective=False;c.caustics_refractive=False
cam=bpy.data.cameras.new('三园电影机');cam.sensor_width=36;cam.clip_start=.018;cam.clip_end=6500
cam.dof.use_dof=True;cam.dof.aperture_blades=9
o=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(o);s.camera=o
flow=None
if shot==1:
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
        if shot==16:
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
if shot==22:
    boat=bpy.data.objects['汎舟  小艇'];boat.animation_data_clear();boat.hide_render=False;boat.rotation_euler=(0,0,0)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
count=optics.FRAMES[shot-1]
path=F/mode/f'{shot:02d}';path.mkdir(parents=True,exist_ok=True)
frames=range(count) if mode=='film' else [count//2]
if e.get('INDICES'):frames=[int(v) for v in e['INDICES'].split(',')]
print('DIRECT',shot,mode,len(s.objects),count,c.samples,flush=True)
lit=False
for i in frames:
    if sys.platform=='darwin' and i%4==0:
        import subprocess
        pressure=subprocess.check_output(["sysctl","-n","kern.memorystatus_vm_pressure_level"]).strip()
        if pressure!=b"1":
            print("MEMORY",pressure,flush=True)
            time.sleep(9)
            if subprocess.check_output(["sysctl","-n","kern.memorystatus_vm_pressure_level"]).strip()!=b"1":
                raise RuntimeError("MEMORY_REOPEN")
    file=path/f'{i:04d}.png'
    if file.exists() and not e.get('FORCE'):continue
    # Avoid reusing Metal session state across long sequences on unified memory.
    # Paving and the backlit translucent stones proved sensitive to old state.
    r.use_persistent_data=mode=='film' and shot not in (2,3,4,5,6,7,10,11,18) and i%8!=7
    start=time.monotonic()
    t=i/(count-1) if mode=='film' or e.get('INDICES') else .5
    pose=optics.sample(shot,t)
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
