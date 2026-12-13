# SPDX-License-Identifier: GPL-3.0-or-later
"""Native Blender camera reconstruction of every shot in the WebGL film.
The lighting and water in that film come from the web renderer. Camera transforms,
focal lengths, durations and focal targets are shared. The Cycles track is editable.
"""
import json,bpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
TITLE='入苑  三园游线'
def install(base,night):
    if TITLE in bpy.data.scenes:return
    takes=json.loads((ROOT/'source/itinerary.json').read_text())
    cut=bpy.data.scenes.new(TITLE);cut.use_fake_user=True
    cut.view_settings.view_transform=base.view_settings.view_transform;cut.view_settings.look=base.view_settings.look
    queue=cut.sequence_editor_create().strips
    def config(s):
        s.render.fps=24;s.render.resolution_x=3840;s.render.resolution_y=1608;s.render.resolution_percentage=100
        s.render.filepath='//../.work/itinerary-frames/'
    config(cut);cut.frame_start=1
    day=base.copy();day.name='入苑  三园日景'
    dusk=night.copy();dusk.name='入苑  南池入夜'
    for s in [day,dusk]:
        config(s);s.use_fake_user=True;s.timeline_markers.clear();s.animation_data_clear();s.view_settings.exposure=0
        cam=bpy.data.cameras.new(s.name+'  镜头');ob=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(ob);s.camera=ob
        cam.dof.use_dof=True;cam.dof.aperture_blades=9;cam.clip_start=.02;cam.clip_end=14000
    frame=1
    for i,(name,duration,a,b,lens,eve,ev) in enumerate(takes):
        s=dusk if eve else day;ob=s.camera;cam=ob.data
        n=round(24*duration)
        if eve:dusk.frame_start=frame
        s.timeline_markers.new(name,frame=frame)
        cut.timeline_markers.new(name,frame=frame)
        cam.lens=lens
        for k in range(n):
            # Key every exposed frame to avoid interpolation across a cut.
            f=frame+k;t=k/(n-1);t=t*.51+.49*t*t*(3-2*t)
            ob.location=Vector(a[:3]).lerp(Vector(b[:3]),t)
            aim=Vector(a[3:]).lerp(Vector(b[3:]),t)
            direction=aim-ob.location;ob.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
            cam.dof.focus_distance=direction.length
            cam.dof.aperture_fstop=13 if direction.length<1.7 else 3.4 if direction.length<8 else 4
            s.cycles.film_exposure=2**([.59,.63,.55,2.92,.46,.46,2.07,.41,.49,.64,.53,.47,.4,3.58][i])
            for item,key in [(ob,'location'),(ob,'rotation_euler'),(cam,'lens'),(cam.dof,'focus_distance'),(cam.dof,'aperture_fstop'),(s.cycles,'film_exposure')]:item.keyframe_insert(key,frame=f)
        frame+=n;s.frame_end=frame-1
    day.frame_start=1;cut.frame_end=frame-1
    from trajectory import guard
    before=bpy.context.window.scene
    for s in (day,dusk):
        guard(s)
        bpy.context.window.scene=s
        s.frame_set(s.frame_start);strip=queue.new_scene(s.name,s,1,s.frame_start)
        assert strip.left_handle==s.frame_start and strip.right_handle==s.frame_end+1
    bpy.context.window.scene=before
    wav=ROOT/'.work/itinerary/mix.wav'
    if wav.exists():
        music=queue.new_sound('入苑  水声与拨弦',str(wav),2,1);music.sound.pack()
        assert music.sound.packed_file and music.right_handle==frame
        music.sound.filepath='//../sound/入苑.wav'
    cut['说明']='网页影片的同轨镜头。Cycles 与网页光照和喷泉时相不同。'
