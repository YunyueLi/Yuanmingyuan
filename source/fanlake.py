# SPDX-License-Identifier: GPL-3.0-or-later
"""扇面湖和大宫门外东西御道。先建三园、门墙及西山，再调用 build()。
米制。WEST/EAST 的岸线与 ROADS 中心线可在 Blender 之外读取。
"""
import math
import random
import numpy as np
from math import pi, sin, cos, hypot

COL='35  外前湖  扇面与御道'
MONUMENT=(161.8,-904.5)
# The three stone roads meet at true transverse joints. The approach branches
# terminate at the exposed joints of the outer slabs already laid by gate.yard.
DIKE=[(495,-1079.25),(469,-1044),(462,-1033),(377,-871),(371,-858),
      (366,-842),(365,-822),(365,-648),(364.72,-644.7),(363.96,-642.04),
      (362.62,-639.85),(361.31,-638.69),(359.94,-638.12),(358.99,-638)]
BYPASS=[(141,-1079.25),(141,-1049),(140,-1006),(141,-945),(143,-908),
        (145,-893),(149,-877),(157,-860),(169,-847),(181,-834),(188,-821),
        (191,-803),(192,-659),(192.2,-650),(192.7,-645),(193.8,-642),
        (195.51,-639.61),(197.45,-638.34),(199.01,-638)]
SOUTH=[(-93,-1027),(-57,-1035),(-34,-1042),(-8,-1053),(19,-1069),(45,-1078),
       (73,-1082),(129,-1082),(158,-1082),(479,-1082),(515,-1082),
       (537,-1083.7),(559,-1088),(580,-1095),(651,-1126),(713,-1153),
       (737,-1165),(753,-1177),(766,-1197),(770,-1215)]
WALK=DIKE+[(337.567,-638),(279,-638),(279,-598)]
ROADS=[DIKE,BYPASS,SOUTH]
# 湖西进水汊、北口收窄和东湖尖尾见样式雷图 1-11。
WEST=[(166,-914),(168,-902),(173,-895),(185,-889),(195,-885),(201,-878),
      (204,-868),(206,-866),(211,-866),(213,-869),(216,-877),(222,-883),
      (231,-886),(246,-887),(268,-886.6),(311,-888),(348,-887),(363,-888),
      (372,-891),(379,-899),(387,-914),(400,-942),(413,-966),(426,-991),
      (441,-1018),(445,-1028),(445.5,-1037),(443,-1046),(437,-1051),
      (421,-1054),(377,-1053),(327,-1052),(295,-1053),(247,-1053),
      (205,-1054),(178,-1055),(165,-1053),(159,-1049),(156,-1045),
      (155,-1039),(159,-1036),(164,-1033),(166,-1025),(167,-987),(165,-953)]
EAST=[(405,-889),(410,-884),(419,-882),(438,-881),(469,-881),
      (506,-882),(521,-885),(531,-890),(536,-898),(537,-907),(535,-928),
      (535,-958),(534,-987),(534,-1016),(537,-1024),(544,-1029),
      (543,-1035),(535,-1038),(531,-1041),(528,-1047),(521,-1051),
      (511,-1052),(502,-1050),(493,-1046),(485,-1038),(478,-1026),
      (470,-1009),(462,-990),(451,-970),(440,-951),(432,-932),
      (426,-913),(420,-905),(412,-899),(406,-894)]
BOUNDS=(-113,-1235,790,-632)
STATIONS=[('斜堤',(422.,-956.765,3.08),(405.,-885.,3.0),31),
          ('扇面湖',(546.,-1262.,143.),(340.,-916.,4.),33),
          ('扇湖风荷',(440.874,-944.336,1.18),(441.28,-943.32,.786),47),('东荷',(434.91,-944.4,1.86),(444.7,-934.5,.58),43),('西岸',(157.2,-909.2,2.96),(161.8,-904.5,2.39),40)]
def edges(path,close=False):
    return zip(path,path[1:]+path[:int(close)])

