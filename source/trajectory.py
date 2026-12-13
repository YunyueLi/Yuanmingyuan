# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross-check the saved Blender animation curves against all public shot lists."""
from pathlib import Path
import bpy,json
from mathutils import Vector,Euler
from bpy_extras.anim_utils import animdata_get_channelbag_for_assigned_slot as channels

def curves(obj):
    return {(f.data_path,f.array_index):f for f in channels(obj.animation_data).fcurves}

def guard(scene):
    """Hold the departing pose up to the cut, including fractional shutter samples."""
    boundaries=sorted({m.frame for m in scene.timeline_markers})[1:]
    for obj in (scene.camera,scene.camera.data,scene):
        for (path,_),fc in curves(obj).items():
            if path not in ('location','rotation_euler','lens','dof.focus_distance','dof.aperture_fstop','cycles.film_exposure'):continue
            for cut in boundaries:
                fc.keyframe_points.insert(cut-.5,fc.evaluate(cut),options={'FAST'})
            for k in fc.keyframe_points:
                k.interpolation='CONSTANT' if k.co.x+1 in boundaries else 'LINEAR'
            fc.update()
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=.5

def verify():
    total=0;worst=angle=0.
    for src in ('itinerary','lakeside','springs'):
        short=src=='lakeside'
        scenes=['听泉  蓄水楼'] if src=='springs' else ['水殿  剪辑','万方安和  上灯'] if short else ['入苑  三园日景','入苑  南池入夜']
        takes=json.loads(Path(__file__).with_name(src+'.json').read_text())
        start=1
        for name,seconds,a,b,lens,dusk,exp,*extras in takes:
            sc=bpy.data.scenes[scenes[dusk]]
            cam=sc.camera;obj=curves(cam);data=curves(cam.data)
            def vector(path,t):
                return Vector([obj[path,i].evaluate(t) for i in range(3)])
            n=round(seconds*24)
            for j in range(n):
                t=j/(n-1)
                mix=.56 if short and dusk else .32 if short else .49
                t=t*(1.-mix)+mix*t*t*(3-2*t)
                xyz=Vector(a[:3]).lerp(Vector(b[:3]),t)
                if short and dusk:xyz.y-=.76*t*(1-t)
                aim=Vector(a[3:]).lerp(Vector(b[3:]),t)
                i=start+j;pos=vector('location',i)
                axis=Euler(vector('rotation_euler',i)).to_matrix()@Vector((0,0,-1))
                delta=(pos-xyz).length
                diff=(axis-(aim-xyz).normalized()).length
                focal=data.get(('lens',0))
                assert abs((focal.evaluate(i) if focal else cam.data.lens)-lens)<.001,(name,i,'lens')
                assert delta<.0005 and diff<.0001,(name,i,delta,diff)
                if j==0 and start>sc.frame_start:
                    assert (vector('location',i-.24)-pos).length<.0005,(name,i,'cut in')
                if j==n-1 and i<sc.frame_end:
                    assert (vector('location',i+.24)-pos).length<.0005,(name,i,'cut out')
                worst=max(worst,delta);angle=max(angle,diff);total+=1
            start+=n
    assert total==2724
    print('Verified',total,'native exposures. Maximum camera deviation (m)',worst,'axis chord',angle,flush=True)
