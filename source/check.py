# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only acceptance checks, run with Blender -b project/Wanfang.blend -P source/check.py."""
from pathlib import Path
import sys, bpy, math, json
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path[0:0]=[str(root/'source'),str(root/'tour'),str(root)]
import film,walk
s=bpy.context.scene
assert s.name=='万方安和  三园'
assert [int(c.name[:2]) for c in walk.cameras(s)]==list(range(1,49))
boat=s.objects['汎舟  小艇']
assert boat.hide_viewport and boat.hide_render and len(boat.vertex_groups)>=8
assert boat['turn_radius_m']<2.10
assert all(im.packed_file or im.source!='FILE' or not im.users for im in bpy.data.images)
assert not bpy.data.libraries
assert len([o for o in s.objects if o.name.startswith('井口天花  团花')])==33
assert len([o for o in s.objects if o.name.startswith('隔扇 ')])==68
assert len([o for o in s.objects if o.type=='MESH' and '  刻字' in o.name])==3
assert len([o for o in s.objects if '板桥' in o.name and o.users_collection[0].name[:2] in ['01','02','03','04','05']])==3
assert all(len(o.data.polygons)>0 for o in s.objects if o.type=='MESH')
assert not [o.name for o in s.objects if not all(math.isfinite(t) for t in o.location)]
print('Static cameras, 33 bays, 68 elevations, three bridges, local meshes and links OK')
stone=s.objects['水下  墙基与四面水涵']
pins=s.objects['水下  柏木钉']
core=s.objects['水下  基心']
assert abs(stone.dimensions.x-44.45)<.02 and abs(stone.dimensions.y-44.45)<.02
assert abs(pins.dimensions.z-1.4)<.002
for i in range(4):
    from mathutils import Matrix
    r=Matrix.Rotation(i*math.pi/2,3,'Z')
    for z,through in [(-1.13,True),(-.55,False),(-1.83,False)]:
        src=r@Vector((-6,-8.96,z))
        direction=r@Vector((1,0,0))
        hits=[o.ray_cast(src,direction,distance=12)[0] for o in (stone,pins,core)]
        assert any(hits)!=through,(i,z,hits)
print('Footing extents, 4 open channels, floor and ceiling checks OK')
walk.check()
ground=s.objects['三园  地形与河床']
pairs=walk.colliders(s)
for title,path in walk.APPROACHES.items():
    result=walk.probe(path,ground,pairs)
    if not result.startswith('PASS'):raise ValueError((title,result))
for title,path in {
    '南廊、佳气迎人、中宇、观妙音':[(8.96,-20.82),(4.48,-20.82),(4.48,-17.92),(0,-17.92),(0,0),(-13.44,0)],
    '屏后窄巷、圆光罩、北一路':[(0,0),(1.84,0),(1.84,4.99),(0,4.99),(0,17.92)],
    '中宇至东南桥':[(0,0),(0,-17.92),(4.48,-17.92),(4.48,-20.82),(20.75,-20.82),(20.75,-18.9),(25.6,-18.9)],
    '中宇至西一路':[(0,0),(-17.92,0),(-17.92,-17.92)],
    '中宇至东北桥':[(0,0),(17.92,0),(17.92,17.92),(29,17.92)],
    '中宇至西北桥':[(0,0),(1.84,0),(1.84,4.99),(0,4.99),(0,17.92),(-17.92,17.92),(-17.92,27.1)],
    '南明间双侧绕屏':[(8.96,-20.82),(4.48,-20.82),(4.48,-16.63),(13.44,-16.63),(13.44,-20.82)],
    '东北板桥至东岸值房':[(18,17.92),(30.97,17.92),(30.97,13.7),(36.90,13.7),(36.90,19.4)],
    '院中至东抱厦':[(36.90,19.4),(40.55,19.4),(40.55,24.5),(40.55,26.1),(44.62,26.1),(44.62,24.5),(46.45,24.5)],
    '院中至茶桌':[(36.9,19.4),(43.85,19.4),(43.85,26.2)],
    '西值房两间':[(36.9,19.4),(36.9,16.95),(34.12,16.95),(34.12,19.85),(36.9,19.85)],
    '南值房':[(36.9,19.4),(44.15,19.4),(44.15,16.79)]
}.items():
    result=walk.probe(path,ground,pairs)
    print(title,result,flush=True)
    assert result.startswith('PASS'),(title,result)