def distance(x,y,path,closed=False):
    """Signed distance to polyline (negative inside polygons)."""
    scalar=np.isscalar(x) and np.isscalar(y)
    if scalar:
        d=1.e20;inside=False
        for (a,b),(c,e) in edges(path,closed):
            u,v=c-a,e-b
            if closed and (b>y)!=(e>y) and x<a+(y-b)*u/v:inside=not inside
            t=min(1.,max(0.,((x-a)*u+(y-b)*v)/(u*u+v*v)))
            d=min(d,(x-a-u*t)**2+(y-b-v*t)**2)
        return math.sqrt(d)*(-1 if inside else 1)
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    d=np.full(x.shape,1.e20);inside=np.zeros(x.shape,bool)
    for (a,b),(c,e) in edges(path,closed):
        u,v=c-a,e-b
        if closed and v:inside^=((b>y)!=(e>y))&(x<a+(y-b)*(u/v))
        t=np.clip(((x-a)*u+(y-b)*v)/(u*u+v*v),0,1)
        d=np.minimum(d,(x-a-u*t)**2+(y-b-v*t)**2)
    return np.sqrt(d)*np.where(inside,-1.,1.)

def shore(x,y):
    """距图上水涯米数。正值陆地。网格局部泥岸的细小不齐另计。"""
    return np.minimum(distance(x,y,WEST,True),distance(x,y,EAST,True))

def road(x,y):
    """距三线石板外缘米数。宫门交界处收窄部分从宽预留。"""
    return np.minimum.reduce([distance(x,y,p)-w for p,w in zip(ROADS,[2.,2.,2.75])])

def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def _local(x,y):
    a,b,c,d=BOUNDS
    return (x>a)&(x<c)&(y>b)&(y<d)

def _refine(v,t,mi):
    """Bisect shared TIN edges. Retain face assignments outside the new basins.
    The original loop order of uncut faces is preserved within the remote set.
    """
    keep=~np.any(_local(v[:,0],v[:,1])[t],axis=1)
    far,far_m=t[keep],mi[keep]
    t,mi=t[~keep],mi[~keep]
    for step in range(7):
        e=t[:,((0,1),(1,2),(2,0))].reshape(-1,2)
        d=v[e[:,0],:2]-v[e[:,1],:2]
        length=np.hypot(*d.T)
        ok=length>1.045
        ends=e[ok];length=length[ok]
        x,y=(.5*(v[ends[:,0],:2]+v[ends[:,1],:2])).T
        ok=_local(x,y)&np.all(_local(v[:,0],v[:,1])[ends],axis=1)
        need=np.zeros(len(x),bool)
        for area,f,lim in [((x>118)&(x<575)&(y< -837),shore,1.045),
                            (ok,road,1.46)]:
            i=np.flatnonzero(area&ok&(length>lim))
            dd=f(x[i],y[i])
            if f is shore:
                need[i]|=(np.abs(dd)<(3.25+.62*length[i]))|((length[i]>5.45)&(dd<9.))
            else:need[i]|=dd<(2.13+.62*length[i])
        cut=np.unique(np.sort(ends[ok&need],axis=1),axis=0)
        if not len(cut):break
        pts={tuple(p):i for i,p in enumerate(cut.tolist(),len(v))}
        mask=np.zeros(len(v),bool);mask[cut.ravel()]=True
        change=(mask[t].sum(axis=1)>=2)
        v=np.vstack([v,.5*(v[cut[:,0]]+v[cut[:,1]])])
        def middle(a,b):return pts.get((a,b) if a<b else (b,a))
        patch=[];indices=[]
        for (a,b,c),material in zip(t[change].tolist(),mi[change].tolist()):
            x,y,z=middle(a,b),middle(b,c),middle(c,a)
            if x and y and z:patch.extend(((a,x,z),(x,b,y),(z,y,c),(x,y,z)))
            elif not (x or y or z):patch.append((a,b,c))
            else:
                for _ in range(3):
                    if x and not z:break
                    a,b,c=b,c,a;x,y,z=y,z,x
                patch.append((a,x,c))
                if y:patch.extend(((x,b,y),(x,y,c)))
                else:patch.append((x,b,c))
            indices.extend([material]*(len(patch)-len(indices)))
        t=np.vstack([t[~change],np.array(patch,np.int32)])
        mi=np.r_[mi[~change],np.array(indices,np.int32)]
    return v,np.vstack([far,t]),np.r_[far_m,mi]

