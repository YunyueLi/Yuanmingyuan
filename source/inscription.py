# SPDX-License-Identifier: GPL-3.0-or-later
"""重排内外檐匾联。在各区建成后调用 build()，亦可对未更新的母版增量应用。

所有平匾以正对匾面时右起排读，纵联上起。正衙两联随御座匾联架定位，见 audience.py。
归一依据是可见笔画的外接框和墨量重心。采用代用楷体，不构拟御笔。
"""
import math,glob,os
from math import sin,cos,pi
import numpy as np
import bpy

# Display text in reading order, layout length and height available to the
# outermost ink boundary. Third dimension is distance from local origin to
# board surface. Fourth is front relief above that surface.
SPEC={
    '御门  園明圓':  ('圓明園',2.86,.838,.014,.034),
    '御门  良賢入出':('出入賢良',2.774,.647,.014,.027),
    '正大光明  代用楷书':('正大光明',2.949,.729,.017,.037),
    '和安方萬  刻字':('萬方安和',2.039,.484,.012,.021),
    '皓月清風為契友  刻字':('皓月清風為契友',.223,1.48,.0045,.0096),
    '高山流水是知音  刻字':('高山流水是知音',.223,1.48,.0045,.0096),
    '心天之心而宵衣旰食': ('心天之心而宵衣旰食',.302,3.292,.0055,.017),
    '樂民之樂以和性怡情': ('樂民之樂以和性怡情',.302,3.292,.0055,.017),
    '圆明园  楷书':('圓明園',1.979,.544,.010,.025),
    '奉三无私  楷书':('奉三無私',2.403,.537,.010,.025),
    '九洲清晏  楷书':('九洲清晏',2.397,.537,.010,.025),
    '鉴碧亭  字':('鑑碧亭',2.07,.557,.012,.022),
    '正觉  正覺寺':('正覺寺',.083,.266,.003,.004),
}
ISLAND={'镜中阁':2.17,'蓬岛瑶台':2.601,'随安室':1.636,'日日平安报好音':3.028,
        '畅襟楼':2.147,'神洲三岛':2.41,'瀛海仙山':1.986}
TRANS=str.maketrans('镜阁岛瑶台随畅楼报','鏡閣島瑤臺隨暢樓報')
for key,w in ISLAND.items():
    height=min(.218*w,w*.303-.184)
    SPEC['岛额  '+key]=(key.translate(TRANS),.824*w,height,.0055,.018)
for word,w in [('春雨軒',1.78),('澗壑餘清',2.165),('蕙氣清陰',2.079),('杏花村',1.127)]:
    SPEC[word+'  额字']=(word,w,.497 if word!='杏花村' else .338,.010,.022)
for word in ('綺春園','中和堂','迎暉殿'):
    SPEC['绮春  '+word+'额字']=(word,2.332,.597,.021,.031)
for word,h in [('海嶽開襟',.61),('高明精粹',.534),('林淵錦鏡',.508),('秀挹岑清',.508)]:
    SPEC['额  '+word]=(word,2.533,h,.048,.035)

def spec(name):
    if name in SPEC:return SPEC[name]
    if name.endswith('  銅鍍金字'):
        txt=name.split('  ')[0]
        wide=txt=='方壺勝境'
        width=2.63 if wide else 2.264 if len(txt)==4 else 1.687 if txt in ('集瑞亭','凝祥亭') else 1.79
        return (txt,width,.559 if wide else .525,.019,.031)
    return None

def face():
    variables=[os.environ.get('YMY_FONT','')]
    for pattern in ('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc',
                    '/System/Library/Fonts/Supplemental/Kaiti.ttc','/System/Library/Fonts/Supplemental/Songti.ttc',
                    'C:/Windows/Fonts/kaiu.ttf','C:/Windows/Fonts/simkai.ttf',
                    '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'):
        variables.extend(sorted(glob.glob(pattern)))
    return next((p for p in variables if p and os.path.isfile(p)),None)

