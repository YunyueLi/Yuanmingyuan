# SPDX-License-Identifier: GPL-3.0-or-later
"""Real-world surface scans for Cycles. Keep all earlier pigment, wear and bump inputs."""
import bpy,base64,json
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
# tile span (m), average linear luminance, colour fraction, added relief (m), roughness fraction
RECIPE={
 'wood':(.74,.036,.26,.00048,.12),
 'bark':(1.,.043,.77,.016,.44),
 'stone':(1.82,.36,.72,.016,.41),
 'ashlar':(1.02,.36,.27,.0024,.23),
 'grass':(2.8,.25,.86,.027,.48),
 'ceramic':(.92,.36,.14,.00051,.12)
}
def kind(name):
    if 'Cortex' in name:return 'bark'
    # A fresh build grades the fan lakes before installing surface scans.
    # In an incremental build the same shader is copied from the grass bank
    # with its scan group already wired. install() skips that case below.
    if name.startswith('扇面湖  从滩地到园外田野'):return 'grass'
    if '湿土与苔地' in name or '覆土' in name or '松下壤' in name:return 'grass'
    if any(w in name for w in ('叠石','层理石','湖石','水蚀石','花岗石')):return 'stone'
    if any(w in name for w in ('琉璃','釉瓦','鱼子绿釉','布瓦')):return 'ceramic'
    if any(w in name for w in ('花梨','檀','木','油饰','髹','地板','桥板','舷板','官红','青黛','漆','坐板','横铺板')):return 'wood'
    if ('石' in name or '砖' in name or '阶沿' in name) and '石青' not in name:return 'ashlar'
def scan_group(key,pics):
    span,mean,amount,depth,rough=RECIPE[key]
    tree=bpy.data.node_groups.new('表面  '+key,'ShaderNodeTree')
    link=tree.links.new
    def node(t,x,y):
        a=tree.nodes.new(t if t.startswith('Node') else 'ShaderNode'+t);a.location=(x,y);return a
    for side in ['INPUT','OUTPUT']:
        for nm,ty in [('Pigment','Color'),('Roughness','Float'),('Normal','Vector')]:
            sock=tree.interface.new_socket(name=nm,in_out=side,socket_type='NodeSocket'+ty)
            if nm=='Normal' and side=='INPUT':sock.hide_value=True
    src=node('NodeGroupInput',-530,480).outputs;out=node('NodeGroupOutput',610,120).inputs
    coord=node('TexCoord',-1030,25);scale=node('VectorMath',-828,25);scale.operation='SCALE'
    link(coord.outputs['Object'],scale.inputs[0]);scale.inputs['Scale'].default_value=1/span
    def sample(typ,y):
        t=node('TexImage',-618,y);t.image=pics[('stone' if key in ('ashlar','ceramic') else key)+typ]
        t.projection='BOX';t.projection_blend=.21;link(scale.outputs[0],t.inputs[0]);return t.outputs[0]
    hue=sample('C',225);scatter=sample('R',-105)
    gray=node('RGBToBW',-293,162);link(hue,gray.inputs[0])
    factor=node('Math',-104,153);factor.operation='MULTIPLY';factor.inputs[1].default_value=1/mean;link(gray.outputs[0],factor.inputs[0])
    mul=node('MixRGB',184,416);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=amount
    link(src[0],mul.inputs[1]);link(factor.outputs[0],mul.inputs[2]);link(mul.outputs[0],out[0])
    roughen=node('MixRGB',184,125);roughen.inputs[0].default_value=rough
    link(src[1],roughen.inputs[1]);link(scatter,roughen.inputs[2]);link(roughen.outputs[0],out[1])
    relief=node('Bump',184,-149);relief.inputs['Strength'].default_value=.54;relief.inputs['Distance'].default_value=depth
    link(gray.outputs[0],relief.inputs['Height']);link(src[2],relief.inputs['Normal']);link(relief.outputs[0],out[2])
    return tree
def install():
    data=json.loads((ROOT/'web/surfaces.js').read_text().split('=',1)[1].rstrip(';'))
    pics={};groups={k:bpy.data.node_groups['表面  '+k] for k in RECIPE if '表面  '+k in bpy.data.node_groups};count=0
    (ROOT/'.work').mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=ROOT/'.work') as tmp:
        for key,payload in data.items():
            if key.endswith('N'):continue
            if '实采  '+key in bpy.data.images:
                pics[key]=bpy.data.images['实采  '+key];continue
            f=Path(tmp)/(key+'.jpg');f.write_bytes(base64.b64decode(payload))
            pic=pics[key]=bpy.data.images.load(str(f));pic.name='实采  '+key
            if key.endswith('R'):pic.colorspace_settings.name='Non-Color'
            pic.pack();pic.filepath_raw='//scans/'+f.name
    for mat in bpy.data.materials:
        key=kind(mat.name)
        if not key or not mat.node_tree:continue
        nt=mat.node_tree
        if mat.name.startswith('扇面湖  从滩地到园外田野'):
            # fanlake._mix has two Principled shaders. The apron is input 2,
            # the grass bank is input 1, independent of node insertion order.
            mix=next(n for n in nt.nodes if n.type=='MIX_SHADER')
            p=mix.inputs[1].links[0].from_node
            assert p.type=='BSDF_PRINCIPLED',mat.name
        else:
            p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not p or any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('表面  ') for n in nt.nodes):continue
        if key not in groups:groups[key]=scan_group(key,pics)
        g=nt.nodes.new('ShaderNodeGroup');g.node_tree=groups[key];g.location=(p.location.x-185,p.location.y+325)
        for i,n in enumerate(['Base Color','Roughness','Normal']):
            s=p.inputs[n]
            if s.links:nt.links.new(s.links[0].from_socket,g.inputs[i])
            elif i==2:
                geo=nt.nodes.new('ShaderNodeNewGeometry');geo.location=(g.location.x-207,g.location.y+120)
                nt.links.new(geo.outputs['Normal'],g.inputs[i])
            else:g.inputs[i].default_value=s.default_value
            nt.links.new(g.outputs[i],s)
        count+=1
    print('SCAN GROUPS',list(groups),count,flush=True)