def _toe(x,y):
    # Minute ebb scallops, broken down by fetch. Narrow dry land under the
    # fence and terrace is untouched, including the two transverse openings.
    return (np.sin(.56*x+np.cos(.43*y)*2.32)+np.sin(.57*y-.074*x)*.75+
            .51*np.sin(.91*y+.97*x))*.124

def _grade(v):
    local=_local(v[:,0],v[:,1])
    x,y,z=v[local,:3].T
    d=shore(x,y)+_toe(x,y)
    r=road(x,y)
    def adjust(h,f):
        z[:]+=smooth(f)*(h-z)
    # Low, permeable natural shore; the first submerged metre is gradual.
    # Keep the inner planting shelf within reach of rhizomes in the east basin.
    dy=.029*np.sin(.168*x+.295*y)+.046*np.sin(.291*x-.135*y)
    bank=np.where(d>=0,.998*np.tanh(.197*d)+dy,
                  -.078*np.minimum(-d,14.)-.3*np.tanh(-d/3.25)+dy-.39*smooth((-d-16)/11))
    adjust(bank,(13.-d)/5.)
    adjust(.864,np.minimum((6.3-np.abs(x-208.5))/3.2,(4.8-np.abs(y+866.2))/2.3))
    adjust(-.591,np.minimum((2.31-np.abs(x-208.5))/.91,np.minimum((y+875.)/1.45,(-y-864.)/.94)))
    # The roadbed is earth fill, not a ribbon suspended across the pond.
    shoulder=1.435-.016*np.maximum(0.,r)+.026*np.sin(.318*x+.415*y)
    adjust(shoulder,(7.-r)/5.95)
    adjust(1.419,(2.7-r)/1.95)
    adjust(1.316,(4.6-np.hypot(x-MONUMENT[0],y-MONUMENT[1]))/2.29)
    # Gate paving and soil of the two flanking yards were set out by gate.grade.
    # Sink the asphalt-free shoulders below the existing forecourt to its margin.
    adjust(1.451,(y+648.)/2.75*np.clip((3.5-r)/2,0.,1.))
    v[local,2]=z
    return d,r,local

def terrain(ob):
    me=ob.data
    assert len(me.polygons)==len(me.loop_triangles)
    old_count=len(me.vertices)
    def read(src,prop,n,typ):
        a=np.empty(len(src)*n,dtype=typ);src.foreach_get(prop,a)
        return a.reshape(-1,n)
    p=me.color_attributes.get('Pigment')
    v=read(me.vertices,'co',3,'f4')
    if p:v=np.hstack([v,read(p.data,'color',4,'f4')])
    t=read(me.loop_triangles,'vertices',3,'i4')
    mi=read(me.polygons,'material_index',1,'i4').ravel()
    v,t,mi=_refine(v,t,mi)
    d,r,local=_grade(v)
    # Within the basins the 30 m field texture would give a rectangular margin.
    # Return to the project's silt/grass shader. Preserve the far vertex colours.
    blend=np.zeros(len(v),'f4')
    blend[local]=np.maximum(smooth((34.-d)/16.),smooth((15.-r)/10.))
    if p:v[:,6]*=1-blend
    idx=np.any(blend[t]>.0,axis=1)
    if p and len(me.materials)>1:
        mi[idx&(mi==1)]=_mix(me)
    else:mi[idx]=0
    c=v.shape[1]>3
    if c:me.color_attributes.remove(p)
    me.clear_geometry()
    me.vertices.add(len(v));me.loops.add(t.size);me.polygons.add(len(t))
    me.vertices.foreach_set('co',v[:,:3].copy().ravel())
    me.loops.foreach_set('vertex_index',t.ravel())
    me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i4'))
    me.polygons.foreach_set('material_index',mi)
    me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    me.update(calc_edges=True)
    if c:
        pig=me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        pig.data.foreach_set('color',v[:,3:].copy().ravel())
        me.color_attributes.active_color=pig
    print('Fan basins / added terrain vertices',len(v)-old_count,flush=True)

