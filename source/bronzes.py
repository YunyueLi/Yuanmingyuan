# SPDX-License-Identifier: GPL-3.0-or-later
"""Local bronze modelling and in-place replacement of the two fountain meshes."""
from math import cos, sin, pi, tau
import numpy as np

class Skin:
    """Blend fascia and tapered bones in metres, then extract a shared quad skin."""
    def __init__(self,step):
        self.step=step
        self.parts=[]

    def muscle(self,a,b,r,depth=None,blend=None,cut=False):
        # Longitudinal axis through the two poles. Width is transverse to
        # the sagittal plane, depth is measured in the plane of the limb.
        p,q=np.array(a),np.array(b)
        t=q-p
        length=np.linalg.norm(t)
        t=t/length
        v=np.cross(t,[1.,0.,0.])
        if np.linalg.norm(v)<1e-5:v=np.cross(t,[0.,0.,1.])
        v=v/np.linalg.norm(v)
        axes=np.array([np.cross(v,t),v,t])
        sizes=np.array([r,depth or r,length*.5])
        self.parts.append(((p+q)*.5,axes,sizes,r*.35 if blend is None else blend,cut))

    def build(self,m,metal):
        h=self.step
        def bounds(p,axes,sizes,blend,cut):
            ext=np.linalg.norm(axes*sizes[:,None],axis=0)+blend*2+h*3
            return np.array([p-ext,p+ext])
        boxes=np.array([bounds(*part) for part in self.parts])
        origin=boxes[:,0].min(axis=0)
        shape=np.ceil((boxes[:,1].max(axis=0)-origin)/h).astype(int)+2
        field=np.full(shape,1.,dtype=np.float32)
        for (p,axes,sizes,k,cut),box in zip(self.parts,boxes):
            lo,hi=np.floor((box-origin)/h).astype(int)
            sl=tuple(slice(max(0,a),b+1) for a,b in zip(lo,hi))
            f=field[sl]
            x,y,z=[(g.astype(np.float32)*h+float(origin[i]-p[i])) for i,g in enumerate(np.ogrid[sl])]
            norms=[]
            for axis,rad in zip(axes,sizes):
                a,b,c=map(float,axis/rad)
                norms.append((a*x+b*y+c*z)**2)
            length=np.sqrt(sum(norms))
            # First-order signed distance keeps the blending band constant
            # from the tip to the wide end of an elongated muscle.
            d=length*(length-1)/np.maximum(.01,np.sqrt(sum(g/float(r*r) for g,r in zip(norms,sizes))))
            d=np.where(length<.05,-min(sizes),d)
            if cut: f*=-1
            f[:]=np.minimum(f,d)-np.maximum(0.,k-np.abs(f-d))**2/(4*k)
            if cut:f*=-1
        # Each sign-changing lattice edge owns one quad. Its corners are
        # centroids of the surface crossings in the four adjacent cells.
        stride=np.array([shape[1]*shape[2],shape[2],1])
        # Resolve diagonal-only contacts before meshing. A checkerboard on
        # one face would otherwise produce four quads meeting at one edge.
        # Fill the closer outside sample. Never cut into a joint.
        inside=field<0
        for _ in range(8):
            changed=False
            for j in range(3):
                u,v=stride[(j+1)%3],stride[(j+2)%3]
                a=np.moveaxis(inside,j,0)
                p,q,r,s=a[:,:-1,:-1],a[:,1:,:-1],a[:,:-1,1:],a[:,1:,1:]
                idx=np.argwhere((p==s)&(q==r)&(p!=q))
                if not len(idx):continue
                base=idx@np.roll(stride,-j)
                corners=base[:,None]+[0,u,v,u+v]
                val=field.ravel()[corners]
                key=corners[np.arange(len(idx)),np.argmin(np.where(val>=0,val,10),axis=1)]
                field.ravel()[key]=-h*.11
                inside.ravel()[key]=True
                changed=True
            # Two opposite solid corners or two opposite void corners of
            # a cube can also meet at only one vertex.
            cubes=[inside[ix:ix+shape[0]-1,iy:iy+shape[1]-1,iz:iz+shape[2]-1]
                   for ix in (0,1) for iy in (0,1) for iz in (0,1)]
            count=sum(c.astype(np.uint8) for c in cubes)
            mask=(count==2)|(count==6)
            for j in range(4):mask&=cubes[j]==cubes[7-j]
            if mask.any():
                base=np.argwhere(mask)@stride
                corners=base[:,None]+[i*stride[0]+j*stride[1]+k for i in (0,1) for j in (0,1) for k in (0,1)]
                val=field.ravel()[corners]
                key=corners[np.arange(len(base)),np.argmin(np.where(val>=0,val,10),axis=1)]
                field.ravel()[key]=-h*.11
                inside.ravel()[key]=True
                changed=True
            if not changed:break
        quads=[];hits=[]
        for j in range(3):
            lo=tuple(slice(None,-1) if j==d else slice(None) for d in range(3))
            hi=tuple(slice(1,None) if j==d else slice(None) for d in range(3))
            coord=np.argwhere(inside[lo]!=inside[hi])
            idx=coord@stride
            f=field.ravel()[idx]
            frac=f/(f-field.ravel()[idx+stride[j]])
            pos=coord.astype(float)
            pos[:,j]+=frac
            u,v=stride[(j+1)%3],stride[(j+2)%3]
            q=idx[:,None]+np.array([0,-u,-u-v,-v])
            q[f>0]=q[f>0,::-1]
            quads.append(q);hits.append(pos)
        quads=np.vstack(quads)
        ids,index=np.unique(quads.ravel(),return_inverse=True)
        faces=index.reshape(-1,4)
        n=np.bincount(index)
        pts=np.array([np.bincount(index,weights=axis.repeat(4))/n for axis in np.vstack(hits).T]).T
        # Smooth displacement on the shared edge graph, not separate facets.
        nbr=faces[:,[1,2,3,0]].ravel()
        for strength in (.54,-.31,.48,-.23,.28):
            avg=np.array([np.bincount(index,weights=axis[nbr])/n for axis in pts.T]).T
            pts+=(avg-pts)*strength
        first=m.verts((pts*h+origin).tolist())
        for face in (faces+first).tolist():m.face(metal,face,True)

