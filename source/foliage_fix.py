# SPDX-License-Identifier: GPL-3.0-or-later
"""林木收尾。只在全园地形、盆池和岛面均已生成后调用 build()。
只改共享草木网格，保持全部相机、网格名和父子关系。
"""
from collections import Counter
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Quaternion

TAG='枝叶校合_2'

def _points(me):
    p=np.empty((len(me.vertices),3),'f4')
    me.vertices.foreach_get('co',p.ravel())
    return p

def _runs(me,kind):
    # Find blocks of a single material in emitted vertex order.
    slot=next((i for i,m in enumerate(me.materials) if m and m.name=='Flora  '+kind),None)
    if slot is None:return []
    mi=np.empty(len(me.polygons),'i4')
    starts=np.empty_like(mi)
    vi=np.empty(len(me.loops),'i4')
    me.polygons.foreach_get('material_index',mi)
    me.polygons.foreach_get('loop_start',starts)
    me.loops.foreach_get('vertex_index',vi)
    mask=np.zeros(len(me.vertices),bool)
    mask[vi[np.repeat(mi==slot,np.diff(np.r_[starts,len(vi)]))]]=True
    return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)

def _willow(p,me):
    fixed=0
    for a,b in _runs(me,'Salix'):
        if b-a!=52 or a<18:continue
        line=p[a-18:a].reshape(6,3,3).mean(axis=1)
        # The stem is a broken line. Snap the blade root to the closest
        # segment, including the curved transition just below the bough.
        twig=line[1:]-line[:-1]
        for i in range(a,b,4):
            w=np.clip(((p[i]-line[:-1])*twig).sum(1)/(twig*twig).sum(1),0.,1.)
            jump=line[:-1]+w[:,None]*twig-p[i]
            p[i:i+4]+=jump[(jump*jump).sum(1).argmin()]
            fixed+=1
    return fixed

def _reeds(p):
    if len(p)!=1106:return 0
    j=0
    for stem in range(14):
        a,b,c=p[j:j+15].reshape(3,5,3).mean(axis=1)
        # Attach on the two rendered segments, including the sharp bend.
        j+=15
        for k in range(6):
            t=.177+k*.123
            v=a+(b-a)*(t/.54) if t<.54 else b+(c-b)*((t-.54)/.46)
            p[j:j+9]+=v-p[j:j+2].mean(0)
            j+=9
        if stem%3==1:j+=28
    return 84

def _branch(p,me):
    """Add a real support at each missing terminal lateral on shared low LODs."""
    runs=_runs(me,'Salix')
    if not len(runs):return [],0
    wood=[];fixed=0
    shrub='.shrub.' in me.name
    for a,b in runs:
        count=b-a
        if (shrub and count==120) or (not shrub and count in (112,280)):
            stride=10 if count==280 else 4
            # Two shoots on a bush, one on each outlying pine or locust arm.
            for k in range(2 if shrub else 1):
                root=p[a-4*(2-k):a-4*(2-k)+4].mean(0) if shrub else p[a-3:a].mean(0)
                for idx in range(a+k*60,a+k*60+(60 if shrub else count),12 if shrub else 4*stride):
                    end=p[idx+(8 if shrub else 3*stride)]
                    if np.linalg.norm(end-root)>.005:wood.append((root,end.copy()))
        elif not shrub:
            # Intermediate sprays were placed along the chord of the side
            # branch. Move entire sprays onto its actual curved centreline.
            if count not in (414,1064,954,2044):continue
            ring=p[a-16:a].reshape(4,4,3).mean(axis=1)
            off=a+count//2
            center=ring[1]*.53+ring[2]*.47
            jump=center-p[off:off+2].mean(0)
            if np.linalg.norm(jump)<.27:
                p[off:b]+=jump
                fixed+=1
    return wood,fixed

def _laterals(me,wood):
    bm=bmesh.new()
    try:
        bm.from_mesh(me)
        pigment=bm.verts.layers.color.get('Pigment')
        bark=next(i for i,m in enumerate(me.materials) if m.name.endswith('Cortex'))
        for root,end in wood:
            a,b=Vector(root),Vector(end)
            side=(b-a).orthogonal().normalized()*.0081
            pts=[bm.verts.new(q) for q in (a+side,a-side,b+(b-a)*.025)]
            if pigment is not None:
                for v in pts:v[pigment]=(.291,.226,.172,1.)
            f=bm.faces.new(pts);f.material_index=bark
        bm.to_mesh(me)
    finally:bm.free()

