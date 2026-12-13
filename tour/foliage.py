# SPDX-License-Identifier: GPL-3.0-or-later
"""Reversible visibility changes in the current view layer. No scene edits."""
from math import hypot,ceil
from zlib import crc32

def clip_planes(eye,lens):
    """Prefer depth precision at altitude. Include the outermost western ridge."""
    x,y,z=eye
    if z>=1100:near=1.7
    elif z>=290:near=.48
    elif z>=64:near=.16
    elif z>=16:near=.07
    elif lens>54:near=.009
    else:near=.028
    return near,1000*ceil((6050+hypot(x,y,z))/1000)

def visibility_groups(scene,layer,space):
    # Ignore hidden or selected items, the near bank, bamboo, grasses and lotus.
    root=scene.collection.children
    def eligible(obj):
        return (obj.type=='MESH' and not obj.hide_get(view_layer=layer)
                and not obj.select_get(view_layer=layer)
                and obj.visible_get(view_layer=layer,viewport=space))
    grove=root.get('Grove')
    if grove:
        for band in grove.children:
            if not band.name.startswith('Grove '):continue
            # A newly modelled crown can have many linked branch objects.
            # Resolve visibility once at the mother tree's root. Keeping the
            # whole group visible while editing one member prevents detached
            # leafy branches when crossing a distance threshold.
            stems={}
            for obj in band.objects:
                if obj.type!='MESH':continue
                data=obj.data.name
                if not data.startswith('Grove.'):continue
                root_obj=obj.parent if data.startswith('Grove.spray.') and obj.parent else obj
                stems.setdefault(root_obj,[]).append(obj)
            for obj,parts in stems.items():
                if not all(eligible(part) for part in parts):continue
                data=obj.data.name
                # Stable choices for every stem. Keep a sparse distant canopy
                # in all directions, including aerial and cross-pond views.
                slot=crc32(obj.name.encode('utf-8'))&7
                if data.startswith('Grove.shrub.'):
                    radius=(76,38,48,32,58,41,52,36)[slot]
                else:
                    if not slot:continue
                    radius=(0,65,93,58,129,71,99,61)[slot]
                x,y,_=obj.matrix_world.translation
                yield x,y,radius,tuple(parts)
    flora=root.get('Flora')
    if not flora:return
    willows={}
    for obj in flora.objects:
        if obj.type!='MESH' or not obj.data.name.startswith('Salix.tuft.'):continue
        trunk=obj.parent
        if trunk is not None and trunk.type=='MESH' and trunk.data.name.startswith('Salix.skeleton.'):
            willows.setdefault(trunk,[]).append(obj)
    for trunk,tips in willows.items():
        x,y,_=trunk.matrix_world.translation
        # willow() produces four terminal sprays per secondary limb. Keep
        # the outward end on every limb. At medium range keep two sprays.
        batches={18:[],43:[]}
        for i,obj in enumerate(tips):
            if i%4!=3 and eligible(obj):
                batches[43 if i%4==1 else 18].append(obj)
        for radius,objects in batches.items():
            if objects:yield x,y,radius,tuple(objects)

class Canopy:
    def __init__(self,scene,layer,space):
        self.layer=layer
        self.groups=tuple(visibility_groups(scene,layer,space))
        self.hidden=set()
        self.anchor=None

    def plan(self,eye):
        x,y,z=eye
        rise=min(.62,max(0.,(z-18)*.012))
        target=set()
        for u,v,r,objects in self.groups:
            # 7 m of hysteresis prevents toggling while pausing at a cut.
            limit=r*(1+rise)+(-3.5 if objects[0] in self.hidden else 3.5)
            if (x-u)**2+(y-v)**2>limit**2:target.update(objects)
        return target

    def update(self,eye):
        if self.anchor is not None:
            x,y,z=self.anchor
            if (eye[0]-x)**2+(eye[1]-y)**2<12.25 and abs(eye[2]-z)<6:return
        self.anchor=tuple(eye)
        target=self.plan(eye)
        for obj in self.hidden-target:
            obj.hide_set(False,view_layer=self.layer)
            self.hidden.discard(obj)
        for obj in target-self.hidden:
            obj.hide_set(True,view_layer=self.layer)
            self.hidden.add(obj)

    def restore(self):
        for obj in self.hidden:
            try:obj.hide_set(False,view_layer=self.layer)
            except (ReferenceError,RuntimeError):pass
        self.hidden.clear()
        self.anchor=None