for title,result in walk.water_probes(ground).items():
    assert result.startswith('PASS'),(title,result)
skiff=walk.Skiff(s)
try:
    skiff.place((8.96,-28.6,1.2),-math.pi/2)
    assert skiff.obj.data==boat.data and skiff.obj.hide_render
    assert abs(skiff.obj.rotation_euler.z-math.pi/2)<.001
finally:
    skiff.remove()
assert '汎舟  漫游临时实例' not in s.objects
clip=bpy.data.scenes['水殿  剪辑']
assert {ob for ob in s.objects if ob.type=='MESH'}.issubset(set(clip.objects))
assert clip.frame_start==1 and clip.frame_end==sum(r[1] for r in film.TAKES)
bpy.context.window.scene=clip
frame=1
for title,n,eye1,eye2,look1,look2,lens,fstop,ev in film.TAKES:
    for offset,eye in ((0,eye1),(n-1,eye2)):
        clip.frame_set(frame+offset)
        assert (clip.camera.location-Vector(eye)).length<.001,(title,offset)
        assert abs(clip.camera.data.lens-lens)<.001
        assert abs(clip.cycles.film_exposure-2**ev)<.005
    print(title,frame,frame+n-1,'OK')
    frame+=n
night=bpy.data.scenes['万方安和  上灯']
bpy.context.window.scene=night
assert night.frame_start==361 and night.frame_end==456
assert sum(o.type=='LIGHT' and not o.name.startswith('正觉  亭窗漫射') for o in night.objects)==35
temple_fill=[o for o in night.objects if o.type=='LIGHT' and o.name.startswith('正觉  亭窗漫射')]
assert len(temple_fill)==2 and all(o.data.type=='AREA' and o.data.use_custom_distance and
        0<o.data.cutoff_distance<10 and s.objects.get(o.name)==o for o in temple_fill)
assert night.objects['南池  暮舟'].data==boat.data
for frame,pt in [(361,(19.48,-35.1,1.76)),(456,(21.46,-34.12,2.14))]:
    night.frame_set(frame)
    assert (night.camera.location-Vector(pt)).length<.001
    assert abs(night.cycles.film_exposure-2**3.55)<.005
editor=bpy.data.scenes['水殿  全片'].sequence_editor
assert sorted((t.left_handle,t.right_handle,t.scene.name) for t in editor.strips if t.type=='SCENE')==[(1,361,clip.name),(361,457,night.name)]
audio=[t for t in editor.strips if t.type=='SOUND']
if audio:
    assert len(audio)==1 and audio[0].sound.packed_file and audio[0].left_handle==1 and audio[0].right_handle==457
    print('Packed soundtrack verified',audio[0].sound.packed_file.size)
else:print('Silent rebuild, no sound strip.')
print('Evening rig, boat, 35 lamps, two temple window lights and two linked scene strips OK')
bpy.context.window.scene=s
light=walk._light
w=bpy.context.window
s=w.scene
v=next(a.spaces.active for a in w.screen.areas if a.type=='VIEW_3D')
proof=light.Proof(w,v)
vis=s.view_settings.exposure
boat=walk.Skiff(s)
for withboat in [False,True]:
    if withboat:boat.place((8.96,-28.6,1.2),0)
    for mode in (light.DAY,light.DUSK,light.DAY,light.DUSK):
        assert proof.show(mode,walk.START,boat.obj)
        assert w.scene.name==mode
        if withboat:assert w.scene.objects[boat.obj.name]==boat.obj
        if mode==light.DUSK:assert w.scene.objects['南池  暮舟'].hide_get()==withboat
        print(v.shading.type,w.scene.name,w.scene.cycles.device,w.scene.view_settings.exposure,withboat)
        proof.adjust(-.5)
    proof.close()
    assert abs(s.view_settings.exposure-vis)<1e-5
    assert v.shading.type=='SOLID' and w.scene==s
    assert bpy.data.scenes[light.DUSK].objects.get('汎舟  漫游临时实例')==None
    assert s.cycles.preview_samples==1024
    boat.remove()
print('Walk, day and dusk round trips verified')
long=bpy.data.scenes['入苑  三园游线']
assert long.frame_end==1500 and len(long.timeline_markers)==14
assert sorted((o.left_handle,o.right_handle) for o in long.sequence_editor.strips if o.type=='SCENE')==[(1,1357),(1357,1501)]
assert any(o.type=='SOUND' and o.sound.packed_file for o in long.sequence_editor.strips)
for k in range(12,26):
    assert any(c.name.startswith(str(k)) for c in s.collection.children),k
