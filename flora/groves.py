# SPDX-License-Identifier: GPL-3.0-or-later
"""Summer woodland study, centered on Wanfang Anhe.

Poses are interpretive, not surveyed individual trees. A conifer retains flattened
tiers, while deciduous forms divide into rounded, arching lateral branchlets.
At these distances the real geometric unit of the canopy is a spray of leaves.
"""
import bpy
from math import cos,sin,pi,tau,hypot,sqrt
from random import Random
from . import Mesh, Z, V, polar, mul, mix, _bamboo

def _tree(kind, variant, lod):
    name=f'Grove.{kind}.{lod}.{variant}'
    cache=bpy.data.meshes.get(name)
    if cache is not None:return cache
    m=Mesh();s=Random(742+variant*151+{'pine':11,'locust':23,'shrub':57,'maple':74}[kind]);u=s.uniform
    pine=kind=='pine'; shrub=kind=='shrub'; maple=kind=='maple'
    bark=(.113,.058,.028) if pine else (.079,.062,.047)
    tone=u(.7,1.25)
    low,high={
        'pine':((.012,.039,.024),(.067,.128,.035)),
        'locust':((.018,.053,.017),(.128,.231,.039)),
        'maple':((.028,.067,.018),(.139,.212,.029)),
        'shrub':((.024,.042,.019),(.161,.201,.027))
    }[kind]
    def branch(start,end,arc,w,N,n):
        m.use('Cortex')
        path=[start]
        axis=polar(u(0,tau))
        phase=u(0,tau)
        for j in range(1,N):
            t=j/N
            flex=axis*(.28*sin(phase+10*t)) + polar(phase+7*t)*.11
            path.append(start.lerp(end,t)+(arc+flex*w)*sin(t*pi))
        path.append(end)
        m.tube(path,[w*(1-.87*j/N) for j in range(N+1)],bark,n,.77 if w>.15 else 0)
        return path
    def frond(pt, az, scale, tint):
        # Folded cluster of leaves. The rachis is shared across both lobes.
        x=polar(az);y=polar(az+pi*.5)
        axis=(x+Z*u(-.48,.86)).normalized()*scale
        center=pt+axis*.55+Z*(scale*.069)
        wing=(y+Z*u(-.65,.65))*scale*(.225 if pine else .47 if maple else .312)
        i=m.p(pt,mul(tint,.56))
        if maple:
            # Palmately lobed broad blades break up the outer edge in silhouette.
            for reach,width in ((.37,-.92),(.46,-.47),(.85,-.73),(.64,-.24),(1,0),(.64,.24),(.85,.73),(.46,.47),(.37,.92)):
                m.p(pt+axis*reach+wing*width+Z*(.009*(1-abs(width))),mul(tint,.84+reach*.32))
            m.face(i,i+1,i+2,i+3,i+4,i+5)
            m.face(i,i+5,i+6,i+7,i+8,i+9)
            return
        m.p(center+wing,tint)
        m.p(pt+axis,mul(tint,1.24))
        m.p(center-wing,mul(tint,.94))
        if lod==0:
            m.p(center+Z*(scale*.096),mul(tint,.88))
            m.face(i,i+3,i+2,i+4)
            m.face(i,i+4,i+2,i+1)
        else:
            m.face(i,i+3,i+2,i+1)
    def plume(core,angle,rv,top):
        # Oblique, lobed sprays rather than solid crown shells.
        m.use('Salix')
        if shrub:rv*=.58
        small=(.197,.235,.332)[lod] if not shrub else (.112,.143,.183)[lod]
        count=((14,9,7) if not shrub else (9,7,5))[lod]
        n=((7,5,4) if not shrub else (5,4,3))[lod]
        for j in range(count):
            a=angle+u(-2.56,2.56)
            dy=polar(a)
            slope=u(-.38,.64) if pine else u(-.62,1.09)
            length=rv*u(.48,1.26)
            tip=core+(dy+Z*slope).normalized()*length+Z*(.069 if pine else .133)*rv
            base=mix(low,high,u(.13,.59)+top*.29)
            if lod<2:
                # Tapering twig supporting each spray.
                arm=polar(a+pi/2)*(.009 if not shrub else .0042)
                idx=m.p(core+arm,bark);m.p(core-arm,bark);m.p(tip,bark)
                m.face(idx,idx+1,idx+2)
            for k in range(n):
                t=(k+u(0,.63))/n
                pos=core.lerp(tip,t)
                leaf_angle=a+(-1)**k*u(.34,1.64)
                col=mul(base,tone*(.66+.49*t)*u(.79,1.18))
                frond(pos,leaf_angle,small*u(.75,1.34),col)
    if shrub:
        for i in range(12):
            a=i*2.4+u(-.39,.39)
            base=polar(a)*u(.03,.136)-Z*.31
            tip=polar(a)*u(.36,1.09)+Z*u(.55,1.61)
            shoot=branch(base,tip,Z*.23-polar(a)*.17,.028,4,4)
            for p in (shoot[-2],shoot[-1]):plume(p,a,.54,p.z/2)
        return m.done(name)
    lean=polar(u(0,tau))*u(.14,1.19)
    base=V((0,0,-.78))
    trunk=branch(base,lean+Z*(8.98 if pine else 5.01),polar(u(0,tau))*.42,.289 if pine else .356,14,(13,8,6)[lod])
    if lod<2:
        for i in range(6):
            a=i*2.4
            branch(trunk[2 if pine else 3],trunk[1]+polar(a)*u(.37,.68)-Z*.98,polar(a)*.14,.111,5,6)
    I=16 if pine else 10
    for i in range(I):
        t=i/(I-1); a=i*2.39997+u(-.44,.44)
        outer=polar(a)
        if pine:
            root=trunk[5+int(8.9*t)]
            reach=u(2.44,3.68)*(1-.511*t**2)
            lift=u(-.23,.86)+t*.36
            arc=Z*u(-.43,.03)+polar(a+pi/2)*u(-.34,.34)
        else:
            root=trunk[(5+int(8.8*t)) if maple else (7+int(6.8*t))]
            reach=u(2.24,3.84)*(1-.69*t*t)
            lift=u(1.25,2.33)+t*(1.4 if maple else 2.29)
            arc=Z*u(-.41,.34)-outer*u(.18,.71)
        end=root+outer*reach+Z*lift
        arm=branch(root,end,arc,(.102 if pine else .172)*(1-.49*t),7,6 if lod<2 else 4)
        secondary=(5 if pine else 7) if lod<2 else (4 if pine else 5)
        for j in range(secondary):
            b=a+(-1)**j*u(.54,1.61)
            start=arm[3+round(4*j/(secondary-1))]
            tip=start+polar(b)*u(.47,1.16)+Z*(u(.12,.53) if pine else u(-.38,.78))
            branch(start,tip,Z*(.079 if pine else .19),.034,3 if lod<2 else 2,4 if lod<2 else 3)
            plume(tip,b,u(.51,.97),min(1,tip.z/9))
            if lod==0 or (lod==1 and j%2==0):
                plume(start.lerp(tip,.49),a,u(.51,.83),min(1,tip.z/9))
    return m.done(name)

