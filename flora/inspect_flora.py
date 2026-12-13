# SPDX-License-Identifier: GPL-3.0-or-later
"""Run Blender -b -P flora/inspect_flora.py -- bloom|bank|willow|pod|grove [SEED]."""
import os,sys,bpy,math,time
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flora
args=sys.argv[sys.argv.index('--')+1:]
target=args[0];seed=int(args[1]) if len(args)>1 else 2
assert target in ('bloom','pod','bud','leaf','bank','willow','weeping','grove','ridge','bamboo')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=14;scene.cycles.use_denoising=True
scene.render.resolution_x=1080;scene.render.resolution_y=760;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Sky')
scene.world.use_nodes=True
n=scene.world.node_tree.nodes
sky=n.new("ShaderNodeTexSky")
sky.sun_elevation=.63;sky.sun_rotation=2.43
sky.air_density=1.12
scene.world.node_tree.links.new(sky.outputs[0],n.get('Background').inputs[0])
n.get('Background').inputs[1].default_value=.064
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
bpy.ops.object.camera_add()
cam=bpy.context.object;scene.camera=cam
def point(at,look,lens,aperture=0):
    cam.location=at
    heading=Vector(look)-cam.location
    cam.rotation_euler=heading.to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.clip_start=.007
    if aperture:
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=heading.length
        cam.data.dof.aperture_fstop=aperture
def base(col):
    bpy.ops.mesh.primitive_plane_add(size=130,location=(0,0,-.004))
    mat=bpy.data.materials.new('Base');mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(*col,1.)
    bpy.context.object.data.materials.append(mat)
start=time.time()
if target in ('bloom','pod','bud','leaf'):
    base((.012,.042,.037));flora.pond(0,.8,2,1.85,seed=258,flowers=False)
    flora.lotus(0,0,seed=seed,kind=target if target!='leaf' else 'bloom')
    leaf=flora.leaf(.12,.09,seed=4,dew=True)
    if target=='leaf':point((.39,-.45,1.22),(.12,.08,.37),65,16)
    elif target=='pod':point((.18,-.31,.985),(0,0,.707),86,13)
    else:point((.31,-.506,1.23),(0,0,.713),89,16)
elif target in ('willow','weeping'):
    base((.089,.097,.037));flora.willow(0,0,seed=seed,weeping=target=='weeping')
    point((5,-15,2.6),(0,0,4.04),42)
elif target=='bamboo':
    base((.089,.097,.037));flora.bamboo(0,0,seed=seed)
    point((2,-7.3,1.53),(0,0,2.16),36)
elif target in ('grove','ridge'):
    import numpy as np
    from flora import groves
    terrain=np.load(os.path.join(os.path.dirname(__file__),'..','atlas','relief.npz'))
    near,far=terrain['near'],terrain['far']
    def height(x,y):
        if -124<x<106 and -194<y<76:
            return near[round((y+194)*4),round((x+124)*4)]/1000
        return far[round((820-y)/2),round((500+x)/2)]/100
    grove=groves.build(height)
    verts,faces=terrain['vertices'],terrain['triangles']
    ix=np.flatnonzero((np.abs(verts[:,:2])<275).all(axis=1))
    ids=np.full(len(verts),-1);ids[ix]=np.arange(len(ix))
    tris=ids[faces];tris=tris[(tris>=0).all(axis=1)]
    relief=bpy.data.meshes.new('Relief test')
    relief.from_pydata(verts[ix].tolist(),[],tris.tolist(),shade_flat=False)
    mat=bpy.data.materials.new('Soil');mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.093,.116,.031,1)
    relief.materials.append(mat)
    scene.collection.objects.link(bpy.data.objects.new('Terrain',relief))
    base((.021,.057,.047));bpy.context.object.scale=(5,5,1)
    bpy.context.object.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.16
    if target=='grove':point((-3,0,2.1),(-58,9,4.5),48)
    else:point((33,-44,48),(-49,8,4),49)
    cam.data.clip_end=420
    scene.cycles.samples=7
    scene.render.resolution_y=590
else:
    base((.05,.08,.021));flora.bank(0,0,seed=seed)
    point((1,-2.4,.73),(0,0,.33),53,6)
print('Flora generated in',time.time()-start,flush=True)
scene.render.filepath=os.path.join(os.path.dirname(__file__),'..','.work','flora',target+'.png')
bpy.ops.render.render(write_still=True)