assert len(next(c for c in s.collection.children if c.name.startswith('25')).objects)==7
assert all(bpy.data.objects.get('巡景  '+name) for name in ['檐铃','铜铎云纹'])
assert len([pic for pic in bpy.data.images if pic.name.startswith('实采') and pic.packed_file])==8
for index,(name,seconds,a,b,lens,eve,ev) in enumerate(json.loads((root/'source/itinerary.json').read_text())):
    scene=bpy.data.scenes['入苑  南池入夜' if eve else '入苑  三园日景']
    if bpy.context.window.scene!=scene:bpy.context.window.scene=scene
    first=scene.timeline_markers[name].frame
    for t,loc in [(first,a),(first+round(seconds*24)-1,b)]:
        scene.frame_set(t)
        assert abs(scene.camera.data.lens-lens)<.01,(name,t,scene.camera.data.lens,lens)
        assert (scene.camera.location-Vector(loc[:3])).length<.001,(name,t,scene.camera.location,loc)
for title,count in [('云龙勾头',324),('如意滴水',320),('椽头栀花',324)]:
    pieces=[o for o in s.objects if o.name.startswith('海岳  '+title)]
    assert len(pieces)==count and len({o.data for o in pieces})==1,(title,len(pieces))
bpy.context.window.scene=s
print('Courtyard and film camera checks complete.')

import trajectory
trajectory.verify()
import feature
feature.verify()
assert bpy.data.scenes['行人步态'].get('traveller_source')=='source/traveller.py' 
spring=bpy.data.scenes['听泉  剪辑']
assert spring.frame_end==768 and len(spring.timeline_markers)==8
assert any(o.type=='SOUND' and o.sound.packed_file and o.right_handle==769 for o in spring.sequence_editor.strips)
groups={int(c.name[:2]):c for c in s.collection.children if c.name[:2].isdigit()}
for number in range(26,34):assert len(groups[number].all_objects)>0
moving=[ob for ob in groups[28].all_objects if ob.name.startswith('机汲')]
assert len(moving)==14
wheel=next(ob for ob in moving if '主盘' in ob.name)
pistons=[ob for ob in moving if '提杆' in ob.name]
s.frame_set(1);z0=[ob.location.z for ob in pistons]
s.frame_set(108);assert abs(wheel.rotation_euler.z-1.07)<.0001
assert max(abs(ob.location.z-a) for ob,a in zip(pistons,z0))>.12
assert all(d.driver.is_valid for ob in moving for d in ob.animation_data.drivers)
s.frame_set(1)
print('14 moving components and sound strips validated')

# The local terrain and the two rings of western relief share all join vertices.
field=s.objects['京西  山前田野']
ranges=s.objects['京西  西山群峰']
water=s.objects['京西  昆明湖']
assert all(obj.name in groups[8].objects for obj in (field,ranges,water))
assert s.objects['巡景  京西山水'].data.clip_end>38000
assert all(abs(v.co.z-6.10)<.00001 for v in water.data.vertices)
assert 0<len(groups[34].objects)==groups[34]['株数']
edge={tuple(v.co) for v in s.objects['三园  地形与河床'].data.vertices
      if v.co.x in (-500,2529) or v.co.y in (-1249,820)}
n=len(edge)
assert n==1360,n
assert edge=={tuple(field.data.vertices[i].co) for i in range(n)}
assert all(field.data.vertices[len(field.data.vertices)-n+i].co==ranges.data.vertices[i].co for i in range(n))
print('Western relief: both joins verified,',n,'points each,',len(groups[34].objects),'trees')

# Every retaken photograph should still launch into the original lens and location.
import districts
for title,p,q,lens,ev in districts.SITES:
    if title not in ('正大光明','殿内宝座','方壶胜境','京西山水'):continue
    cam=s.objects['巡景  '+title]
    assert abs(cam.data.lens-lens)<.0001
    assert (cam.location-Vector(p)).length<.001
    assert ((cam.matrix_world.to_quaternion()@Vector((0,0,-1)))-(Vector(q)-Vector(p)).normalized()).length<.0001
    assert abs(cam['exposure']-ev)<.0001
print('Lenses, sightlines, positions and exposures of four plates verified')

