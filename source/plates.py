# SPDX-License-Identifier: GPL-3.0-or-later
"""Camera bookmarks for the expanded garden, rendered directly from the saved master."""
import bpy,os,sys,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'source'),str(ROOT)]
import device
s=bpy.data.scenes['万方安和  三园']
bpy.context.window.scene=s
device.choose(s)
r=s.render
r.resolution_x=width=int(os.getenv('SIZE',3840));r.resolution_y=round(width*9/16);r.resolution_percentage=100
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=19
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.046;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3
s.cycles.samples=int(os.getenv('SPP',24));s.cycles.use_denoising=True
r.use_persistent_data=True
if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=True
s.cycles.denoising_prefilter='FAST'
if hasattr(s.cycles,'use_auto_tile'):s.cycles.use_auto_tile=True
if hasattr(s.cycles,'tile_size'):s.cycles.tile_size=int(os.getenv('TILE',2048))
folder=ROOT/os.getenv('OUT','.work/plates');folder.mkdir(parents=True,exist_ok=True)
import membership
owner=membership.index()
cams={o.name[len('巡景  '):]:o for o in s.objects if o.name.startswith('巡景  ') and o.type=='CAMERA'}
for key in ('06','48','20','31'):
    obj=next((c for c in s.objects if c.type=='CAMERA' and c.name.startswith(key+' ')),None)
    if obj is not None:
        cams[str(int(key))]=obj
picks=os.getenv('PLATES',','.join(k for k in cams if not k.isdigit())).split(',')
# Each high crown links its envelope. Keep the detailed branches in the
# ground and courtyard views. Only the two regional aerials use envelopes.
if set(picks).issubset({'三园','京西山水'}):
    for me in list(bpy.data.meshes):
        distant=me.get('远景树冠')
        if distant:me.user_remap(distant)
# Drop remote collections for a ground-level shot, keeping local vegetation, land and water.
keep={'00','08','09','14','22','23'}
for name in picks:
    x,y,z=cams[name].location
    if name in ('三园','京西山水','扇面湖'):keep=None;break
    if x<600 and y< -150:keep.update(['12','13','16','19','24','29'])
    if x<175 and y>=-150:
        keep.update(['01','02','03','04','05','06','07','10','11','30','31','32','33','Fl','Gr'])
    if abs(x-1040)<200 and y<330:keep.update(['15','20'])
    if y>365 and x<1400:keep.update(['20'])
    elif y>365:keep.update(['17','27','28'])
    if y< -650 and x>975:keep.update(['18','26','36','34'])
    if y< -490 and x<800:keep.update(['35','37','34'])
    if abs(x-1528)<130 and abs(y-202)<130:keep.update(['17','21','25'])
if set(picks).issubset({'三园','京西山水','扇面湖'}):
    # At this height fine ornament is smaller than one pixel. Unload it in this process.
    def tiny(o):
        if o.type!='MESH':return False
        c=owner[o][:2]
        if picks==['扇面湖']:
            if c in ('14','34','22') and (abs(o.location.x-340)>1050 or abs(o.location.y+771)>980):return True
            if c in ('15','17','18','20','21','25','26','27','28','32','33','36'):return True
            return c in ('23','24','06','07','10') or (c not in ('00','08','14','22','34','35','37') and max(o.dimensions)<.65)
        if c=='34' and ((picks==['三园'] and (abs(o.location.x-965)>2460 or abs(o.location.y+110)>1720)) or o.location.y>2600 or o.location.x>3100):return True
        return c in ('23','24','25','06','07','10') or (c not in ('00','08','14','22') and max(o.dimensions)<1.26)
    bpy.data.batch_remove(ids=[o for o in s.objects if tiny(o)])
    bpy.data.batch_remove(ids=[me for me in bpy.data.meshes if not me.users])
