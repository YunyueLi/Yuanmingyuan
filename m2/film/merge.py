# SPDX-License-Identifier: GPL-3.0-or-later
"""Build and reopen the editable M2 master, without rendering.

From the project root, run the commands serially. B points to Blender.
  "$B" -b .work/m1.blend --python-exit-code 1 -P m2/film/merge.py
  PACK=gate,region27,region17 VIEWS=1 "$B" -b project/Wanfang.blend --python-exit-code 1 -P m2/film/merge.py -P web/export.py
  python3 -B m2/film/merge.py --packs

An invocation on the saved master only verifies it. The original project and
the immutable .work/m1.blend are never destinations. The animated water uses
native geometry-node modifiers, without a startup handler, external caches,
script auto-execution, per-frame meshes or live Python dependencies.
"""
from pathlib import Path
from types import SimpleNamespace
import base64
import gzip
import hashlib
import json
import math
import os
import struct
import sys
import wave

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT/'.work/m1.blend'
OUTPUT = ROOT/'project/Wanfang.blend'
AUDIO = HERE.parent/'audio'
MAIN = '万方安和  三园'
GATE = '12  大宫门'
LIONS = ('烧古铜狮  西','烧古铜狮  东')
CORNICE = ('局部精修  筒瓦搭接与滴水','局部精修  斗口与柱箍')
HORSE = ('铜兽首  午马','石衣  午马')
TREE = '内垣  岸槐'
WATER = {18:'海晏堂',19:'大水法'}
OLD = ('水线  正午齐喷','辰首涌泉','水法  自由射流','水法  破碎及溅落')
FLOW = {f'水线  {name}  {kind}' for name in WATER.values() for kind in ('射流','飞沫')}
PLATES = {5:'大宫门',16:'午马',18:'海晏堂',19:'大水法'}
REV = 'M2.1'


def require(ok,*why):
    if not ok:raise RuntimeError(' '.join(map(str,why)))


def source_mix():
    """Use only audio matching the reviewed PCM, even with stale FLAC mtimes."""
    mix=AUDIO/'film90.wav'
    tag=json.loads((AUDIO/'levels.json').read_text())['film90']
    # FLAC STREAMINFO carries the MD5 of decoded interleaved little-endian PCM.
    with wave.open(str(mix),'rb') as w:
        require((w.getnchannels(),w.getframerate(),w.getsampwidth(),w.getnframes())==
                (2,48000,3,4320000),'Expected 90 seconds of 24-bit stereo',mix)
        md5=hashlib.md5()
        sha=hashlib.sha256()
        while block:=w.readframes(65536):
            md5.update(block)
            sha.update(block)
        require(sha.hexdigest()==tag['pcm24_sha256'],'Unexpected film mix',sha.hexdigest())
    flac=ROOT/'sound/圆明园.flac'
    if flac.exists():
        with flac.open('rb') as f:
            head=f.read(42)
        if head.startswith(b'fLaC') and head[26:42]==md5.digest():
            return flac,sha.hexdigest()
    return mix,sha.hexdigest()


def soundtrack(write):
    path,pcm_hash=source_mix()
    cut=bpy.data.scenes[feature.TITLE]
    track=feature.sound_strip(feature.TITLE,2160)
    sound=track.sound
    digest=feature.master_hash(path,2160)
    require(not sound.library,'Cannot repack a linked sound')
    if write:
        if sound.packed_file:sound.unpack(method='REMOVE')
        sound.filepath=str(path)
        sound.pack()
        sound.filepath='//../sound/圆明园'+path.suffix
        cut['原声 PCM SHA256']=pcm_hash
        cut['原声文件 SHA256']=digest
    require(sound.packed_file and not track.mute and track.volume>0,'Missing or muted soundtrack')
    packed=hashlib.sha256(sound.packed_file.data).hexdigest()
    require(cut.get('原声 PCM SHA256')==pcm_hash and packed==cut.get('原声文件 SHA256'),
            'The packed soundtrack does not match the reviewed master')
    if write:require(packed==digest,'Audio pack changed during save')
    print('MIX',sound.filepath,packed,flush=True)


