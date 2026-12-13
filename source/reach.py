# SPDX-License-Identifier: GPL-3.0-or-later
"""Measured modern relief outside the model. No aerial photographs or background cards.
The central hole is sewn to the ordered perimeter of the existing local relief.
See research/西山地形.md and research/园外田野.md for limits of the interpretation.
"""
from pathlib import Path
from math import pi,sin,cos
from random import Random
import numpy as np
from atlas import terrain
BASE=Path(__file__).resolve().parents[1]/'atlas'
LABEL='08  京西  海淀至西山'
GROVES='34  远郊  林缘与堤柳'
WEST='京西山水'
# Approximate outline to distinguish the basin of Qingyi Yuan against the foothills.
# Long causeway and two interruptions to show the separated waters, no guessed buildings.
KUNMING=[(-2050,-770),(-1750,-900),(-1410,-820),(-1200,-920),(-1140,-1100),
 (-1220,-1580),(-1330,-1920),(-1470,-2330),(-1390,-2710),(-1780,-2570),(-2210,-2420),
 (-2410,-2230),(-2520,-1890),(-2660,-1770),(-2780,-1530),(-2810,-1310),(-2710,-1100),
 (-2570,-1020),(-2410,-1160),(-2220,-880)]
DIKE=[(-2180,-810),(-2260,-1180),(-2150,-1420),(-1990,-1760),(-1840,-2020),(-1870,-2500)]
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3.-2*t)
def ring(x,y,points,closed=True):
    d=np.full_like(x,1e15,dtype=float);inside=np.zeros(x.shape,bool)
    for (a,b),(c,e) in zip(points,points[1:]+points[:int(closed)]):
        u,v=c-a,e-b
        if v:inside^=((b>y)!=(e>y))&(x<a+(y-b)*(u/v))
        t=np.clip(((x-a)*u+(y-b)*v)/max(.0001,u*u+v*v),0,1)
        d=np.minimum(d,(x-a-u*t)**2+(y-b-v*t)**2)
    return np.sqrt(d)*np.where(inside&closed,-1.,1.)
def shore(x,y):
    d=np.full(x.shape,3000.)
    i=(x< -760)&(x> -3360)&(y< -388)&(y> -3220)
    a,b=x[i],y[i]
    edge=ring(a,b,KUNMING)
    bank=ring(a,b,DIKE,False)
    island=np.hypot((a+1570)*.89,(b+1580)*1.16)
    d[i]=np.maximum.reduce((edge,16-bank,85-island))
    return d
def sample(grid,x,y):
    xs,ys,z=grid
    u=np.clip((x-xs[0])/(xs[1]-xs[0]),0,len(xs)-1.001)
    v=np.clip((y-ys[0])/(ys[1]-ys[0]),0,len(ys)-1.001)
    i=u.astype('i4');j=v.astype('i4');u=u-i;v=v-j
    return (z[j,i]*(1-u)+z[j,i+1]*u)*(1-v)+(z[j+1,i]*(1-u)+z[j+1,i+1]*u)*v
def height(grid,x,y,coast):
    z=sample(grid,x,y)
    # Flatten the water, make an actual lakebed, restore the low dike.
    z=(1.-smooth((coast-12.)/134.))*(6.10+1.95*np.tanh(coast*.089))+smooth((coast-12.)/134.)*z
    return z
def fringe(x,y):
    out=np.full(x.shape,9999.)
    for p in terrain.CONTROLS['precincts'].values():out=np.minimum(out,ring(x,y,p))
    return out