# New districts are inserts into one shared TIN. Read only saved objects.
# In particular do not import temple.py, whose module-level declarations
# instantiate Blender materials. Its literal VIEWS and WALK are data.
import ast
import numpy as np
import fanlake, inscription

def constants(file,*keys):
    node=ast.parse((root/'source'/file).read_text(encoding='utf-8'))
    return {target.id:ast.literal_eval(stmt.value)
            for stmt in node.body if isinstance(stmt,ast.Assign)
            for target in stmt.targets if isinstance(target,ast.Name) and target.id in keys}

temple_data=constants('temple.py','VIEWS','WALK')
def sanctuary(x,y,z=0.):
    theta=math.radians(3.2)
    return (1339.5+math.cos(theta)*x-math.sin(theta)*y,-931.+math.sin(theta)*x+math.cos(theta)*y,z)

def check_areas():
    assert groups[35].get('扇面已成') and groups[36].get('中路建成')
    assert groups[37].get('御道草丛') and s.get('枝叶校合_2')
    for number in (35,36,37):
        c=groups[number]
        assert c.objects and not c.hide_render and not c.hide_viewport,c.name
        for scene in bpy.data.scenes:
            if scene.objects.get(ground.name)==ground:
                assert scene.collection.children.get(c.name)==c,(scene.name,c.name)
    # A repeat cut of a remote precinct once removed all point colours and
    # collapsed the three material slots to one. Verify real coverage, not
    # just the existence of slots or a zeroed-out layer.
    me=ground.data
    colour=me.color_attributes.get('Pigment')
    assert colour and colour.domain=='POINT' and len(colour.data)==len(me.vertices),'Missing terrain colour coverage'
    rgba=np.empty((len(me.vertices),4),'f4');colour.data.foreach_get('color',rgba.ravel())
    assert np.isfinite(rgba).all() and min(np.ptp(rgba[:,:3],axis=0))>.015
    alpha=rgba[:,3]
    assert min(np.count_nonzero(mask) for mask in (alpha<.01,alpha>.99,(alpha>.05)&(alpha<.95)))>150
    mi=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('material_index',mi)
    hits=np.bincount(mi,minlength=len(me.materials))
    for label in ('汀岸  湿土与苔地','京西  田畴与山色','扇面湖  从滩地到园外田野'):
        idx=next((i for i,m in enumerate(me.materials) if m and m.name==label),-1)
        assert idx>=0 and hits[idx]>1000,(label,hits)
    print('Terrain RGB, alpha and face assignments',len(rgba),hits.tolist(),flush=True)

