# SPDX-License-Identifier: GPL-3.0-or-later
"""From the open Blender master to compact, local-file compatible mesh streams."""
from pathlib import Path
import os,sys,json,gzip,base64,struct,bpy
import numpy as np
from collections import defaultdict
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]; DEST=ROOT/'web'/'data';DEST.mkdir(exist_ok=True,parents=True)
sys.path[:0]=[str(ROOT),str(ROOT/'source')]
only=os.getenv('PACK','').split(',')
scene=bpy.data.scenes.get('万方安和  三园') or bpy.context.scene
groups=defaultdict(lambda:defaultdict(list))
import membership
owner=membership.index()
cameras=[];views={}
for obj in scene.objects:
    if obj.type=='CAMERA' and obj.name[:2].isdigit():
        v=obj.matrix_world.to_quaternion()@Vector((0,0,-1))
        cameras.append([obj.name,list(obj.matrix_world.translation),list(v),obj.data.lens])
    if obj.type=='CAMERA' and obj.name.startswith('巡景  '):
        aim=obj.matrix_world.to_quaternion()@Vector((0,0,-1))
        eye=obj.matrix_world.translation
        target=obj.get('朝向目标',eye+aim*(obj.data.dof.focus_distance if obj.data.dof.use_dof else 20.))
        views[obj.name[len('巡景  '):]]=[list(eye),list(target),obj.data.lens]
    if obj.type!='MESH':continue
    name=obj.name;data=obj.data.name;c=owner[obj]
    # Runtime valves drive the jets. Including the offline exposure here
    # would leave a second, stationary stream behind a closed nozzle.
    if name.startswith(('三园  水位','水线 ','辰首涌泉  水膜与飞沫')) or obj.hide_render and name!='汎舟  小艇':continue
    zone='palace'
    if data.startswith('Grove.'):zone='grove'
    elif c[:2] in ['00','08']:zone='land'
    elif c.startswith('12'):zone='gate'
    elif c.startswith('13'):zone='hall'
    elif c.startswith('14') or c.startswith('林地'):zone='forest'
    elif c[:2].isdigit() and int(c[:2])>14:zone='region'+c[:2]
    elif c[:2]=='07' or c=='Flora':zone='life'
    elif name.startswith('水下'):zone='base'
    elif c[:2]=='06':zone='inside'
    elif c[:2]=='10':zone='boat'
    groups[zone][obj.data].append(obj)
def emit(name,blob):
    b=base64.b64encode(gzip.compress(blob,compresslevel=3,mtime=0))
    file=DEST/(name+'.js')
    tmp=file.with_suffix('.tmp')
    tmp.write_bytes(b'window.loadGarden("'+name.encode()+b'","'+b+b'");')
    os.replace(tmp,file)
    print('OUTPUT',name,len(blob),len(b),flush=True)
def get(seq,prop,dim=3,ty='f4'):
    a=np.empty(len(seq)*dim,dtype=ty)
    seq.foreach_get(prop,a)
    return a.reshape(-1,dim)
def material(m):
    if not m:return [.26,.22,.13,0]
    n=m.name;col=list(m.diffuse_color[:3]);kind=0
    # 石青 and 石绿 describe mineral pigments applied to timber.
    # Test painted members before the generic masonry and textile rules.
    if any(k in n for k in ['金箔','鎏金','铜','錾花','锻钉','金色','镀金','盘金','沥粉贴金']):kind=2
    elif n.startswith(('旋子  ','额枋  ','门额  群青','石绿  小木作','褪金  赭黄')):kind=7
    elif '灯纱' in n or '灯火' in n:kind=3
    elif '纱纸' in n or '绢' in n:kind=4
    elif any(k in n for k in ['琉璃','釉瓦','鱼子绿釉']):kind=11
    elif any(k in n for k in ['叠石','层理石','湖石','水蚀石','花岗石']):kind=12
    elif 'Cortex' in n:kind=13
    elif any(k in n for k in ['粉青','釉','瓷','玻璃','积水']):kind=5
    elif any(k in n for k in ['艾叶青','石','砖','灰口','素砂','覆土','墁地','灰土','墁砖','苏土','白灰']):kind=6
    elif any(k in n for k in ['板','花梨','髹','官红','木','漆','朱','楠','檀','油','青黛','石绿']):kind=7
    elif any(k in n for k in ['布瓦','灰塑','板瓦']):kind=8
    if n.startswith('仿哥釉'):kind=15
    if n.startswith('笔洗  浮清'):kind=16
    if n.startswith("洋楼  细泉积水"):kind=20
    if ('Flora' in n or '槐叶  双面透光' in n) and not ('Cortex' in n or 'Culm' in n):kind=1
    return [*col,kind]
