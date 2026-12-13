# SPDX-License-Identifier: GPL-3.0-or-later
"""万方安和  西岸林下。植物与湖石的分布是有意留出水口和行舟空间的推演。"""
from math import sin,cos,pi,tau,atan2
from random import Random
from collections import Counter
import bpy
from mathutils import Vector as V, Quaternion, noise
from flora import Mesh, Z, polar, mul, mix, groves
import banks

LABEL='31  万方安和  西岸林下'

def _shelf(k):
    """Bedded, split blocks. X runs along shore. Positive Y runs uphill."""
    name='Bank.rock.schist.%d'%k
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    m=Mesh();m.use('Cortex');s=Random(38285+k*63);u=s.uniform
    phase=u(-.4,.4);offset=V((k*32.,13.12,1.8))
    tone=mul(s.choice([(.227,.216,.172),(.184,.185,.168),(.187,.165,.136)]),u(.83,1.04))
    lean=u(-.21,.23)
    def stone(p,width,depth,h,t):
        n=14
        outlines=[u(.78,1.14) for _ in range(n)]
        phi=phase+u(-.17,.17);slip=u(-.14,.14)
        # Joint planes are displaced separately from the stratification.
        pitch=u(-.21,.21)
        rows=[(-1,.76),(-.4,.97),(-.06,1.),(.06,.75),(.128,.687),(.216,1.),(.67,.951),(.826,.983),(.938,.84),(1.,.44)]
        for j,(level,r) in enumerate(rows):
            idx=len(m.v)
            for i in range(n):
                a=tau*i/n+phi
                def edge(w):return (1 if w>0 else -1)*abs(w)**.498
                x=edge(cos(a))*outlines[i]*r
                y=edge(sin(a))*outlines[i]*r
                v=V((x,y,level))
                relief=noise.fractal(v*1.77+offset,.81,2.26,3)
                scale=1.+.232*relief+.113*sin(4*a+level*.19)-.162*(1+cos(a*3+phi))**1.65*.47
                loc=V(((x*scale+lean*level)*width,(y*scale+slip*level)*depth,
                       (level+.151*relief)*h+x*pitch*width+y*.284*depth))+p
                c=mul(tone,t*(.29,.43,.68,.387,.24,.64,.917,1,1.13,1.1)[j]*u(.867,1.14))
                moss=noise.noise(loc*2.63+offset)*.94+level*.54
                c=mix(c,(.052,.074,.022),max(0,min(.898,moss-.174)))
                m.p(loc,c)
            if j==0:m.face(*reversed(range(idx,idx+n)))
            else:
                for i in range(n):
                    a=idx+i;b=idx+(i+1)%n
                    m.face(a-n,b-n,b,a)
        m.face(*range(idx,idx+n))
    stone(V((0,0,0)),u(.593,1.007),u(.503,.676),u(.51,1.02),1)
    for i in (-1,1):
        stone(V((i*u(.51,.78),u(-.38,.026),u(-.19,.01))),u(.24,.485),u(.276,.49),u(.291,.51),u(.79,1.12))
    if k in (1,3,5):
        # Climber follows the visible surface of the ledge even at a fracture.
        from mathutils.bvhtree import BVHTree
        rock=BVHTree.FromPolygons(m.v,m.f)
        front=V((0.,-1.,0.))
        high=max(v[2] for v in m.v)
        for side in ((-1,1) if k==3 else ((1,) if k==1 else (-1,))):
            x0=side*u(.04,.35)
            rot=u(0,tau)
            path=[]
            drift=u(-.022,.037)
            for j in range(s.randint(9,17)):
                x=x0+side*(j*drift+.077*sin(j*.416+rot))
                z=high*(.866-j*.053)
                hit=rock.ray_cast((x,-3.,z),(0.,1.,0.),6.)[0]
                if hit is not None:path.append(hit+front*.016)
            if len(path)<3:continue
            path[0]-=front*.055
            m.use('Culm')
            m.tube(path,[.006*(1-.62*i/len(path)) for i in range(len(path))],(.071,.093,.021),4)
            m.use('Salix')
            for j,p in enumerate(path[1:]):
                rad=u(.047,.109)
                axis=V(((-1)**j*u(.38,.91),-.51,-.71))*rad
                wing=axis.cross(front).normalized()*(rad*.526)
                tint=mul((.058,.125,.023),u(.49,1.21))
                v=m.p(p,mul(tint,.41))
                for t,w in ((.24,-.49),(.29,-1.),(.61,-.74),(.56,-.29),(1.,0.),(.58,.32),(.69,.75),(.29,1.),(.21,.57)):
                    m.p(p+axis*t+wing*w+front*(rad*.42*sin(t*pi)),mul(tint,.72+.53*t))
                m.face(v,v+1,v+2,v+3,v+4,v+5)
                m.face(v,v+5,v+6,v+7,v+8,v+9)
    me=m.done(name)
    mat=bpy.data.materials.get('湖石  水痕与苔')
    if not mat:
        mat=banks._patch('gravel',0).materials[0].copy()
        mat.name='湖石  水痕与苔'
        for node in mat.node_tree.nodes:
            if node.type=='VECT_MATH':node.inputs[1].default_value=(.86,.91,2.56)
            if node.type=='BUMP':node.inputs['Distance'].default_value=.0058
    me.materials[0]=mat
    return me