def gate(scene):
    import stage,entrance
    stage.s=scene
    coll=bpy.data.collections[GATE]
    require(all(name in coll.objects for name in (*LIONS,'大宫门  朱扉门钉与举架')),
            'Missing M1 entrance')
    require(any(m and m.name.startswith('旋子') for m in coll.objects['大宫门  朱扉门钉与举架'].data.materials),
            'Expected the rebuilt painted gate')
    ground=[m for m in bpy.data.materials if m.name.startswith(('御路  长条石','御前墁砖'))]
    require(ground,'Missing paving materials')
    if not all(m.get('庭前湿痕') for m in ground):
        require(not any(m.get('庭前湿痕') for m in ground),'Partially updated pavement')
        stage.ground()
        for m in ground:m['庭前湿痕']=REV
    if not all(name in coll.objects for name in CORNICE):
        require(not any(name in coll.objects for name in CORNICE),'Partial cornice')
        entrance.detail()
    if not coll.get('门狮与新槐'):
        require(not any(o.name.startswith(TREE) for o in coll.objects),'Partial court')
        # Take the exact botanical prototype used in the approved full frame.
        templates=[o for o in scene.objects if o.type=='MESH' and not o.hide_render
                   and o.name.startswith(('岸槐','山松')) and o.data.name=='Grove.locust.1.0']
        require(templates,'Missing the M1 foliage template')
        entrance.court(SimpleNamespace(objects=templates))
        for obj in coll.objects:
            if not obj.name.startswith(TREE):continue
            for m in obj.data.materials:
                if m and m.name.startswith('槐叶  双面透光'):m.name='Flora  '+m.name
            obj['植栽']='按院墙遮映关系推演的槐树，非逐株历史定位。'
        coll['门狮与新槐']=REV


def sculpture():
    import horse_sculpt
    head,robe=horse_sculpt.enhance()
    for obj in (head,robe):
        me=obj.data
        if me.get('三园顶点色'):continue
        # Retain the tint and chased metal rims of the Cycles casting. Reduce
        # the legacy vertex-scale patina. The browser supplies the fine oxide.
        col=me.color_attributes['Pigment']
        require(col.domain=='POINT',obj.name,'needs point colour')
        tab=np.array([mat.diffuse_color[:] for mat in me.materials],dtype='f4')
        mi=np.empty(len(me.polygons),'i4')
        n=np.empty_like(mi)
        v=np.empty(len(me.loops),'i4')
        me.polygons.foreach_get('material_index',mi)
        me.polygons.foreach_get('loop_total',n)
        me.loops.foreach_get('vertex_index',v)
        rgba=np.empty((len(me.vertices),4),'f4')
        col.data.foreach_get('color',rgba.ravel())
        slots=np.zeros(len(rgba),'i4')
        slots[v]=np.repeat(mi,n)
        strength=.26 if obj==head else .17
        rgba[:,:3]=rgba[:,:3]*strength+tab[slots,:3]*(1-strength)
        col.data.foreach_set('color',rgba.ravel())
        me['三园顶点色']=REV
        me.update()
    return head


