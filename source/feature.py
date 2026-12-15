# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender counterpart of the 90-second exhibition camera. Geometry stays linked."""
import hashlib,json,math,sys,os,wave
from pathlib import Path
import bpy
from mathutils import Vector,Euler
ROOT=Path(os.environ.get('YMY_FEATURE_ROOT',Path(__file__).resolve().parents[1])).resolve()
sys.path.insert(0,str(ROOT/'source'))
from trajectory import guard,curves
TITLE='圆明园  影片剪辑'
DAY='圆明园  三园摄影'
NIGHT='圆明园  南池灯影'
TAKES=json.loads((ROOT/'.work/m2/premiere.json').read_text())
NATIVE=all(len(row)>13 and 'frames' in row[13] for row in TAKES)
# Source masters, not copies of the compressed web audio. A sound datablock's
# existing relative path is its unpacking destination, not the mix location.
MASTERS={
    TITLE:('sound/圆明园.flac',2160),
    '入苑  三园游线':('.work/itinerary/mix.wav',1500),
    '水殿  全片':('.work/mix.wav',456),
    '听泉  剪辑':('.work/springs/mix.wav',768),
}
def master_hash(path,frames):
    """Validate 24-bit stereo and the exact sample count per channel."""
    expected=(48000,2,24,frames*2000)
    if path.suffix=='.wav':
        # wave in Python 3.12+ also handles FFmpeg WAVE_FORMAT_EXTENSIBLE PCM.
        with wave.open(str(path),'rb') as src:
            fmt=(src.getframerate(),src.getnchannels(),8*src.getsampwidth(),src.getnframes())
            if fmt==expected and len(src.readframes(fmt[3]))!=6*fmt[3]:
                raise ValueError(f'Truncated WAV: {path}')
    else:
        with path.open('rb') as src:header=src.read(42)
        if len(header)!=42 or header[:4]!=b'fLaC' or header[4]&127 or int.from_bytes(header[5:8],'big')!=34:
            raise ValueError(f'Invalid FLAC STREAMINFO: {path}')
        info=int.from_bytes(header[18:26],'big')
        fmt=(info>>44,1+((info>>41)&7),1+((info>>36)&31),info&((1<<36)-1))
    if fmt!=expected:raise ValueError(f'{path}: {fmt} expected {expected}')
    with path.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()

def sound_strip(label,frames):
    scene=bpy.data.scenes[label]
    if (scene.render.fps,scene.render.fps_base,scene.frame_start,scene.frame_end)!=(24,1,1,frames):
        raise ValueError(f'Unexpected edit rate or range: {label}')
    tracks=[t for t in scene.sequence_editor.strips if t.type=='SOUND']
    if len(tracks)!=1 or not tracks[0].sound or (tracks[0].left_handle,tracks[0].right_handle)!=(1,frames+1):
        raise ValueError(f'Expected exactly one full-length soundtrack: {label}')
    return tracks[0]

def strip_state(t):
    # Only immutable values survive re-opening the file. Keep the original
    # sound ID, paths, automation, routing and handles rather than making strips.
    keys=('name','channel','left_handle','right_handle','frame_offset_start','frame_offset_end',
          'volume','pan','speed_factor','mute','lock','show_waveform')
    return (t.sound.name,t.sound.filepath,*(getattr(t,k,None) for k in keys))

def audio_plan():
    result={}
    for label,(rel,frames) in MASTERS.items():
        src=ROOT/rel
        track=sound_strip(label,frames)
        if track.sound.library:raise ValueError(f'Linked sound cannot be repacked: {label}')
        result[label]=(master_hash(src,frames),src.stat().st_size,strip_state(track))
    if len({old[0] for expected,size,old in result.values()})!=len(result):
        raise ValueError('Shared soundtrack IDs across separate edits')
    return result

def verify_audio(plan):
    for label,(expected,size,state) in plan.items():
        track=sound_strip(label,MASTERS[label][1])
        if state!=strip_state(track):raise ValueError(f'Strip properties changed: {label}')
        packed=track.sound.packed_file
        if not packed or packed.size!=size or hashlib.sha256(packed.data).hexdigest()!=expected:
            raise ValueError(f'Packed soundtrack differs from master: {label}')
        print('Packed audio verified',label,size,expected,track.sound.filepath,flush=True)

def refresh_audio():
    """Preflight all four inputs before touching any in-memory data."""
    plan=audio_plan()
    for label,(expected,size,state) in plan.items():
        rel,frames=MASTERS[label]
        sound=sound_strip(label,frames).sound
        packed=sound.packed_file
        if packed and packed.size==size and hashlib.sha256(packed.data).hexdigest()==expected:continue
        try:
            sound.filepath=str(ROOT/rel)
            # REMOVE drops only the in-memory pack. Unlike USE_LOCAL it never
            # writes the old audio back over the master or the unpacking path.
            if packed:sound.unpack(method='REMOVE')
            sound.filepath=str(ROOT/rel)
            sound.pack()
        finally:sound.filepath=state[1]
    verify_audio(plan)
    return plan