def geometry(me,objs,zone):
    co=get(me.vertices,'co')
    tri=get(me.loop_triangles,'vertices',3,'i4')
    if len(tri)==0:return
    pig=me.color_attributes.get('Pigment')
    table=np.array([material(m) for m in me.materials] or [[.14,.17,.06,0]],dtype='f4')
    if len(table)>1:
        idx=get(me.loop_triangles,'material_index',1,'i4').ravel()
        mat=np.zeros(len(co),dtype='u2')
        for i in range(3):mat[tri[:,i]]=idx
        col=table[mat]
    else:col=np.tile(table,(len(co),1))
    if pig and pig.domain=='POINT':
        col[:,:3]=get(pig.data,'color',4)[:,:3]
    if zone in ('forest','region34') and not me.name.startswith('Imperial.'):
        a=col[:,1]>col[:,0]*.8
        col[a,3]=1
    if zone=='land':
        if me.name.startswith('三园'):
            col[:,3]=9
            if pig:
                # Encode the exterior mix in the same unsigned byte as the
                # regular terrain. The nearby garden continues to use grass scans.
                a=get(pig.data,'color',4)[:,3]
                col[:,3]=9+np.round(222*a)
        else:col[:,3]=19 if me.name=='京西  昆明湖' else 18
    # 16 bits per axis in each component's own local bounds. Ground uses float metres.
    lo=co.min(0);hi=co.max(0)
    bits=np.uint32 if len(co)>65535 else np.uint16
    byte=np.empty((len(co),4),'u1')
    byte[:,:3]=np.rint(255*np.sqrt(col[:,:3].clip(0,1)));byte[:,3]=col[:,3]
    xyz=co if zone=='land' else np.rint((co-lo)/np.maximum(hi-lo,1e-7)*65535).astype('<u2')
    norm=np.rint(get(me.vertices,'normal').clip(-1,1)*127).astype('i1') if (pig or zone in ['land','life','forest','grove','region33','region32','region34']) else None
    if len(table)>1 and zone!='land':
        # Material IDs are discrete. If a corner shared by two materials is
        # interpolated as a float, stone and moss can interpolate through
        # emissive lantern, polished brass or glass. Split just those corners.
        face=np.broadcast_to(idx[:,None],tri.shape)
        mismatch=table[mat[tri],3]!=table[face,3]
        if mismatch.any():
            pairs=np.column_stack([tri[mismatch],face[mismatch]])
            distinct,ids=np.unique(pairs,axis=0,return_inverse=True)
            src,slot=distinct.T
            tri[mismatch]=len(co)+ids.ravel()
            extension=byte[src].copy()
            if not pig:extension[:,:3]=np.rint(255*np.sqrt(table[slot,:3].clip(0,1)))
            extension[:,3]=table[slot,3]
            xyz=np.concatenate([xyz,xyz[src]]);byte=np.concatenate([byte,extension])
            if norm is not None:norm=np.concatenate([norm,norm[src]])
            bits=np.uint32 if len(xyz)>65535 else np.uint16
            assert not np.ptp(byte[tri,3],axis=1).any(),me.name
    # Gate columns, studs and tile caps mix turned faces with hard shoulders.
    # Keep the split loop normals of the original mesh, including cap seams.
    if zone=='gate' and any(tag in me.name for tag in ('朱扉门钉与举架','八檩卷棚歇山','局部精修  筒瓦搭接与滴水','局部精修  斗口与柱箍')):
        corners=get(me.loop_triangles,'loops',3,'i4').ravel()
        vectors=get(me.corner_normals,'vector')
        np.clip(vectors,-1,1,out=vectors)
        vectors*=127
        # One packed key per corner. The tile overlaps alone add well over
        # a million corners. Avoid a structured sort and its extra buffers.
        q=np.rint(vectors,out=vectors).astype('i1').view('u1')
        del vectors
        keys=tri.ravel().astype('u8')
        for axis in range(3):
            keys<<=8
            keys|=q[corners,axis]
        del q,corners
        unique,mapping=np.unique(keys,return_inverse=True)
        del keys
        ids=unique>>24
        xyz=xyz[ids];byte=byte[ids]
        norm=np.empty((len(ids),3),'u1')
        for axis in range(3):norm[:,axis]=(unique>>(16-8*axis))&255
        norm=norm.view('i1');tri=mapping.reshape(-1,3)
        bits=np.uint32 if len(xyz)>65535 else np.uint16
    instances=np.array([np.array(o.matrix_world)[:3] for o in objs],'<f4')
    rec=[me.name,len(xyz),tri.size,len(objs),lo.tolist(),hi.tolist(),int(norm is not None)]
    return rec,[xyz,byte,norm,tri.astype(bits),instances]