def _seat(objs,H,results):
    pebbles={}
    for o in objs:
        name=o.data.name
        x,y,z=o.matrix_world.translation
        if name.startswith('Grove.shrub.'):
            # Select only the ground plantings. Planters, raised beds, palace
            # terraces and the separate hillside north of Zhonghetang stand
            # above the bare relief and must retain their authored altitudes.
            if not ((1028<x<1081 and 129<y<170) or (26<x<145 and -102<y<-41)):
                continue
            h=H(x,y)
            if h<.05:
                o.hide_viewport=True;o.hide_render=True
                results['water']+=1
            elif z-h>.06:
                o.location.z-=z-h+.06
                results['shrub']+=1
        elif name.startswith(('Bank.gravel.','Bank.grass.','Bank.scrub.undergrowth.','Sedge.')):
            if 1432<x<1481 and -801<y<-755:continue
            h=H(x,y)
            if h<-.8 or abs(h-z)>.46:continue
            # Anchor real tufts and gravel fragments on sloping soil. Rotate
            # only the low clumps, leaving the taller herb stems upright.
            gravel=name.startswith('Bank.gravel.')
            radius=(.46 if gravel else .49 if name.startswith('Sedge.') else .84)*max(o.scale.x,o.scale.y)
            sx=(H(x+radius,y)-H(x-radius,y))/(2*radius)
            sy=(H(x,y+radius)-H(x,y-radius))/(2*radius)
            slope=(sx*sx+sy*sy)**.5
            if slope<.075:continue
            if slope>1.28 and not name.startswith('Sedge.'):
                o.hide_render=True;o.hide_viewport=True
                results['exposed']+=1;continue
            if slope>.86:sx*=.86/slope;sy*=.86/slope
            v=Vector((-sx,-sy,1)).normalized()
            q=Vector((0,0,1)).rotation_difference(v)
            heading=o.rotation_euler.z
            o.rotation_euler=(q@Quaternion((0,0,1),heading)).to_euler()
            o.location.z=min(z,h-(.011 if gravel else .034))
            if gravel and len(o.data.vertices)==315:
                if o.data not in pebbles:
                    pebbles[o.data]=[Vector(v) for v in _points(o.data).reshape(7,45,3)[:,:9,:].mean(1)]
                offset=0.
                for q0 in pebbles[o.data]:
                    v0=o.rotation_euler.to_matrix()@(q0*o.scale)+o.location
                    offset=min(offset,H(v0.x,v0.y)-v0.z-.008)
                if offset<-.185:
                    o.hide_render=True;o.hide_viewport=True;results['gravel']+=1
                else:o.location.z+=offset
            results['tilt']+=1

def build():
    sc=bpy.context.scene
    if sc.get(TAG):return
    ground=sc.objects.get('三园  地形与河床')
    if not ground:raise RuntimeError('林木收尾需先建立地形。')
    bpy.context.view_layer.update()
    geo=ground.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def H(x,y):
        hit,p,_,_=geo.ray_cast((x,y,50.),(0.,0.,-1.),distance=76.)
        return p.z if hit else -99.
    prefixes=('Grove.','Shore.','Woodland.bank.','Sedge.','Bank.','Peltate.','Nelumbo.')
    objs=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and o.data.name.startswith(prefixes)]
    results=Counter()
    # Read terrain before editing linked data. Changing a mesh invalidates
    # evaluated objects when the next dependency graph is requested.
    _seat(objs,H,results)
    for me in dict.fromkeys(o.data for o in objs):
        name=me.name
        if me.get(TAG):continue
        wood=[]
        if name.startswith(('Peltate.','Nelumbo.')):
            if '.Jade.' in name or '.fan.' in name:continue
            p=_points(me)
            if len(p)<108 or p[0,2]>-.29:continue
            # Only the submerged part of the existing 12-ring stem changes.
            v=p[:108].reshape(12,9,3)
            descent=np.clip((-v[:,:,2].mean(1)-.035)/.30,0.,1.)
            v[:,:,2]-=descent[:,None]**2*2.91
            results['petiole']+=1
        elif name.startswith('Shore.Salix.'):
            p=_points(me);results['willow']+=_willow(p,me)
        elif name.startswith('Bank.reed.'):
            p=_points(me);results['reed']+=_reeds(p)
        elif name.startswith(('Grove.','Shore.','Woodland.bank.')):
            p=_points(me);wood,n=_branch(p,me)
            results['spray']+=n
        elif name.startswith('Sedge.'):
            p=_points(me)
            for a,b in _runs(me,'Sedge'):
                if (b-a)%30==0:
                    tips=p[a:b].reshape(-1,15,2,3)
                    tips[:,0,:,2]-=.197
                    tips[:,1,:,2]-=.032
        else:continue
        me.vertices.foreach_set('co',p.ravel())
        if wood:
            _laterals(me,wood)
            results['wood']+=len(wood)
        me.update()
        me[TAG]=True
    _fan_edges(sc,ground,results)
    sc[TAG]=True
    print('FOLIAGE',dict(results),flush=True)
    return dict(results)

