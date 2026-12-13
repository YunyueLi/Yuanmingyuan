# SPDX-License-Identifier: GPL-3.0-or-later
"""The 40 regional woodland patterns as linked, fully branched crowns.
The earlier envelope is a second mesh on each prototype for high-altitude use.
"""
from math import sin,cos,tau
from random import Random
import bpy
from mathutils import Vector
from woodland import _Geometry,_pattern,_dir,_shade,Z,LABEL

class Crown(_Geometry):
    def tuft(self,o,kind,tint,r,h,az,rng,n=7,small=False):
        # Advance the parent tree's random stream exactly as in the survey.
        # All articulated branches then originate at the same joints at both LODs.
        _Geometry().tuft(o,kind,tint,r,h,az,rng,n,small)
        s=Random(round(1e5*(r+az*.371+h*.89)))
        u=s.uniform
        willow=kind=='柳';pine=kind=='松';spire=kind=='柏'
        number=10 if small else 19 if spire else 22 if willow else 24
        wood=(.063,.041,.023)
        for j in range(number):
            angle=az+j*2.399963+u(-.23,.23)
            a=_dir(angle);w=Z.cross(a)
            height=(j+u(.02,.95))/number
            width=((1.-.54*height) if spire else (1.-.52*height*height))*u(.72,1.26)
            b=o+r*width*(a*.49+w*u(-.13,.13))+Z*h*(height*.42+u(-.07,.19))
            tip=o+r*width*(a+w*u(-.24,.24))+Z*h*(height*1.19+u(-.32,.08))
            if willow:tip.z-=u(1.07,1.92)
            if pine:tip.z+=.2*cos(angle-az)
            thickness=min(.046,.0132*r)
            self.wood([o,b,tip],[thickness,.59*thickness,.13*thickness],wood,3)
            size=.37 if small else min(.805,max(.38,(r*r*h)**(1/3)*.327))
            count=7 if small else 12 if willow else 11
            for k in range(count):
                t=.18+.82*(k+u(.06,.93))/count
                attach=o.lerp(b,2*t) if t<=.5 else b.lerp(tip,2*t-1.)
                turn=angle+k*2.4+u(-.46,.46)
                radial=_dir(turn)
                side=Z.cross(radial)
                lift=u(-.39,.6)+(1.18 if spire else -1.6 if willow else .05)
                axis=.43*a+radial*(.54 if willow else 1.)+Z*lift
                span=size*u(.57,1.43)
                end=attach+axis*span
                mid=attach.lerp(end,.54)+Z*span*u(.072,.295)
                wing=(side+Z*u(-.92,.92))*span*(.163 if willow else .29 if pine else .32)
                tint2=_shade(tint,(.46+.44*height+.32*t)*u(.56,1.24))
                base=self.point(attach,_shade(tint2,.59))
                self.point(mid-wing,_shade(tint2,.93))
                self.point(end,_shade(tint2,1.31))
                self.point(mid+wing,tint2)
                self.faces.extend(((base,base+1,base+2),(base,base+2,base+3)))

def material(template):
    # The old volume was perforated. Here the openings lie between leaf sprays.
    mat=template.copy();mat.name='林地  枝端与复叶'
    tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    inp=bs.inputs['Alpha']
    for link in list(inp.links):tree.links.remove(link)
    inp.default_value=1.
    for n in tree.nodes:
        if n.type=='BUMP':n.inputs['Strength'].default_value=.38
        if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=9.13
    while True:
        unused=[n for n in tree.nodes if n.type!='OUTPUT_MATERIAL' and not any(o.is_linked for o in n.outputs)]
        if not unused:break
        for n in unused:tree.nodes.remove(n)
    return mat

def build():
    group=bpy.data.collections[LABEL]
    if group.get('复叶枝组'):return
    mat=None;num=0;points=0
    for q in range(5):
        for j in range(8):
            name=f'Woodland.{q}.{j}'
            old=bpy.data.meshes.get(name)
            if not old:continue
            if mat is None:mat=material(old.materials[0])
            geo=Crown()
            for i,(x,y,kind,scale,seed) in enumerate(_pattern(q,j)):
                geo.tree(x,y,kind,scale,seed,i==0)
            old.name='林地远景.'+str(q)+'.'+str(j)
            me=geo.finish(name,mat)
            me['stem_count']=old['stem_count']
            old.user_remap(me)
            me['远景树冠']=old
            points+=len(me.vertices);num+=1
    assert num==40,num
    group['复叶枝组']=num
    print('WOODLAND CROWNS',num,points,flush=True)
