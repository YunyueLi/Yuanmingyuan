# SPDX-License-Identifier: GPL-3.0-or-later
"""Bake measured support, body clearance and overlapping stairs from Blender geometry.
WALK_OUT overrides the output directory. FIELD=17,20,21 selects collections.
Each package starts with its ordinary ground field and may include small upper decks.
All entries use the original millimetre grid contract understood by web/mesh.js.
"""
import bpy,numpy as np,math,json,struct,base64,gzip,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=bpy.data.scenes.get('万方安和  三园') or bpy.context.scene
terrain=s.objects['三园  地形与河床']
D=Path(os.environ.get('WALK_OUT',root/'web'/'data'))
D.mkdir(parents=True,exist_ok=True)
checks=D if os.getenv('WALK_OUT') else root/'.work'
checks.mkdir(parents=True,exist_ok=True)
INVALID=-32768
HEAD=1.725
# A narrow local search column for each of the two superimposed return stairs.
# The prior determines where to cast, never the walking surface itself.
def moon(level):
    base,n=((3.93,18),(10.41,14))[level]
    def limits(x,y):
        a,b=x-1528,y-202
        if -3.96<=a<=-1.48 and -2.456<=b<=2.756:
            run=1 if b>=1.53 else (b+2.43)/3.96 if a< -2.728 else 1+(1.53-b)/3.96
            h=base+.18*n*run
            return h-.125,h+.275
        if -4.05<a< -2.72 and -3.69<b< -2.456:
            return base-.073,base+.23
        if -2.728<=a<-1.36 and -3.69<b<-2.456:
            return base+.36*n-.088,base+.36*n+.182
        return None
    return limits

def yichun(x,y):
    if abs(x-1233.6)<1.04 and y<559.70:
        h=2.42+min(4.18,max(0,(y-552.6)*.19/.32))
        return h-.12,h+.255
    h=6.6+.52*min(1,max(0,(y-561.58)/14.84))+.20*min(1,max(0,(y-587.58)/15.84))
    return h-.105,h+.168

def haiyan(x,y):
    # Include the actual 32 wedge-shaped treads, not an infinite plane over the pool.
    if x<1654.51 and abs(y-510)>3.84:
        if abs(y-510)>16.36:return None
        return 1.62,6.825
    return 6.54,6.825

def yuanying(x,y):
    if y<534.91 and abs(abs(x-1771)-21.273)<2.46:
        h=1.72+4*min(1,max(0,(y-525.595)/9.175))
        return h-.10,h+.259
    return 5.59,6.208

# Footprint, sampling interval and vertical search windows. Overlap extends at
# least one pace past each first riser so the masks never tear at the landing.
DECKS={
 'walk_temple':[('link36',(1382.,-974.),(196.,44.),.18,None)],
 'walk_fanghu':[('level_fanghu',(1230.9,549.45),(22.2,66.1),.06,yichun)],
 'walk_moon':[('level_moon2',(1521.8,195.8),(12.4,12.4),.045,lambda x,y:(10.322,10.592)),
              ('level_moon3',(1521.8,195.8),(12.4,12.4),.045,lambda x,y:(15.362,15.632)),
              ('level_moonA',(1523.8,198.25),(3,6.8),.045,moon(0)),
              ('level_moonB',(1523.8,198.25),(3,6.8),.045,moon(1))],
 'walk_west':[('level_haiyan',(1639.1,488.85),(28.6,42.3),.0625,haiyan),
              ('level_yuanying',(1746.5,524.15),(49,39.45),.075,yuanying)]
}
# Extra entries keep the established axis grid and its registration intact.
YARDS=[('court29',(172.,-650.),(214.,136.),.115,None),
       ('posts29',(212.,-862.),(134.,213.),.129,None)]
