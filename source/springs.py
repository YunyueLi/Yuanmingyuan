# SPDX-License-Identifier: GPL-3.0-or-later
"""《听泉》机位与声场，同源于网页的逐帧摄影表。"""
import bpy,json
from pathlib import Path
from mathutils import Vector
from trajectory import guard
ROOT=Path(__file__).resolve().parents[1]

def install(base):
    s=base.copy();s.name='听泉  蓄水楼'
    s.use_fake_user=True;s.timeline_markers.clear();s.animation_data_clear();s.view_settings.exposure=0
    cam=bpy.data.cameras.new('听泉  变焦组');ob=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(ob);s.camera=ob
    cam.dof.use_dof=True;cam.dof.aperture_blades=9;cam.clip_end=14000
    cut=bpy.data.scenes.new('听泉  剪辑');cut.use_fake_user=True
    cut.view_settings.view_transform=base.view_settings.view_transform;cut.view_settings.look=base.view_settings.look
    for sc in [s,cut]:
        sc.frame_start=1;sc.render.fps=24;sc.render.resolution_x=3840;sc.render.resolution_y=1608
        sc.render.resolution_percentage=100;sc.render.filepath='//../.work/springs-frames/'
    frame=1;prev=None
    for title,seconds,a,b,lens,night,ev,mode,zone,stop,near,exposure in json.loads((ROOT/'source/springs.json').read_text()):
        for sc in (s,cut):sc.timeline_markers.new(title,frame=frame)
        n=round(24*seconds)
        cam.lens=lens;cam.dof.aperture_fstop=stop;cam.clip_start=.032
        s.cycles.film_exposure=2**exposure
        for j in range(n):
            t=j/(n-1);t=.51*t+.49*t*t*(3-2*t)
            ob.location=Vector(a[:3]).lerp(Vector(b[:3]),t)
            direction=Vector(a[3:]).lerp(Vector(b[3:]),t)-ob.location
            rot=direction.to_track_quat('-Z','Y').to_euler()
            if j:rot.make_compatible(prev)
            ob.rotation_euler=rot;prev=rot
            cam.dof.focus_distance=direction.length
            for item,key in [(ob,'location'),(ob,'rotation_euler'),(cam,'lens'),(cam.dof,'focus_distance'),(cam.dof,'aperture_fstop'),(s.cycles,'film_exposure')]:item.keyframe_insert(key,frame=frame)
            frame+=1
    s.frame_end=cut.frame_end=frame-1
    guard(s);s.render.motion_blur_shutter=.69
    before=bpy.context.window.scene;bpy.context.window.scene=s;s.frame_set(1)
    queue=cut.sequence_editor_create().strips
    strip=queue.new_scene(s.name,s,1,1);assert strip.right_handle==frame
    bpy.context.window.scene=before
    wav=ROOT/'.work/springs/mix.wav'
    if wav.exists():
        music=queue.new_sound('听泉  木齿与水声',str(wav),2,1);music.sound.pack()
        assert music.sound.packed_file and music.right_handle==frame
        music.sound.filepath='//../sound/听泉.wav'
    cut['说明']='与网页同轨。机汲运动来自帧号，喷泉瞬态、雾色与水面采用独立着色。'