class Field:
    """Small native GN field graph with shared groups for the two sites."""
    def __init__(self,spray):
        name='水法  '+('飞沫与落点' if spray else '射流行波')
        self.group=bpy.data.node_groups.new(name,'GeometryNodeTree')
        ui=self.group.interface
        for side in ('INPUT','OUTPUT'):
            ui.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
        self.group.is_modifier=True
        self.link=self.group.links.new
        self.rows={}
        t=self.node('GeometryNodeInputSceneTime',0).outputs['Seconds']
        if spray:
            # B(a)=B0+v*a+g*a². The rotating normal aligns the breakup
            # with the tangent. The last fifth are impact splashes and
            # have zero transverse spread. The input stays editable.
            a=self.attr('Age')
            b=self.math('FRACT',self.math('ADD',a,self.math('MULTIPLY',t,self.attr('Rate'))))
            gain=self.math('MINIMUM',1.,self.math('MINIMUM',self.math('MULTIPLY',b,26.),
                           self.math('MULTIPLY',self.math('SUBTRACT',1.,b),28.)))
            v=self.attr('Initial',True)
            grav=self.scale(self.attr('Falling',True),b)
            trajectory=self.add(self.attr('Origin',True),self.scale(self.add(v,grav),b))
            axis=self.math('NORMALIZE',self.add(v,self.add(grav,grav)),vector=True)
            cross=self.math('CROSS_PRODUCT',axis,self.attr('Transverse',True),vector=True)
            normal=self.math('NORMALIZE',cross,vector=True)
            direction=self.add(self.attr('Azimuth',True),self.scale(normal,self.attr('Inclination')))
            width=self.math('ADD',self.attr('Radius'),self.math('MULTIPLY',b,self.math('ADD',
                                self.attr('Scatter'),self.math('MULTIPLY',b,self.attr('Contract')))))
            scattered=self.add(trajectory,self.scale(direction,width))
            ball=self.attr('Droplet',True)
            axial=self.math('DOT_PRODUCT',axis,ball,vector=True)
            drop=self.add(ball,self.scale(axis,self.math('MULTIPLY',axial,1.08)))
            offset=self.add(scattered,self.scale(drop,gain))
        else:
            def wave(label,speed,vector):
                a=self.attr(label)
                b=self.math('SUBTRACT',a,self.math('MULTIPLY',t,speed))
                diff=self.math('SUBTRACT',self.math('SINE',b),self.math('SINE',a))
                return self.scale(self.attr(vector,True),diff)
            offset=self.add(wave('Phase',54.,'Amplitude'),wave('Ripple',78.,'Radial'))
        x=round(offset.node.location.x/210)+1
        obj=self.node('NodeGroupInput',x-1)
        out=self.node('GeometryNodeSetPosition',x)
        self.link(obj.outputs['Geometry'],out.inputs['Geometry'])
        self.link(offset,out.inputs['Offset'])
        self.link(out.outputs['Geometry'],self.node('NodeGroupOutput',x+1).inputs['Geometry'])

    def node(self,kind,col):
        n=self.group.nodes.new(kind)
        n.location=(210*(col+1),-260*self.rows.get(col,0))
        self.rows[col]=self.rows.get(col,0)+1
        return n

    def attr(self,name,vector=False):
        node=self.node('GeometryNodeInputNamedAttribute',0)
        node.data_type='FLOAT_VECTOR' if vector else 'FLOAT'
        node.inputs['Name'].default_value=name
        return node.outputs['Attribute']

    def math(self,op,*values,vector=False):
        x=max(round(v.node.location.x/210) for v in values if hasattr(v,'node'))
        n=self.node('ShaderNodeVectorMath' if vector else 'ShaderNodeMath',x)
        n.operation=op
        for i,v in enumerate(values):
            sock=n.inputs['Scale'] if op=='SCALE' and i==1 else n.inputs[i]
            if hasattr(v,'node'):self.link(v,sock)
            else:sock.default_value=v
        return n.outputs['Value'] if op=='DOT_PRODUCT' else n.outputs[0]

    def scale(self,v,f):return self.math('SCALE',v,f,vector=True)
    def add(self,a,b):return self.math('ADD',a,b,vector=True)


def field(mesh,name,x,vector=False):
    a=np.asarray(x,dtype='f4').ravel()
    require(len(a)==len(mesh.vertices)*(3 if vector else 1) and np.isfinite(a).all(),name,'invalid field')
    attr=mesh.attributes.new(name=name,type='FLOAT_VECTOR' if vector else 'FLOAT',domain='POINT')
    attr.data.foreach_set('vector' if vector else 'value',a)