def geometry(items,origin,size,cap):
    verts=[];faces=[];edges=[];furniture=[]
    for ob in items:
        if ob.type!='MESH' or ob.hide_render or ob.name.startswith('水线 '):continue
        matrix=ob.matrix_world
        box=[matrix@Vector(v) for v in ob.bound_box]
        if max(v.z for v in box)<0 or min(v.z for v in box)>cap+HEAD:continue
        if any(min(v[j] for v in box)>origin[j]+size[j] or max(v[j] for v in box)<origin[j] for j in [0,1]):continue
        me=ob.data
        xyz=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',xyz)
        m=np.array(matrix)
        pts=xyz.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        idx=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',idx)
        idx=idx.reshape(-1,3)
        z=pts[:,2][idx]
        idx=idx[(z.max(1)>.02)&(z.min(1)<cap+HEAD)]
        if not len(idx):continue
        # Keep tagged furniture and vessels in the BVH as obstacles, never supports.
        blocked=not ob.name.startswith(('东路  斜堤至','西路  一亩园至')) and any(k in ob.name for k in ('铜炉与石座','花梨木案','榆木桌','板凳','炕床',
            '坐垫','衣架','宝座','周壁案','节宴席案','帐榻','香几','御案','炕桌','水缸','粗陶','竹提篮','挡众木'))
        furniture.extend([blocked]*len(idx))
        # A 12 mm door leaf can fall between all vertical rays. Project vertical
        # facets into a narrow collision strip at body height instead.
        tri=pts[idx]
        tall=np.ptp(tri[:,:,2],axis=1)>.269
        t=tri[tall]
        if len(t):
            normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
            edges.append(t[np.abs(normal[:,2])<.021*np.linalg.norm(normal[:,:2],axis=1)])
        ids,inv=np.unique(idx.ravel(),return_inverse=True)
        faces.extend((inv.reshape(-1,3)+len(verts)).tolist());verts.extend(pts[ids].tolist())
    print('BVH',len(verts),len(faces),flush=True)
    return BVHTree.FromPolygons(verts,faces,all_triangles=True),furniture,np.concatenate(edges) if edges else []

def barriers(ar,origin,step,edges):
    if not len(edges):return
    # Rasterize each facet at <= .4 grid pitches. A floor or stair riser only
    # interrupts the body if its top rises more than a legal step above this cell.
    ny,nx=ar.shape
    for k in range(0,len(edges),24000):
        t=edges[k:k+24000]
        p=(t[:,:,:2]-origin)/step
        use=(p[:,:,0].max(1)>-.5)&(p[:,:,0].min(1)<nx)&(p[:,:,1].max(1)>-.5)&(p[:,:,1].min(1)<ny)
        p=p[use];t=t[use]
        if not len(p):continue
        # For a true vertical face the projection is a segment. Select its longest axis.
        axis=np.ptp(p,axis=1).argmax(1)
        j=np.arange(len(p))
        r=p[j,:,axis]
        a,b=p[j,r.argmin(1)],p[j,r.argmax(1)]
        lo,hi=t[:,:,2].min(1)*1000,t[:,:,2].max(1)*1000
        n=np.maximum(1,np.ceil(np.abs(b-a).max(1)*2.5).astype('i'))
        take=np.repeat(j,n+1)
        u=(np.arange(len(take))-(np.cumsum(n+1)-n-1)[take])/n[take]
        xy=np.floor(a[take]+(b-a)[take]*u[:,None]+.5).astype('i')
        x,y=xy.T
        keep=(x>=0)&(x<nx)&(y>=0)&(y<ny)
        x,y,take=x[keep],y[keep],take[keep]
        base=ar[y,x].astype('i')
        valid=(base>0)&(hi[take]>base+334)&(lo[take]<base+HEAD*1000)
        ar[y[valid],x[valid]]=INVALID