def check_signs():
    letters={o.name:o for o in s.objects if o.type=='MESH' and o.get('匾文')}
    expected={o.name for o in s.objects if o.type=='MESH' and inscription.spec(o.name)}
    assert len(letters)==46 and set(letters)==expected and set(inscription.SPEC)<=expected,(len(letters),expected-set(letters))
    chars=set()
    for name,o in letters.items():
        text,w,h,d,th=inscription.spec(name)
        assert text==o['匾文'] and not o.hide_render and not o.hide_viewport,name
        chars.update(text)
        v=np.empty((len(o.data.vertices),3),'f4');o.data.vertices.foreach_get('co',v.ravel())
        assert np.isfinite(v).all() and len(v)>60*len(text),name
        size=np.ptp(v,axis=0)
        assert np.max(np.abs(size[:2]-tuple(o['净字面'])))<.00003,name
        assert np.max(np.abs(v.max(0)[:2]+v.min(0)[:2]))<.00004,name
        assert size[0]<=w*1.08 and size[1]<=h*1.08,(name,size,w,h)
        # Seat the relief below the backing plane, then project the full
        # specified depth. Each em cell must contain actual front geometry.
        assert v[:,2].min() < -d and abs(v[:,2].max()-(th-d))<.00003,name
        cell=max(w,h)/len(text)
        front=v[v[:,2]>th-d-.00002,int(h>w)]
        for j in range(len(text)):
            assert np.any(abs(front-(j-(len(text)-1)/2)*cell)<.45*cell),(name,j)
    assert len(chars)==132,len(chars)
    assert '缺文' in letters['正觉  正覺寺']
    assert s.objects['明间内额  漆地金边'].data.name.startswith('正大光明  紫檀宋龙边')
    # Check contact against the actual backing, independent of nominal offsets.
    for title,back in [('御门  園明圓','大宫门  朱扉门钉与举架'),
                       ('正大光明  代用楷书','明间内额  漆地金边'),
                       ('和安方萬  刻字','匾联  月白地'),
                       ('鉴碧亭  字','外檐  鉴碧亭匾')]:
        label,frame=letters[title],s.objects[back]
        xf=frame.matrix_world.inverted()@label.matrix_world
        ok,p,*_=frame.ray_cast(xf@Vector((0,0,.1)),xf.to_3x3()@Vector((0,0,-1)),distance=.24)
        assert ok and abs((xf.inverted()@p).z+inscription.spec(title)[3])<.003,title
    print('46 tablet and couplet reliefs / 132 characters, occupied cells and backing planes OK',flush=True)
    # Check the real meshes in world space. A text-to-board check alone
    # will still pass if an entire board is floating in front of the post.
    def surface(obj,origin,axis):
        inv=obj.matrix_world.inverted()
        ok,p,*_=obj.ray_cast(inv@Vector(origin),inv.to_3x3()@Vector(axis),distance=1.2)
        assert ok and not obj.hide_render and not obj.hide_viewport,(obj.name,origin)
        return obj.matrix_world@p
    panels=[o for o in s.objects if o.name.startswith('紫檀联板  铜字底')]
    assert len(panels)==2
    beam=s.objects['御座  匾联架横枋']
    for side,text in [('东','心天之心而宵衣旰食'),('西','樂民之樂以和性怡情')]:
        post=s.objects['御座  '+side+'联立木与座础']
        cleats=s.objects['御座  '+side+'联承托与背榫']
        x,y,z=letters[text].matrix_world.translation
        board=min(panels,key=lambda o:abs(o.matrix_world.translation.x-x))
        assert abs(x-post.matrix_world.translation.x)<.001
        assert abs(surface(board,(x,y-.10,z),(0,1,0)).y-y-.0055)<.001
        for h in (z-1.659,z,z+1.659):
            front=(x,y-.16,h)
            back=(x,y+.65,h)
            a=surface(board,back,(0,-1,0)).y
            b=surface(cleats,front,(0,1,0)).y
            c=surface(cleats,back,(0,-1,0)).y
            d=surface(post,front,(0,1,0)).y
            assert -.001<a-b<.015 and -.001<c-d<.09,(side,h,a,b,c,d)
        u=post.matrix_world.translation.y
        assert abs(surface(post,(x,u,2.6),(0,0,1)).z-2.78)<.002
        top=surface(post,(x,u,8.95),(0,0,-1)).z
        bottom=surface(beam,(x,u,8.05),(0,0,1)).z
        assert -.001<top-bottom<.08,(side,top,bottom)
    print('Both couplets: ink, backboards, six supports, posts, bases and transom OK',flush=True)

def check_views():
    fans={name:(p,q,mm) for name,p,q,mm in fanlake.STATIONS}
    entries=[t for t in districts.SITES if t[0] in fans]
    assert len(entries)==len(fans)==5
    # The production cameras in districts.SITES include the final framing,
    # depth of field and lens refinements from the location tests.
    entries.extend((name,sanctuary(*p),sanctuary(*q),mm,ev) for name,p,q,mm,ev in temple_data['VIEWS'])
    assert len(entries)==12
    for name,p,q,mm,ev in entries:
        cam=groups[9].objects['巡景  '+name]
        target=Vector(q)-cam.location
        assert (cam.location-Vector(p)).length<.001 and abs(cam.data.lens-mm)<.0001,name
        assert (cam.matrix_world.to_quaternion()@Vector((0,0,-1))-target.normalized()).length<.00015,name
        assert abs(cam['exposure']-ev)<.0001 and cam.data.clip_start<target.length<cam.data.clip_end,name
        if name=='扇湖风荷':
            dof=cam.data.dof
            assert dof.use_dof and abs(dof.focus_distance-target.length)<.002 and abs(dof.aperture_fstop-3.6)<.001
            flower=min((o for o in groups[37].objects if o.type=='MESH' and o.data.name.startswith('Nelumbo.fan.')),
                       key=lambda ob:(ob.location.xy-Vector(q).xy).length)
            assert (flower.location.xy-Vector(q).xy).length<.002
            xyz=sum((flower.data.vertices[i].co for i in range(9)),Vector((0,0,0)))/9
            assert (flower.matrix_world@xyz-Vector(q)).length<.12
    print('12 camera poses, lenses, exposures and east-lake flower focus verified',flush=True)

