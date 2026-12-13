# SPDX-License-Identifier: GPL-3.0-or-later
from craft import *
def init():
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    scene.render.engine='CYCLES'
    scene.render.resolution_x=3840;scene.render.resolution_y=2160;scene.render.resolution_percentage=100
    scene.render.fps=24
    scene.cycles.samples=64; scene.cycles.use_denoising=True;scene.cycles.max_bounces=7
    scene.cycles.diffuse_bounces=4;scene.cycles.glossy_bounces=4;scene.cycles.transmission_bounces=5
    scene.cycles.sample_clamp_indirect=5
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.022
    import device
    device.choose(scene)
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    world=scene.world=bpy.data.worlds.new('盛夏  西北郊天光');world.use_nodes=True
    ns=world.node_tree.nodes;ln=world.node_tree.links.new
    sky=ns.new('ShaderNodeTexSky');sky.location=(-430,0)
    print('Sky',sky.sky_type,flush=True)
    if sky.sky_type in ('PREETHAM','HOSEK_WILKIE'):
        try:sky.sky_type='MULTIPLE_SCATTERING'
        except:sky.sky_type='NISHITA'
    sky.sun_elevation=radians(23);sky.sun_rotation=radians(149);sky.sun_size=radians(.76)
    sky.altitude=62;sky.air_density=1.12
    if hasattr(sky,"aerosol_density"):sky.aerosol_density=1.58
    bg=ns.get('Background');bg.inputs[1].default_value= .064
    # 降低直射与天空漫射的反差，特意保留背光木作的层次。
    if hasattr(sky,'sun_intensity'):sky.sun_intensity=.74
    ln(sky.outputs[0],bg.inputs[0])
def camera(name,loc,target,lens=42,aperture=None,shift=0):
    data=bpy.data.cameras.new(name);data.lens=lens;data.clip_start=.012;data.clip_end=6500;data.shift_y=shift
    ob=bpy.data.objects.new(name,data);group('09  取景').objects.link(ob)
    ob.location=loc
    delta=Vector(target)-Vector(loc)
    ob.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
    if aperture:
        data.dof.use_dof=True;data.dof.focus_distance=delta.length;data.dof.aperture_fstop=aperture;data.dof.aperture_blades=9
    ob['exposure']={1:.24,2:.36,3:1.18,4:1.87,5:1.18,6:.45,7:.92,8:1.25,9:.62,10:.9,11:1.12,12:.38,13:.77,14:.54,15:.57,16:.45,17:.46,18:.62,19:1.87,20:1.81,21:.55,22:.65,23:.36,24:.39,25:.54,26:.24,27:.47,28:1.15,29:1.27,30:.28}.get(int(name[:2]),0.)
    return ob
def cameras():
    return [camera(*a) for a in [
        ('01 水殿',(21,-54,3.08),(6.65,-17.92,3.08),39,None,.018),
        ('02 屋脊',(34,-43,69),(0,0,1.4),26),
        ('03 廊下',(-.74,-20.84,2.73),(9.6,-21.08,2.57),30),
        ('04 南明间',(8.99,-21.1,2.39),(8.96,-17.6,2.39),25),
        ('05 观戏',(-13.44,.53,2.68),(-13.44,17.92,3.28),52),
        ('06 莲房',(5.358,-26.208,1.262),(5.142,-25.517,.699),73,12),
        ('07 东桥',(31.16,18.04,2.58),(17.92,17.92,2.58),32,None,.045),
        ('08 西北',(-29,28,13),(-6,6,3.1),32),
        ('09 总平面',(930,-1960,2800),(860,-280,0),32),
        ('10 木作',(5.39,-21.04,2.4),(6.35,-20.12,2.36),65,6.3),
        ('11 南窗案头',(10.074,-19.884,2.4),(8.82,-18.49,2.039),42,7.1),
        ('12 偏舟',(2.3,-36.6,1.32),(8.96,-17.92,1.32),44,None,.094),
        ('13 隔水回望',(-30.4,-30,2.7),(-1,-6,2.7),31,None,.038),
        ('14 夏汀',(5.512,-26.94,.692),(5.8,-21,1.76),25,16),
        ('15 入画',(-37,-50,4.2),(-1,-9,3.32),34),
        ('16 远眺',(-22.6,-72.7,9.3),(0,-7,3.45),40),
        ('17 西山',(16,-72,5.88),(-2,-6,4.2),40),
        ('18 回纹',(-2.24,-20.93,2.62),(6.76,-20.99,2.31),34),
        ('19 檐影',(7.55,-21.13,2.69),(10.38,-17.29,2.79),38,6.3),
        ('20 书斋',(6.14,-19.81,2.39),(8.72,-17.85,2.39),30,8),
        ('21 莲舟',(5.45,-26.33,1.032),(5.139,-25.54,.708),80,8),
        ('22 庭水',(-12.76,3.1,2.74),(-13.44,17.92,2.52),39),
        ('23 映日',(4.5,-43,1.68),(6.8,-18.,1.68),45,None,.073),
        ('24 南望',(-31.5,-62.4,5.9),(-.5,-9,3.75),40),
        ('25 林梢',(-42,-82,17),(-1,-6,2.46),47),
        ('26 金波',(9,-75,3.61),(1,-12,3.15),41),
        ('27 东南岸',(23.6,-33,2.4),(6,-17.92,2.46),30),
        ('28 阑干',(6.54,-21.11,2.66),(8.94,-17.2,2.42),32,7.1),
        ('29 炉香',(8.24,-19.13,2.48),(7.827,-18.48,2.127),61,5.3),
        ('30 浮叶',(4.995,-26.14,.79),(5.122,-25.69,.34),52,7.1)
    ]]
