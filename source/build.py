# SPDX-License-Identifier: GPL-3.0-or-later
import bpy,sys,os,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'source'),str(ROOT)]
os.chdir(ROOT)
start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
from craft import *
import studio,podium,roof
studio.init();scene=bpy.context.scene
mode=os.environ.get('MODE','full')
def run(title,fn):
    print('BUILD',title,round(time.time()-start,1),flush=True);fn()
run('podium',podium.build)
run('roof',roof.build)
if mode!='frame':
    import joinery
    run('joinery',joinery.build)
if mode=='full':
    import garden,chamber,partitions,footings,skiff
    run('skiff',skiff.build)
    run('footings',footings.build)
    run('chamber',chamber.build)
    run('partitions',partitions.build)
    scene['interior_fitted']=True
    run('garden',garden.build)
    import finish
    run('finish',finish.build)
    import court
    run('court',court.build)
    import districts
    run('districts',districts.build)
    import cascade
    run("cascade",cascade.install)
    from flora import understory,sprays
    run("understory",understory.install)
    run("refine banks",understory.refine_banks)
    run("summer sprays",sprays.install)
    import scans
    run('scans',scans.install)
else:
    m=Mesh();m.quad(studio.watermat(),(-1000,-1000,0),(1000,-1000,0),(1000,1000,0),(-1000,1000,0));m.finish('00','试样水面')
cams=studio.cameras();scene.camera=cams[0]
if mode=='full':studio.rooms()
print('BUILT',len(bpy.data.objects),round(time.time()-start,2),flush=True)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.overlay.show_overlays=False;v.clip_end=45000;v.clip_start=.025
            v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.show_cavity=True
            v.region_3d.view_distance=63;v.region_3d.view_location=(0,0,1.6);v.region_3d.view_rotation=cams[1].rotation_euler.to_quaternion()
scene.render.filepath='//../gallery/'
if mode=='full':
    import film,dusk,passage,itinerary
    night=dusk.prepare(scene,film.mount())
    passage.install(scene)
    itinerary.install(scene,night)
    import springs
    springs.install(scene)
    import feature,traveller
    feature.install(scene,night)
    traveller.build()
    scene['坐标']='中宇当心间为原点，X 向园东，Y 向园北，Z 向上。单位米，水面为相对零点'
    scene['年代']='以 1860 年前为目标。木构尺寸参照同治估单，关联图样非同期，不能视作实测复原'
    scene['范围']='万方安和及西岸、杏花春馆首院、宫门外扇子湖、大宫门及夹道至九洲清晏、福海三岛、方壶胜境、海岳开襟、海晏堂及机汲、生肖水法、大水法、远瀛观、正觉寺、绮春园宫门与迎晖殿、鉴碧亭等。非穷尽复原'
    scene['图档']='research/万方安和.md，research/东岸.md，atlas/README.md'
    for title,doc in [('阅读与使用','README.md'),('项目要求','验收要求.md'),('表面与色层','research/材质.md'),('檐下瓦件','research/檐铃.md'),('成片核对','research/成片核对.md'),('蓄水楼','research/机汲与锡海.md'),('绮春园','research/绮春园新景.md'),('西洋楼','research/生肖水法.md'),('夹道','research/园墙.md'),('杏花春馆','research/近邻.md'),('岸林','research/西岸林下.md'),('荷塘','research/荷塘.md'),('京西','research/西山地形.md'),('田野','research/园外田野.md'),('林丛','research/三园林地.md'),('步行','research/步行复核.md'),('实测','research/横屏实测.md'),('观日影','research/日影与室内采光.md'),('静帧对照','research/画面对照.md'),('扇子湖','research/扇子湖.md'),('堤岸','research/扇湖草木.md'),('正觉寺','research/正觉寺.md')]:
        text=bpy.data.texts.new('圆明三园  '+title)
        text.use_fake_user=True
        text.write((ROOT/doc).read_text(encoding='utf-8'))
    feature.notes()
if os.getenv('SAVE','1')=='1':
    dest=os.getenv('DEST','.work/rebuild.blend' if mode=='full' else '.work/inspect.blend')
    (ROOT/dest).parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/dest),compress=True)
if os.getenv('SHOTS'):
    exec((ROOT/'source/shoot.py').read_text())