def animate(flow,clock):
    """Bake local velocity and timing attributes once, never a frame cache."""
    a=flow.fraction*flow.d+flow.offset-clock
    envelope=flow.grow*(1.-flow.fraction**7)
    count=flow.theta.shape[2]
    field(flow.skin,'Phase',np.repeat(54*a,count,axis=1))
    field(flow.skin,'Ripple',78*a[:,:,None,:]+3*flow.theta)
    field(flow.skin,'Amplitude',np.repeat(.137*flow.r*flow.u*envelope,count,axis=1),True)
    field(flow.skin,'Radial',.118*flow.filament*(envelope*flow.radius)[:,:,None,:],True)
    age=(flow.phase+clock/flow.d)%1.
    velocity=np.repeat(flow.d*flow.v,flow.N,axis=1)
    falling=np.repeat(.5*flow.d**2*flow.g,flow.N,axis=1)
    origin=np.repeat(flow.p,flow.N,axis=1)
    radial=np.repeat(flow.r*.92,flow.N,axis=1)
    scatter=flow.d*flow.speed*.81
    contract=flow.d*flow.speed*(-.48)
    k=int(flow.N*.78)
    w=2*flow.down/9.81
    kick=flow.speed*np.concatenate((np.cos(flow.az),np.sin(flow.az),flow.az*0),axis=2)
    kick[:,:,2:3]=flow.down
    origin[:,k:]=flow.q
    velocity[:,k:]=(kick*w)[:,k:]
    falling[:,k:]=(.5*w**2*flow.g)[:,k:]
    radial[:,k:]=scatter[:,k:]=contract[:,k:]=0
    for name,data,vec in [('Age',age,False),('Rate',np.ones_like(age)/flow.d,False),
                          ('Radius',radial,False),('Scatter',scatter,False),('Contract',contract,False),
                          ('Inclination',np.sin(flow.az),False),('Azimuth',np.cos(flow.az)*flow.u,True),
                          ('Transverse',np.repeat(flow.u,flow.N,axis=1),True),
                          ('Initial',velocity,True),('Falling',falling,True)]:
        field(flow.spray,name,np.repeat(data,6,axis=1),vec)
    rest=flow.coords(clock)[1]
    field(flow.spray,'Origin',np.repeat(origin.reshape(-1,3),6,axis=0)-rest,True)
    field(flow.spray,'Droplet',flow.rad[:,:,None,:]*flow.unitball[None,None,:,:],True)


def fountains(scene):
    import plumes
    coll=bpy.data.collections[plumes.COL]
    for obj in scene.objects:
        if obj.name.startswith(OLD):obj.hide_render=obj.hide_viewport=True
    if FLOW.issubset(coll.objects.keys()):return
    require(not FLOW.intersection(coll.objects.keys()),'Incomplete M2 water')
    nodes=[Field(False).group,Field(True).group]
    total=0
    for shot,key in WATER.items():
        water=plumes.Flow(shot)
        clock=.074
        water.update(clock)
        animate(water,clock)
        total+=len(water.p)
        for i,(me,kind) in enumerate(((water.skin,'射流'),(water.spray,'飞沫'))):
            obj=next(o for o in coll.objects if o.data==me)
            obj.name=me.name=f'水线  {key}  {kind}'
            obj['喷口数']=len(water.p)
            obj['水法说明']='正午齐喷演示。射流按喷口、落点与重力推算，水压、雾化和散射为表现性推演。'
            obj.modifiers.new('水法  时序','NODES').node_group=nodes[i]
    require(total==len(plumes.jets()),'Incomplete nozzle map')


def plates(scene,write):
    for shot,name in PLATES.items():
        p=optics.sample(shot,.5)
        eye,aim,focus=(V(p[k]) for k in ('eye','aim','focus'))
        ob=scene.objects['巡景  '+name]
        c=ob.data
        if write:
            ob.location=eye
            ob.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler()
            ob['朝向目标']=list(aim)
            ob['exposure']=p['ev']
            ob['太阳方位及仰角']=[p['az'],p['el']]
            c.sensor_fit='HORIZONTAL'
            c.sensor_width=36.
            c.lens=p['lens']
            c.clip_start=.018
            c.dof.use_dof=True
            c.dof.focus_object=None
            c.dof.focus_distance=(focus-eye).dot((aim-eye).normalized())
            c.dof.aperture_fstop=p['stop']
            c.dof.aperture_blades=9
        require((ob.location-eye).length<.0005 and (V(ob['朝向目标'])-aim).length<.0005
                and abs(c.lens-p['lens'])<.0005,'Plate mismatch',name)


