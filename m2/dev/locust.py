# SPDX-License-Identifier: GPL-3.0-or-later
"""Retain attachment points and replace the coarse folded sprays with pinnate leaves."""
import numpy as np,bpy
from mathutils import Vector as V
def foliage(me):
    key='宫垣复叶 '+me.name
    cache=bpy.data.meshes.get(key)
    if cache:return cache
    n=len(me.vertices);cols=np.empty((n,4),'f4')
    def read(attr,prop,out):
        attr.foreach_get(prop,out.ravel());return out
    read(me.color_attributes['Pigment'].data,'color',cols)
    xyz=read(me.vertices,'co',np.empty((n,3),'f4'))
    index=read(me.polygons,'material_index',np.empty(len(me.polygons),'i4'))
    lens=read(me.polygons,'loop_total',np.empty(len(index),'i4'))
    off=read(me.polygons,'loop_start',np.empty(len(index),'i4'))
    loop=read(me.loops,'vertex_index',np.empty(len(me.loops),'i4'))
    qs=np.where(lens==4)[0]
    quad=loop[off[qs,None]+np.arange(4)]
    # Two quads in each summer spray share the longitudinal fold.
    selector=(quad[:,1]==quad[:,0]+3)&(quad[:,3]==quad[:,0]+4)
    first=qs[selector]
    sel=(first+1<len(index))
    first=first[sel]
    first=first[(lens[first+1]==4)&(loop[off[first+1]]==loop[off[first]])]
    if not len(first):
        first=qs[(quad[:,1]==quad[:,0]+3)&(quad[:,2]==quad[:,0]+2)&(quad[:,3]==quad[:,0]+1)]
        paired=False
    else:paired=True
    print('PINNATE',me.name,n,len(first),flush=True)
    if not len(first):raise ValueError("未找到可替换的槐叶")
    mask=np.ones(len(index),dtype=bool);mask[first]=False
    if paired:mask[first+1]=False
    trunk=[tuple(loop[off[i]:off[i]+lens[i]]) for i in np.where(mask)[0]]
    root=loop[off[first]]
    P=xyz[root];A=xyz[root+2]-P;Y=xyz[root+1]-xyz[root+3];N=len(P)
    Z=np.array([0.,0.,1.],dtype='f4')
    def unit(x):return x/np.maximum(.000001,np.linalg.norm(x,axis=1)[:,None])
    U=unit(A);W=unit(Y)
    rng=np.random.default_rng(2132)
    def u(a,b):return rng.uniform(a,b,(N,1)).astype('f4')
    D=unit(np.cross(U,W));A*=1.22
    C=cols[root+1,:3].copy()
    # Chlorophyll gradient on exposed sprays, variation shared down a stem.
    height=(P[:,2:3]-P[:,2].min())/max(.01,float(np.ptp(P[:,2])))
    C*=u(.96,1.54)*(1+height*.48)*np.array([[1.17,1.055,.87]],"f4")
    co=[xyz];rgb=[cols];face=[];mat=[]
    def emit(vs,fs,factor):
        start=sum(len(z) for z in co)
        co.append(np.stack(vs,axis=1).reshape(-1,3))
        rgb.append(np.column_stack([(C[:,None]*factor[:,None]*np.linspace(.74,1.28,len(vs),dtype='f4')[None,:,None]).reshape(-1,3),np.ones(N*len(vs),'f4')]))
        for f in fs:
            face.append(start+np.arange(N,dtype='i4')[:,None]*len(vs)+np.array(f,dtype='i4'))
            mat.append(index[first])
    emit([P-.0012*W,P+.0012*W,P+A+.0005*W,P+A-.0005*W],[[0,1,2,3]],u(.46,.77))
    for j in range(9):
        if j==8:
            R=P+A;axis=unit(U+W*u(-.22,.22))
        else:
            t=.14+(j//2)*.216+u(-.023,.023)
            R=P+A*t;axis=unit(W*((-1)**j)+U*u(.23,.87)+Z*u(-.61,.34))
        length=u(.062,.099)
        B=unit(np.cross(axis,D)+Z*u(-.54,.46))*length*u(.18,.277)
        L=axis*length;M=R+L*.54+Z*u(.002,.011)
        tip=R+L-Z*u(.002,.018)
        emit([R,R+.23*L-.83*B,M-B,tip-.159*L-.72*B,tip,tip-.16*L+.69*B,M+B,R+.20*L+.71*B],[[0,1,2,3,4],[0,4,5,6,7]],u(.77,1.24))
    out=bpy.data.meshes.new(key)
    # Keep the narrow woody axes and the same material slots as the parent tree.
    out.from_pydata(np.vstack(co).tolist(),[],trunk+[s for group in face for s in group.tolist()])
    for i,m in enumerate(me.materials):
        if i in set(index[first].tolist()):
            m=m.copy();m.name="槐叶  双面透光"
            n=m.node_tree.nodes;link=m.node_tree.links.new
            outnode=next(a for a in n if a.type=='OUTPUT_MATERIAL')
            mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.31
            face=n.new('ShaderNodeBsdfTranslucent')
            attr=n.new('ShaderNodeAttribute');attr.attribute_name='Pigment'
            link(attr.outputs['Color'],face.inputs[0])
            link(outnode.inputs[0].links[0].from_socket,mix.inputs[1])
            link(face.outputs[0],mix.inputs[2]);link(mix.outputs[0],outnode.inputs[0])
        out.materials.append(m)
    out.polygons.foreach_set('material_index',np.concatenate([index[mask]]+mat).astype('i4'))
    pg=out.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
    pg.data.foreach_set('color',np.vstack(rgb).astype('f4').ravel())
    out.update()
    return out