def clear(ground):
    # Existing plant prototypes are shared. Only unlink the affected occurrences.
    import bpy
    for c in bpy.data.collections:
        if not c.name.startswith(('34  ','23  ','Grove','14  ')):continue
        discard=[]
        for a in list(c.objects):
            x,y=a.location[:2]
            if a.parent or not _local(x,y):continue
            d=shore(x,y);r=road(x,y)
            if d<5.0 or r<2.9 or hypot(x-MONUMENT[0],y-MONUMENT[1])<5.:
                discard.append(a)
            elif d<15 or r<9:
                ok,p,*_=ground.ray_cast((x,y,25),(0,0,-1))
                if ok:a.location.z=p.z-.033
        for a in discard:c.objects.unlink(a)
        if c.name.startswith('34  '):c['株数']=len(c.objects)
        if discard:print('Fan zone / cleared',c.name,len(discard),flush=True)

def block(m,stone,base,top):
    i=m.verts((*base,*top))
    m.face(stone,(i+3,i+2,i+1,i))
    for j in range(4):
        a=i+j;b=i+(j+1)%4
        m.face(stone,(a,b,b+4,a+4))
    m.face(stone,(i+4,i+5,i+6,i+7))

def pave(path,title,rng):
    from craft import Mesh,material
    m=Mesh()
    gravel=material('御路  夯土','8A785F',.86,0,7.1,.009,.64)
    bed=material('御路  砂缝','655443',.89,0,41.,.003,.58)
    granite=[material('御路  白虎涧花岗石 '+str(i),h,.67,0,8.2,.0022,.34)
             for i,h in enumerate(('BD9D85','BC9D86','B49781','B19884','C0A68E','AB8A77'))]
    edgeset=[material('御路  压边 '+str(i),h,.73,0,5.4,.0026,.37)
             for i,h in enumerate(('A6967F','A58E77','9A8673'))]
    trunk=path is SOUTH
    legs=[]
    for (x,y),(p,q) in edges(path):
        a,b=p-x,q-y;l=hypot(a,b)
        legs.append((a/l,b/l,l))
    normals=[]
    for i,(x,y) in enumerate(path):
        a,b,_=legs[max(0,i-1)];c,d,_=legs[min(i,len(legs)-1)]
        s=1.+a*c+b*d
        u,v=-(b+d)/s,(a+c)/s
        half=2.75 if trunk else 1.17+.83*smooth((-y-645)/12)
        if not trunk:
            if i==0:u,v=-1/b,0.
            if i==len(path)-1:u,v=0.,1. if path is BYPASS else -1.
        normals.append((u*half,v*half))
    if trunk:cols=[-1.,-.908,-.542,-.182,.182,.542,.908,1.]
    else:cols=[-1.,-.873,-.293,.293,.873,1.]
    start=0.;total=sum(t[-1] for t in legs)
    for k,((x,y),(p,q)) in enumerate(edges(path)):
        ux,uy=normals[k];vx,vy=normals[k+1]
        l=legs[k][2]
        def at(t,c,h):
            z=0.
            if trunk:
                tail=min(start+t*l,total-start-t*l)
                if tail<21:z=-.163*(1.-smooth(tail/21.))
            return (x+t*(p-x)+c*(ux+t*(vx-ux)),y+t*(q-y)+c*(uy+t*(vy-uy)),h+z)
        # A continuous bedding course visible in the 6–10 mm joints.
        def under(a,b):
            m.quad(bed,at(a,-1,1.483),at(b,-1,1.483),at(b,1,1.483),at(a,1,1.483))
        under(0,1)
        for side in (-1,1):
            n=max(2,round(l/.97))
            edge=[at(i/n,side*(1+rng.uniform(.21,.37)),rng.uniform(1.32,1.38)) for i in range(n+1)]
            for i in range(n):
                a,b=i/n,(i+1)/n
                if not trunk and ((not k and not i) or (k==len(legs)-1 and i==n-1)):continue
                ribbon=(at(a,side*.946,1.469),at(b,side*.946,1.469),edge[i+1],edge[i])
                m.quad(gravel,*ribbon[::side])
        for j,(left,right) in enumerate(zip(cols,cols[1:])):
            rim=j==0 or j==len(cols)-2
            n=max(1,round(l/(1.60 if rim else 1.095 if trunk else .885)))
            cuts=[0]+[(i+(.30 if j%2 else -.082)+rng.uniform(-.061,.06))/n for i in range(1,n)]+[1]
            for s,t in zip(cuts,cuts[1:]):
                z=1.50-.015*abs(.5*(left+right))**2+rng.uniform(-.0031,.0021)
                c=rng.choice(edgeset if rim else granite)
                def corners(g,h):
                    a,b=s+g/l,t-g/l
                    r,w=left+g*.53,right-g*.53
                    return at(a,r,h),at(b,r,h),at(b,w,h),at(a,w,h)
                # Four sloped facets along the top arris. No bevel modifier,
                # so the softened stone edges also survive web export.
                i=m.verts((*corners(.003,1.37),*corners(.003,z-.008),*corners(.011,z)))
                m.face(c,(i+3,i+2,i+1,i))
                for base in (i,i+4):
                    for e in range(4):
                        a=base+e;b=base+(e+1)%4
                        m.face(c,(a,b,b+4,a+4))
                m.face(c,(i+8,i+9,i+10,i+11))
        start+=l
    return m.finish(COL,title)