def _corridor(x,y,w):
    if (28-w<x<49+w and 9-w<y<31+w):return True
    if -17.92-w<x<-17.92+w and 24<y<54:return True
    if abs(y+18.9)<w and 22<x<51:return True
    if abs(y-17.92)<w and 25<x<56:return True
    # Keep the long bank beyond the southeast bridge walkable.
    if -145<y<-18 and abs(x-(26.65+.022*y))<max(1.36,w-.24):return True
    # Avoid placing tree boles at two adjacent landmark control points.
    return (x-108)**2+(y+40)**2<18**2 or (x-108)**2+(y+199)**2<18**2

def build(height,seed=1860,extent=240):
    """Create an editable linked woodland. height(x, y) gives land z in metres."""
    coll=bpy.data.collections.new('Grove')
    bpy.context.scene.collection.children.link(coll)
    groups=[]
    for band in ('32–72 m','72–136 m','136–240 m'):
        group=bpy.data.collections.new('Grove  '+band)
        coll.children.link(group);groups.append(group)
    rng=Random(seed);u=rng.uniform
    grid={};trees=[]
    def plant(x,y,z,kind,lod,scale):
        variant=rng.randrange((4,3,3)[lod] if kind!='shrub' else 3)
        if kind=='locust' and variant==3 and lod==0:kind='maple'
        template=_tree(kind,variant,lod)
        ob=bpy.data.objects.new({'pine':'油松','locust':'国槐','maple':'夏枫','shrub':'林下灌丛'}[kind],template)
        ob.location=(x,y,z-.035)
        ob.rotation_euler=(u(-.067,.067),u(-.093,.093),u(0,tau))
        ob.scale=(scale*u(.79,1.19),scale*u(.81,1.12),scale*u(.93,1.09))
        groups[lod].objects.link(ob)
    for i in range(9800):
        a=u(0,tau);r=sqrt(u(32**2,extent**2))
        x,y=cos(a)*r,sin(a)*r
        if _corridor(x,y,3.1):continue
        # Interlocking stands with sunlit openings; fewer trees near flat aprons.
        stand=.44+.24*sin(x*.082+y*.036)+.23*cos(y*.119-x*.074)+.109*sin((x+y)*.232)
        if rng.random()>stand+.16:continue
        z=float(height(x,y))
        if z<.51:continue
        if r<80 and min(float(height(x+dx,y+dy)) for dx,dy in ((.68,0),(-.68,0),(0,.68),(0,-.68)))<max(.19,z-.58):continue
        lod=0 if r<72 else 1 if r<136 else 2
        scale=u(.66,1.24) if lod<2 else u(.84,1.52)
        spacing=(3.85 if lod<2 else 5.74)*scale
        gx,gy=int(x//8),int(y//8)
        if any((x-X)**2+(y-Y)**2<(.51*(spacing+D))**2 for i0 in range(gx-2,gx+3) for j0 in range(gy-2,gy+3) for X,Y,D in grid.get((i0,j0),())):continue
        grid.setdefault((gx,gy),[]).append((x,y,spacing))
        pine=.27+.18*sin(.105*x-.078*y)+min(.32,.098*max(0,z-1.12))
        kind='pine' if rng.random()<pine else 'locust'
        plant(x,y,z,kind,lod,scale)
        trees.append((x,y,lod))
    for X,Y,lod in trees:
        if rng.random()>(.65,.37,.18)[lod]:continue
        az=u(0,tau)
        for j in range(rng.randint(2,6)):
            a=az+.48*j;r=u(1.16,3.42);x=X+cos(a)*r;y=Y+sin(a)*r
            if not 32<hypot(x,y)<min(240,extent) or _corridor(x,y,2.08):continue
            z=float(height(x,y))
            if z<.27:continue
            plant(x,y,z,'shrub',lod,u(.54,1.26))
    # Smaller regenerating shrubs at the sunlit fringe. Equal-height lawns and
    # open routes are left clear. The bank still receives the separate sedges.
    for _ in range(470):
        az=u(0,tau);dist=sqrt(u(33**2,85**2))
        X=dist*cos(az);Y=dist*sin(az)
        z0=float(height(X,Y))
        if z0<.18 or _corridor(X,Y,2.62):continue
        gx=float(height(X+.91,Y))-float(height(X-.91,Y))
        gy=float(height(X,Y+.91))-float(height(X,Y-.91))
        slope=hypot(gx,gy)
        if slope<.32 and rng.random()<.76:continue
        if slope>2.12:continue
        for j in range(rng.randint(2,6)):
            ds=u(-2.6,2.6)/max(slope,.06)
            x=X+ds*gy+u(-.62,.62)
            y=Y-ds*gx+u(-.62,.62)
            if not 32<hypot(x,y)<extent or _corridor(x,y,1.98):continue
            z=float(height(x,y))
            if z>=.167:plant(x,y,z,'shrub',0,u(.29,.79))
    print('Grove: planted',len(trees),'trees,',sum(len(g.objects) for g in groups)-len(trees),'understory plants.',flush=True)
    # Jiaqing 2 and Daoguang 4 poems mention both bamboo and pine. The exact
    # number and positions are a planting study, not documented stem records.
    for X,Y in ((-54,9),(-57,-18),(-41,33),(-8,44),(13,42),(46,-8)):
        for j in range(5):
            x=X+u(-3.6,3.6);y=Y+u(-2.4,2.4)
            if not 32<hypot(x,y)<extent or _corridor(x,y,2.63):continue
            z=float(height(x,y))
            if z<.71 or min(float(height(x+dx,y+dy)) for dx,dy in ((.7,0),(-.7,0),(0,.7),(0,-.7)))<z-.39:continue
            ob=bpy.data.objects.new('早园竹',_bamboo(rng.randrange(3)))
            ob.location=(x,y,z-.089);ob.scale=(u(.77,1.19),)*3
            ob.rotation_euler.z=u(0,tau);groups[0].objects.link(ob)
    return coll