def _sward(variant):
    """A dry bank turf with real blades, seed sprays and a few pale yellow cinquefoils."""
    from math import tau,cos,sin,sqrt
    from random import Random
    from flora import Mesh,Z,polar,mul,mix
    s=Random(76175+variant*419);u=s.uniform
    m=Mesh();grass=variant<6;gold=variant>=6
    tone=mix((.059,.113,.028),(.194,.249,.044),u(.03,.946))
    # The patch's long axis follows the road. Ends thin out in both directions.
    for j in range(23 if grass else 12):
        d=polar(j*2.4)*sqrt(s.random())
        root=Vector((d.x*.914,d.y*.529,-.089))
        green=mul(tone,u(.624,1.389))
        size=(.16,.234,.22,.291,.15,.233,.133,.175)[variant]
        height=size*u(.692,1.296)*(1-.24*d.length)
        m.use('Sedge')
        for k in range(8):
            v=polar(k*2.4+u(-.26,.34));side=v.cross(Z)
            reach=u(.062,.326)*(.64+.65*height)
            color=mul(green,u(.68,1.25))
            if s.random()<.116:color=mul((.305,.207,.076),u(.64,1.29))
            h=height*u(.7,1.36)
            tip=root+v*reach+Z*(.078+h*u(.26,1.051))
            knee=root+v*reach*.383+Z*(.078+h*.863)
            wing=(side+Z*u(-.44,.44))*u(.007,.017)
            i=m.p(root-wing*.49,mul(color,.41));m.p(root+wing*.49,mul(color,.49))
            m.p(knee-wing,color);m.p(knee+wing,mul(color,.836))
            if variant in (1,3,5):
                bend=knee.lerp(tip,.525)+Z*(.17*h)
                m.p(bend-wing*.56,color);m.p(bend+wing*.56,mul(color,1.06))
                m.p(tip,mul(color,1.19))
                m.face(i,i+1,i+3,i+2);m.face(i+2,i+3,i+5,i+4);m.face(i+4,i+5,i+6)
            else:
                m.p(tip,mul(color,1.19))
                m.face(i,i+1,i+3,i+2);m.face(i+2,i+3,i+4)
        if grass and j%3==1:
            # A second, spreading broadleaf layer breaks up the vertical grass.
            m.use('Folium')
            for k in range(9):
                a=polar(j+k*2.4)
                tip=root+a*u(.133,.29)+Z*u(.142,.271)
                wing=a.cross(Z)*u(.019,.043)
                mid=root.lerp(tip,.69)+Z*.062
                green2=mix((.039,.082,.019),(.119,.208,.033),u(.063,.934))
                i=m.p(root,mul(green2,.51));m.p(mid-wing,mul(green2,.843))
                m.p(tip,mul(green2,1.292));m.p(mid+wing,green2)
                m.face(i,i+1,i+2,i+3)
        if grass and j%5==1 and variant in (1,3,5):
            # A grass ear rises just clear of mature blades.
            v=polar(j*2.4)*u(.08,.24)
            top=root+v+Z*(height*1.137+.109)
            m.use('Culm')
            m.tube([root,top],[.0023,.0013],mul(green,1.34),3)
            m.use('Floret')
            m.tube([top,top+v*.103+Z*.041,top+v*.23+Z*.092],[.003,.008,.001],(.387,.291,.089),5)
        if not gold or j%2:continue
        # Yellow five-part flowers low in the turf, with basal five-foliate fans.
        m.use('Culm')
        top=root+polar(j*2.37)*u(.024,.108)+Z*u(.179,.283)
        m.tube([root,top],[.0022,.0015],green,3)
        for r in range(2):
            core=root.lerp(top,.47+r*.16)
            m.use('Folium')
            for k in range(5):
                up=polar(j*.69+r*3.14+k*1.13)
                wing=up.cross(Z)*.0085;mid=core+up*.022+Z*.012
                i=m.p(core,green);m.p(mid-wing,green);m.p(core+up*.047+Z*.018,mul(green,1.398));m.p(mid+wing,mul(green,.84))
                m.face(i,i+1,i+2,i+3)
        m.use('Petal')
        scale=u(.008,.012)
        for k in range(5):
            e=polar(k*tau/5+j);q=e.cross(Z);yellow=(.966,.688,.047)
            i=m.p(top,(.978,.389,.012))
            m.p(top+(e*.69-q*.451+Z*.121)*scale,yellow)
            m.p(top+(e+Z*.339)*scale,(.98,.826,.131))
            m.p(top+(e*.69+q*.451+Z*.12)*scale,yellow)
            m.face(i,i+1,i+2,i+3)
    return m.done('Bank.grass.dike.'+str(variant))