def rooms():
    views=[]
    for title,eye,point,lens,ev in [
        ('31 圆光罩',(.19,10.04,2.63),(0,5.35,2.56),29,7.4),
        ('32 假仙楼',(.42,-13.84,2.63),(0,-8.025,2.73),32,4.67),
        ('33 观妙音案',(-12.33,1.91,2.58),(-13.5,-.43,1.99),25,4.6),
        ('34 水涵勘视',(-7.52,-8.96,-1.17),(1,-8.96,-1.17),25,10.65),
        ('35 北廊回望',(11.48,27.84,2.73),(-.9,17.92,2.9),31,1.05),
        ('36 水下台基',(-8.2,-11.7,-1.52),(-3.77,-8.56,-1.11),23,10.5),
        ('37 泊舟',(8.96,-28.6,1.2),(8.96,-20.1,1.17),18,.45),
        ('38 缆绳',(9.32,-27.67,.858),(8.98,-27,.413),45,.34)
    ]:
        view=camera(title,eye,point,lens)
        view['exposure']=ev
        views.append(view)
    return views
def watermat():
    m=material('夏水  短波与长涌','294A3C',.072,0,0)
    p=bs(m);p.inputs['IOR'].default_value=1.333
    p.inputs['Transmission Weight'].default_value=.32
    p.inputs['Coat Weight'].default_value=.33;p.inputs['Coat Roughness'].default_value=.048
    n=m.node_tree.nodes;link=m.node_tree.links.new
    t=n.new('ShaderNodeTexCoord');t.location=(-1100,0)
    prev=None
    for j,(sc,span,dis) in enumerate([(.92,(.57,3.72,1),.028),(4.5,(.81,3.6,1),.0034)]):
        v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=span;v.location=(-870,-360*j)
        ad=n.new('ShaderNodeVectorMath');ad.operation='ADD';ad.location=(-1070,-360*j)
        link(t.outputs['Object'],ad.inputs[0]);link(ad.outputs[0],v.inputs[0])
        for frame in [1,360]:
            ad.inputs[1].default_value=(.00251*(frame-1),(.00115 if j else -.0019)*(frame-1),0)
            ad.inputs[1].keyframe_insert('default_value',frame=frame)
        a=n.new('ShaderNodeTexNoise');a.location=(-650,-360*j);a.inputs['Scale'].default_value=sc;a.inputs['Detail'].default_value=2.5
        link(v.outputs[0],a.inputs['Vector'])
        b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=dis;b.inputs['Strength'].default_value=.62;b.location=(-408,-360*j)
        link(a.outputs['Fac'],b.inputs['Height'])
        if prev:link(prev,b.inputs['Normal'])
        prev=b.outputs[0]
    link(prev,p.inputs['Normal'])
    return m