def lighting(head):
    """Leave the tour, old shorts and original garden entirely free of film lights."""
    import stage
    day,night=(bpy.data.scenes[k] for k in (feature.DAY,feature.NIGHT))
    if all(sc.get('逐镜补光')==REV for sc in (day,night)):return
    require(not any(sc.get('逐镜补光') for sc in (day,night)),'Partial light rig')
    def cue(ob,first,last):
        ob['镜次']=[first,last]
        for frame,off in ((sum(optics.FRAMES[:first-1]),True),
                          (sum(optics.FRAMES[:first-1])+1,False),
                          (sum(optics.FRAMES[:last]),False),
                          (sum(optics.FRAMES[:last])+1,True)):
            ob.hide_render=ob.hide_viewport=off
            ob.keyframe_insert('hide_render',frame=frame)
            ob.keyframe_insert('hide_viewport',frame=frame)
    def mist(first,last,center,size,density):
        key=f'摄影  {first:02d}  局部水汽'
        mat=bpy.data.materials.new(key)
        mat.use_nodes=True
        nt=mat.node_tree
        nt.nodes.clear()
        out=nt.nodes.new('ShaderNodeOutputMaterial')
        air=nt.nodes.new('ShaderNodeVolumeScatter')
        air.location=(-285,0)
        air.inputs['Density'].default_value=density
        air.inputs['Anisotropy'].default_value=.36
        air.inputs['Color'].default_value=(.82,.885,1.,1.)
        nt.links.new(air.outputs[0],out.inputs['Volume'])
        me=bpy.data.meshes.new(key)
        x,y,z=(v/2 for v in size)
        me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
                        (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],
                       [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        me.materials.append(mat)
        me.update()
        ob=bpy.data.objects.new(key,me)
        (night if first==22 else day).collection.objects.link(ob)
        ob.location=center
        ob.display_type='WIRE'
        cue(ob,first,last)
    previous=stage.s
    stage.s=day
    base=V(optics.BELL)
    M=head.matrix_world
    cue(stage.light('檐下回光',base+V((-.44,.18,.15)),base+V((0,0,.12)),.15,.51,2.8,(1.,.842,.659)),1,1)
    cue(stage.light('晓光水影',(11,-27,3.56),(9,-19,3.2),12,3,740,(.84,.876,1.)),2,2)
    cue(stage.light('白石庭反射',(275,-581,4.7),(280,-568,6),16,6,1240,(1,.79,.59)),5,7)
    cue(stage.light('朱窗漏光',(279.35,-457.6,5.9),(279.35,-450.17,6.63),3.8,3.8,70,(1,.806,.594)),8,9)
    cue(stage.light('侧庭天光',M@V((.27,1.7,2.56)),M@V((0,0,1.24)),.47,1.58,131,(1,.823,.62)),16,16)
    cue(stage.light('水面反射',M@V((1.86,-.48,1.71)),M@V((0,0,1.2)),1.2,.8,22,(.73,.845,1)),16,16)
    stage.s=previous
    mist(5,7,(279,-537,15),(175,157,45),.00156)
    for j in (8,9):mist(j,j,(279,-450.4,6),(46,26,15),.0092 if j==8 else .0035)
    mist(16,16,(1649,510,8),(60,65,24),.003)
    mist(17,18,(1649,510,8),(60,65,24),.0014)
    mist(19,19,(1771,510,8),(60,65,24),.0014)
    for j in (2,4,12,13,14,20,21,22):
        x,y,_=optics.sample(j,.5)['eye']
        mist(j,j,(x,y,9),(223,241,40),.00176 if j in (2,4) else .00094)
    for sc in (day,night):
        sc['逐镜补光']=REV
        sc.render.use_motion_blur=False
        sc.render.engine='CYCLES'
        sc.cycles.seed=837
        sc.cycles.use_animated_seed=False
        sc.cycles.use_adaptive_sampling=True
        sc.cycles.use_denoising=True
        sc.cycles.denoiser='OPENIMAGEDENOISE'
        sc.camera.data.clip_start=.018
        sc.camera.data.clip_end=6500.
    bpy.data.scenes[feature.TITLE]['说明']='原景网格、逐镜摄影轨、局部水汽、补光和无损声轨。主景水法使用几何节点，电影特写另按喷口生成高密度水膜与飞沫。'


def verify_motion(scene,streams):
    """Evaluate the actual node trees, including after reopening the file."""
    saved=scene.frame_current,scene.frame_subframe
    def pose(frame):
        scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        result={}
        for o in streams:
            me=o.evaluated_get(graph).data
            require(len(me.vertices)==len(o.data.vertices),'Changed water topology',o.name)
            xyz=np.empty((len(me.vertices),3),'f4')
            me.vertices.foreach_get('co',xyz.ravel())
            require(np.isfinite(xyz).all(),'Invalid coordinates',o.name)
            result[o.name]=xyz[::47].copy()
        return result
    try:
        a=pose(98)
        b=pose(99)
        for name in FLOW:
            dx=float(np.linalg.norm(b[name]-a[name],axis=1).max())
            require(.0001<dx<35.,'Frozen or unbounded node animation',name,dx)
            print('WATER',name,'sampled displacement (m)',round(dx,5),flush=True)
    finally:
        scene.frame_set(saved[0],subframe=saved[1])


def validate(scene):
    import trajectory,membership,xiyang
    require(scene.get('三园合版')==REV,'Wrong data revision')
    owner=membership.index()
    c=bpy.data.collections[GATE]
    for name in CORNICE:
        require(len([o for o in c.objects if o.name.startswith(name)])==1,name,'missing or duplicated')
    trees=[o for o in c.objects if o.name.startswith(TREE)]
    require(len(trees)==5 and len({o.data for o in trees})==1,'Expected five instances of a single tree')
    require(any(m and m.name.startswith('Flora  槐叶') for m in trees[0].data.materials),'Missing canopy material')
    for name in LIONS:
        require(owner[scene.objects[name]]==GATE and scene.objects[name].data.get('Rechased'),name,'unrefined')
    for name in HORSE:
        o=scene.objects[name]
        require(owner[o].startswith('27') and o.get('细雕版本')==3 and o.data.get('三园顶点色'),name,'wrong zoning or finish')
    from zodiac import PORT
    require((scene.objects[HORSE[0]].matrix_world@PORT-V(xiyang.jets()[6][0])).length<.00028,'Moved horse nozzle')
    running=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(('水线 ',*OLD)) and not o.hide_render]
    require({o.name for o in running}==FLOW,'Duplicated or missing water',running)
    for o in running:
        require(owner[o]==xiyang.COL and len(o.modifiers)==1 and o.modifiers[0].node_group and
                len(o.modifiers[0].node_group.links)>10,'Missing water animation',o.name)
    require(sum(o['喷口数'] for o in running if o.name.endswith('射流'))==len(xiyang.jets()),'Missing nozzles')
    verify_motion(scene,running)
    plates(scene,False)
    feature.verify()
    trajectory.verify()
    soundtrack(False)
    print('VERIFIED',len(scene.objects),'objects',len(bpy.data.scenes),'scenes',len(running),'water layers',flush=True)