def _dapple(src):
    """Fill the spaces between outer sprays from *actual* secondary branch tips."""
    from math import tau
    from random import Random
    from flora import Mesh,Z,polar,mul,mix
    weep=src.name.startswith('Shore.')
    s=Random(81425+sum(ord(q) for q in src.name));u=s.uniform
    m=Mesh();p=_points(src)
    for a,b in _runs(src,'Culm'):
        if (b-a)!=(18 if weep else 4):continue
        # The new spray is fixed where the existing pendulous shoot attaches.
        root=Vector(p[a:a+3].mean(0)) if weep else Vector(p[a])
        d=polar(u(0,tau))
        reach=u(.41,1.024)
        elbow=root+d*reach*.56+Z*u(.061,.521)
        length=min(root.z-1.932,u(.642,2.842) if weep else u(-.61,1.113))
        tip=root+d*reach-Z*length
        mid=tip.lerp(elbow,.52)+d*.188
        m.use('Culm')
        m.tube([root,elbow,mid,tip],[.009,.008,.005,.0017],(.093,.066,.031),3)
        m.use('Salix')
        green=mix((.031,.077,.018),(.185,.277,.054),u(.079,.931))
        for k in range(16):
            t=k/15
            start=root.lerp(elbow,t*3) if t<1/3 else elbow.lerp(mid,t*3-1) if t<2/3 else mid.lerp(tip,t*3-2)
            a0=polar(k*2.4+u(-.42,.42))
            vein=a0*u(.083,.267)+Z*u(-.237,.167)
            breadth=(a0.cross(Z)+Z*u(-.56,.44))*u(.026,.057)
            blade=start+vein*.47+Z*.039
            hue=mul(green,u(.739,1.16))
            i=m.p(start,mul(hue,.679));m.p(blade-breadth,hue)
            m.p(start+vein,mul(hue,1.143));m.p(blade+breadth,mul(hue,.874))
            m.face(i,i+1,i+2,i+3)
    return m.done(('Shore.dapple.' if weep else 'Fan.tree.dapple.')+src.name.split('.')[-1])