def write(name,source):
    buf=bytearray();meta=[]
    for key,arrays in source:
        meta.append(key)
        for a in arrays:
            if a is None:continue
            buf.extend(a.tobytes())
            buf.extend(b'\x00'*(-len(buf)%4))
    mort=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
    mort+=b' '*(-len(mort)%4)
    emit(name,struct.pack('<I',len(mort))+mort+buf)
def stream(name,entries):
    for m,obs in entries.items():
        distant=m.get('远景树冠') if name=='forest' else None
        if distant:
            rec,arrays=geometry(m,obs[:1],name)
            rec[0]='Crown.'+m.name
            yield rec,arrays
            rec,arrays=geometry(distant,obs,name)
            rec[0]=m.name
            yield rec,arrays
        else:
            packed=geometry(m,obs,name)
            if packed:yield packed
for name,entries in groups.items():
    if only[0] and name not in only:continue
    write(name,stream(name,entries))
if not only[0] or 'land' in only or 'beds' in only:
    with np.load(ROOT/'atlas/relief.npz') as data:
        heights={k:data[k].astype('<i2') for k in ('far','near')}
    # Project the final, locally regraded Blender topography back into the navigation raster.
    terrain=scene.objects['三园  地形与河床']
    def resample(grid,origin,spacing,scale,box):
        # Work in grid indices. Rounding a two-metre walk from an odd origin
        # to nearest-even indices would visit alternate nodes twice and miss
        # the intervening ones. Keep the cells bracketing each boundary too.
        from math import floor,ceil
        x0,y0=origin;dx,dy=spacing
        x1,y1,x2,y2=box
        lo,hi=sorted(((y1-y0)/dy,(y2-y0)/dy))
        rows,cols=grid.shape
        irange=range(max(0,floor((x1-x0)/dx)),min(cols,ceil((x2-x0)/dx)+1))
        jrange=range(max(0,floor(lo)),min(rows,ceil(hi)+1))
        cast=terrain.ray_cast
        for j in jrange:
            y=y0+dy*j
            for i in irange:
                x=x0+dx*i
                hit,pt,_,_=cast((x,y,50),(0,0,-1))
                if not hit:raise ValueError(('No terrain below navigation cell',x,y))
                grid[j,i]=round(pt.z*scale)
    precincts=[(-114,-1236,794,-630),(1250,-986,1606,-740),(21,-111,168,-11),
               (1498,-991,1672,-711),(162,-656,386,-211),(938,103,1092,225),
               (1570,430,1842,615),(1412,-820,1504,-704),(1110,460,1350,666),
               (1450,130,1602,278)]
    for box in precincts:
        resample(heights['far'],(-500,820),(2,-2),100,box)
        # bed() uses this finer, south-to-north raster west of x=106,
        # notably on the approach to 杏花春馆 across the narrow stream.
        if box[0]<=106 and box[2]>=-124 and box[1]<=76 and box[3]>=-194:
            resample(heights['near'],(-124,-194),(.25,.25),1000,box)
    with np.load(ROOT/'atlas/western.npz') as region:
        heights['western']=np.rint(region['z'][::-3,::3]).astype('<i2')
    write('beds',([ [k,*v.shape], [v] ] for k,v in heights.items()))
if not only[0] or 'land' in only or os.getenv('VIEWS')=='1':
    controls=json.loads((ROOT/'atlas/control.json').read_text())
    controls['cameras']=sorted(cameras)
    controls['plates']=views
    controls['packs']=sorted(groups)
    if 'region17' in groups:
        from source.xiyang import jets,stair,world,basin_profiles
        controls['basins']=basin_profiles()
        controls['jets']=jets()
        controls['stairs']=[[world(stair(i/90,d)) for i in range(91)] for d in [-1,1]]
    lights=bpy.data.scenes.get('万方安和  上灯')
    controls['lights']=[list((o.parent.matrix_world @ o.location) if o.parent else o.location) for o in lights.objects if o.type=='LIGHT' and not o.name.startswith('正觉  亭窗漫射')] if lights else []
    (DEST/'world.js').write_text('window.YMY='+json.dumps(controls,ensure_ascii=False,separators=(',',':'))+';')
