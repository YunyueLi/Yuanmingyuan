from pathlib import Path
import bpy,sys,os,gc
sys.path.insert(0,str(Path.cwd()/'flora'))
import imperial
dest=Path(os.environ['T'])/'src/trees.blend'
meshes=set()
for i,(kind,quality) in enumerate([('pine',1),('willow',1),('white',.61),('locust',.79),('bamboo',.65),('cypress',.58),('shrub',.57),('reed',.55),('pine',.52),('willow',.56),('locust',.53)]):
    m=imperial.make(kind,361 if i<8 else 1118,quality);gc.collect()
    m.name='Imperial.'+kind+('.b' if i>=8 else '')
    meshes.add(m)
    print(m.name,len(m.vertices),len(m.polygons),m['Height'],m['Radius'],flush=True)
bpy.data.libraries.write(str(dest),meshes,fake_user=True,compress=True)
