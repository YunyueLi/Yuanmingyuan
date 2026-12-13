# SPDX-License-Identifier: GPL-3.0-or-later
"""Additional districts in the common metre frame. Execute from build.py before copying scenes."""
import importlib,os,bpy
from mathutils import Vector
GROUPS='gate zhengda audience penglai jiuzhou xiyang jianbi fanghu haiyue chime eave woodland avenue foreground banks reach qichun zodiac hydraulic enclosure neighbour shorelife desk jadeleaf fanlake fanflora temple foliage_fix inscription courtgrove botanical canopy cropland'
SITES=[
 ('东夹道',(305.72,-564.71,3.01),(322,-564.29,3.28),33,.62),
 ('藤岸',(-39.,-32.,1.26),(-51,-25,1.29),44,.58),
 ('大宫门',(279,-598,3.08),(279,-564,6.),34,.58),
 ('御门匾额',(277.4,-578.2,4.1),(279,-568.5,7.3),47,.68),
 ('出入贤良',(278,-531,3.24),(279,-500,5.46),35,.61),
 ('正大光明',(279,-497.88,4.07),(279,-452,7.24),26.8,.47),
 ('殿内宝座',(279,-457.83,4.41),(279,-450.2,4.943),21.9,1.95),
 ('御座团龙',(280.313,-452.701,4.234),(278.705,-450.228,4.202),52,3.33),
 ('前檐雀替',(295,-463,4.43),(282,-458,7.38),36,1.33),
 ('九洲清晏',(272,-312,3.2),(276,-285,5.2),29,.51),
 ('奉三无私',(275,-287,3.86),(266,-286,4.),25,2.5),
 ('后殿',(281,-257,3.64),(284,-255,3.72),23,4.8),
 ('蓬岛瑶台',(997,90,2.2),(1012,133,4.65),33,.67),
 ('福海三岛',(981,44,81),(1012,163,2),29,.56),
 ('六方亭',(1034,140.5,3.04),(1063,152,5.1),37,.6),
 ('海晏堂',(1617,510,4.55),(1653,510,8),28,.49),
 ('大水法',(1771,494,4.23),(1771,523,6.6),29,.36),
 ('观水法',(1771,515,4.45),(1771,493,5.25),28,.33),
 ('鉴碧亭',(1463,-825,2.74),(1456,-778,5.75),42,.58),
 ('海岳开襟',(1575,146.0,20.2),(1528,202,11.4),43,.34),
 ('方壶胜境',(1201,446,11.30),(1241,548,4.74),34.65,.47),
 ('引桥',(1197,515,2.),(1235,554,8.3),31,.34),
 ('海岳湖面',(1534,111,2.13),(1528,202,9.2),43,.40),
 ('汀芷',(1478,-800,1.15),(1460,-782,3.1),31,.2),
 ('方一桥',(1172,545,4.38),(1184,564,2.06),29,.18),
 ('方一桥水口',(1161.2,542.64,.828),(1172,546.604,1.62),25,.22),
 ('桥下',(1167.42,545.48,.494),(1172,546.604,.921),24,.32),
 ('斜堤', (422.0, -956.765, 3.08), (405.0, -885.0, 3.0), 31, 0.5),
 ('扇面湖', (546.0, -1262.0, 143.0), (340.0, -916.0, 4.0), 33, 0.5),
 ('扇湖风荷', (440.904, -944.25, 1.492), (441.28, -943.32, 0.866), 78, 0.48),
 ('东荷', (434.91, -944.4, 1.013), (443.5, -935.6, 0.57), 75, 0.68),
 ('西岸', (157.2, -909.2, 2.96), (161.8, -904.5, 2.39), 35, 0.39),
 ('京西山水',(5790,-1650,2320),(-1600,-120,-280),33,.56),
 ('三园',(952,-1690,2110),(951,-283,1),26,.85)
]
def build():
    for name in os.getenv('BUILD',GROUPS).split():
        print('DISTRICT',name,flush=True)
        importlib.import_module(name).build()
        bpy.context.view_layer.update()
    from craft import group
    c=group('09  三园取景')
    for title,p,q,lens,ev in SITES:
        if bpy.context.scene.objects.get('巡景  '+title):continue
        data=bpy.data.cameras.new(title);data.lens=lens;data.clip_start=.032;data.clip_end=45000 if title in ("京西山水","三园") else 14000
        obj=bpy.data.objects.new('巡景  '+title,data);obj.location=p;obj.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        if title in ('御座团龙','汀芷','方一桥','扇湖风荷','西岸','东荷'):
            data.dof.use_dof=True;data.dof.focus_distance=(Vector(q)-Vector(p)).length;data.dof.aperture_fstop=9 if title=='御座团龙' else 3.6 if title=='扇湖风荷' else 2.35 if title in ('西岸','东荷') else 4
            data.dof.aperture_blades=9
        obj['exposure']=ev;c.objects.link(obj)
    bpy.context.view_layer.update()