def position(row,k,n):
    if NATIVE:
        marks=row[13]['frames']
        assert len(marks)==n
        pose=marks[k]
        eye=Vector(pose[:3])
        return eye,Vector(pose[3:6])-eye,pose[6]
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
    s.render.resolution_x,s.render.resolution_y=(1920,1080) if NATIVE else (3840,1608)
    s.render.resolution_percentage=100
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
    cut['说明']='原景网格、摄影轨和无损声轨。局部雾区、补光与动态水法在分镜渲染时生成。'
    cut['镜表']='.work/m2/premiere.json'
    bpy.context.window.scene=before
def keyframes(day,night,cut):
    """The same camera and solar tracks are used in new builds and reconforms."""
    sky=next((n for n in day.world.node_tree.nodes if n.type=='TEX_SKY'),None)
    if NATIVE:
        # The last scene strip is a separately lit lake, sharing no animated
        # sky datablock with either the main rig or the existing short film.
        night.world=day.world.copy()
        night.world.name='圆明园  福海余晖'
        night.world.node_tree.animation_data_clear()
        last_sky=next((n for n in night.world.node_tree.nodes if n.type=='TEX_SKY'),None)
        for s in (day,night,cut):
            s.render.resolution_x,s.render.resolution_y=1920,1080
            s.render.resolution_percentage=100
        hull=night.objects.get('汎舟  小艇')
        boat=night.objects.get('福海  暮舟')
        if hull and not boat:
            boat=hull.copy()
            boat.name='福海  暮舟'
            night.collection.objects.link(boat)
        if boat:
            boat.animation_data_clear()
            boat.hide_render=boat.hide_viewport=False
            boat.rotation_euler=(0.,0.,0.)
        cut['说明']='原景网格、摄影轨和无损声轨。局部雾区、补光与动态水法在分镜渲染时生成。'
    frame=1
    for i,row in enumerate(TAKES):
        title,dur,a,b,lens,dusk,ev,mode,dest,stop=row[:10]
        n=round(dur*24);s=night if dusk else day
        if not len(s.timeline_markers):s.frame_start=frame
        for owner in [s,cut]:owner.timeline_markers.new('%02d  %s'%(i+1,title),frame=frame)
        emitter=sky if not dusk else (last_sky if NATIVE else None)
        if emitter and isinstance(mode,dict):
            x,y,z=mode['axis']
            emitter.sun_elevation=math.atan2(z,math.hypot(x,y))
            emitter.sun_rotation=math.atan2(x,y)%(2*math.pi)
            keys=['sun_rotation','sun_elevation']
            if NATIVE:
                power,diameter=row[13]['sun']
                emitter.sun_intensity=power
                emitter.sun_size=math.radians(diameter)
                keys+=['sun_intensity','sun_size']
            for key in keys:emitter.keyframe_insert(key,frame=frame)
        ob=s.camera;c=ob.data;c.lens=lens;c.dof.aperture_fstop=stop
        exposure=row[13]['ev'] if NATIVE else [.68,.27,.29,.29,.58,.7,.48,2.75,1.3,1.8,1.25,.25,.52,.34,4.85,.25,.26,.35,.35,.26,.35,3.52][i]
        s.cycles.film_exposure=2**exposure
        prev=None
        for j in range(n):
            pos,axis,distance=position(row,j,n)
            if NATIVE and boat and 'skiff' in row[13]:
                boat.location=row[13]['skiff'][j]
                boat.keyframe_insert('location',frame=frame)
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
def main():
    update_audio=os.getenv('REFRESH_AUDIO')=='1'
    if os.getenv('VERIFY_AUDIO')=='1':
        verify();verify_audio(audio_plan())
        import trajectory
        trajectory.verify()
        print('All four edits verified',flush=True)
        return
    if update_audio:
        out=ROOT/'.work/new-film.blend'
        if out.resolve()==Path(bpy.data.filepath).resolve():raise ValueError('Refusing to overwrite the input project')
        if os.getenv('RECONFORM')=='1':reconform()
        else:verify()
        import trajectory
        trajectory.verify()
        plan=refresh_audio()
        notes()
        bpy.context.preferences.filepaths.save_version=0
        if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False):
            raise RuntimeError(f'Could not save {out}')
        if 'FINISHED' not in bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False):
            raise RuntimeError(f'Could not reopen {out}')
        verify();trajectory.verify();verify_audio(plan)
        print('Reopened and verified all four edits',out,flush=True)
        return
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

if __name__=='__main__':main()
