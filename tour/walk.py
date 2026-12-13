# SPDX-License-Identifier: GPL-3.0-or-later
"""Temporary Blender viewport tour. No file writes, startup preferences or add-on installation."""
from math import sin,cos,asin,atan2,ceil,pi,hypot,exp,floor
from pathlib import Path
import importlib.util
from time import perf_counter
import bpy
from mathutils import Vector

# Load only the local tour modules. Keep Blender's module search path intact.
def sibling(name):
    path=Path(__file__).resolve().with_name(name+'.py')
    spec=importlib.util.spec_from_file_location('wanfang_'+name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

_display=sibling('foliage')
_water=sibling('water')
_light=sibling('light')

START=(8.96,-20.82,2.73)
EYE=1.58
DIGITS=('ONE','TWO','THREE','FOUR','FIVE','SIX','SEVEN','EIGHT','NINE','ZERO')
LOOK=('LEFT_ARROW','RIGHT_ARROW','UP_ARROW','DOWN_ARROW')
MOVE=('W','S','A','D','Q','E')
FAST=('LEFT_SHIFT','RIGHT_SHIFT')
SLOW=('LEFT_CTRL','RIGHT_CTRL')
TRACKED=set(LOOK+MOVE+FAST+SLOW)

def path(x,y,ground):
    """Deck, waterside steps, three bridges and the actual relief in garden coordinates."""
    if 28.8<x<=47.1 and 12.9<=y<=28.0:
        if 35.40<x<45.70 and 21.08<y<27.925 or 45.50<x<47.10 and 22.94<y<26.06:return 1.32
        if 20.70<=y<=21.08 and min(abs(x-40.55),abs(x-43.85))<1.12:return 1.181
        if 32.8<x<35.79 and 15.28<y<21.50 or 42.59<x<45.71 and 15.28<y<18.52:return 1.201
        if 35.53<x<45.45 and 15.50<y<=21.08:return 1.049
        if 28.8<=x<=31.89 and 17.067<y<18.768:return 1.035
        if 30.27<x<31.89 and 12.94<y<17.13 or 31.89<=x<37.7 and 12.94<y<14.55 or 36.1<x<37.7 and 14.55<=y<15.51:return 1.039
    b=17.92
    if abs(x)<3.8 and abs(y)<=b or abs(y)<3.8 and abs(x)<=b:
        return 1.15
    u,v=x,y
    for _ in range(4):
        if -3.8<=u<=21.8 and abs(v+b)<=3.88:
            return 1.15
        u,v=-v,u
    if abs(x-8.96)<1.31 and -24.5<y<=-21.8:
        return 1.15-.15*int((-21.8-y)/.35)
    for u,v,end,width in ((x,y-b,28.8,1.0),(y,x+b,26.7,.79),(x,y+18.9,25.6,.76)):
        if 21.8<=u<=end and abs(v)<width:
            return 1.15-.15*(u-21.8)/(end-21.8)
    if ground is not None:
        ok,p,n,_=ground.ray_cast((x,y,100.),(0,0,-1))
        if ok and p.z>.12 and n.z>.57:return p.z
    return None

def heading(az,el):
    return Vector((sin(az)*cos(el),cos(az)*cos(el),sin(el)))

def pose(space,eye,az,el,lens):
    v=space.region_3d
    if v.view_perspective!='PERSP':v.view_perspective='PERSP'
    near,far=_display.clip_planes(eye,lens)
    if abs(space.clip_start-near)>.0001:space.clip_start=near
    if abs(space.clip_end-far)>1:space.clip_end=far
    if abs(space.lens-lens)>.001:space.lens=lens
    fwd=heading(az,el)
    v.view_rotation=fwd.to_track_quat('-Z','Y')
    if abs(v.view_distance-.45)>.0001:v.view_distance=.45
    v.view_location=Vector(eye)+fwd*v.view_distance

def cameras(scene):
    return sorted([c for c in scene.objects if c.type=='CAMERA' and c.name[:2].isdigit()],key=lambda o:o.name)

def colliders(scene):
    """Cull by object XY bounds before querying Blender's own object-space BVHs."""
    items=[]
    # Never walk all trees or ask for users_collection per instance.
    architectural={obj for col in scene.collection.children
                   if col.name[:2] in ('01','02','03','04','05','06')
                   for obj in col.all_objects}
    for obj in sorted(architectural,key=lambda obj:obj.name):
        if obj.type!='MESH' or obj.hide_viewport or not obj.visible_get():continue
        mat=obj.matrix_world
        box=[mat@Vector(v) for v in obj.bound_box]
        if min(v.z for v in box)>2.83 or max(v.z for v in box)<1.55:continue
        inv=mat.inverted_safe()
        items.append((min(v.x for v in box)-.5,max(v.x for v in box)+.5,
                      min(v.y for v in box)-.5,max(v.y for v in box)+.5,obj,inv,inv.to_3x3()))
    return items

def blocked(items,pos,step):
    reach=step.length+.15
    axis=step.normalized()
    for a,b,c,d,obj,inv,rot in items:
        if not (a<=pos.x<=b and c<=pos.y<=d):continue
        direction=rot@axis
        for h in (.50,1.12):
            origin=inv@(pos+Vector((0,0,h-EYE)))
            if obj.ray_cast(origin,direction,distance=reach*direction.length)[0]:return obj.name
    return False

def shore_rocks(scene):
    """Index the actual rotated rock bounds in 8 m cells. Ignore submerged stones."""
    cells={}
    for col in scene.collection.children:
        if not col.name.startswith('07  '):continue
        for obj in col.all_objects:
            if obj.type!='MESH' or not obj.name.startswith('湖石'):continue
            matrix=obj.matrix_world
            box=[matrix@Vector(v) for v in obj.bound_box]
            if max(v.z for v in box)<-.22 or min(v.z for v in box)>.64:continue
            a,b=min(v.x for v in box),max(v.x for v in box)
            c,d=min(v.y for v in box),max(v.y for v in box)
            r=_water.RADIUS
            for i in range(floor((a-r)/8),floor((b+r)/8)+1):
                for j in range(floor((c-r)/8),floor((d+r)/8)+1):
                    cells.setdefault((i,j),[]).append((a,b,c,d,'岸石'))
    return cells

def water_probes(ground):
    """Return individual water route and negative check results for source/check.py."""
    return _water.probes(ground,shore_rocks(bpy.context.scene))

class Skiff:
    """One temporary viewport object, sharing only the source mesh and its materials."""
    def __init__(self,scene):
        self.scene=scene
        self.source=scene.objects.get('汎舟  小艇')
        self.obj=None

    def place(self,eye,az):
        if self.source is None or self.source.type!='MESH':return
        if self.obj is None:
            self.obj=bpy.data.objects.new('汎舟  漫游临时实例',self.source.data)
            self.obj.hide_render=True
            self.obj.hide_select=True
            self.scene.collection.objects.link(self.obj)
        self.obj.location=(eye[0],eye[1],0.)
        # Heading is clockwise from north. The bow points along local +Y.
        self.obj.rotation_euler=(0.,0.,-az)

    def remove(self):
        if self.obj is not None:
            try:bpy.data.objects.remove(self.obj,do_unlink=True)
            except ReferenceError:pass
            self.obj=None

def viewport(space):
    """Only temporary view options. Keep the model, materials and all cameras untouched."""
    settings=[
        (space.region_3d,dict(view_location=None,view_rotation=None,view_distance=None,view_perspective=None)),
        (space,dict(clip_start=.032,clip_end=9500.,lens=33.,show_gizmo=False)),
        (space.overlay,dict(show_overlays=False)),
        (space.shading,dict(type='SOLID',light='STUDIO',studio_light='outdoor.sl',
             use_world_space_lighting=True,color_type='MATERIAL',show_shadows=False,shadow_intensity=.40,
             show_cavity=True,cavity_type='SCREEN',curvature_ridge_factor=.22,curvature_valley_factor=.85,
             show_object_outline=False,show_specular_highlight=True,background_type='VIEWPORT',
             background_color=(.54,.68,.76)))]
    old=[]
    for owner,props in settings:
        for name in props:
            current=getattr(owner,name)
            old.append((owner,name,tuple(current) if name=='background_color' else current.copy() if hasattr(current,'copy') else current))
    try:
        for owner,props in settings:
            for name,value in props.items():
                if value is not None:setattr(owner,name,value)
    except Exception:
        restore(old)
        raise
    return old

def restore(changes):
    for owner,name,value in reversed(changes):
        try:setattr(owner,name,value)
        except (ReferenceError,ValueError,TypeError,RuntimeError):continue

class YMY_OT_explore(bpy.types.Operator):
    bl_idname='view3d.wanfang_explore'
    bl_label='漫游万方安和'
    bl_options={'BLOCKING'}

    def leave_boat(self):
        self.boating=False
        self.drift=None
        self.skiff.remove()

    def board(self,fuhai=False):
        x,y=self.eye.x,self.eye.y
        az=self.az
        if fuhai:
            x,y=_water.FUHAI
            az=atan2(-46.,17.)
            place='福海'
        elif self.boating:
            if hypot(x-_water.LANDING[0],y-_water.LANDING[1])<3.5:
                self.reset()
            else:
                self.leave_boat()
                self.keys.clear()
                self.flying=True
                self.label='水上'
            return
        elif self.flying:
            place='水上'
        elif abs(x-8.96)<1.72 and -24.75<=y<=-20.22:
            x,y=_water.LANDING
            az=-pi/2
            place='南踏跺'
        else:
            self.label='请到南踏跺或飞至开阔水面'
            return
        hit=_water.obstruction(self.ground,self.rocks,x,y)
        if hit:
            self.label=hit+'，请移至开阔水面'
            return
        self.keys.clear()
        self.boating=True
        self.flying=False
        self.drift=None
        self.eye=Vector((x,y,_water.EYE))
        self.az=az
        self.el=-.12
        self.lens=28.
        self.label=place

    def sail(self,v,t):
        speed=1.82
        if self.keys.intersection(FAST):speed*=2.4
        if self.keys.intersection(SLOW):speed*=.19
        desired=v.normalized()*speed if v.length else Vector((0.,0.,0.))
        vx,vy=self.drift or (0.,0.)
        fade=exp(-t/.24)
        vx=vx*fade+desired.x*(1-fade)
        vy=vy*fade+desired.y*(1-fade)
        if hypot(vx,vy)<.009 and not v.length:
            self.drift=None
            return
        x,y,hit=_water.advance(self.ground,self.rocks,self.eye.x,self.eye.y,vx*t,vy*t)
        self.eye=Vector((x,y,_water.EYE))
        self.drift=None if hit else (vx,vy)
        label=hit+'，请转向' if hit else '水上'
        if self.label!=label:
            self.label=label
            self.caption()

    def reset(self):
        self.leave_boat()
        self.eye=Vector(START)
        self.az=self.el=0.
        self.flying=False
        self.lens=31.
        self.keys.clear()
        self.label='南明间'
        self.idx=-1

    def jump(self,index):
        if index<0 or index>=len(self.stops):return
        self.leave_boat()
        self.keys.clear()
        self.idx=index
        c=self.stops[index]
        self.eye=c.matrix_world.translation.copy()
        v=c.matrix_world.to_quaternion()@Vector((0,0,-1))
        self.az=atan2(v.x,v.y)
        self.el=asin(max(-.99999,min(.99999,v.z)))
        self.lens=max(20.,min(130.,c.data.lens))
        self.label=c.name
        self.flying=True

    def draw_pose(self):
        self.el=max(-1.56,min(1.56,self.el))
        if self.boating:self.skiff.place(self.eye,self.az)
        if self.lite:self.canopy.update(self.eye)
        pose(self.space,self.eye,self.az,self.el,self.lens)
        self.area.tag_redraw()

    def photo(self,mode):
        self.keys.clear()
        self.drag=False
        self.drift=None
        if self.proof.active==mode:
            self.proof.close()
        else:
            self.canopy.restore()
            # A flight may have moved away from the original numbered view.
            ev=None
            if self.idx>=0 and (self.stops[self.idx].location-self.eye).length<.2:
                ev=self.stops[self.idx].get('exposure')
            self.proof.show(mode,self.eye,self.skiff.obj,ev)
        if not self.proof.active:self.draw_pose()
        else:pose(self.space,self.eye,self.az,self.el,self.lens)
        self.caption()
        self.area.tag_redraw()

    def caption(self):
        if self.proof.active:
            light='日景' if self.proof.active==_light.DAY else '薄暮'
            ev=self.window.scene.view_settings.exposure
            self.area.header_text_set(f'{self.label}    {light}  Cycles  {ev:+.2f} EV    P 日景    N 薄暮    − / + 曝光    空格 继续漫游    Esc 退出')
            return
        mode='飞行  Q / E 降升' if self.flying else '步行'
        if self.boating:mode='行舟' if self.skiff.obj is not None else '行舟视点'
        quality='轻量' if self.lite else '完整'
        shade='开' if self.space.shading.show_shadows else '关'
        self.area.header_text_set(f'{self.label}    {mode}    WASD 移动    拖动环顾    B 行舟    Shift+B 福海    F 飞行    R 返回    P 日景    N 薄暮    数字选景    L 林木 {quality}    V 投影 {shade}    Esc 退出')

    def invoke(self,context,event):
        if context.area is None or context.area.type!='VIEW_3D':return {'CANCELLED'}
        self.area=context.area
        self.space=context.space_data
        self.window=context.window
        self.wm=context.window_manager
        self.stops=cameras(context.scene)
        self.ground=context.scene.objects.get('三园  地形与河床')
        self.obstacles=colliders(context.scene)
        self.rocks=shore_rocks(context.scene)
        self.skiff=Skiff(context.scene)
        self.proof=_light.Proof(self.window,self.space)
        self.canopy=_display.Canopy(context.scene,context.view_layer,self.space)
        self.lite=True
        self.shadows={True:False,False:True}
        self.keys=set()
        self.drag=False
        self.closed=False
        self.timer=None
        self.changes=viewport(self.space)
        try:
            self.reset()
            self.draw_pose()
            self.caption()
            self.last=perf_counter()
            self.timer=self.wm.event_timer_add(1./60.,window=self.window)
            self.wm.modal_handler_add(self)
        except Exception:
            self.finish()
            raise
        return {'RUNNING_MODAL'}

    def step(self,t):
        k=self.keys
        def axis(a,b):return int(a in k)-int(b in k)
        self.az+=axis('RIGHT_ARROW','LEFT_ARROW')*t*1.52
        self.el+=axis('UP_ARROW','DOWN_ARROW')*t*1.25
        v=heading(self.az,self.el if self.flying else 0)*axis('W','S')+Vector((cos(self.az),-sin(self.az),0))*axis('D','A')
        if self.flying:v.z+=axis('E','Q')
        if self.boating:
            self.sail(v,t)
        elif v.length>0:
            speed=(max(4.3,min(250.,abs(self.eye.z)*.54)) if self.flying else 1.58)
            if k.intersection(FAST):speed*=4.0 if self.flying else 2.4
            if k.intersection(SLOW):speed*=.19
            v=v.normalized()*(speed*t)
            if self.flying:
                self.eye+=v
            else:
                n=max(1,ceil(v.length/.095))
                for _ in range(n):
                    # Resolve axes independently for sliding along solid partitions.
                    for delta in (Vector((v.x/n,0,0)),Vector((0,v.y/n,0))):
                        if delta.length<1e-7:continue
                        dest=self.eye+delta
                        h=path(dest.x,dest.y,self.ground)
                        if h is None or abs(h+EYE-self.eye.z)>.35 or blocked(self.obstacles,self.eye,delta):continue
                        dest.z=h+EYE
                        self.eye=dest
        self.draw_pose()

    def modal(self,context,event):
        try:return self.handle(event)
        except Exception:
            self.finish()
            raise

    def handle(self,event):
        name=event.type
        if name=='ESC' or self.area.type!='VIEW_3D':
            self.finish()
            return {'CANCELLED'}
        if name=='WINDOW_DEACTIVATE':
            self.keys.clear();self.drag=False;self.drift=None
        if event.value=='PRESS' and not event.is_repeat and name in ('P','N'):
            self.photo(_light.DAY if name=='P' else _light.DUSK)
            return {'RUNNING_MODAL'}
        if self.proof.active:
            if event.value=='PRESS':
                if name in ('MINUS','NUMPAD_MINUS','EQUAL','NUMPAD_PLUS'):
                    self.proof.adjust(-.5 if 'MINUS' in name else .5)
                    self.caption()
                    self.area.tag_redraw()
                elif name in ('SPACE','R','HOME'):
                    self.photo(self.proof.active)
                    if name!='SPACE':
                        self.reset();self.draw_pose();self.caption()
            return {'RUNNING_MODAL'}
        if name=='TIMER':
            now=perf_counter()
            if self.drift or self.keys.intersection(MOVE+LOOK):self.step(min(.14,now-self.last))
            self.last=now
        elif name in TRACKED:
            if event.value=='PRESS':self.keys.add(name)
            elif event.value=='RELEASE':self.keys.discard(name)
        elif name in ('LEFTMOUSE','RIGHTMOUSE','MIDDLEMOUSE'):
            self.drag=event.value=='PRESS'
        elif name=='MOUSEMOVE' and self.drag:
            self.az+=(event.mouse_x-event.mouse_prev_x)*.0036
            self.el+=(event.mouse_y-event.mouse_prev_y)*.0036
            self.draw_pose()
        elif event.value=='PRESS' and not event.is_repeat:
            if name=='F':
                if self.flying:
                    h=path(self.eye.x,self.eye.y,self.ground)
                    if h is None:
                        self.label='水面按 B 行舟，岸上按 F 降落'
                    else:
                        self.eye.z=h+EYE;self.flying=False;self.lens=31.;self.label='地面'
                else:
                    self.leave_boat()
                    self.flying=True
                    self.label='自由飞行'
            elif name=='B':self.board(event.shift)
            elif name=='R' or name=='HOME':self.reset()
            elif name in DIGITS:self.jump(DIGITS.index(name))
            elif name in ('LEFT_BRACKET','RIGHT_BRACKET') and self.stops:
                self.jump((self.idx+(1 if name=='RIGHT_BRACKET' else -1))%len(self.stops))
            elif name=='L':
                self.lite=not self.lite
                if not self.lite:self.canopy.restore()
                self.space.shading.show_shadows=self.shadows[self.lite]
            elif name=='V':
                sh=self.space.shading
                sh.show_shadows=not sh.show_shadows
                self.shadows[self.lite]=sh.show_shadows
            elif name in ('WHEELUPMOUSE','WHEELDOWNMOUSE'):
                self.lens=max(19.,min(118.,self.lens*(1.09 if name=='WHEELUPMOUSE' else 1/1.09)))
            elif name=='BACK_SPACE':
                self.lens=31.;self.el=0.
            self.draw_pose()
            self.caption()
        return {'RUNNING_MODAL'}

    def finish(self):
        if self.closed:return
        self.closed=True
        try:
            if self.timer is not None:self.wm.event_timer_remove(self.timer)
        finally:
            try:
                self.proof.close()
                self.leave_boat()
            finally:
                self.canopy.restore()
                restore(self.changes)
        try:self.area.header_text_set(None);self.area.tag_redraw()
        except ReferenceError:pass

    def cancel(self,context):self.finish()

def launch():
    w=bpy.context.window
    if not w:return .25
    areas=[a for a in w.screen.areas if a.type=='VIEW_3D']
    if not areas:
        print('万方安和需要一个可用的三维视图。',flush=True)
        return None
    a=max(areas,key=lambda x:x.width*x.height)
    r=next(r for r in a.regions if r.type=='WINDOW')
    with bpy.context.temp_override(window=w,area=a,region=r):
        print('Wanfang',bpy.ops.view3d.wanfang_explore('INVOKE_DEFAULT'),flush=True)
    return None

# Ordered checkpoints, following the same walk logic as the live operator.
# Stop before the writing desk in the south room. The southeast bridge is offset
# from the entrance, requiring a turn along the covered perimeter.
APPROACHES={
    '东北板桥':[(29.6,17.92),(28.8,17.92),(21.8,17.92),(20.81,17.92),(18.,17.92)],
    '西北板桥':[(-17.92,27.5),(-17.92,26.7),(-17.92,21.8),(-17.92,20.81),(-17.92,18.)],
    '东南板桥':[(26.27,-18.90),(25.6,-18.90),(21.8,-18.90),(20.81,-18.90),(20.81,-17.92),(18.,-17.92)],
    '南码头':[(8.96,-24.32),(8.96,-21.8),(8.96,-20.82),(8.96,-19.25)]}

def probe(route,ground,obstacles):
    x,y=route[0]
    z=path(x,y,ground)
    if z is None:return 'NO SURFACE at '+str(route[0])
    pos=Vector((x,y,z+EYE))
    count=0
    for finish in route[1:]:
        dx,dy=finish[0]-x,finish[1]-y
        n=max(1,ceil((dx*dx+dy*dy)**.5/.06))
        for i in range(1,n+1):
            a,b=x+dx*i/n,y+dy*i/n
            h=path(a,b,ground)
            if h is None:return f'NO SURFACE at {a:.3f},{b:.3f}'
            if abs(h+EYE-pos.z)>.35:return f'STEP at {a:.3f},{b:.3f} {pos.z-EYE:.3f} to {h:.3f} m'
            hit=blocked(obstacles,pos,Vector((a-pos.x,b-pos.y,0.)))
            if hit:return f'BLOCKED at {a:.3f},{b:.3f} by {hit}'
            count+=1
            pos=Vector((a,b,h+EYE))
        x,y=finish
    return f'PASS {count} steps, endpoint {x:.2f},{y:.2f}, eye {pos.z:.3f} m'

def check():
    scene=bpy.context.scene
    space=next(a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D')
    old=viewport(space)
    try:
        assert path(*START[:2],None)+EYE==START[2]
        assert path(8.96,-25,None) is None
        assert abs(path(28.8,17.92,None)-1.) < 1e-6
        assert abs(path(-17.92,26.7,None)-1.) < 1e-6
        assert abs(path(25.6,-18.9,None)-1.) < 1e-6
        assert path(0.,0.,None)==1.15
        obstacles=colliders(scene)
        canopy=_display.Canopy(scene,bpy.context.view_layer,space)
        print('walk range plan',len(canopy.plan(START)),'instances culled at entry',
              'clip planes',_display.clip_planes(START,31.),_display.clip_planes((930,-1960,2800),32.),flush=True)
        pose(space,START,0,0,31.)
        view=space.region_3d
        assert (view.view_location-(view.view_rotation@Vector((0,0,-1)))*view.view_distance-Vector(START)).length<.0001
        print('walk check',len(cameras(scene)),'views',len(obstacles),'collision objects',
              'entry obstruction',blocked(obstacles,Vector(START),Vector((0,.65,0))),flush=True)
        ground=scene.objects.get('三园  地形与河床')
        for title,route in APPROACHES.items():
            try:print('walk route',title,probe(route,ground,obstacles),flush=True)
            except Exception as exc:print('walk route',title,'ERROR',repr(exc),flush=True)
        try:
            for title,result in water_probes(ground).items():
                print('water route',title,result,flush=True)
        except Exception as exc:print('water route ERROR',repr(exc),flush=True)
    finally:restore(old)

if __name__=='__main__':
    bpy.utils.register_class(YMY_OT_explore)
    if bpy.app.background:check()
    else:bpy.app.timers.register(launch,first_interval=.55)
