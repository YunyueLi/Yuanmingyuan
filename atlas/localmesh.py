# SPDX-License-Identifier: GPL-3.0-or-later
"""Locally bisect a relief TIN, preserving face assignments and point colours.
Shared cut vertices keep both banks welded to the surrounding triangles.
"""
import numpy as np

def refine(mesh,mask,max_edge=1.15):
    v=np.empty(len(mesh.vertices)*3,'f4');mesh.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    t=np.empty(len(mesh.loop_triangles)*3,'i');mesh.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
    # The full garden may have received the pond margins and field colours
    # before an individual building calls refine(). clear_geometry() will
    # discard these layers, so keep the original vertex order and interpolate
    # in linear colour space, including the terrain blending mask in alpha.
    if len(t)!=len(mesh.polygons):raise ValueError('局部细分仅适用于三角地形')
    active=mesh.color_attributes.active_color
    active=active.name if active else None
    colours={}
    for attr in mesh.color_attributes:
        if attr.domain!='POINT':raise ValueError('地形色层须按顶点存储')
        a=np.empty((len(v),4),'f4')
        attr.data.foreach_get('color',a.ravel())
        colours[attr.name]=(attr.data_type,a)
    mi=np.empty(len(t),'i4');mesh.polygons.foreach_get('material_index',mi)
    sm=np.empty(len(t),bool);mesh.polygons.foreach_get('use_smooth',sm)
    for _ in range(7):
        # Assemble a common edge set for both sides of each split.
        region=mask(v[:,0],v[:,1])
        chunk=t[np.any(region[t],axis=1)]
        edges=np.vstack([chunk[:,[j,(j+1)%3]] for j in range(3)])
        d=v[edges[:,0],:2]-v[edges[:,1],:2]
        edges=np.unique(np.sort(edges[(d*d).sum(1)>max_edge**2],axis=1),axis=0)
        if not len(edges):break
        cut=dict(zip((tuple(x) for x in edges),range(len(v),len(v)+len(edges))))
        new=np.mean(v[edges],axis=1)
        for key,(kind,a) in colours.items():
            colours[key]=(kind,np.vstack([a,np.mean(a[edges],axis=1)]))
        opts=np.zeros(len(v),bool);opts[edges.ravel()]=True
        changed=np.count_nonzero(opts[t],axis=1)>=2
        pieces=[];multiplicity=[]
        def point(x,y):return cut.get((x,y) if x<y else (y,x))
        for a,b,c in t[changed].tolist():
            x=point(a,b);y=point(b,c);z=point(c,a)
            # For a triangular face, k cut edges create k+1 daughters.
            # changed can include faces touching a cut only at vertices.
            multiplicity.append(1+int(x is not None)+int(y is not None)+int(z is not None))
            if not(x or y or z):pieces.append((a,b,c));continue
            if x and y and z:
                pieces.extend(((a,x,z),(x,b,y),(y,c,z),(x,y,z)))
                continue
            for k in range(3):
                if x and not z:break
                a,b,c=b,c,a;x,y,z=y,z,x
            pieces.append((a,x,c))
            if y:pieces.extend(((x,b,y),(y,c,x)))
            else:pieces.append((x,b,c))
        t=np.vstack([t[~changed],np.array(pieces,'i')])
        mi=np.r_[mi[~changed],np.repeat(mi[changed],multiplicity)]
        sm=np.r_[sm[~changed],np.repeat(sm[changed],multiplicity)]
        v=np.vstack([v,new])
    if len(v)==len(mesh.vertices):return
    print('Relief refinement',len(mesh.vertices),'->',len(v),'vertices',flush=True)
    for key in colours:mesh.color_attributes.remove(mesh.color_attributes[key])
    mesh.clear_geometry()
    mesh.vertices.add(len(v));mesh.loops.add(t.size);mesh.polygons.add(len(t))
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.foreach_set('vertex_index',t.ravel())
    mesh.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32))
    mesh.polygons.foreach_set('material_index',mi)
    mesh.polygons.foreach_set('use_smooth',sm)
    mesh.update(calc_edges=True)
    for name,(kind,a) in colours.items():
        attr=mesh.color_attributes.new(name=name,type=kind,domain='POINT')
        attr.data.foreach_set('color',a.ravel())
    if active:mesh.color_attributes.active_color=mesh.color_attributes[active]
