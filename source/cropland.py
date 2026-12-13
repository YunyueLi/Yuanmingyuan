# SPDX-License-Identifier: GPL-3.0-or-later
"""Cultivated relief in the documented agricultural sectors outside the gardens.
The small bunds, field shapes, crop height and breaks are reconstructed scenery.
"""
from math import sin,ceil
from random import Random
import bpy
import numpy as np
import reach

# West of the gardens, leave the horse grounds, Kunming basin and historic
# village sites open. Northern bands stop before the projected drain.
SECTORS=[
    ('园北',-270,926,1180,1344,.088),
    ('北洼',1220,911,2120,1430,-.047),
    ('东郊',2280,-127,3190,830,-.053),
    ('东北',2220,936,3150,1675,-.131),
    ('马厂南',-1010,-1980,-444,-1734,.052),
    ('六郎庄',-1045,-2380,-565,-2015,.092),
    ('巴沟西',-1610,-3090,-716,-2518,.15),
    ('北坞',-3480,-2150,-2917,-1210,.083),
    ('功德寺',-3110,-981,-2520,-705,.119)]
def build():
    sc=bpy.context.scene
    col=bpy.data.collections[reach.LABEL]
    if col.get('畦面'):return
    main=sc.objects['三园  地形与河床']
    outer=sc.objects['京西  山前田野']
    rng=Random(18600416);u=rng.uniform
    def ground(x,y):
        obj=main if -500<=x<=2529 and -1249<=y<=820 else outer
        ok,p,normal,_=obj.ray_cast((x,y,180.),(0,0,-1))
        if not ok or p.z<.44 or p.z>18.5 or normal.z<.945:return
        return p.z
    mat=reach.soil()
    mat.name='京西  青稻与田塍'
    for n in mat.node_tree.nodes:
        if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=.107
        if n.type=='BUMP':n.inputs['Distance'].default_value=.136
        if n.type=='VALTORGB':
            for e,v in zip(n.color_ramp.elements,(.586,1.26)):e.color=(v,v,v,1.)
    total=0
    for name,xmin,ymin,xmax,ymax,slope in SECTORS:
        def xy(a,b):
            # A sheared grid follows the bend of a feeder. Use identical
            # coordinates for shared borders, offset the ditches into each cell.
            x=xmin+a+slope*b+6.9*sin(.017*b+.007*a)
            y=ymin+b+.034*a+9.6*sin(.011*a+.0047*b)
            return x,y
        vertices=[];faces=[];colors=[]
        def plot(x,y,w,d,tone):
            nx=ceil(w/13.);ny=ceil(d/13.)
            # Boundary order is counterclockwise. The outside lip dives into
            # the parent surface. The sunken inside strip is the irrigation bed.
            us=[i/nx for i in range(nx+1)]
            vs=[j/ny for j in range(ny+1)]
            edge=[(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)]
            base=[]
            for b in vs:
                for a in us:
                    ex,ey=xy(x+w*a,y+d*b)
                    z=ground(ex,ey)
                    if z is None:return False
                    base.append(z)
            if max(base)-min(base)>2.45:return False
            lip=(.157,.122,.065);damp=(.042,.071,.049)
            previous=None
            for inset,dz,c in [(0.,-.38,lip),(.55,.28,lip),(1.54,.32,lip),(1.99,.107,damp),(2.94,.116,damp),(3.37,.404,tone)]:
                loop=[]
                for i,j in edge:
                    a,b=us[i],vs[j]
                    ex,ey=xy(x+inset+(w-inset*2)*a,y+inset+(d-inset*2)*b)
                    z=ground(ex,ey)
                    if z is None:z=base[i+j*(nx+1)]
                    loop.append(len(vertices));vertices.append((ex,ey,z+dz))
                    colors.append(c)
                if previous is not None:
                    for k in range(len(loop)):
                        faces.append((previous[k-1],previous[k],loop[k],loop[k-1]))
                previous=loop
            table=dict(zip(edge,previous))
            for j in range(1,ny):
                for i in range(1,nx):
                    a,b=us[i],vs[j]
                    ex,ey=xy(x+inset+(w-inset*2)*a,y+inset+(d-inset*2)*b)
                    z=ground(ex,ey)
                    if z is None:z=base[i+j*(nx+1)]
                    table[i,j]=len(vertices);vertices.append((ex,ey,z+u(.402,.554)))
                    f=u(.862,1.127)
                    colors.append(tuple(e*f for e in tone))
            for j in range(ny):
                for i in range(nx):
                    faces.append(tuple(table[t] for t in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
            return True
        count=0;y=u(0,48.)
        while y<ymax-ymin-49:
            d=min(ymax-ymin-y,u(57.,129.))
            x=u(0,98.)
            while x<xmax-xmin-40:
                w=min(xmax-xmin-x,u(44.,92.))
                if rng.random()<.93 and not (name=='六郎庄' and x<120 and y<106):
                    sun=u(.12,.9);l=u(.78,1.14)
                    tone=((.032+.12*sun)*l,(.089+.138*sun)*l,(.019+.021*sun)*l)
                    if plot(x,y,w,d,tone):count+=1
                x+=w+u(.4,4.4)
            y+=d+u(1.1,6.1)
        if not faces:continue
        me=bpy.data.meshes.new('京西  田塍  '+name)
        me.from_pydata(vertices,[],faces,shade_flat=False)
        me.materials.append(mat)
        vc=me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        cl=np.column_stack((colors,np.ones(len(colors),'f4'))).astype('f4')
        vc.data.foreach_set('color',cl.ravel())
        me.color_attributes.active_color=vc;me.update()
        o=bpy.data.objects.new(me.name,me);col.objects.link(o)
        o['畦面']=count;o['依据']='京西农田景观分区推演，畦界非图档实测。见 research/园外田野.md'
        total+=count
        print('PLANTING',name,count,len(vertices),flush=True)
    assert total>90
    col['畦面']=total