def extract(mesh):
    # Blender's separate side and face strips share positions, not indices.
    # Weld the caps analytically; use actual ink area, discarding the em box.
    co=np.empty((len(mesh.vertices),3),'f4');mesh.vertices.foreach_get('co',co.ravel())
    if not len(co):raise ValueError('未取得汉字轮廓')
    tri=np.empty((len(mesh.loop_triangles),3),'i4')
    mesh.loop_triangles.foreach_get('vertices',tri.ravel())
    top=tri[np.all(co[tri,2]>0,axis=1)]
    xy,idx=np.unique(np.round(co[:,:2].astype(float),6),axis=0,return_inverse=True)
    top=idx.ravel()[top]
    a,b,c=xy[top].transpose(1,0,2)
    area=(b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0]
    center=.73*(xy.min(0)+xy.max(0))*.5+.27*np.average((a+b+c)/3.,0,np.abs(area))
    # Cap winding also gives winding of counters. Keep the sides of enclosed
    # apertures separate so a fine internal brushstroke never fills a hole.
    top=top[np.abs(area)>1e-10]
    edges=top[:,((0,1),(1,2),(2,0))].reshape(-1,2)
    keys,dex,count=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
    rim=edges[dex[count==1]]
    delta=xy[rim[:,1]]-xy[rim[:,0]]
    length=np.linalg.norm(delta,axis=1)
    direction=np.stack([delta[:,1],-delta[:,0]],1)/np.maximum(1e-8,length[:,None])
    normal=np.zeros_like(xy)
    for j in (0,1):np.add.at(normal,rim[:,j],direction)
    normal/=np.maximum(.001,np.linalg.norm(normal,axis=1))[:,None]
    xy-=center
    return xy,top,rim,normal

def alphabet(text,font):
    coll=bpy.data.collections.new('待制匾字')
    bpy.context.scene.collection.children.link(coll)
    objs={}
    for ch in sorted(set(text)):
        cu=bpy.data.curves.new('字模','FONT');cu.font=font;cu.body=ch
        cu.size=1.;cu.align_x=cu.align_y='CENTER';cu.resolution_u=5;cu.extrude=.009
        obj=bpy.data.objects.new('制字坯',cu)
        coll.objects.link(obj);objs[ch]=obj
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();result={}
    for ch,obj in objs.items():
        evaluated=obj.evaluated_get(dg)
        result[ch]=extract(evaluated.to_mesh());evaluated.to_mesh_clear()
    bpy.data.batch_remove(ids=[*objs.values(),*[o.data for o in objs.values()],coll])
    return result

def letters(ob,letters,recipe):
    text,w,h,d,th=recipe
    vert=h>w;count=len(text)
    order=list(text if vert else reversed(text))
    verts=[];faces=[];smooth=[];offset=0
    cell=(h if vert else w)/count
    base=min(cell*.998,(w if vert else h)*1.094)
    major=text in ('正大光明','圓明園','出入賢良','萬方安和')
    for j,ch in enumerate(order):
        xy,cap,rim,n=letters[ch]
        size=np.ptp(xy,axis=0);peak=max(size)
        # Correct small and open characters gently; no anisotropic stretching.
        zoom=(.841/peak)**.55
        z=min(base*zoom,(cell*.962)/size[int(vert)],(w if vert else h)*.943/size[int(not vert)])
        p=xy*z
        # Individual word rhythm of the interior tablet. Simple glyphs have
        # fewer interior whites; leave their long strokes room to spread.
        k=2 if ch in '正大之明天上' else 1
        wide=z*(.0051 if major else .0037)*(1.16 if k==2 else 1.)
        if ch in '鑑臺壺薰萬靈嶽':wide*=.75
        r=wide*.97
        # Four concentric sections give a burnished shoulder to the metal.
        # The rearmost section sits 2 mm inside the lacquer ground.
        zs=[(-d-min(.002,th*.19),wide*.70),(-d+th-1.26*r,wide),
            (-d+th-.29*r,wide*.63),(-d+th,0.)]
        if not major:zs.pop(2)
        amount=(j-(count-1)/2)*cell
        p=p+((0,-amount) if vert else (amount,0))
        a,b=(rim+offset).T
        m=len(p)
        faces.extend((cap[:,::-1]+offset).tolist());smooth.extend([False]*len(cap))
        for ix,(height,f) in enumerate(zs):
            pts=p+n*f
            verts.append(np.column_stack((pts,np.full(m,height))))
            if ix:
                faces.extend(np.column_stack([a,b,b+m,a+m]).tolist())
                smooth.extend([ix>1]*len(a));a=a+m;b=b+m
        faces.extend((cap+offset+(len(zs)-1)*m).tolist());smooth.extend([False]*len(cap))
        offset+=m*len(zs)
    v=np.vstack(verts)
    v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))*.5
    old=ob.data
    me=bpy.data.meshes.new(text+'  面校楷字')
    me.from_pydata(v.tolist(),[],faces)
    me.materials.append(old.materials[0])
    me.polygons.foreach_set('use_smooth',np.asarray(smooth,bool))
    me.update()
    ob.data=me
    ob['匾文']=text;ob['题字']='代用楷字，纵联上起' if vert else '代用楷字，面向额框从右起读'
    ob['净字面']=[round(x,5) for x in np.ptp(v[:,:2],axis=0)]
    return old

