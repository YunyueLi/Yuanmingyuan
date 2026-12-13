# SPDX-License-Identifier: GPL-3.0-or-later
"""《水殿》原生摄影轨。与静帧共用建筑、植被、天气及水波，不需要外部图片。"""
from pathlib import Path
import bpy,os,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import device
from mathutils import Vector
from bpy_extras.anim_utils import animdata_get_channelbag_for_assigned_slot

# 24 fps. 每组的两端依次给出机位、瞄准点、焦距、光圈与相对曝光。
DAY='水殿  剪辑'
TRACK='水殿摄影轨'
VERSION=2
ORIGINAL=[
 ('01  林梢',72,(-45,-83,20),(-36,-78,13),(-.6,-6,2.8),(-.3,-8,3.1),45,11,.49),
 ('02  近岸',72,(23.6,-33,2.4),(21.2,-33.5,2.16),(6,-17.92,2.46),(6.94,-18.12,2.54),30,11,.43),
 ('03  回纹',72,(-2.22,-20.935,2.596),(.28,-20.95,2.611),(7.3,-21.158,2.38),(8.45,-21.08,2.416),32,9,.81),
 ('04  明间',72,(8.495,-21.26,2.415),(9.232,-20.807,2.35),(8.91,-17.6,2.397),(8.986,-17.607,2.317),24,8,1.79),
 ('05  莲房',72,(5.224,-26.234,1.19),(5.434,-26.172,1.295),(5.137,-25.52,.694),(5.142,-25.517,.70),70,11,.37),
]
STABLE=ORIGINAL.copy()
# 近岸从柳梢退出的区间开始，避免镜头擦过叶尖。保持三秒镜长。
STABLE[1]=('02  近岸',72,(22.64,-33.20,2.304),(21.2,-33.5,2.16),
           (6.376,-18.,2.492),(6.94,-18.12,2.54),30,11,.43)
# 在同一檐廊缓移 0.64 米，略离槅扇。瞄准点同速前移，让窗棂的近景运动只来自视差。
STABLE[2]=('03  回纹',72,(-1.34,-21.035,2.60),(-.70,-21.035,2.60),
           (7.65,-21.10,2.395),(8.29,-21.10,2.395),32,9,.81)

def _active_takes():
    # 旧工程可在不重挂、不另存的情况下由 check.py 检查原摄影轨。
    scene=bpy.data.scenes.get(DAY)
    if scene is not None and scene.objects.get('水殿  电影机') and scene.get(TRACK,1)<VERSION:
        return ORIGINAL
    return STABLE

TAKES=_active_takes()

def _curves(owner,paths):
    anim=owner.animation_data
    if anim is None or anim.action is None:return ()
    bag=animdata_get_channelbag_for_assigned_slot(anim)
    return [c for c in bag.fcurves if c.data_path in paths] if bag else ()

def install(scene):
    global TAKES
    cam=scene.objects.get('水殿  电影机')
    if cam:
        camdata=cam.data
    else:
        camdata=bpy.data.cameras.new('水殿  电影机')
        cam=bpy.data.objects.new('水殿  电影机',camdata)
        bpy.data.collections['09  取景'].objects.link(cam)
    camdata.dof.use_dof=True;camdata.dof.aperture_blades=9
    camdata.clip_start=.01;camdata.clip_end=6500
    # 只清理本片的机位、镜头和曝光通道，保留其他动画、剪辑条、声音和自定义标记。
    owners=[(cam,{'location','rotation_euler'}),(camdata,{'lens','dof.aperture_fstop','dof.focus_distance'}),
            (scene,{'cycles.film_exposure'})]
    for owner,paths in owners:
        ad=owner.animation_data
        if ad and ad.action and ad.action.users>1 and _curves(owner,paths):
            ad.action=ad.action.copy()
        for fc in _curves(owner,paths):fc.keyframe_points.clear()
    scene.render.fps=24;scene.render.fps_base=1.;scene.frame_start=1
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=.5
    scene.cycles.use_animated_seed=False
    frame=1
    ends=set()
    for title,duration,eye1,eye2,target1,target2,lens,fstop,ev in STABLE:
        marker=scene.timeline_markers.get(title) or scene.timeline_markers.new(title,frame=frame)
        marker.frame=frame
        ends.add(frame+duration-1)
        prev=None
        for k in range(duration):
            t=k/(duration-1);t=.68*t+.32*t*t*(3-2*t)
            cam.location=Vector(eye1).lerp(Vector(eye2),t)
            target=Vector(target1).lerp(Vector(target2),t)
            delta=target-cam.location
            rotation=delta.to_track_quat('-Z','Y')
            prev=rotation.to_euler('XYZ',prev) if prev else rotation.to_euler('XYZ')
            cam.rotation_euler=prev
            camdata.lens=lens
            camdata.dof.aperture_fstop=fstop
            camdata.dof.focus_distance=delta.length
            if title.startswith('05'):
                f=min(1,max(0,(t-.39)*2.9))
                pt=Vector((5.06,-25.52,.709)).lerp(Vector((5.246,-25.484,.681)),f*f*(3-2*f))
                camdata.dof.focus_distance=(pt-cam.location).dot(delta.normalized())
            scene.cycles.film_exposure=2**ev
            # 切点置于两帧的中间。前镜末帧及后镜首帧各有半帧静止余量，
            # 使 180° 快门的开闭时刻都采到本镜，防止穿越数十米的混合影像。
            for at in ((frame-.5,frame) if frame>1 and k==0 else (frame+k,)):
                for owner,paths in owners:
                    for key in sorted(paths):owner.keyframe_insert(data_path=key,frame=at)
        frame+=duration
    for owner,paths in owners:
        for fc in _curves(owner,paths):
            for key in fc.keyframe_points:
                key.interpolation='CONSTANT' if key.co.x in ends else 'LINEAR'
            fc.update()
    TAKES=STABLE
    scene[TRACK]=VERSION
    scene.frame_end=frame-1;scene.frame_set(1);scene.camera=cam
    return cam