def rubble(rng):
    """Scattered lengths of battered, low stone toe. No parapet or dock."""
    from craft import Mesh,material
    m=Mesh()
    rock=[material('扇面湖  灰砾 '+str(i),h,.76,0,7.4,.0087,.64)
          for i,h in enumerate(('7D7664','867664','736A58','968571','6E695E'))]
    wet=[material('扇面湖  水痕 '+str(i),h,.35,0,4.7,.0064,.75)
          for i,h in enumerate(('464337','494A36','584738','544936','474431'))]
    rngu=rng.uniform
    for loop in (WEST,EAST):
        for j,((x,y),(a,b)) in enumerate(edges(loop,True)):
            d=hypot(a-x,b-y)
            along=(loop is WEST and 18<=j<26) or (loop is EAST and 22<=j<=32)
            reach=(loop is WEST and (j in [3,4,5,6,7,8,9,10] or 38<=j<43))
            ux,uy=(a-x)/d,(b-y)/d
            n=max(1,round(d/.93))
            for i in range(n):
                s=(i+.5)*d/n
                t=x+ux*s;u=y+uy*s
                # Both loops wind clockwise, left normal looks out of the basin.
                mark=sin(t*.367-u*.21)+.72*sin(t*.067+u*.046)
                if mark<(-.79 if reach else -.25 if along else 1.14):continue
                offset=rngu(-.047,.231)
                cx=t-uy*offset;cy=u+ux*offset
                ht=rngu(.175,.325) if along or reach else rngu(.102,.223)
                width=(d/n)*rngu(.422,.56)
                l=rngu(.224,.483)
                i0=rng.randrange(len(rock))
                footprint=[(-1,-.59),(-.77,-1),(.71,-1),(1,-.66),(1,.73),(.74,1),(-.75,1),(-1,.61)]
                ring=[(q*rngu(.91,1.08),v*rngu(.89,1.06)) for q,v in footprint]
                horizon=[rngu(.046,.103) for _ in ring]
                for row,(z,f) in enumerate(((-.275,.96),(0.,1.),(ht*.87,.97),(ht,.758))):
                    k=m.verts((cx+ux*p*width*f-uy*q*l*f,cy+uy*p*width*f+ux*q*l*f,
                        (horizon[u] if row==1 else z+rngu(-.019,.018))) for u,(p,q) in enumerate(ring))
                    if not row:m.face(wet[i0],tuple(range(k+7,k-1,-1)))
                    else:
                        for m0 in range(8):
                            e=k+m0;b0=k+(m0+1)%8
                            m.face(wet[i0] if row==1 else rock[i0],(e-8,b0-8,b0,e),True)
                m.face(rock[i0],tuple(range(k,k+8)))
    return m.finish(COL,'扇面湖  迎水坡脚与汀砾')

