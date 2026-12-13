# SPDX-License-Identifier: GPL-3.0-or-later
"""《入苑》. 2.39:1. Native keyed travelling shots at 24 fps, rendered with Cycles."""
from pathlib import Path
import bpy,math,sys,os
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
import device
TITLE='入苑  穿过宫门'
# Duration in seconds, start/end of dolly and aim, horizontal lens, aperture, EV, camera shift
SHOTS=[
 ('宫门',5,(285.3,-605,3.22),(280.1,-596,3.12),(280,-564,5.52),(279,-564,5.96),32,8,.56,0),
 ('门额',4,(276.93,-578.9,4.13),(278.6,-577.6,4.2),(278.91,-568.5,7.28),(279,-568.5,7.4),47,5.6,.78,0),
 ('过御河',5,(281,-534,3.24),(279,-523.2,3.45),(278.3,-509,3.58),(279,-500,5.51),28,8,.55,0),
 ('月台',6,(275,-491.6,3.09),(278.72,-479.6,3.51),(278.8,-452,6.14),(279,-452,6.32),26,8,.56,0),
 ('檐影',4,(295,-463.2,4.15),(291,-462.6,4.55),(288,-458.2,6.68),(283,-458.8,7.38),41,5.6,1.31,0),
 ('升座',6,(279,-459.34,4.36),(279,-456.96,4.37),(279,-450,5.52),(279,-450,5.42),20,7.1,3.19,0)
]
def install(base):
    if TITLE in bpy.data.scenes:return bpy.data.scenes[TITLE]
    s=base.copy();s.name=TITLE;s.use_fake_user=True;s.view_settings.exposure=0
    cam=bpy.data.cameras.new('入苑  变焦摄影机')
    ob=bpy.data.objects.new('入苑  轨道',cam);s.collection.objects.link(ob);s.camera=ob
    cam.clip_start=.032;cam.clip_end=7500;cam.dof.use_dof=True;cam.dof.aperture_blades=9
    s.render.resolution_x=3840;s.render.resolution_y=1608;s.render.resolution_percentage=100;s.render.fps=24
    s.render.use_persistent_data=True;s.render.filepath='//../.work/passage/'
    s.frame_start=1;first=1
    for i,(title,duration,a,b,c,d,lens,aperture,ev,shift) in enumerate(SHOTS):
        s.timeline_markers.new(title,frame=first)
        frames=duration*24
        for j in range(frames):
            if j%4 and j!=frames-1:continue
            u=j/(frames-1);u=.55*u+.45*u*u*(3-2*u)
            ob.location=Vector(a).lerp(Vector(b),u)
            delta=Vector(c).lerp(Vector(d),u)-ob.location
            ob.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
            cam.lens=lens;cam.shift_y=shift;cam.dof.aperture_fstop=aperture;cam.dof.focus_distance=delta.length
            s.cycles.film_exposure=2**ev
            for item,key in [(ob,'location'),(ob,'rotation_euler'),(cam,'lens'),(cam,'shift_y'),(cam.dof,'aperture_fstop'),(cam.dof,'focus_distance'),(s.cycles,'film_exposure')]:
                item.keyframe_insert(key,frame=first+j)
        first+=frames
    s.frame_end=first-1;s.frame_set(1)
    return s
def render():
    s=install(bpy.context.scene);bpy.context.window.scene=s
    device.choose(s)
    # The passage is framed north. Omit out-of-view objects in the render process only.
    import membership
    owner=membership.index()
    for o in s.objects:
        if o.type!='MESH':continue
        label=owner[o][:2]
        if label in ('14','22') and (abs(o.location.x-279)>195 or o.location.y> -165 or o.location.y< -632):o.hide_render=True
        if label not in ['00','08','12','13','14','16','22','23','24','29']:o.hide_render=True
    s.render.resolution_x=w=int(os.getenv('WIDTH',1920));s.render.resolution_y=2*round(w*67/320)
    s.cycles.samples=int(os.getenv('SPP',16));s.cycles.use_animated_seed=False
    s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12
    out=ROOT/os.getenv('FRAMES','.work/passage');out.mkdir(exist_ok=True,parents=True)
    s.render.filepath=str(out)+'/'
    if os.getenv('TEST'):
        for frame in map(int,os.environ['TEST'].split(',')):
            s.frame_set(frame)
            s.render.filepath=str(out/('%04d.png'%frame))
            bpy.ops.render.render(write_still=True,scene=s.name)
    else:
        s.frame_start=int(os.getenv('FIRST',1));s.frame_end=int(os.getenv('LAST',s.frame_end));s.render.use_overwrite=False
        bpy.ops.render.render(animation=True,scene=s.name)
if __name__=='__main__':render()