def _tuft(k):
    """Arching coarse grass, ochre dead leaves, sedge culms and seed spikes."""
    name='Bank.scrub.undergrowth.%d'%k
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    m=Mesh();s=Random(37218+k*387);u=s.uniform
    hue=s.choice([(.137,.202,.038),(.153,.185,.039),(.092,.152,.031),(.165,.192,.038)])
    for j in range(12):
        d=polar(j*2.4)
        root=d*u(.052,1.17)-Z*.106
        crown=(1.12-.487*root.length)*u(.475,.886)
        m.use('Sedge')
        for i in range(7):
            a=i*2.4+j;d=polar(a);q=d.cross(Z)
            h=crown*u(.48,1.13);width=u(.014,.047)
            reach=h*u(.247,1.13)
            old=s.random()<.078
            if old:h*=.53
            tint=mul((.349,.209,.071) if old else hue,u(.69,1.13))
            bow=u(.042,.343);curl=u(-.38,.38)
            for r in range(4):
                t=r/3
                pt=root+d*(reach*t**1.5)+Z*(h*t+bow*sin(pi*t))+q*(curl*t*t*reach)
                col=mul(tint,.34+.91*t)
                if r==3:
                    b=m.p(pt,col);m.face(b-2,b-1,b)
                else:
                    w=width*(.45+.64*sin(pi*t))
                    b=m.p(pt-q*w,col);m.p(pt+q*w+Z*(w*.64),mul(col,.784))
                    if r:m.face(b-2,b-1,b+1,b)
        if j%4==0:
            p=root+d*.131+Z*(crown+.23)
            m.use('Culm')
            m.tube([root,p,p+Z*.116+d*.036,p+Z*.186+d*.057],[.008,.013,.018,.001],(.33,.266,.086),4)
    return m.done(name)

