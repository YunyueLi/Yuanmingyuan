# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender counterpart of the 90-second exhibition camera. Geometry stays linked."""
import json,math,sys,os
from pathlib import Path
import bpy
from mathutils import Vector,Euler
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
from trajectory import guard,curves
TITLE='圆明园  影片剪辑'
DAY='圆明园  三园摄影'
NIGHT='圆明园  南池灯影'
TAKES=json.loads((ROOT/'source/premiere.json').read_text())
def position(row,k,n):
    t=k/(n-1);r=min(1.,max(0.,(t-.04)/.67))
    u=.81*t+.19*t*t*(3-2*t)
    a,b=row[2:4]
    p=[v+(b[h]-v)*u for h,v in enumerate(a)]
    if len(row)>11:
        for h,v in enumerate(row[11]):p[h]+=4*u*(1-u)*v
    eye=Vector(p[:3]);axis=Vector(p[3:])-eye
    focus=axis.length
    if len(row)>12:focus=row[12][0]+(row[12][1]-row[12][0])*r*r*(3-2*r)
    return eye,axis,focus
def configure(s):
    s.use_fake_user=True
    s.timeline_markers.clear()
    s.animation_data_clear()
    s.render.fps=24;s.render.fps_base=1
    s.render.resolution_x=3840;s.render.resolution_y=1608;s.render.resolution_percentage=100
    s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
    s.render.filepath='//../.work/premiere-frames/'
def install(base,evening):
    if bpy.data.scenes.get(TITLE):return
    before=bpy.context.window.scene
    cut=bpy.data.scenes.new(TITLE)
    configure(cut);cut.frame_start=1;cut.frame_end=2160
    cut.view_settings.view_transform=base.view_settings.view_transform
    cut.view_settings.look=base.view_settings.look
    seq=cut.sequence_editor_create().strips
    day,night=base.copy(),evening.copy()
    for s,name in [(day,DAY),(night,NIGHT)]:
        s.name=name;configure(s);s.view_settings.exposure=0
        data=bpy.data.cameras.new(name+'  光学组')
        data.dof.use_dof=True;data.dof.aperture_blades=9
        data.sensor_fit='HORIZONTAL';data.sensor_width=36
        data.clip_start=.027;data.clip_end=46000
        ob=bpy.data.objects.new(name+'  机身',data)
        s.collection.objects.link(ob);s.camera=ob
    # The Cycles version uses its own physical sky. It does not depend on
    # any generated frame. Change solar angles only at cuts.
    day.world=base.world.copy();day.world.name='圆明园  逐镜天光'
    keyframes(day,night,cut)
    for s in (day,night):
        bpy.context.window.scene=s
        s.frame_set(s.frame_start)
        strip=seq.new_scene(s.name,s,1,s.frame_start)
        assert strip.left_handle==s.frame_start and strip.right_handle==s.frame_end+1
    sound=seq.new_sound('圆明园  序曲与园声',str(ROOT/'sound/圆明园.flac'),2,1)
    sound.sound.pack()
    assert sound.right_handle==2161 and sound.sound.packed_file
    sound.sound.filepath='//../sound/圆明园.flac'
    cut['说明']='原景网格、摄影轨和无损声轨。网页成片的调色、文字及实时水法不烘进三维模型。'
    cut['镜表']='source/premiere.json'
    bpy.context.window.scene=before
def keyframes(day,night,cut):
    """The same camera and solar tracks are used in new builds and reconforms."""
    sky=next((n for n in day.world.node_tree.nodes if n.type=='TEX_SKY'),None)
    frame=1
    for i,row in enumerate(TAKES):
        title,dur,a,b,lens,dusk,ev,mode,dest,stop=row[:10]
        n=round(dur*24);s=night if dusk else day
        if not len(s.timeline_markers):s.frame_start=frame
        for owner in [s,cut]:owner.timeline_markers.new('%02d  %s'%(i+1,title),frame=frame)
        if not dusk and sky and isinstance(mode,dict):
            x,y,z=mode['axis']
            sky.sun_elevation=math.atan2(z,math.hypot(x,y))
            sky.sun_rotation=math.atan2(x,y)%(2*math.pi)
            for key in ['sun_rotation','sun_elevation']:sky.keyframe_insert(key,frame=frame)
        ob=s.camera;c=ob.data;c.lens=lens;c.dof.aperture_fstop=stop
        s.cycles.film_exposure=2**([.68,.27,.29,.29,.58,.7,.48,2.75,1.3,1.8,1.25,.25,.52,.34,4.85,.25,.26,.35,.35,.26,.35,3.52][i])
        prev=None
        for j in range(n):
            pos,axis,distance=position(row,j,n)
            rot=axis.to_track_quat('-Z','Y').to_euler()
            if prev is not None:rot.make_compatible(prev)
            prev=rot
            ob.location=pos;ob.rotation_euler=rot;c.dof.focus_distance=distance
            for part,path in ((ob,'location'),(ob,'rotation_euler'),(c,'lens'),(c.dof,'focus_distance'),(c.dof,'aperture_fstop'),(s.cycles,'film_exposure')):
                part.keyframe_insert(path,frame=frame)
            frame+=1
        s.frame_end=frame-1
    if sky and day.world.node_tree.animation_data:
        for curve in curves(day.world.node_tree).values():
            for k in curve.keyframe_points:k.interpolation='CONSTANT'
    assert frame==2161
    for s in (day,night):
        guard(s)