def _fan_edges(sc,ground,results):
    import fanflora
    c=bpy.data.collections.get(fanflora.LABEL)
    if not c or c.get('御道草丛'):return
    import fanlake as site
    import banks
    from math import atan2,sin,cos,hypot,tau
    from random import Random
    # No depsgraph update is needed until all terrain queries have finished.
    geo=ground.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def h(x,y):
        hit,p,_,_=geo.ray_cast((x,y,40.),(0.,0.,-1.),distance=65.)
        return p.z if hit else -99.
    s=Random(765818);u=s.uniform;models={};canopies={}
    def grow(x,y,r,az,variant,stretch=1.):
        shrub=variant<0
        if 158.85<x<164.8 and -907.4<y<-901.6:return
        if (x-434.91)**2+(y+944.4)**2<5.3:return
        if 197<x<221 and -883<y<-856:return
        if site.road(x,y)<(.141+(1.812 if shrub else 1.239)*r):return
        z=h(x,y)
        if z<.14:return
        d=max(.16,.62*r)
        sx=(h(x+d,y)-h(x-d,y))/(2*d);sy=(h(x,y+d)-h(x,y-d))/(2*d)
        if hypot(sx,sy)>.342:return
        if variant not in models:
            models[variant]=banks._patch('scrub',-1-variant) if shrub else _sward(variant)
        obj=bpy.data.objects.new('柳阴  林下杂灌' if shrub else '堤上  委陵菜' if variant>5 else '堤上  草穗',models[variant])
        c.objects.link(obj)
        obj.location=(x,y,z-(.076 if shrub else .026))
        obj.scale=(r,r*u(.773,1.033),r*stretch)
        obj.rotation_euler=(Quaternion((0,0,1),az) if shrub else Vector((0,0,1)).rotation_difference(Vector((-sx,-sy,1)).normalized())@Quaternion((0,0,1),az)).to_euler()
        results['undergrowth' if shrub else 'grasses']+=1
    # On the sunny shoulders keep open patches of lower sward between the
    # taller swathes. A true angular transition leaves the stone edging clear.
    for path,step in ((site.DIKE,.931),(site.BYPASS,2.677),(site.SOUTH,5.41)):
        for x,y,dx,dy in fanflora._along(path,step,s):
            if y>-838 or (path is site.SOUTH and not 112<x<572):continue
            width=2.75 if path is site.SOUTH else 2.
            for sign in (-1,1):
                intensity=sin(.334*x+y*.365+sign*2)+.61*cos(.785*x-.625*y)+.42*sin(x*.162-y*.137)
                hero=path is site.DIKE and -1008<y<-884
                fringe=1+(intensity>-.75)+(intensity>.18)+(hero and intensity>-.25)
                if intensity<-.816 and s.random()<.646:continue
                for j in range(fringe):
                    r=u(.61,1.27) if j else u(.36,.681)
                    side=sign*(width+1.278*r+u(.153,.66)+j*u(1.004,2.834))
                    along=u(-1.29,1.56)
                    a=x-dy*side+dx*along;b=y+dx*side+dy*along
                    q=s.randrange(6,8) if j==1 and intensity>.39 and s.random()<.267 else s.randrange(6)
                    grow(a,b,r,atan2(dy,dx)+u(-1.076,1.092),q,u(.771,1.289))
    # Near the meeting of the willow shadows and the open eastern bank,
    # staggered swathes follow the soil, with fine turfy edges on the dry side.
    for i in range(136):
        t=u(.267,.833);x=462-85*t;y=-1033+162*t
        side=1 if s.random()<.74 else -1
        off=u(2.75,14.6);x+=side*.886*off;y+=side*.465*off
        if sin(x*.92+y*.383)+.77*cos(y*1.36)<-.925:continue
        length=u(.7,2.45);angle=u(0,tau);k=s.randrange(6)
        for j in range(s.randint(3,7)):
            shift=u(-length,length)
            xx=x+cos(angle)*shift+u(-.46,.47)
            yy=y+sin(angle)*shift+u(-.49,.48)
            q=k if j%2 else s.randrange(8)
            r=u(.68,1.36)
            grow(xx,yy,r,angle+u(-1.36,1.18),q,u(.57,1.498))
    # Low clumps are offset from the actual tree bases. Gaps to the east
    # remain open for the fan lake and flower camera axes.
    trees=[o for o in c.objects if o.data and o.data.name.startswith(('Fan.tree.','Shore.Salix.'))]
    for o in trees:
        x,y,z=o.location
        if not (121<x<548 and -1094<y<-829):continue
        close=(369<x<463 and -1013<y<-871) or (128<x<246 and -944<y<-858)
        if close or (-979<y<-864 and x>442):
            if o.data not in canopies:canopies[o.data]=_dapple(o.data)
            crown=bpy.data.objects.new('堤柳  次生侧枝',canopies[o.data])
            c.objects.link(crown)
            crown.matrix_world=o.matrix_world.copy();results['crowns']+=1
        for j in range(16 if close else 5):
            a=u(0,tau);r=u(.27,2.821);w=u(.63,1.28)
            shrub=j in (1,4,8) and s.random()<.696 and abs(y+944)>2.5
            k=-s.randrange(1,4) if shrub else s.randrange(6)
            grow(x+cos(a)*r,y+sin(a)*r,w*.83 if shrub else w,a,k,u(.56,.924) if shrub else u(.86,1.363))
    # Break the opposite bank into uneven trees with lower companions.
    for j,o in enumerate(trees):
        x,y,z=o.location
        if not (442<x<546 and -978<y<-866):continue
        for side in (-1,1):
            if side<0 and j%3==1:continue
            q=x+side*u(3.35,5.84);t=y+u(2.7,7.32);z=h(q,t)
            if z<.35 or site.road(q,t)<4:continue
            size=u(.531,.963)
            companion=bpy.data.objects.new('东汀  小乔木',trees[(j+17)%len(trees)].data)
            c.objects.link(companion)
            companion.location=(q,t,z-.135);companion.rotation_euler.z=u(0,tau)
            companion.scale=(size,size*u(.936,1.123),size*u(.782,1.198))
            results['companion']+=1
    c['御道草丛']=True