def inlet(rng):
    """Northwest intake, a short covered section over the mouth of the cut."""
    from craft import Mesh,stones,limestone,wet,mortar
    m=Mesh()
    x=208.5
    with m.at(x,-867.25):
        m.box(wet,0,.02,-.748,3.7,6.42,.40)
        for i in range(7):
            m.box(stones[i%4],0,-2.64+.88*i,-.505,2.416,.874,.102)
        for s in (-1,1):
            m.box(mortar,s*1.56,.07,.095,.68,5.65,1.35)
            for k in range(5):
                z=-.62+.309*(k+.5)
                for i in range(4):
                    m.box(wet if k<2 else rng.choice(stones),s*1.55,-2.07+1.395*i,z,.725,1.388,.304)
            for i in range(5):
                m.box(limestone,s*1.57,-2.26+i*1.145,1.077,.806,1.14,.314)
            for k in range(-2,3):
                # Revetments diminish before they meet the planted earth bank.
                for i in range(4):
                    m.box(stones[(i+k)%4],s*(2.24+i*.695),-2.47+.36*i,.33+.279*k-.178*i,
                          .73,.927,.274)
        for i in range(6):
            m.box(rng.choice(stones),0,-1.681+.80*i,1.051,2.401,.793,.295)
        m.box(stones[2],0,-2.23,1.055,2.441,.313,.311)
    return m.finish(COL,'西湖  西北进水口与石盖梁',.008)

def _wavebase(m,mat):
    """Four carved faces sharing a rounded corner section. Relief is removed
    from the stone itself, with a submerged bottom course and a worn top lip."""
    def contour(w,h,r):
        outline=[]
        for j,ct in enumerate((108,54,108,54)):
            angle=j*pi/2
            a,b=(w-r,h-r) if j%2==0 else (h-r,w-r)
            ca,sa=cos(angle),sin(angle)
            for i in range(ct):
                x=a*(2*i/ct-1.)
                outline.append((x*ca+(b+r)*sa,x*sa-(b+r)*ca,sa,-ca))
            for i in range(7):
                az=angle+i*pi/14
                outline.append((a*ca+b*sa+r*sin(az),a*sa-b*ca-r*cos(az),sin(az),-cos(az)))
        return np.array(outline).T
    x,y,nx,ny=contour(1.235,.579,.082)
    u=x*ny-y*nx
    front=np.abs(ny)**4
    # Flowing ridges and scrolls. The crest turns inwards above a trough.
    top=.373+.066*np.cos(7.88*u+.55*np.sin(3.*u))*front+.018*np.sin(4*u)
    top=np.maximum(top,.328+.119*np.exp(-3.3*u*u)*front)
    feather=1.-smooth((np.abs(x)-1.04)/.169)*smooth((np.abs(y)-.37)/.185)
    top=.381+(.56*feather)*(top-.381)
    t=u[None,:]
    v=np.linspace(-.06,1.,33)[:,None]
    z=top*v
    phase=(z-.102-.075*np.cos(7.88*t+.53*np.sin(2.38*t)+1.14*v))
    cut=.025*(1-np.cos(phase*62))+.013*np.exp(-((phase-.06)/.03)**2)
    # Opposed crests and small inner volutes on the main faces.
    D=np.full_like(cut,1e3)
    for k in np.linspace(0,1,104):
        angle=pi*(.91+2.36*k)
        r=.158*(1-.82*k)
        ox=.570+r*cos(angle);oz=.188+.80*r*sin(angle)
        D=np.minimum(D,(np.abs(t)-ox)**2+(z-oz)**2)
    cloud=np.exp(-D/.00035)*front
    delta=smooth((z+.015)/.078)*smooth((1-v)/.185)
    carve=delta*(.013*(1.-feather)+feather*(cut*(1-cloud)+cloud*.078+.013*(1-v)))
    levels=[(-.24*np.ones_like(x),.067),(-.026*np.ones_like(x),.01)]
    levels+=list(zip(z,carve))
    levels.extend([(top+.019,.016),(top+.034,.059),(np.full_like(x,.408),.077)])
    n=len(x)
    for j,(h,loss) in enumerate(levels):
        k=m.verts(zip(x-loss*nx,y-loss*ny,h))
        if j:
            for i in range(n):
                a=k+i;b=k+(i+1)%n
                m.face(mat,(a-n,b-n,b,a),True)
        else:m.face(mat,tuple(range(k+n-1,k-1,-1)))
    # Top broken into triangles so no non-planar face cuts through the foot.
    p=m.verts([(0,0,.408)])
    for j in range(n):m.face(mat,(k+j,k+(j+1)%n,p),True)
    m.box(mat,0,0,.407,1.214,.765,.133)

