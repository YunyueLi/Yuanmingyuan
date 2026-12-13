# SPDX-License-Identifier: GPL-3.0-or-later
"""正殿背后、寿山、前湖及西折路近景。放在 gate.grade 和 jiuzhou.grade 后运行。
树位据相对地貌推演，见 research/三园林地.md。所有树种使用工程内资产。"""
import bpy
from math import hypot,atan2,sin,cos,tau
from random import Random
from atlas import terrain
import flora
from flora import groves

WEST=((279,-430),(250,-428),(223,-427),(207,-418),(206,-361),(206,-341),(228,-341),(245,-346),(276,-346))
LABEL='19  前湖  寿山松与岸柳'

def distance(x,y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    t=min(1,max(0,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
    return hypot(x-a[0]-dx*t,y-a[1]-dy*t)

def free(x,y,r):
    if x<198 or x>336 or y< -429.02 or y> -342.77:return False
    if 246<x<306 and y> -348:return False
    if (abs(x-252)<4.35+r and y< -414) or (abs(x-276)<5.18+r and y> -362):return False
    if any(distance(x,y,a,b)<1.61+r for a,b in zip(WEST,WEST[1:])):return False
    if abs(x-206)<4.41+r and -361.7<y<-340.97:return False
    return True

def build(seed=186021):
    scene=bpy.context.scene
    c=bpy.data.collections.new(LABEL);scene.collection.children.link(c)
    geo=scene.objects.get('三园  地形与河床')
    if geo:
        geo=geo.evaluated_get(bpy.context.evaluated_depsgraph_get())
        def H(x,y):
            ok,p,_,_=geo.ray_cast((x,y,26),(0,0,-1),distance=42)
            return p.z if ok else -1.
    else:H=terrain.height
    s=Random(seed);u=s.uniform
    def attach(me,name,x,y,z,scales,a):
        o=bpy.data.objects.new(name,me);c.objects.link(o)
        o.location=(x,y,z);o.rotation_euler.z=a;o.scale=scales
        return o
    def shift(ob):
        for old in list(ob.users_collection):old.objects.unlink(ob)
        c.objects.link(ob)
        return ob
    def tree(kind,x,y,z,scale,lod):
        v=s.randrange(3)
        me=groves._tree(kind,v,lod)
        ob=attach(me,{'pine':'山松','locust':'岸槐','shrub':'芳丛','maple':'青枫'}[kind],x,y,z-.053,
                  (scale*u(.88,1.13),scale*u(.87,1.11),scale*u(.88,1.086)),u(0,tau))
        ob.rotation_euler.x=u(-.059,.059);ob.rotation_euler.y=u(-.083,.083)
    def nearest(x,y,dist=3.5):
        hits=[]
        for i in range(-5,6):
            for j in range(-5,6):
                X=x+i*dist*.2;Y=y+j*dist*.2
                if not free(X,Y,2.38):continue
                z=H(X,Y)
                if z<.398:continue
                if min(H(X+dx,Y+dy) for dx,dy in ((.55,0),(-.55,0),(0,.55),(0,-.55)))<.166:continue
                hits.append((hypot(i,j)+.33*abs(z-.582),X,Y,z))
        return min(hits) if hits else None
    stems=[]
    # Reuse the full weeping willow boughs of the island or Wanfang study.
    templates=[o for o in scene.objects if o.type=='MESH' and o.data.name.startswith('Salix.skeleton.') and '垂柳' in o.name]
    if not templates:
        w=shift(flora.willow(230,-351,1.,seed=32,weeping=True))
        for p in list(w.children):shift(p)
        templates=[w]
    prototype=templates[0]
    children=list(prototype.children)
    for j,(px,py,r) in enumerate(((263.2,-423.4,1.067),(286.31,-352.43,.865),(216,-376.3,.91))):
        hit=nearest(px,py)
        if not hit:continue
        _,x,y,z=hit
        o=attach(prototype.data,'垂柳  前湖',x,y,z-.108,(r,r,r),u(0,tau))
        stems.append((x,y,5.31))
        for i,twig in enumerate(children):
            # Retain a full terminal spray on each pair of descending branchlets.
            if (i+j)%2:continue
            t=twig.copy();c.objects.link(t);t.parent=o
            t.scale=(t.scale.x*1.08,t.scale.y*1.11,t.scale.z*1.06)
    if prototype.users_collection[0]==c:
        for p in children:bpy.data.objects.remove(p,do_unlink=True)
        bpy.data.objects.remove(prototype,do_unlink=True)
    def dry(x,y,d=.5):
        return min(H(x+d,y),H(x-d,y),H(x,y+d),H(x,y-d))>.17
    def plant(x,y,scale,kind,lod,space):
        if not free(x,y,2.24):return False
        if any(hypot(x-a,y-b)<(r+space)*.489 for a,b,r in stems):return False
        z=H(x,y)
        if z<.345 or not dry(x,y):return False
        tree(kind,x,y,z,scale,lod);stems.append((x,y,space))
        return True
    # Openings centred on the two water stairs. Neither landing receives a tree line.
    for x,y in ((232,-423.6),(242,-423.5),(271,-423.7),(285,-424.1),(303,-421.67),(288.5,-425.8),
                (291,-349.72),(261.1,-350.5),(248.47,-354.3),(213.6,-364.1),(211.4,-397.4),
                (201.42,-381.2),(214,-416.7),(234.7,-347.8),(313.71,-349.8)):
        plant(x,y,u(.824,1.218),'pine' if y< -419 or s.random()<.51 else 'locust',0,4.757)
    for j in range(3356):
        if len(stems)>=88:break
        x=u(198.61,335.55);y=u(-428.495,-343.07)
        if (212<x<235 and -405<y< -392) or (284<x<298 and -354<y<-348):continue
        wave=.517+.24*sin(.207*x+.016*y)+.28*cos(.177*y-.026*x)
        if s.random()>wave+.197:continue
        scale=u(.752,1.289)
        site=H(x,y)
        kind='pine' if site>1.884 or s.random()<.36 else 'locust'
        if x<237 and -401<y< -360 and s.random()<.163:kind='maple'
        plant(x,y,scale,kind,1 if x<319 else 2,4.525*scale)
    for x,y,_ in stems:
        if s.random()>.71:continue
        az=u(0,tau)
        for j in range(s.randint(2,5)):
            a=az+.478*j;b=u(1.6,3.4)
            X=x+b*cos(a);Y=y+b*sin(a)
            if not free(X,Y,.762):continue
            z=H(X,Y)
            if z<.233:continue
            tree('shrub',X,Y,z,u(.366,1.096),1)
    banks=[]
    for k in range(2056):
        x=u(198.6,335.62);y=u(-426.9,-343.31)
        if not free(x,y,.583):continue
        z=H(x,y)
        if -.28<z<.345:
            banks.append((x,y,z))
    stones=[m for m in bpy.data.meshes if m.name.startswith('蓬洲  湖石') or m.name.startswith('水际叠石 ')]
    count=0
    for x,y,z in banks:
        dx=H(x+.61,y)-H(x-.61,y);dy=H(x,y+.61)-H(x,y-.61)
        a=atan2(dy,dx)
        if stones and cos(x*.347-y*.157)>-.07:
            for j in range(1+s.randrange(4)):
                t=u(-1.492,1.492);X=x-sin(a)*t;Y=y+cos(a)*t
                if not free(X,Y,.629):continue
                Z=H(X,Y)
                if not -.6<Z<.51:continue
                r=u(.157,.653)
                attach(s.choice(stones),'湖岸散石',X,Y,Z-r*.191,(.876*r,1.39*r,u(.64,1.18)*r),a)
        if z>.225 or z<-.119 or count>=47:continue
        for j in range(1+s.randrange(3)):
            t=u(-.616,.682);X=x-sin(a)*t;Y=y+cos(a)*t
            Z=H(X,Y)
            if not -.138<Z<.235 or not free(X,Y,.603):continue
            shift(flora.bank(X,Y,Z-.044,seed=s.randrange(390),radius=u(.325,.814),height=u(.385,.841)))
            count+=1
    c['stems']=len(stems)
    print('AVENUE',len(stems),'trees,',len(c.objects),'objects',flush=True)
    return c
