import bpy,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['T'])/'src'))
import orchard
s=bpy.data.scenes['万方安和  三园']
bpy.context.window.scene=s
for o in list(s.objects):
    if o.name.startswith('内垣  岸槐'):o.hide_render=True
orchard.add(s,['bank','gate','hall','cascade','lake'])