def merge():
    source=Path(bpy.data.filepath).resolve()
    require(source in (SOURCE,OUTPUT),'Refusing an unrelated input',source)
    s=bpy.data.scenes[MAIN]
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    if source==OUTPUT:
        validate(s)
        return
    before={sc.name for sc in bpy.data.scenes}
    require(not s.get('三园合版'),'Use the unchanged .work/m1.blend')
    require(feature.NATIVE and feature.ROOT==ROOT,'Rebuild the camera manifest with timeline.py')
    source_mix()
    gate(s)
    head=sculpture()
    fountains(s)
    plates(s,True)
    bpy.context.view_layer.update()
    if feature.TITLE in bpy.data.scenes:feature.reconform()
    else:feature.install(s,bpy.data.scenes['万方安和  上灯'])
    lighting(head)
    soundtrack(True)
    feature.notes()
    s['三园合版']=REV
    s['水法']='海晏堂与大水法合计 141 股，水膜与飞沫由几何节点驱动。关闭水法时序修改器可编辑静态水形。'
    require(before.issubset(bpy.data.scenes.keys()),'An existing scene was removed')
    bpy.context.view_layer.update()
    validate(s)
    OUTPUT.parent.mkdir(exist_ok=True)
    temp=OUTPUT.with_name('.Wanfang-'+str(os.getpid())+'.blend')
    bpy.context.preferences.filepaths.save_version=0
    result=bpy.ops.wm.save_as_mainfile(filepath=str(temp),check_existing=False,compress=True,relative_remap=False,copy=True)
    require('FINISHED' in result and temp.stat().st_size>0,'Failed to save',result)
    temp.replace(OUTPUT)
    print('MASTER',OUTPUT,OUTPUT.stat().st_size,flush=True)