def colours(x,y,z,d):
    # Vary meadow blocks, align traces of plots only where the historical
    # agricultural landscape is documented. These are not cadastral boundaries.
    u=x+.108*y+21*np.sin(y*.0021)+38*np.sin(x*.0029+y*.00066)
    v=y-.108*x+19*np.sin(x*.00335)+22*np.sin(y*.0027)
    row=np.floor(v/117.)
    f=u/64.+.33*np.sin(row*2.77)
    tint=np.mod(np.sin(np.floor(f)*234.4+row*167.71)*109.92,1.)
    crop=((x< -450)&(x> -1180)&(y< -1570)&(y> -2600))|((x< -440)&(x> -3750)&(y< -2180)&(y> -3880))|((x< -2630)&(x> -3970)&(y< -825)&(y> -2210))|((x>2220)&(x<3850)&(y> -270)&(y<1630))
    a=.5+.18*np.sin(x*.005-y*.003)+.22*np.sin(y*.008+np.sin(x*.011))+.13*np.cos(y*.038+x*.041)
    c=np.where(crop&(z<19.),tint*.86+.21*a,.16*tint+.76*a)
    fibres=.87+.075*np.sin(u*.032+np.cos(v*.027))+.049*np.sin(x*.16+y*.08)
    shade=np.stack((.059+c*.162,.091+c*.15,.036+.027*c),-1)*fibres[...,None]
    high=smooth((z-15)/68)[...,None]
    wood=np.stack((.034+.037*a,.077+.041*c,.043+.025*c),-1)
    shade=shade*(1-high)+wood*high
    return shade*(.72+.28*smooth((d+5.)/32.))[...,None]
def dem():
    with np.load(BASE/'western.npz',allow_pickle=False) as data:return tuple(data[k] for k in ('x','y','z'))
def meshdata(grid,boundary):
    a,b,c=boundary[np.argsort(np.arctan2(boundary[:,1]+214.5,boundary[:,0]-1014.5))].T
    # Expand a rectangle rather than stretch a disk, sampling the original 30 m
    # grid densely near the viewer and progressively more sparsely near the limit.
    t=np.r_[np.arange(0,1400,15),np.arange(1400,3200,30),np.arange(3200,6800,72),np.arange(6800,10600,120),np.arange(10600,20200,206),21000.][:,None]
    dx=np.where(a<1014.5,t,np.minimum(t,5100+np.maximum(0,t-5100)*.34))
    dy=np.where(b> -214.5,t*.98,np.minimum(t,5100+np.maximum(0,t-5100)*.41))
    x=a+dx*(a-1014.5)/1514.5
    y=b+dy*(b+214.5)/1034.5
    coast=shore(x,y)
    h=height(grid,x,y,coast);k=smooth((t+14)/850);k[0]=0
    z=(1-k)*(c+(1-c)*smooth(t/152.))+k*h
    # Keep outlying depressions separate from the lake plane. This prevents
    # the edges of the rectangular water mesh from showing in aerial views.
    on_rim=(x< -990)&(x> -2980)&(y< -617)&(y> -2860)&(coast>8)
    z=np.where(on_rim,np.maximum(z,7.28),z)
    vertices=np.stack((x,y,z),-1).astype('f4')
    colour=colours(x,y,z,coast).astype('f4')
    return vertices,colour