def boss(m,metal,x,y,z,rx,ry,rz,n=16,rings=8):
    """A rounded closed boss with one vertex per pole, even on tiny claws."""
    a=m.verts([(x,y,z-rz)])
    for row in range(1,rings):
        t=pi*(row/rings-.5)
        k=m.verts((x+rx*cos(t)*cos(i*tau/n),y+ry*cos(t)*sin(i*tau/n),z+rz*sin(t)) for i in range(n))
        for i in range(n):
            u=k+i;v=k+(i+1)%n
            m.face(metal,(a,v,u) if row==1 else (u-n,v-n,v,u),True)
    b=m.verts([(x,y,z+rz)])
    for i in range(n):m.face(metal,(k+i,k+(i+1)%n,b),True)

def sweep(m,metal,points,sides=14,steps=3):
    """Cubic interpolation of a cast ridge, rim, tendon, tail or antler."""
    from mathutils import Vector
    pts=[Vector(v) for v in points]
    path=[]
    for j in range(len(pts)-1):
        a,b,c,d=pts[max(0,j-1)],pts[j],pts[j+1],pts[min(j+2,len(pts)-1)]
        for k in range(steps):
            t=k/steps
            path.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    path.append(pts[-1])
    u=None
    for j,sample in enumerate(path):
        p=sample.xyz
        axis=(path[min(j+1,len(path)-1)].xyz-path[max(0,j-1)].xyz).normalized()
        u=axis.orthogonal().normalized() if u is None else (u-axis*u.dot(axis)).normalized()
        v=axis.cross(u)
        start=m.verts(tuple(p+max(.0006,sample.w)*(u*cos(tau*i/sides)+v*sin(tau*i/sides))) for i in range(sides))
        if not j:m.face(metal,tuple(reversed(range(start,start+sides))))
        else:
            for i in range(sides):
                a=start+i;b=start+(i+1)%sides
                m.face(metal,(a-sides,b-sides,b,a),True)
    m.face(metal,tuple(range(start,start+sides)))

def ear(m,metal,s,hound=False):
    """Paired folded outer ears, with a hollow on the forward face."""
    from mathutils import Vector
    if hound:
        root=Vector((s*.072,-.447,.89));axis=Vector((s*.085,.125,-.075))
        width=Vector((s*.43,.05,.91)).normalized();size=.057
    else:
        root=Vector((s*.095,-.58,2.042));axis=Vector((s*.249,.087,.186))
        width=Vector((-s*.60,0,.80));size=.077
    normal=axis.cross(width).normalized()
    # Positive local cross-section winds around the direction of extrusion.
    width=normal.cross(axis).normalized()
    N=18
    for j in range(16):
        f=j/15
        center=root+axis*f
        center.z+=sin(pi*f)*(.050 if hound else .019)
        center.y+=.034*sin(pi*f)
        w=size*(.045+.955*sin(.25+(pi-.25)*f)**.84)
        def point(i):
            t=tau*i/N
            a,b=cos(t),sin(t)
            return tuple(center+w*(width*a+normal*(b*.155+s*.47*(1-a*a))))
        first=m.verts(point(i) for i in range(N))
        if j==0:m.face(metal,tuple(range(first+N-1,first-1,-1)))
        else:
            for i in range(N):
                a=first+i;b=first+(i+1)%N
                m.face(metal,(a-N,b-N,b,a),True)
    m.face(metal,tuple(range(first,first+N)))

def install():
    """Replace Blender mesh data in place. No temporary objects or new instances."""
    import bpy
    import xiyang
    names=('大水法  逐鹿与八道角泉','水猎  铜犬')
    originals=[bpy.data.objects[n].data for n in names]
    groups=[[o for o in bpy.data.objects if o.type=='MESH' and o.data==mesh] for mesh in originals]
    if list(map(len,groups))!=[1,10]:
        raise RuntimeError('Expected one stag and ten linked hounds, found '+str(list(map(len,groups))))
    materials={mat.name:mat for mesh in originals for mat in mesh.materials if mat}
    shapes=xiyang.wildlife(mesh_only=True,materials=materials)
    updates=[]
    for old,shape in zip(originals,shapes):
        new=bpy.data.meshes.new(old.name+' 修形')
        new.from_pydata(shape.v,[],shape.f)
        slots=list(old.materials)
        for mat in slots:new.materials.append(mat)
        translate=[slots.index(mat) for mat in shape.ms]
        new.polygons.foreach_set('material_index',[translate[i] for i in shape.mi])
        new.polygons.foreach_set('use_smooth',shape.sm)
        for key in old.keys():new[key]=old[key]
        new.update()
        if new.validate():raise RuntimeError('Invalid geometry: '+old.name)
        updates.append(new)
    for group,old,new in zip(groups,originals,updates):
        name=old.name
        for obj in group:obj.data=new
        if not old.users:
            bpy.data.meshes.remove(old)
            new.name=name
    return updates
