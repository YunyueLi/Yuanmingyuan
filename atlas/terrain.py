# SPDX-License-Identifier: GPL-3.0-or-later
"""三园地形与水系。Blender 内可独立运行，或将项目根目录加入 sys.path 后调用 build()。"""
from pathlib import Path
from functools import lru_cache
import json
import numpy as np
import math

BASE=Path(__file__).resolve().parent
CONTROLS=json.loads((BASE/'control.json').read_text(encoding='utf-8'))
BRIDGES=((-17.92,26.7),(28.8,17.92),(25.6,-18.9))

@lru_cache(None)
def _grid(key):
    with np.load(BASE/'relief.npz', allow_pickle=False) as npz:
        return npz[key]

def height(x,y):
    """米。负值为水底。近区 25 cm，远区 2 m 的地形采样，供植被、石岸与远景定位。"""
    if -124<=x<106 and -194<=y<76:
        grid=_grid('near'); dx=(124+x)*4;dy=(194+y)*4;unit=.001
    else:
        grid=_grid('far'); dx=(500+x)*.5;dy=(820-y)*.5;unit=.01
    i=math.floor(dx);j=math.floor(dy)
    if i<0 or j<0 or j+1>=grid.shape[0] or i+1>=grid.shape[1]:return 0.
    u=dx-i;v=dy-j
    return float(unit*((1-v)*((1-u)*grid[j,i]+u*grid[j,i+1])+v*((1-u)*grid[j+1,i]+u*grid[j+1,i+1])))

def _material(name,is_water):
    import bpy
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(.053,.133,.123,1.) if is_water else (.128,.177,.063,1.)
    tree=m.node_tree
    def add(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    wire=tree.links.new
    p=tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=.12 if is_water else .85
    xyz=add('TexCoord',-1300,80).outputs['Object']
    def texture(y,k,detail):
        n=add('TexNoise',-1050,y)
        n.inputs['Scale'].default_value=k
        n.inputs['Detail'].default_value=detail
        wire(xyz,n.inputs['Vector'])
        return n.outputs['Fac']
    if is_water:
        p.inputs['IOR'].default_value=1.333
        p.inputs['Transmission Weight'].default_value=.54
    else:
        mottled=texture(440,.71,7)
        z=add('SeparateXYZ',-1040,690)
        wire(xyz,z.inputs[0])
        mix=add('Math',-770,660); mix.operation='MULTIPLY_ADD'
        wire(mottled,mix.inputs[0]);mix.inputs[1].default_value=.38;wire(z.outputs[2],mix.inputs[2])
        fall=add('MapRange',-535,680)
        fall.inputs['From Min'].default_value=.39
        fall.inputs['From Max'].default_value=.94
        wire(mix.outputs[0],fall.inputs[0])
        ramp=add('ValToRGB',-740,370)
        ramp.color_ramp.elements[0].color=(.033,.039,.012,1.)
        ramp.color_ramp.elements[0].position=.23
        ramp.color_ramp.elements[1].color=(.19,.183,.061,1.)
        ramp.color_ramp.elements[1].position=.78
        ramp.color_ramp.elements.new(.51).color=(.08,.11,.025,1.)
        wire(mottled,ramp.inputs[0])
        col=add('MixRGB',-300,490)
        col.inputs[1].default_value=(.045,.032,.018,1.)
        wire(fall.outputs[0],col.inputs[0]);wire(ramp.outputs[0],col.inputs[2]);wire(col.outputs[0],p.inputs['Base Color'])
    bump=add('Bump',-388,-95)
    bump.inputs['Strength'].default_value=.24 if is_water else .59
    bump.inputs['Distance'].default_value=.017 if is_water else .035
    wire(texture(-86,2.5 if is_water else 16.,4),bump.inputs['Height'])
    wire(bump.outputs['Normal'],p.inputs['Normal'])
    return m

def build():
    """Create a single unbroken relief mesh, its pond surface and guide curves."""
    import bpy
    parent=bpy.data.collections.new('00  三园  山形水系')
    bpy.context.scene.collection.children.link(parent)
    def place(name,data,group=parent):
        obj=bpy.data.objects.new(name,data)
        group.objects.link(obj)
        return obj
    with np.load(BASE/'relief.npz', allow_pickle=False) as data:
        xyz,tri=data['vertices'],data['triangles']
    g=bpy.data.meshes.new('三园  近岸加密地形')
    g.vertices.add(len(xyz));g.loops.add(tri.size);g.polygons.add(len(tri))
    g.vertices.foreach_set('co',xyz.reshape(-1))
    g.loops.foreach_set('vertex_index',tri.reshape(-1))
    g.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype=np.int32))
    g.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype=np.bool_))
    g.update(calc_edges=True)
    ground=place('三园  地形与河床',g)
    g.materials.append(_material('汀岸  湿土与苔地',False))
    ground['依据']='清华同衡历史桥梁研究图 28、166、213 页。岸线为图上推演，高程为相对示意。'
    ground['方向']='园轴向北偏西约 6.4 度，米制。中宇中心 x=y=0，水面 z=0。'
    w=bpy.data.meshes.new('三园  水位')
    w.from_pydata([(-498,-1246,0),(2526,-1246,0),(2526,818,0),(-498,818,0)],[],[(0,1,2,3)])
    w.materials.append(_material('池水  碧影',True))
    water=place('三园  水位基面',w)
    guides=bpy.data.collections.new('参照  三园范围与地名（仅编辑）')
    parent.children.link(guides)
    guides.hide_render=True;guides.hide_viewport=True
    for key,ring in CONTROLS['precincts'].items():
        curve=bpy.data.curves.new(key,'CURVE')
        curve.dimensions='3D';s=curve.splines.new('POLY');s.points.add(len(ring)-1)
        for (x,y),pt in zip(ring,s.points):pt.co=(x,y,height(x,y)+1,1)
        s.use_cyclic_u=True
        guide=place('范围  '+key,curve,guides)
        guide.hide_render=True;guide.show_in_front=True
    for key,(x,y) in CONTROLS['landmarks'].items():
        guide=place(key,None,guides)
        guide.empty_display_type='PLAIN_AXES';guide.empty_display_size=7.
        guide.location=(x,y,max(0.,height(x,y))+3)
        guide.show_name=True;guide.hide_render=True;guide.show_in_front=True
    return ground,water

if __name__=='__main__':
    build()