def land_z(x,y):
    ok,p,*_=ground.ray_cast((x,y,25),(0,0,-1),distance=32.)
    assert ok,(x,y)
    return p.z

def check_planting():
    water=s.objects['三园  水位基面']
    for x,y in ((287,-975),(491,-944)):
        hit,p,*_=water.ray_cast((x,y,2.),(0,0,-1))
        assert hit and abs(p.z)<1e-5 and land_z(x,y)<-.8,(x,y)
    for x,y in ((422,-956.765),(365,-825),(141,-932),(161.8,-904.5)):
        assert land_z(x,y)>.9,(x,y)
    inlet=s.objects['西湖  西北进水口与石盖梁']
    for x,blocked in [(208.5,False),(210.05,True)]:
        assert inlet.ray_cast((x,-873,.36),(0,1,0),distance=6.)[0]==blocked,x
    assert inlet.ray_cast((208.5,-867.25,.39),(0,0,1),distance=1.)[0]
    trees=[];waterplants=[];grasses=[];branches=[]
    for o in groups[37].objects:
        if o.hide_render or o.type!='MESH':continue
        if o.name.startswith(('扇湖  斜柳','扇湖  岸木','东汀  小乔木')):trees.append(o)
        if o.data.name.startswith(('Nelumbo.fan.','Peltate.fan.')):waterplants.append(o)
        if o.name.startswith('堤上  '):grasses.append(o)
        if o.name.startswith('堤柳  次生侧枝'):branches.append(o)
    assert len(trees)>100 and len(waterplants)>200 and len(grasses)>2000 and len(branches)>15
    origins={tuple(o.location) for o in trees}
    assert all(tuple(o.location) in origins for o in branches)
    xy=np.array([o.location[:2] for o in trees+grasses])
    margins=fanlake.road(xy[:,0],xy[:,1])
    assert margins[:len(trees)].min()>2.3 and margins.min()>.1
    for o in trees+grasses[::13]:
        x,y,z=o.location
        gap=land_z(x,y)-z
        assert .002<gap<.25,(o.name,gap)
    for o in waterplants:
        x,y,z=o.location
        assert abs(z)<.001 and fanlake.distance(x,y,fanlake.EAST,True)<.8,o.name
        bed=land_z(x,y)
        assert bed<-.035 and min((o.matrix_world@Vector(c)).z for c in o.bound_box)<bed,o.name
    print('Fan ponds, stone inlet, tree bases, understory, rooted lotus stems OK',
          len(trees),len(grasses),len(waterplants),flush=True)

check_areas()
check_signs()
check_views()
check_planting()