def _apron():
    from craft import Mesh,material,stones,place,wet
    m=Mesh();r=random.Random(1763);u=r.uniform
    colors=[material('扇面湖  石趾野草 '+str(i),h,.65,0,14,.0007,.45) for i,h in enumerate(('827B33','676D31','4F6128','9B9547'))]
    # Low blades lean out of crevices in the contact shadow.
    for k in range(292):
        a=u(0.,2*pi);f=u(1.,1.75) if k%3==0 else u(.955,1.14)
        x=cos(a);y=sin(a);g=f/max(abs(x)/1.24,abs(y)/.58)
        x*=g;y*=g;z=.006
        if k<154:
            b=u(0.,pi)
            with m.at(x,y,z-.016,b):
                scale=u(.023,.091)
                m.spin(wet if k%4 else r.choice(stones),0,0,[(-.083,scale*.64),(.01,scale),(.019+scale*.25,scale*.46),(.023+scale*.34,scale*.145)],6)
        if k%4==0:continue
        h=u(.061,.227)
        for _ in range(r.randint(5,10)):
            ang=u(0,2*pi);w=u(.003,.014)
            lean=h*u(.28,.94);vx=cos(ang);vy=sin(ang)
            i=m.verts((x+vx*lean*o+vy*w*t,y+vy*lean*o-vx*w*t,z+h*p-.012) for o,p,t in
                      ((0,-.38,-1),(0,-.38,1),(.33,.64,.47),(.33,.64,-.47),(1,u(.71,1.17),0)))
            c=r.choice(colors)
            m.face(c,(i,i+1,i+2,i+3));m.face(c,(i+3,i+2,i+4))
    place(m.finish(COL,'西湖  碑足苔砾与细草'),*MONUMENT,1.301,-pi/2)

def _mix(me):
    # Same two shaders on the garden and field side. Pigment alpha controls
    # their transition over a 16 m strip, also used by the web ground material.
    mat=me.materials[0].copy();mat.name='扇面湖  从滩地到园外田野'
    nt=mat.node_tree;link=nt.links.new
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    existing=out.inputs[0].links[0].from_socket
    old=me.materials[1].node_tree
    nodes={}
    for src in old.nodes:
        if src.type=='OUTPUT_MATERIAL':continue
        n=nt.nodes.new(src.bl_idname)
        n.location=(src.location.x,src.location.y-1200)
        nodes[src]=n
        for prop in ('layer_name','blend_type','interpolation','operation'):
            if hasattr(src,prop):setattr(n,prop,getattr(src,prop))
        for a,b in zip(n.inputs,src.inputs):
            if hasattr(b,'default_value') and not b.is_linked:a.default_value=b.default_value
        if src.type=='VALTORGB':
            for a,b in zip(n.color_ramp.elements,src.color_ramp.elements):a.position=b.position;a.color=b.color
    for item in old.links:
        a,b=item.from_node,item.to_node
        start=nodes[a].outputs[list(a.outputs).index(item.from_socket)]
        if b.type=='OUTPUT_MATERIAL':target=start
        else:link(start,nodes[b].inputs[list(b.inputs).index(item.to_socket)])
    pig=nt.nodes.new('ShaderNodeVertexColor');pig.layer_name='Pigment';pig.location=(700,-400)
    mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(1030,120);out.location=(1250,120)
    link(pig.outputs[1],mix.inputs[0]);link(existing,mix.inputs[1]);link(target,mix.inputs[2]);link(mix.outputs[0],out.inputs[0])
    me.materials.append(mat)
    return len(me.materials)-1