def packed(zone):
    """Read one exported pack. Discard each geometry after counting kinds."""
    path=ROOT/'web'/'data'/(zone+'.js')
    raw=path.read_bytes()
    prefix=f'window.loadGarden("{zone}","'.encode()
    require(raw.startswith(prefix) and raw.endswith(b'");'),'Malformed wrapper',path)
    data=gzip.decompress(base64.b64decode(raw[len(prefix):-3],validate=True))
    del raw
    n=struct.unpack_from('<I',data)[0]
    p=n+4
    for name,v,idx,count,lo,hi,norm in json.loads(data[4:p]):
        p+=(6*v+3)&~3
        kinds=set(data[p+3:p+4*v:4])
        p+=4*v
        if norm:p+=(3*v+3)&~3
        p+=((2 if v<=65535 else 4)*idx+3)&~3
        p+=count*48
        yield name,(count,kinds,norm)
    require(p==len(data),'Wrong vertex layout',zone,p,len(data))


def verify_packs():
    gate=dict(packed('gate'))
    heads=dict(packed('region27'))
    west=dict(packed('region17'))
    leaves=[row for key,row in gate.items() if key.startswith('宫垣复叶')]
    require(len(leaves)==1 and leaves[0][0]==5 and 1 in leaves[0][1] and leaves[0][2],'Missing web foliage',leaves)
    for key in CORNICE:require(key in gate and gate[key][2],'Missing smooth web cornice',key)
    for name in LIONS:
        require(name in gate and 2 in gate[name][1] and gate[name][2],'Missing bronze lion',name)
    for key,kind in zip(HORSE,(2,6)):
        row=heads[key+'  近景雕刻']
        require(row[0]==1 and row[1]=={kind} and row[2],'Wrong material ID or normal stream',key,row)
    require(not any(name.startswith((*OLD,'水线  ')) for name in west),'Static web fountain')
    data=json.loads((ROOT/'web/data/world.js').read_text().split('=',1)[1].rstrip(';\n'))
    require(len(data['jets'])==141,'Web nozzle map')
    for shot,key in PLATES.items():
        a,b,f=data['plates'][key]
        p=optics.sample(shot,.5)
        require(math.dist(a,p['eye'])<.0005 and math.dist(b,p['aim'])<.0005 and abs(f-p['lens'])<.0005,'World.js',key)
    print('VERIFIED gate region27 region17',leaves,'and 141 WebGL nozzles')


if __name__=='__main__':
    sys.path[:0]=[str(HERE),str(HERE.parent/'dev'),str(ROOT/'source'),str(ROOT)]
    import optics
    if '--packs' in sys.argv:verify_packs()
    else:
        import bpy,feature,numpy as np
        from mathutils import Vector as V
        merge()