def check_links():
    # Shoot local-space rays into the actual saved mesh, including geometry
    # on the OTHER side of each join. The web grid has its own integration test.
    def probe(path,names,step,ceiling,low,high,rise):
        points=[]
        for a,b in zip(path,path[1:]):
            n=math.ceil(math.dist(a,b)/step)
            points.extend(np.linspace(a,b,n,endpoint=False))
        points.append(path[-1])
        xy=np.asarray(points)
        z=np.full(len(points),-np.inf)
        for obj in names:
            inv=obj.matrix_world.inverted()
            bounds=np.array([tuple(obj.matrix_world@Vector(c)) for c in obj.bound_box])
            down=inv.to_3x3()@Vector((0,0,-1))
            inside=np.all((xy>=bounds.min(0)[:2]-.001)&(xy<=bounds.max(0)[:2]+.001),axis=1)
            for i in np.flatnonzero(inside):
                hit,p,*_=obj.ray_cast(inv@Vector((*xy[i],ceiling)),down)
                if hit:z[i]=max(z[i],(obj.matrix_world@p).z)
        bad=np.flatnonzero((z<low)|(z>high)|(np.abs(np.diff(z,prepend=z[0]))>rise))
        if len(bad):
            i=bad[0]
            raise AssertionError((names[-1].name,i,xy[i],z[max(0,i-1):i+2]))
        print('Surface contact',names[-1].name,len(z),round(z.min(),3),round(z.max(),3),
              round(np.max(abs(np.diff(z))),3),flush=True)
    gates=[ground,s.objects['仪庭  御道与偃月河两岸'],
           s.objects['宫墙  左右门与南影壁'],s.objects['东挡众木  影壁两翼'],
           s.objects['西挡众木  影壁两翼']]
    north=s.objects['南路  红桥来路']
    for path,road in [(fanlake.WALK,'东路  斜堤至挡众木'),
                      (fanlake.BYPASS+[(220.433,-638),(279,-638),(279,-598)],'西路  一亩园至挡众木')]:
        probe([(path[0][0],-1082)]+path,gates+[north,s.objects[road]],.151,3.45,1.467,1.512,.041)
    probe(fanlake.SOUTH,[ground,north],.318,2.2,1.385,1.54,.11)
    # The foreground three-vault gate has an open centre pair and two closed
    # side pairs. Check both leaves from a standing viewpoint, clear of seams.
    arch=s.objects['正觉  山门  三券、门钉及石券背拱']
    for axis in (-4.03,0.,4.03):
        for offset in (-.38,.38):
            assert arch.ray_cast((axis+offset,-3.,1.75),(0,1,0),distance=6.)[0]==(axis!=0),(axis,offset)
    hall=s.objects['正觉  天王殿  五间二进深歇山']
    plinth=s.objects['正觉  白石台基  大殿至最上楼']
    route=temple_data['WALK']
    # Evaluate each stair in the middle of its tread. This is independent of
    # the sampling phase of the height grid, and avoids using an edge as floor.
    line=[(0,-27),(0,0),(0,35.5),(0,52),(0,57.87)]
    line.extend((0,60.35-(j+.5)*.39) for j in reversed(range(6)))
    line.extend(route[1:])
    probe([sanctuary(x,y)[:2] for x,y in line],
          [ground,s.objects['正觉  石路与夯土院地'],arch,hall,plinth],.188,2.57,1.34,2.47,.242)
    # Separate test of the rear altar, main open throat and raised platform.
    shrine=s.objects['正觉  殊像阁  须弥座及青狮']
    assert (shrine.location-Vector(sanctuary(0,112.86,2.38))).length<.001
    for x,y in ((0.,-18.),(0.,35.5),(0.,76.3),(8.4,91.),(0.,108.1)):
        assert abs(land_z(*sanctuary(x,y)[:2])-1.371)<.022
    assert abs(land_z(*fanlake.MONUMENT)-1.316)<.03
check_links()
def check_woods():
    # Each root ring must stay at the same coordinates in the two models.
    distinct=set()
    for kind in range(5):
        for j in range(8):
            me=bpy.data.meshes[f'Woodland.{kind}.{j}']
            low=me['远景树冠']
            assert me!=low and me['stem_count']==low['stem_count']
            assert len(me.vertices)>len(low.vertices)*4
            def feet(geom):
                return sorted(tuple(round(a,5) for a in v.co) for v in geom.vertices if v.co.z < -1.1)
            roots=feet(low)
            assert roots and roots==feet(me),me.name
            assert len(me.color_attributes['Pigment'].data)==len(me.vertices)
            distinct.add(low)
    assert len(distinct)==40
    print('Woodland pairs and first trunk rings verified',len(distinct),flush=True)
check_woods()
def check_bunds():
    plots=[o for o in groups[8].objects if o.get('畦面')]
    assert len(plots)==9 and sum(o['畦面'] for o in plots)==groups[8]['畦面']
    for patch in plots:
        assert len(patch.data.color_attributes['Pigment'].data)==len(patch.data.vertices)
        heights=[]
        for v in list(patch.data.vertices)[::19]:
            x,y,z=patch.matrix_world@v.co
            surface=ground if -500<=x<=2529 and -1249<=y<=820 else field
            hit,pt,*_=surface.ray_cast((x,y,180.),(0,0,-1))
            assert hit,(patch.name,x,y)
            heights.append(z-pt.z)
        assert -.41<min(heights)<-.35 and .39<max(heights)<.57,patch.name
    print('Field plots, recessed skirts and crop heights',groups[8]['畦面'],flush=True)
check_bunds()
for ids in (bpy.data.scenes,bpy.data.objects,bpy.data.meshes,bpy.data.collections,bpy.data.texts,bpy.data.materials,bpy.data.cameras,bpy.data.actions,bpy.data.lights):
    for block in ids:
        assert chr(183) not in block.name,block.name
for note in bpy.data.texts:
    assert chr(183) not in note.as_string(),note.name
print('Names and embedded documents verified')
print('Master verification complete.',flush=True)