def _willow(k):
    """Canted, forked stems and pendent staves. +X reaches over the water."""
    name='Shore.Salix.%d'%k
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    m=Mesh();s=Random(2715+k*321);u=s.uniform
    bark=(.086,.055,.027);m.use('Cortex')
    axis=[V((0,0,-.73)),V((0,0,.27)),V((.162,-.18,1.25)),V((.614,-.216,2.04))]
    m.tube(axis,[.431,.315,.288,.257],bark,13,1.13)
    for i in range(6):
        d=polar(i*2.4)
        m.tube([axis[1]+Z*.43,d*.43,d*.79-Z*.52],[.139,.094,.029],bark,7,.73)
    for i in range(6):
        a=i*2.4+u(-.24,.24)
        root=axis[2+i%2];d=polar(a)
        tip=root+d*u(1.34,2.35)+Z*u(2.16,4.73)
        crotch=root.lerp(tip,.51)+d*.248+polar(a+pi/2)*.31
        m.use('Cortex')
        m.tube([root,root.lerp(crotch,.537)+d*.22,crotch,tip],[.148,.107,.073,.036],bark,7,.63)
        for j in range(7):
            b=a+u(-1.672,1.672);v=polar(b)
            start=crotch.lerp(tip,j/6)
            end=start+v*u(.53,1.81)+Z*u(-.51,.98)
            m.use('Cortex')
            bend=start.lerp(end,.524)+Z*.423
            m.tube([start,bend,end],[.041,.024,.008],bark,5)
            for l in range(7):
                t=l/6
                top=(start.lerp(bend,2*t) if t<.5 else bend.lerp(end,2*t-1))
                branch=polar(b+(-1)**l*u(.71,1.84))
                length=min(u(.89,3.53),top.z-.82)
                reach=u(.23,.81)
                def at(t):
                    return top+branch*(reach*(1-(1-t)**4))+Z*(.316*sin(3.83*t)-length*t**1.5)+v*(.123*sin(5*t))
                m.use('Culm')
                m.tube([at(j/5) for j in range(6)],[.013,.01,.008,.007,.005,.0025],(.16,.168,.043),3)
                m.use('Salix')
                hue=mix((.045,.107,.026),(.215,.29,.044),u(.012,.89))
                for q in range(13):
                    t=(q+u(.03,.972))/13
                    p=at(t)
                    leaf=polar(b+q*2.3996)*u(.089,.26)+Z*u(-.264,.109)
                    wing=leaf.normalized().cross(Z)*u(.032,.063)
                    c=mul(hue,.72+.41*t)
                    mid=p+leaf*.432+Z*.054
                    g=m.p(p,mul(c,.512));m.p(mid-wing,c);m.p(p+leaf,mul(c,1.13));m.p(mid+wing,mul(c,.828))
                    m.face(g,g+1,g+2,g+3)
    return m.done(name)