def build():
    jobs=[(ob,spec(ob.name)) for ob in bpy.context.scene.objects if ob.type=='MESH' and spec(ob.name) and not ob.get('匾文')]
    if not jobs:return []
    fontfile=face()
    if not fontfile:raise RuntimeError('请用 YMY_FONT 指定支持繁体汉字的楷体。')
    ff=bpy.data.fonts.load(fontfile,check_existing=True)
    abc=alphabet(''.join(r[0] for ob,r in jobs),ff)
    if any(len(item[1])<4 for item in abc.values()):raise ValueError('字体缺少部分繁体汉字，未替换匾额。')
    old=[letters(ob,abc,r) for ob,r in jobs]
    for ob,r in jobs:
        if r[0]=="正大光明":_frieze(ob)
    bpy.data.batch_remove(ids=[m for m in set(old) if not m.users])
    bpy.context.view_layer.update()
    print('Inscription / set',len(jobs),'tablets and couplets;',len(abc),'different glyphs',flush=True)
    return [ob for ob,r in jobs]

def _frieze(plate):
    """1760s 紫檀木雕宋龙边铜字匾对. Profile and ornaments inferred, not a tracing.
    Frame mesh origin matches the parent hall; work in the frame's own metres.
    """
    from craft import Mesh,material
    old=bpy.context.scene.objects.get('明间内额  漆地金边')
    if old is None:return
    board=material('匾  紫檀木心','341811',.41,0.,10,.00032,.29,(.048,1.,1.),.129)
    dark=material('匾  易色檀木','29110D',.52,0.,17,.00031,.24,(.108,1.,1.),.148)
    red=material('匾  浮雕龙身','67331D',.38,0.,22,.00034,.27,(.18,1.,1.),.17)
    rim=material('匾  金铜压线','B57F3D',.39,.68,15,.00018,.22)
    copper=material('匾  鎏金铜字','F7BA5B',.35,.68,24,.00014,.21,None,.136)
    plate.data.materials[0]=copper
    m=Mesh()
    m.box(dark,0,0,0,3.95,.184,1.296)
    m.box(board,0,-.105,0,3.776,.044,1.132)
    for a in (-1,1):
        m.box(dark,1.537*a,0,.89,.089,.109,.801)
        for x,z,y,width,mat in [(1.94,.611,.112,.055,red),(1.893,.572,.126,.019,rim),
                                (1.850,.519,.124,.086,dark),(1.738,.444,.137,.025,red),
                                (1.719,.42,.141,.012,rim)]:
            m.box(mat,0,-y,a*z,2*x+width,.064,width)
            m.box(mat,a*x,-y,0,width,.064,2*z)
        m.box(dark,a*1.825,-.139,0,.142,.052,1.13)
        m.box(dark,0,-.139,a*.51,3.627,.052,.117)
    def relief(mat,path,radius,depth=.173):
        # Convex top and rebated flanks, with one connected sweep along each curl.
        for i,(x,z) in enumerate(path):
            a,b=path[max(0,i-1)];c,d=path[min(i+1,len(path)-1)]
            w=radius(i/(len(path)-1)) if callable(radius) else radius
            r=w/max(math.hypot(c-a,d-b),1e-7)
            k=m.verts((x+(d-b)*r*cos(j*pi/4),-depth-w*sin(j*pi/4),z-(c-a)*r*cos(j*pi/4)) for j in range(8))
            if i:
                for j in range(8):
                    p=k+j;q=k+(j+1)%8
                    m.face(mat,(q-8,p-8,p,q),True)
            else:m.face(mat,tuple(range(k,k+8)))
        m.face(mat,tuple(range(k+7,k-1,-1)))
    def curl(mat,s,t,x,z,r,angle,reverse,w,depth=.18):
        pts=[]
        for i in range(30):
            q=i/29.;a=angle+reverse*q*pi*2.21
            pts.append((s*(x+r*(1-.825*q)*cos(a)),t*(z+r*(1-.825*q)*sin(a))))
        relief(mat,pts,lambda f:w*(1-.59*f),depth)
    for s in (-1,1):
        for t in (-1,1):
            # mitre cap and a seated stud cover the meeting of two mouldings
            m.box(red,1.938*s,-.134,.609*t,.073,.036,.073)
            m.tube(rim,(1.938*s,-.143,.609*t),(1.938*s,-.157,.609*t),.021,12,.013)
        # A small six-lobed knot binds the two vertical half-scrolls.
        relief(red,[(1.819*s+(.054+.012*cos(a*6))*cos(a),(.054+.012*cos(a*6))*sin(a))
                    for a in np.linspace(0.,2*pi,49)],.011,.177)
        m.tube(rim,(1.819*s,-.134,0.),(1.819*s,-.195,0.),.028,12,.014)
    for t in (-1,1):
        for s in (-1,1):
            # Two opposed, sinuous chi dragons face a roundel at the centre.
            path=[]
            for j in range(91):
                u=j/90
                path.append((s*(.27+1.504*u),t*(.504+.037*sin(9*pi*u-.38))))
            relief(red,path,lambda q:.020+.005*cos(pi*q),.173)
            relief(rim,path,.0043,.194)
            for j in range(4):
                x=.42+.33*j
                curl(red,s,t,x,.49,.061,1.13,-1,.012,.182)
                curl(red,s,t,x+.148,.523,.049,-2.10,1,.009,.181)
            for j in range(3):
                h=.104+.123*j
                curl(red,s,t,1.818,h,.063,1.141,-1,.014,.177)
                curl(rim,s,t,1.818,h,.05,1.141,-1,.004,.189)
            curl(red,s,t,1.805,.484,.082,3.08,1,.019,.174)
            for stroke,r in [([(.32,.519),(.253,.52),(.225,.49),(.173,.48),(.131,.489)],.017),
                             ([(.164,.528),(.184,.558),(.218,.548),(.241,.544),(.278,.533),(.301,.565)],.011),
                             ([(.159,.535),(.127,.508),(.102,.523),(.117,.532),(.139,.526)],.012),
                             ([(.243,.556),(.274,.58),(.308,.566),(.36,.568)],.0065)]:
                relief(red,[(s*x,t*y) for x,y in stroke],r,.185)
            relief(red,[(s*(.198+.055*cos(j*pi/9)),t*(.52+.029*sin(j*pi/9))) for j in range(19)],.011,.18)
            m.tube(rim,(.19*s,-.17,.53*t),(.19*s,-.205,.53*t),.012,9,.008)
        for r,w,mat in [(.070,.009,rim),(.049,.012,red),(.025,.012,rim)]:
            relief(mat,[(r*cos(k*pi/15),t*.511+r*sin(k*pi/15)) for k in range(31)],w,.183)
    me=bpy.data.meshes.new('正大光明  紫檀宋龙边')
    me.from_pydata([(x,2.687+y,4.884+z) for x,y,z in m.v],[],m.f)
    for mat in m.ms:me.materials.append(mat)
    me.polygons.foreach_set('material_index',m.mi)
    me.polygons.foreach_set('use_smooth',m.sm);me.update()
    before=old.data;old.data=me
    old['据']='乾隆二十五年紫檀木雕宋龙边铜字记录，刀法、设色、盘饰为推演。'
    if not before.users:bpy.data.meshes.remove(before)