def survey(name,origin,size,step,geo,cap,limits=None):
    tree,furniture,edges=geo
    nx,ny=[round(v/step) for v in size]
    ar=np.full((ny,nx),INVALID,np.int16)
    down=(0.,0.,-1.)
    for j in range(ny):
        y=origin[1]+j*step
        for i in range(nx):
            x=origin[0]+i*step
            if limits:
                band=limits(x,y)
                if not band:continue
                lo,hi=band;ground=-1
            else:
                lo,hi=.092,cap+.025
                ok,q,n,_=terrain.ray_cast((x,y,12.),down)
                ground=q.z if ok else -1
            u,r,face,d=tree.ray_cast((x,y,hi),down,hi-lo+.035)
            top=max(ground,u.z if u else -2.)
            if top<lo:continue
            if u and ground<=u.z+.015:
                if furniture[face]:continue
                if abs(r.z)<.57:
                    # A thin moulding atop a level sill can be steeper than a
                    # shoe can stand on. Accept only with a real slab underneath.
                    if not limits:continue
                    q,n,idx,_=tree.ray_cast((x,y,lo+.006),(0.,0.,1.),.159)
                    if not q or furniture[idx] or abs(n.z)<.7:continue
            elif not limits and n.z<.54:continue
            c,_,_,_=tree.ray_cast((x,y,top+HEAD),down,HEAD-.123)
            if c:continue
            ar[j,i]=round(top*1000)
    if name=='axis':
        seam=(ar[1:-1,:]>=0)&(ar[1:-1,:]+356<np.minimum(ar[:-2,:],ar[2:,:]))
        for j,i in zip(*np.nonzero(seam)):
            j+=1;x=origin[0]+i*step;y=origin[1]+j*step
            pair=[tree.ray_cast((x,y+dy,cap+.025),down,cap+.05)[0] for dy in (-.008,.008)]
            if all(p is not None for p in pair) and abs(pair[0].z-pair[1].z)<.212:
                ar[j,i]=max(ar[j,i],round(1000*min(p.z for p in pair)))
    barriers(ar,origin,step,edges)
    pad=np.pad(ar,1,mode='edge')
    v=ar.copy()
    # Joint horizontal clearance and head clearance. At a stair start a
    # missing cell on the other layer is handled by the overlapping collar.
    for j,i in [(0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
        b=pad[1+j:1+j+ny,1+i:1+i+nx]
        v[(b<0)|(b.astype('i')-ar>375)]=INVALID
    print('walking',name,np.count_nonzero(v>0),flush=True)
    np.save(checks/('check'+name+'.npy'),v)
    return [name,ny,nx,*origin,step],v.tobytes()

def field(name,origin,size,step,items,cap):
    decks=DECKS.get(name,[])
    x0,extent=origin,size
    if name=='walk_temple':extent=(308.,222.)
    if name=='axis' and any(o.name.startswith('挡众木') for o in items):
        decks=YARDS;x0,extent=(172,-862),(214,442)
    geo=geometry(items,x0,extent,{'walk_moon':15.75,'walk_fanghu':7.65,'walk_west':6.95}.get(name,cap+.1))
    parts=[survey(name,origin,size,step,geo,cap)]
    for key,start,extent,dx,limits in decks:parts.append(survey(key,start,extent,dx,geo,cap,limits))
    hdr=json.dumps([meta for meta,data in parts]).encode();hdr+=b' '*(-len(hdr)%4)
    raw=struct.pack('<I',len(hdr))+hdr+b''.join(data+b'\0'*(-len(data)%4) for meta,data in parts)
    b=base64.b64encode(gzip.compress(raw,compresslevel=4,mtime=0))
    path=D/(name+'.js')
    path.write_bytes(b'window.loadGarden("'+name.encode()+b'","'+b+b'");')
def objects(groups):
    return list(dict.fromkeys(o for c in s.collection.children_recursive if c.name[:2] in groups and not c.name.endswith('石山与庭树') for o in c.objects))
def selected(number,name):
    options=os.getenv('FIELD','').split(',')
    return options==[''] or str(number) in options or name in options
if os.getenv('SKIP_WAN')!='1' and (selected(1,'walk') or selected(30,'walk_xing')):
    field('walk',(-36,-32),(88,66),.065,objects(('01','02','03','04','06','30')),1.49)
gate=objects(('12','13','24','29'))
if gate and os.getenv('SKIP_AXIS')!='1' and (selected(12,'axis') or selected(29,'axis')):field('axis',(210,-614),(138,193),.115,gate,3.12)
for num,name,origin,size,step,cap in [
    (15,'walk_isle',(945,116),(133,99),.12,3.26),
    (16,'walk_nine',(178,-435),(171,208),.126,3.34),
    (17,'walk_west',(1590,452),(236,136),.128,2.57),
    (18,'walk_jade',(1424,-803),(64,64),.09,2.11),
    (20,'walk_fanghu',(1135,488),(188,159),.12,3.26),
    (21,'walk_moon',(1474,148),(108,108),.105,4.07),
    (26,'walk_qichun',(1498,-991),(174,280),.10,2.51),
    (30,'walk_xing',(24,-108),(142,95),.1,2.13),
    (35,'walk_fan',(120,-1110),(456,476),.22,1.95),
    (36,'walk_temple',(1272,-979),(126,222),.10,2.49)]:
    if not selected(num,name):continue
    ls=objects(('17','27','28') if num==17 else ('35','29','12') if num==35 else ('36','26') if num in (26,36) else (str(num),))
    if ls:field(name,origin,size,step,ls,cap)