def build():
    root=bpy.context.scene.collection
    prev=bpy.data.collections.get(LABEL)
    if prev:return prev
    ground=bpy.data.objects.get('三园  地形与河床')
    if not ground:raise RuntimeError('先建立三园地形。')
    graph=bpy.context.evaluated_depsgraph_get()
    ground=ground.evaluated_get(graph)
    def H(x,y):
        hit,p,_,_=ground.ray_cast((x,y,60.),(0.,0.,-1.),distance=100.,depsgraph=graph)
        return p.z if hit else -99.
    coll=bpy.data.collections.new(LABEL);root.children.link(coll)
    # Existing film scenes share the garden, and may already have been copied.
    for scene in bpy.data.scenes:
        if scene!=bpy.context.scene and scene.objects.get('三园  地形与河床')==bpy.data.objects.get('三园  地形与河床'):
            if not scene.collection.children.get(LABEL):scene.collection.children.link(coll)
    totals=Counter();s=Random(181708);u=s.uniform
    soles={}
    def check_roots(o):
        me=o.data
        if me not in soles:
            if me.name.startswith('Bank.scrub.undergrowth'):
                # One centre per fan, including seed culms on alternate tufts.
                base=[49*j+16*((j+3)//4) for j in range(12)]
                soles[me]=[(me.vertices[i].co+me.vertices[i+1].co)*.5 for i in base]
            elif me.name.startswith('Bank.gravel.'):
                soles[me]=[me.vertices[i].co.copy() for i in range(0,len(me.vertices),45)]
            elif me.name.startswith('Bank.rock.schist'):
                soles[me]=[min((me.vertices[i+j].co.copy() for j in range(14)),key=lambda p:p.z) for i in (0,140,280)]
            else:soles[me]=[]
        if not soles[me]:return
        transform=o.matrix_basis
        def gap(p):
            x,y,z=transform@p
            return z-max(-.12,H(x,y))+.014
        extra=max(map(gap,soles[me]))
        if extra>0:o.location.z-=extra
    def place(label,me,x,y,z,a,r,ratio=1.,drape=False):
        o=bpy.data.objects.new(label,me)
        o.location=(x,y,z)
        o.scale=(r,r,r*ratio)
        if drape:
            n=V((H(x-.35,y)-H(x+.35,y),H(x,y-.35)-H(x,y+.35),.70)).normalized()
            o.rotation_euler=(Z.rotation_difference(n)@Quaternion(Z,a)).to_euler()
        else:o.rotation_euler.z=a
        check_roots(o)
        coll.objects.link(o)
        totals[label]+=1
        return o
    def western(x,y):
        return (-76<x<-40 and -156<y<23) or (-49<x<19 and -167<y<-137)
    def eastern(x,y):
        return 19<x<min(23.,26.65+.022*y-1.7) and -134<y<-42
    def cover(o):
        if not o.hide_render:o['31_旧岸']=True
        o.hide_viewport=o.hide_render=True
        totals['换下旧岸']+=1
    # Keep old meshes in their own editable collection. Only change visibility
    # where new stone runs fully replace them. Re-seat retained rooted plants.
    trees=[]
    for key in ('07  汀岸与叠石','Flora','Grove'):
        old=bpy.data.collections.get(key)
        if not old:continue
        for o in list(old.all_objects):
            if o.type!='MESH' or o.parent:continue
            x,y,z=o.location
            if not (western(x,y) or eastern(x,y)):continue
            name=o.data.name
            if name.startswith('水际叠石 '):
                cover(o)
            elif name.startswith(('Sedge.','Grove.')):
                h=H(x,y)
                if name.startswith('Sedge.'):
                    if h<-.16 or h>.69:cover(o)
                    else:o.location.z=h-.083
                elif h<.147:cover(o)
                else:
                    o.location.z=h-.112
                    if '.shrub.' not in name:trees.append((x,y,o))
    def add_tree(x,y,kind,size,a):
        z=H(x,y)
        if z<.374 or not western(x,y):return
        near=[o for a,b,o in trees if not o.hide_render and (a-x)**2+(b-y)**2<2.86**2]
        if any(o.name.startswith('岸林') for o in near):return
        for old in near:
            if old.data.name.startswith('Grove.'):cover(old)
        if kind=='willow':me=_willow(s.randrange(3))
        else:
            j=s.randrange(2) if kind!='maple' else 0
            name='Shore.%s.%s'%(kind,j)
            me=bpy.data.meshes.get(name)
            if not me:
                me=groves._tree(kind,j,2 if kind=='maple' else 1).copy();me.name=name
        o=place('岸林  '+kind,me,x,y,z-.066,a,size,u(.84,1.17))
        trees.append((x,y,o))
    for x,y in ((-50.,-21.),(-53.7,-44.),(-63.,-56.),(-56.3,-73.),(-54.5,-116.),(-45,-147),(-12,-152)):
        add_tree(x,y,'willow',u(.95,1.24),u(-.57,.57)+(pi/2 if y<-140 else 0))
    # Find the actual mesh contour by walking from water towards dry soil.
    def edge(x,y,dx,dy,length):
        lo=0;hi=1.
        if H(x,y)>0:return None
        while hi<length and H(x+dx*hi,y+dy*hi)<0:
            lo=hi;hi+=1
        if hi>=length:return None
        for _ in range(6):
            t=(lo+hi)*.5
            if H(x+dx*t,y+dy*t)>0:hi=t
            else:lo=t
        return x+dx*hi,y+dy*hi
    stations=[]
    for i in range(208):
        y=21.-i*.783
        if not -65<y<-59:stations.append((edge(-40.,y,-1.,0.,30.),False))
    for i in range(81):stations.append((edge(-46.+i*.783,-134.,0,-1.,27.),False))
    for i in range(98):stations.append((edge(18.,-44.-i*.896,1.,0.,6.),True))
    for i in range(15):
        for dy in (1.,-1.):stations.append((edge(-56-i*.95,-62.,0.,dy,14.),False))
    for j,(pt,east) in enumerate(stations):
        if not pt:continue
        x,y=pt
        dx=H(x+.413,y)-H(x-.413,y);dy=H(x,y+.413)-H(x,y-.413)
        a=atan2(dy,dx);d=polar(a);q=polar(a-pi/2)
        b=sin(x*.262+y*.214)+.58*cos(y*.478-x*.562)
        wet=sin(x*.191-y*.387)+.57*cos(x*.914+y*.213)
        def shift(off,side=.0):
            xx=x+d.x*off+q.x*side;yy=y+d.y*off+q.y*side
            ok=eastern(xx,yy) if east else western(xx,yy)
            # The west inlet contracts to a four-metre navigable thread.
            # Leave its bends open to the oars, including stone overhangs.
            if xx<-56. and abs(yy+62.+max(0.,-xx-64.)*.134)<3.72:ok=False
            return xx,yy,H(xx,yy) if ok else -99.
        def plant(kind,off,r,drape=False):
            xx,yy,z=shift(off,u(-.39,.39))
            if z<(-.185 if kind in ('reed','sedge') else -.046):return
            m=_tuft(s.randrange(4)) if kind=='林草' else banks._patch(kind,s.randrange(3))
            place('汀下  '+kind,m,xx,yy,z-.057*r,u(0,tau),r,u(.786,1.253),drape)
        crag=(not east and abs(y-.37)<4 and x<-43 and x>-53)
        if crag or (b>-.44 and s.random()<.814):
            r=u(.62,1.25)*(1.62 if crag else .83 if east else 1.)
            xx,yy,z=shift(u(-.114,.718),u(-.35,.35))
            if z>-.242:
                place('湖石  青苔',_shelf(s.randrange(7)),xx,yy,z-.043*r,a-pi/2+u(-.54,.54),r,u(.641,1.29))
            if crag or s.random()<.302:
                xx,yy,z=shift(u(.968,2.32),u(-.351,.351))
                if z>.17:place('湖石  侧峰',_shelf(s.randrange(7)),xx,yy,z-.185*r,a-pi/2+u(-.51,.43),r*.84,u(.86,1.81))
        if b<.46 and s.random()<.632:plant('gravel',u(.073,.46),u(.65,1.15),True)
        if wet>.563 and s.random()<.766:plant('reed',u(-.411,.31),u(.55,1.01))
        if wet>-.51 and s.random()<.784:plant('sedge',u(-.29,.63),u(.64,1.33),True)
        if wet>.11 and b<-.15 and s.random()<.655:plant('flower',u(.27,.591),u(.64,1.))
        if s.random()<.677:plant('林草',u(.664,1.498),u(.715,1.31),True)
        if east:continue
        if b>-.26 and s.random()<.568:plant('fern',u(.838,1.841),u(.831,1.43),True)
        if s.random()<.716:plant('林草',u(1.66,3.794),u(1.,1.646),True)
        if wet>.04 and s.random()<.546:plant('scrub',u(1.614,4.315),u(.774,1.542))
        if s.random()<.258:plant('scrub',u(3.961,8.142),u(1.146,1.868))
        if j%4==1 and s.random()<.887:
            xx,yy,z=shift(u(4.12,11.47),u(-1.67,1.67))
            if z>.657:add_tree(xx,yy,s.choice(('pine','pine','maple','locust')),u(.628,1.323),u(0,tau))
    # Small clearings between separate clumps give views into the grove. Keep
    # the north room's opening on the rockery and the west inlet unobstructed.
    for ax,ay in [(-54.,-12.),(-54.5,-29.),(-59.,-37.),(-58.,-49.),(-63.,-53.),
                  (-62.,-90.),(-60.,-102.),(-54.,-126.),(-47.,-146.),(-26.,-151.)]:
        for i in range(8):
            xx,yy=ax+u(-2.2,2.2),ay+u(-3.,3.)
            h=H(xx,yy)
            if h<.65:continue
            tall=i<2
            me=banks._patch('scrub',s.randrange(3)) if tall else _tuft(s.randrange(4))
            place('坡草  林缘',me,xx,yy,h-.128,u(0,tau),u(.91,1.49),u(.68,1.16),not tall)
    print('31 |',dict(totals),flush=True)
    return coll
