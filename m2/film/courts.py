# SPDX-License-Identifier: GPL-3.0-or-later
"""Paving finish. Use distances from each surveyed mesh face, never a camera projection."""
import bpy,math
from mathutils import Vector
from random import Random

LAYER='石缝  单砖局部坐标'
def finish(mat,west):
    nt=mat.node_tree
    def node(typ,label=''):
        a=nt.nodes.new('ShaderNode'+typ);a.label=label
        return a
    def put(v,socket):
        if isinstance(v,(float,int,tuple)):socket.default_value=v
        else:nt.links.new(v,socket)
    def op(typ,a,b=0):
        m=node('Math');m.operation=typ;put(a,m.inputs[0]);put(b,m.inputs[1])
        return m.outputs[0]
    def scale(x,x0,x1,a,b,label=''):
        m=node('MapRange',label);m.clamp=True
        for k,v in enumerate([x,x0,x1,a,b]):put(v,m.inputs[k])
        return m.outputs[0]
    def xyz(v):
        n=node('SeparateXYZ');put(v,n.inputs[0]);return n.outputs[:3]
    def mul(a,b,factor=1):
        m=node('MixRGB');m.blend_type='MULTIPLY'
        for k,v in enumerate([factor,a,b]):put(v,m.inputs[k])
        return m.outputs[0]
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    world=node('NewGeometry').outputs['Position']
    def noise(sc,detail):
        n=node('TexNoise');put(world,n.inputs['Vector'])
        for key,v in [('Scale',sc),('Detail',detail),('Roughness',.62)]:put(v,n.inputs[key])
        return n.outputs['Fac']
    attr=node('Attribute','每块石材的四条边');attr.attribute_name=LAYER
    u,v,tone=xyz(attr.outputs['Vector'])
    # ±1 at the edges. An irregular narrow band is the rounded, worn arris.
    edge=op('MAXIMUM',op('ABSOLUTE',u),op('ABSOLUTE',v))
    grain=noise(19,4.3)
    lip=scale(op('ADD',edge,scale(grain,.2,.8,-.014,.014)),.945 if west else .913,1.,0.,1.,'磨圆边口')
    lip=op('MULTIPLY',lip,lip)
    wet=noise(.74 if west else .47,5.2)
    if west:
        # Western pool: the centre projects into the forecourt. The damp band recedes on the flanks.
        x,y,z=xyz(world)
        dy=op('SUBTRACT',y,510.)
        dist=op('ADD',op('SUBTRACT',1638.38,x),op('MULTIPLY',.025,op('MULTIPLY',dy,dy)))
        splash=scale(dist,.45,7.3,1.,.04,'池沿回溅范围')
        wet=op('MULTIPLY',splash,scale(wet,.323,.623,.08,1.0))
    else:
        wet=scale(wet,.345,.68,0.,.58,'庭中干湿差')
    incoming=lambda key:p.inputs[key].links[0].from_socket
    base=incoming('Base Color')
    base=mul(base,tone)
    base=mul(base,scale(grain,.21,.81,.82,1.14))
    base=mul(base,scale(wet,0.,1.,1.,.46))
    base=mul(base,scale(lip,0.,1.,1.,.29 if west else .18))
    put(base,p.inputs['Base Color'])
    rough=scale(wet,0.,1.,.626 if west else .625,.095)
    put(op('ADD',rough,scale(grain,.22,.78,-.044,.048)),p.inputs['Roughness'])
    put(op('MULTIPLY',wet,.52),p.inputs['Coat Weight'])
    put(1.333,p.inputs['Coat IOR']);put(.108,p.inputs['Coat Roughness'])
    def bump(h,dist,strength,normal):
        b=node('Bump');put(h,b.inputs['Height']);put(dist,b.inputs['Distance'])
        put(strength,b.inputs['Strength']);put(normal,b.inputs['Normal']);return b.outputs['Normal']
    fine=bump(noise(138.,3.5),.00084,.36,incoming('Normal'))
    put(bump(op('SUBTRACT',1.,lip),.0048,.52,fine),p.inputs['Normal'])
    # Keep the network navigable when the film master is opened in the editor.
    seen={}
    def place(n,k):
        if seen.get(n,-1)>=k:return
        seen[n]=k
        for sock in n.inputs:
            if sock.is_linked:place(sock.links[0].from_node,k+1)
    place(next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
    counts={}
    for n,k in seen.items():
        n.location=(790-k*285,390-counts.get(k,0)*440)
        counts[k]=counts.get(k,0)+1
    mat['材质处理']='依据原铺地砖缝宽度、表面磨蚀与回溅条件推演'

def apply(scene,shot):
    west=shot==18
    obj=scene.objects['海晏堂  十字甬道与石庭' if west else '仪庭  御道与偃月河两岸']
    m=obj.data
    if m.attributes.get(LAYER):return
    groups={}
    for f in m.polygons:
        if len(f.vertices)!=4 or f.normal.z<.95:continue
        n=m.materials[f.material_index].name
        if not n.startswith(('洋楼  灰黄方砖',) if west else ('澄浆方砖','御路  长条石')):continue
        c=obj.matrix_world@f.center
        if not west and not (-495<c.y<-454 and abs(c.x-279)<39):continue
        groups.setdefault(f.material_index,[]).append(f.index)
    # Only the isolated north court receives new finishes. The approved gate is untouched.
    assert sum(map(len,groups.values()))>500
    layer=m.attributes.new(LAYER,'FLOAT_VECTOR','CORNER')
    rand=Random(718)
    for slot,polys in sorted(groups.items()):
        coat=m.materials[slot].copy()
        coat.name=m.materials[slot].name+'  '+('池畔' if west else '殿庭')
        finish(coat,west)
        index=len(m.materials);m.materials.append(coat)
        for i in polys:
            f=m.polygons[i];f.material_index=index
            tone=rand.uniform(.87,1.095)
            for j,xy in zip(f.loop_indices,((-1,-1),(1,-1),(1,1),(-1,1))):
                layer.data[j].vector=(*xy,tone)
    m.update()
    print('PAVING',obj.name,len(groups),sum(map(len,groups.values())),flush=True)