def reconform():
    """Replace generated camera actions only. Keep every scene strip and set."""
    day,night,cut=(bpy.data.scenes[k] for k in (DAY,NIGHT,TITLE))
    assert len(TAKES)==22 and sum(round(row[1]*24) for row in TAKES)==2160
    assert sum(round(row[1]*24) for row in TAKES if not row[5])==2040
    assert day.world!=bpy.data.scenes['万方安和  三园'].world
    cut.timeline_markers.clear()
    for s in (day,night):
        s.timeline_markers.clear()
        for owner in (s,s.camera,s.camera.data):
            owner.animation_data_clear()
    day.world.node_tree.animation_data_clear()
    keyframes(day,night,cut)
    verify()

def verify():
    cut=bpy.data.scenes[TITLE]
    assert cut.frame_start==1 and cut.frame_end==2160 and len(cut.timeline_markers)==22
    assert any(t.type=='SOUND' and t.sound.packed_file and t.right_handle==2161 for t in cut.sequence_editor.strips)
    assert sorted((t.left_handle,t.right_handle) for t in cut.sequence_editor.strips if t.type=='SCENE')==[(1,2041),(2041,2161)]
    day=bpy.data.scenes[DAY]
    tree=day.world.node_tree
    sky=next((n for n in tree.nodes if n.type=='TEX_SKY'),None)
    solar=curves(tree) if sky else {}
    frame=1;delta=0;angle=0
    for row in TAKES:
        s=bpy.data.scenes[NIGHT if row[5] else DAY]
        assert any(m.frame==frame for m in s.timeline_markers)
        if sky and not row[5] and isinstance(row[7],dict):
            x,y,z=row[7]['axis']
            for attr,target in (('sun_elevation',math.atan2(z,math.hypot(x,y))),('sun_rotation',math.atan2(x,y)%(2*math.pi))):
                f=solar[sky.path_from_id(attr),0]
                for step in (frame,frame+round(row[1]*24)-1):
                    assert abs(f.evaluate(step)-target)<.0005,(step,attr,f.evaluate(step),target)

        obj=curves(s.camera);data=curves(s.camera.data)
        n=round(row[1]*24)
        for k in range(n):
            eye,ray,distance=position(row,k,n)
            p=Vector([obj['location',a].evaluate(frame) for a in range(3)])
            v=Euler([obj['rotation_euler',a].evaluate(frame) for a in range(3)]).to_matrix()@Vector((0,0,-1))
            delta=max(delta,(p-eye).length);angle=max(angle,(v-ray.normalized()).length)
            for name,target in [('lens',row[4]),('dof.focus_distance',distance),('dof.aperture_fstop',row[9])]:
                assert abs(data[name,0].evaluate(frame)-target)<.0005,(frame,name)
            frame+=1
    assert frame==2161 and delta<.0005 and angle<.0001,(frame,delta,angle)
    print('Film verified:',frame-1,'frames. Max position and ray error',delta,angle,flush=True)
def notes():
    for label,doc in [('阅读与使用','README.md'),('成片核对','research/成片核对.md'),('序曲','research/序曲.md'),('行人','research/行人.md'),('影片','research/影片.md')]:
        p=ROOT/doc
        if not p.exists():continue
        title='圆明三园  '+label
        block=bpy.data.texts.get(title) or bpy.data.texts.new(title)
        block.use_fake_user=True;block.clear();block.write(p.read_text())
if __name__=='__main__':
    if os.getenv('MINI'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        base=bpy.context.scene;base.world=bpy.data.worlds.new('Solar')
        base.world.use_nodes=True;base.world.node_tree.nodes.new('ShaderNodeTexSky')
        install(base,base)
    else:
        base=bpy.data.scenes['万方安和  三园']
        if os.getenv('RECONFORM')=='1':reconform()
        else:install(base,bpy.data.scenes['万方安和  上灯'])
        import traveller
        if not bpy.data.scenes.get(traveller.TITLE):traveller.build()
        bpy.context.window.scene=base
        notes()
    verify()
    if not os.getenv('MINI'):
        bpy.context.preferences.filepaths.save_version=0
        out=ROOT/'.work/new-film.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