def monument():
    from craft import Mesh,material,place,group
    import bpy,os,glob
    stone=material('前湖碑  浅赭石','BDA58F',.70,0,3.95,.0019,.23)
    water=material('前湖碑  海水座','AB947E',.72,0,2.8,.0036,.39)
    m=Mesh()
    _wavebase(m,water);_apron()
    # Monolith with full back, round crown and two hand-dressed arrises.
    outline=[(-.514,.397),(.514,.397)]
    outline.extend((.474*cos(pi*i/32),1.934+.513*sin(pi*i/32)) for i in range(33))
    n=len(outline)
    for j,(y0,scale) in enumerate(((-.265,.974),(-.249,1.),(.249,1.),(.265,.974))):
        idx=m.verts((a*scale,y0,(b-1.42)*scale+1.42) for a,b in outline)
        if j==0:m.face(stone,tuple(range(idx,idx+n)))
        else:
            for k in range(n):
                a=idx+k;b=idx+(k+1)%n
                m.face(stone,(b-n,a-n,a,b),k>=1 and k<n-1)
    m.face(stone,tuple(range(idx+n-1,idx-1,-1)))
    x,y=MONUMENT;z=1.301
    o=place(m.finish(COL,'西湖  御制前湖诗昆仑石'),x,y,z,-pi/2)
    o['依据']='《大宫门区历史文脉调查研究》图 4-15、4-16。碑址、尺寸与海水纹为推定。'
    paths=([os.getenv('YMY_FONT')] if os.getenv('YMY_FONT') else [])+glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob.glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')+glob.glob('/System/Library/Fonts/Supplemental/Songti.ttc')
    if not paths:return
    # An excerpt only. No attempt to pass a modern transcription off as the
    # original hand. The optional inscription is real editable letter geometry.
    font=bpy.data.fonts.load(paths[0],check_existing=True)
    c=group(COL)
    data=bpy.data.curves.new('前湖詩節錄','FONT')
    data.font=font;data.align_x='CENTER';data.align_y='CENTER'
    data.body='\n'.join(''.join(x) for x in zip('往來車馬愁泥塗','衢左亦不大高衍','御製前湖　　　'))
    data.size=.156;data.space_line=1.11;data.space_character=1.33;data.resolution_u=3
    ob=bpy.data.objects.new('前湖詩節錄',data);c.objects.link(ob)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.append(material('前湖碑  填青','665247',.77,0,11,.00045,.36))
    obj=bpy.data.objects.new('昆仑石  前湖诗节录',me);c.objects.link(obj)
    obj.location=(x-.266,y,z+1.354);obj.rotation_euler=(pi/2,0.,-pi/2)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(data)

def build():
    import bpy
    from craft import group
    main=bpy.data.scenes.get('万方安和  三园') or bpy.context.scene
    ground=main.objects.get('三园  地形与河床')
    if not ground or not main.objects.get('三园  水位基面'):
        raise RuntimeError('需先生成三园地形和水位基面')
    c=group(COL)
    if c.get('扇面已成'):return c
    for s in bpy.data.scenes:
        if s.objects.get(ground.name) and c.name not in s.collection.children:s.collection.children.link(c)
    terrain(ground)
    bpy.context.view_layer.update()
    clear(ground)
    rng=random.Random(1770)
    for path,name in zip(ROADS,('东路  斜堤至挡众木','西路  一亩园至挡众木','南路  红桥来路')):
        pave(path,name,rng)
    rubble(rng);inlet(rng);monument()
    c['扇面已成']=True
    c['水位']='复用三园水位基面 Z=0。开挖后为两片连续水域。'
    c['说明']='research/扇子湖.md。新整堤岸、道路及西北汊口均在相同全园米制坐标。'
    bpy.context.view_layer.update()
    return c
