# SPDX-License-Identifier: GPL-3.0-or-later
import bpy,os,time
from pathlib import Path
scene=bpy.context.scene
evening=os.getenv('REEL')=='evening'
if evening:
    scene=bpy.data.scenes['万方安和  上灯']
    bpy.context.window.scene=scene
    scene.frame_set(int(os.getenv('STILL_FRAME',456)))
if Path(__file__).name=='shoot.py':
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import device
    device.choose(scene)
folder=Path(os.environ.get('OUT','.work')).resolve();folder.mkdir(exist_ok=True,parents=True)
scene.render.resolution_x=int(os.environ.get('SIZE','900'));scene.render.resolution_y=round(scene.render.resolution_x*9/16)
scene.cycles.samples=int(os.environ.get('SPP','6'));scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
scene.render.use_persistent_data=True
if scene.render.resolution_x>=3840:
    scene.cycles.use_auto_tile=True
    scene.cycles.tile_size=1024
    scene.cycles.adaptive_threshold=.046
cams=sorted([o for o in scene.objects if o.type=='CAMERA' and o.name[:2].isdigit()],key=lambda c:c.name)
for key in os.environ['SHOTS'].split(','):
    scene.camera=cams[int(key)-1];scene.render.filepath=str(folder/(('dusk-' if evening else '')+key+'.png'))
    scene.view_settings.exposure=0. if evening else scene.camera.get('exposure',0.)
    print('SHOT',scene.camera.name,flush=True)
    bpy.ops.render.render(write_still=True)