haze_controls=[]
if keep:
    # Do not toggle Object.hide_render individually. Each change forces a full
    # collection sync in every linked scene, and these meshes are being unloaded.
    def remote_mesh(obj):
        if obj.type!='MESH':return False
        prefix=owner[obj][:2]
        if obj.hide_render or prefix not in keep:return True
        if prefix=='37' and obj.data.name.startswith(('Fan.','Bank.','Sedge.','Nelumbo.','Peltate.','Shore.')):
            radius=380 if obj.dimensions.z>3.3 else 142
            return min((obj.location-cams[name].location).length_squared for name in picks)>radius*radius
        if prefix not in ('14','22','19','23','Gr','Fl','34'):return False
        radius=590 if prefix=='34' else 98 if prefix in ('Gr','Fl') else 385 if prefix=='14' else 235
        return min((obj.location-cams[name].location).length_squared for name in picks)>radius*radius
    remote=[ob for ob in s.objects if remote_mesh(ob)]
    bpy.data.batch_remove(ids=remote)
    bpy.data.batch_remove(ids=[me for me in bpy.data.meshes if not me.users])
    print('LOCAL MEMORY',len(remote),'objects unloaded',flush=True)
    # Distant air light attenuates the contribution of hills and distant foliage.
    haze=set()
    for col in s.collection.children:
        if col.name[:2] not in ('08','14','22'):continue
        for o in col.all_objects:
            if o.type=='MESH':haze.update(m for m in o.data.materials if m and m.node_tree)
    land=s.objects.get('三园  地形与河床')
    if land:haze.update(m for m in land.data.materials if m and m.node_tree)
    for mat in haze:
        nt=mat.node_tree;nodes=nt.nodes;link=nt.links.new
        out=next((n for n in nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not out or not out.inputs[0].links:continue
        from_socket=out.inputs[0].links[0].from_socket
        camera=nodes.new('ShaderNodeCameraData')
        fade=nodes.new('ShaderNodeMapRange')
        fade.clamp=True;fade.inputs[1].default_value=80;fade.inputs[2].default_value=710
        fade.inputs[4].default_value=.96
        link(camera.outputs['View Distance'],fade.inputs[0])
        air=nodes.new('ShaderNodeEmission');air.inputs[0].default_value=(.436,.575,.66,1)
        haze_controls.append((air,fade))
        mix=nodes.new('ShaderNodeMixShader')
        link(fade.outputs[0],mix.inputs[0]);link(from_socket,mix.inputs[1]);link(air.outputs[0],mix.inputs[2]);link(mix.outputs[0],out.inputs[0])

sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
# Elevation, azimuth, solar intensity and angular diameter for the three
# retaken plates. Keep the general sky and haze on every other camera.
retakes={'海晏堂':(15,194,.78,1.15),'水力钟':(16,154,.87,1.46),'午马':(13,208,.72,1.34),'大水法':(17,115,.69,1.19),'正觉寺':(18,107,.69,1.71),'正觉殿':(18,135,.69,1.07),'文殊亭':(19,145,.68,1.39),'庭柏':(21,134,.77,1.12),'斜堤':(11,112,.78,1.25),'扇面湖':(21,116,.8,1.1),'东荷':(13,91,.62,1.55),'扇湖风荷':(20,72,.68,1.46),'西岸':(17,217,.79,1.52),'正大光明':(16,122,.86,1.05),'方壶胜境':(16.5,118,.87,1.16),'殿内宝座':(18.1,154,.46,1.15)}
# Broader solar disc on the bevels of the bronze and the fine water film.
retakes.update({
    '叶式洗':(21,149,.81,2.1),'蕙气清阴':(22,153,.74,2.4),
    '48':(23,149,.91,1.27),'6':(22,146,.75,1.65),'20':(23,147,.81,1.8),'31':(21,146,.84,2.1),
    '荷心':(20,153,.82,1.22),'荷脉':(19,146,.85,1.45),'荷汀并影':(21,151,.81,1.65),'青房':(24,148,.82,1.54),
    '檐铃':(22,145,.72,1.6),'铜铎云纹':(23,148,.89,1.9),
    '御座团龙':(20,146,.76,1.77),'骑狮文殊':(18,145,.78,1.83),'殊像阁':(20,146,.82,1.5)
})
sun_base=sky.sun_intensity,sky.sun_size
bounce=None
if '殿内宝座' in picks:
    # A broad photographic fill at the southern opening approximates
    # light reflected off the stone terrace. Never saved in the master.
    from mathutils import Vector
    lamp=bpy.data.lights.new('殿内  白石反射','AREA')
    lamp.shape='DISK';lamp.energy=70.;lamp.size=3.8;lamp.color=(1.,.83,.66)
    bounce=bpy.data.objects.new(lamp.name,lamp);s.collection.objects.link(bounce)
    bounce.location=(279.35,-457.60,5.9)
    bounce.rotation_euler=Vector((0,7.43,.73)).to_track_quat('-Z','Y').to_euler()
    bounce.hide_render=True

for name in picks:
    cam=cams[name];s.camera=cam
    s.view_settings.exposure=cam.get('exposure',0.)+(.31 if name in ('春雨轩','蕙气清阴') else 0.)
    # Repeatable light direction per sequence. The shore is photographed towards low sunlight.
    sky.sun_elevation=math.radians(16 if name in ('大宫门','出入贤良','正大光明','海岳开襟','海岳湖面','汀芷','鉴碧亭') else 23)
    sky.sun_rotation=math.radians(209 if name in ('水车房','汲水轮') else 220 if name=='海晏堂' else 111 if name in ('大宫门','出入贤良','正大光明','方壶胜境','海岳开襟','海岳湖面','方一桥','引桥') else 135 if name in ('春雨轩','涧壑余清') else 72 if name in ('藤岸','杏岛木桥') else 116 if name in ('绮春园宫门','月牙河','堂内','迎晖殿') else 84 if name in ('汀芷','鉴碧亭') else 149)
    if name in retakes:
        altitude,azimuth,intensity,diameter=retakes[name]
        sky.sun_elevation=math.radians(altitude);sky.sun_rotation=math.radians(azimuth)
        sky.sun_intensity=intensity;sky.sun_size=math.radians(diameter)
        if name=='殿内宝座':bounce.hide_render=False
        for air,fade in haze_controls:
            air.inputs[0].default_value=(.26,.39,.412,1)
            fade.inputs[1].default_value=135;fade.inputs[2].default_value=1680;fade.inputs[4].default_value=.82
    if name=='扇面湖':
        import reach
        reach.aerial(s,sky,name)
        s.world.mist_settings.start=183;s.world.mist_settings.depth=1880
    if name in ('三园','京西山水'):
        import reach
        reach.aerial(s,sky,name)
    r.filepath=str(folder/(name+'.png'))
    print('PLATE',name,flush=True)
    bpy.ops.render.render(write_still=True,scene=s.name)

    if name in retakes:
        sky.sun_intensity,sky.sun_size=sun_base
        if bounce:bounce.hide_render=True
        for air,fade in haze_controls:
            air.inputs[0].default_value=(.436,.575,.66,1)
            fade.inputs[1].default_value=80;fade.inputs[2].default_value=710;fade.inputs[4].default_value=.96