def rehang():
    """重挂内存中的《水殿》昼景摄影轨。不保存工程、不渲染、不触碰其他场景。"""
    scene=bpy.data.scenes[DAY]
    if not scene.objects.get('水殿  电影机'):
        raise RuntimeError('未找到《水殿》原生摄影机，请先检查选中的工程。')
    current,sub=scene.frame_current,scene.frame_subframe
    install(scene)
    scene.frame_set(current,subframe=sub)
    return scene
def mount():
    base=bpy.context.scene
    if '水殿  剪辑' in bpy.data.scenes:return bpy.data.scenes['水殿  剪辑']
    base.name='万方安和  三园'
    base.camera=next(c for c in base.objects if c.type=='CAMERA' and c.name.startswith('27 '))
    base.view_settings.exposure=base.camera.get('exposure',.47)
    film=base.copy();film.name='水殿  剪辑';film.view_settings.exposure=0
    film.use_fake_user=True
    install(film);film.render.resolution_x=3840;film.render.resolution_y=2160
    film.render.resolution_percentage=100;film.cycles.samples=32
    film.render.use_persistent_data=True;film.render.filepath='//../.work/frames/'
    film.render.image_settings.file_format='PNG';film.render.image_settings.color_mode='RGB'
    if bpy.context.window:
        bpy.context.window.scene=film
        film.frame_set(1)
        assert abs(film.camera.location.x-TAKES[0][2][0])<1e-4
        bpy.context.window.scene=base
    return film
def render(film):
    os.chdir(Path(__file__).resolve().parents[1])
    if bpy.context.window:bpy.context.window.scene=film
    w=int(os.environ.get('WIDTH','1280'))
    film.render.resolution_x=w;film.render.resolution_y=round(w*9/16)
    film.cycles.samples=int(os.environ.get('SAMPLES','8'))
    film.cycles.max_bounces=5;film.cycles.diffuse_bounces=3
    film.cycles.use_animated_seed=False
    film.render.image_settings.compression=16
    out=Path(os.environ.get('FRAMES','.work/frames')).resolve()
    out.mkdir(parents=True,exist_ok=True)
    film.render.filepath=str(out)+'/'
    film.render.use_overwrite=False
    sel=os.environ.get('CHECK','')
    if sel:
        for f in map(int,sel.split(',')):
            film.frame_set(f)
            print('PROOF',f,'EV',getattr(film.cycles,'film_exposure',-1),flush=True)
            film.render.filepath=str(out/('%04d.png'%f))
            bpy.ops.render.render(write_still=True,scene=film.name)
    else:
        film.frame_start=int(os.environ.get('FIRST',film.frame_start));film.frame_end=int(os.environ.get('LAST',film.frame_end))
        bpy.ops.render.render(animation=True,scene=film.name)
if __name__=='__main__':
    title='万方安和  上灯' if os.getenv('REEL')=='evening' else '水殿  剪辑'
    film_scene=bpy.data.scenes[title]
    device.choose(film_scene)
    render(film_scene)