def surface(name,V,cols,mat,group):
    import bpy
    rows,cols_n=V.shape[:2]
    idx=np.arange(rows*cols_n,dtype='i4').reshape(rows,cols_n)
    a=idx[:-1];b=idx[1:]
    quads=np.stack((a,b,np.roll(b,-1,axis=1),np.roll(a,-1,axis=1)),axis=2).reshape(-1,4)
    m=bpy.data.meshes.new(name)
    m.vertices.add(V.size//3);m.vertices.foreach_set('co',V.ravel())
    m.loops.add(quads.size);m.loops.foreach_set('vertex_index',quads.ravel())
    m.polygons.add(len(quads));m.polygons.foreach_set('loop_start',np.arange(0,quads.size,4,dtype='i4'))
    m.polygons.foreach_set('use_smooth',np.ones(len(quads),dtype='?'))
    m.update(calc_edges=True)
    color=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
    color.data.foreach_set('color',np.column_stack((cols.reshape(-1,3),np.ones(V.size//3,'f4'))).ravel())
    m.color_attributes.active_color=color
    m.materials.append(mat)
    ob=bpy.data.objects.new(name,m);group.objects.link(ob)
    ob['依据']='atlas/western.npz，现状地形。相对零点、园缘过渡和清代地被为推演。'
    return ob
def soil():
    import bpy
    mat=bpy.data.materials.new('京西  田畴与山色');mat.use_nodes=True
    mat.diffuse_color=(.097,.138,.057,1.)
    nt=mat.node_tree;link=nt.links.new
    p=nt.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.91
    def node(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind);n.location=x,y
        return n
    vc=node('VertexColor',-950,440);vc.layer_name='Pigment'
    tc=node('TexCoord',-1290,0)
    n=node('TexNoise',-1000,60);n.inputs['Scale'].default_value=.018;n.inputs['Detail'].default_value=8
    link(tc.outputs['Object'],n.inputs[0])
    ramp=node('ValToRGB',-710,140)
    for e,t,col in zip(ramp.color_ramp.elements,[.28,.71],[.44,1.48]):e.position=t;e.color=(col,col,col,1)
    link(n.outputs[0],ramp.inputs[0])
    mix=node('MixRGB',-410,160);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.9
    link(vc.outputs[0],mix.inputs[1]);link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],p.inputs[0])
    bump=node('Bump',-440,-90);bump.inputs['Distance'].default_value=.96;bump.inputs['Strength'].default_value=.44
    link(n.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
    return mat

def belts(col,land,skirt):
    """Place crowns along the lake, edges of orchards, old fields, windbreaks.
    Use the real triangulated ground for roots. Keep the three gardens clear.
    """
    from woodland import _Geometry,_material
    import bpy
    r=Random(60325);rand=r.uniform
    groups=[]
    for i in range(860):
        bx=rand(-4020,4150);by=rand(-3120,2910)
        angle=rand(-.16,.21)+(pi/2 if r.random()<.51 else 0)
        if -1780<bx< -340 and -498<by<655 and r.random()<.72:continue
        count=r.randint(4,17)
        step=rand(9,18)
        for j in range(count):
            x=bx+j*step*cos(angle)+r.gauss(0,5);y=by+j*step*sin(angle)+r.gauss(0,5)
            if r.random()<.19:continue
            groups.append((x,y,r.random()))
    # Groves and stands rather than a hard, rectangular border of trees.
    for i in range(300):
        a=r.random()
        x=rand(-880,2820);y=rand(-1540,1280)
        for j in range(r.randint(6,18)):
            groups.append((x+r.gauss(0,41),y+r.gauss(0,25),a))
    for (a,b),(x,y) in zip(DIKE,DIKE[1:]):
        for t in np.arange(.04,1.,14/np.hypot(x-a,y-b)):
            groups.append((a+t*(x-a)+rand(-3,3),b+t*(y-b)+rand(-3,3),.01))
    xy=np.array(groups)
    x,y,kind=xy.T
    boundary=fringe(x,y);water=shore(x,y)
    templates={};mat=_material();n=0
    roots=[]
    # The palace approach, several large lanes and the open ground west of the court.
    for i in np.where((boundary>34)&(water>2)&(~((abs(x-279)<147)&(y< -540)))&(~((abs(x-1592)<132)&(y< -780))))[0]:
        X=float(x[i]);Y=float(y[i])
        base=land if -500<X<2529 and -1249<Y<820 else skirt
        ok,point,N,_=base.ray_cast((X,Y,240.),(0,0,-1.),distance=275.)
        if not ok or N.z<.84 or point.z<.29 or point.z>165:continue
        roots.append((i,point))
    print('Grounded roots',len(roots),flush=True)
    for i,point in roots:
        k=('柳' if water[i]<26. else '松' if point.z>32. else '槐' if kind[i]<.68 else '柏' if kind[i]<.78 else '松')
        v=r.randint(0,4);key=k,v
        if key not in templates:
            geo=_Geometry()
            geo.tree(0,0,k,1.,14928+v)
            templates[key]=geo.finish('郊树  '+k+str(v),mat)
        ob=bpy.data.objects.new('远郊  '+k,templates[key])
        col.objects.link(ob);ob.location=point
        s=rand(.71,1.28);ob.scale=(s,s,s*rand(.78,1.19));ob.rotation_euler.z=rand(-pi,pi)
        n+=1
    col['株数']=n
    print('Outer belts',n,flush=True)
def build():
    import bpy
    from craft import group
    land=bpy.context.scene.objects['三园  地形与河床']
    g=group(LABEL)
    edge=np.array([tuple(v.co) for v in land.data.vertices if v.co.x in (-500,2529) or v.co.y in (-1249,820)])
    assert len(edge)>1000
    V,C=meshdata(dem(),edge)
    mat=soil()
    # Split for frustum / distance culling. The common ring is bit-identical.
    margin(land,mat)
    apron=surface('京西  山前田野',V[:159],C[:159],mat,g)
    surface('京西  西山群峰',V[158:],C[158:],mat,g)
    water=bpy.data.meshes.new('京西  昆明湖')
    water.from_pydata([(-2870,-2770,6.10),(-1075,-2770,6.10),(-1075,-707,6.10),(-2870,-707,6.10)],[],[(0,1,2,3)])
    water.materials.append(bpy.context.scene.objects['三园  水位基面'].data.materials[0])
    o=bpy.data.objects.new('京西  昆明湖',water);g.objects.link(o)
    o['尺度']='远景轮廓与相对水位由文献和地形推演。'
    woods=group(GROVES)
    bpy.context.view_layer.update()
    belts(woods,land,apron)
    for s in bpy.data.scenes:
        if not s.objects.get(land.name):continue
        for c in (g,woods):
            if not s.collection.children.get(c.name):s.collection.children.link(c)
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':a.spaces.active.clip_end=45000
    g['来源']='Mapzen Terrain Tiles / USGS / NOAA. Location © OpenStreetMap contributors. 见 research/西山地形.md'
    bpy.context.view_layer.update()
def margin(land,outer):
    # A continuous field colour across the cartographic boundary. Leave all
    # materials and surface detail in the principal gardens untouched.
    me=land.data
    points=np.empty(len(me.vertices)*3,dtype='f4')
    me.vertices.foreach_get('co',points)
    x,y,z=points.reshape(-1,3).T
    color=colours(x,y,z,shore(x,y))
    weight=smooth((fringe(x,y)-14.)/49.)*smooth((z-.12)/.58)
    attr=me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.column_stack((color,weight)).astype('f4').ravel())
    vi=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',vi)
    mi=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('material_index',mi)
    start=np.empty(len(mi),'i4');me.polygons.foreach_get('loop_start',start)
    cut=np.minimum.reduceat(weight[vi],start)>.045
    mi[cut&(mi==0)]=len(me.materials);me.materials.append(outer)
    me.polygons.foreach_set('material_index',mi);me.update()

def aerial(scene,sky,title):
    """Use Cycles' camera-ray mist pass at full precision, not an image overlay."""
    import bpy
    sky.sun_elevation=22*pi/180;sky.sun_rotation=113*pi/180
    sky.sun_intensity=1.12
    if title in ('三园','京西山水'):
        sky.sun_elevation=(16.7 if title=='三园' else 13.6)*pi/180
        sky.sun_rotation=(115 if title=='三园' else 247)*pi/180
        sky.sun_intensity=.935
        sky.sun_size=pi/180
    dist=scene.world.mist_settings
    dist.start=1550;dist.depth=20700;dist.falloff='QUADRATIC'
    if title=='三园':
        dist.start=1950;dist.depth=4870
    if scene.get('aerial_air'):return
    scene['aerial_air']=True
    scene.view_layers[0].use_pass_mist=True
    nt=bpy.data.node_groups.new('远景大气透视','CompositorNodeTree')
    scene.compositing_node_group=nt;scene.render.use_compositing=True
    nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    out=nt.nodes.new('NodeGroupOutput')
    rl=nt.nodes.new('CompositorNodeRLayers');rl.scene=scene;rl.layer=scene.view_layers[0].name
    mix=nt.nodes.new('ShaderNodeMix');mix.data_type='RGBA';mix.inputs[7].default_value=(.227,.317,.432,1.)
    nt.links.new(rl.outputs['Mist'],mix.inputs[0]);nt.links.new(rl.outputs['Image'],mix.inputs[6])
    nt.links.new(mix.outputs[2],out.inputs[0])
