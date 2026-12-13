# SPDX-License-Identifier: GPL-3.0-or-later
"""近景换栽。由场地及林木生成后调用，原始林簇和修剪树留作隐藏的简模。"""
from collections import Counter
from math import cos,sin,hypot,pi,tau,sqrt
from random import Random
import bpy
from mathutils import Vector
from atlas import terrain
from flora import Mesh,Z,polar,mul,mix,groves
import woodland

LABEL='22  近景  宫门、鉴碧、长春园与福海'
CUT={'层伞塔树':'pagoda','三叠修剪':'round','柱柏':'spire','黄杨篱':'hedge'}

def topiary(label):
    """Rounded clippings taper at the margins. Each bough carries forked sprays."""
    name='修剪  '+label
    cached=bpy.data.meshes.get(name)
    if cached:return cached
    kind=CUT[label]
    s=Random(3549+list(CUT).index(label));u=s.uniform
    pagoda=kind=='pagoda';hedge=kind=='hedge'
    if pagoda:
        levels=[(1.129+j*1.011,1.341*(1-.091*j),.393 if j<8 else .646) for j in range(9)]
    elif kind=='spire':
        levels=[(1.711,.996,.873),(2.739,.819,.746),(3.549,.536,.657)]
    elif kind=='round':
        levels=[(.898,.791,.367),(1.493,.858,.384),(2.304,.691,.742)]
    else:levels=[(.436,.533,.398)]
    m=Mesh()
    wood=(.119,.064,.034)
    m.use('Cortex')
    height=levels[-1][0]+levels[-1][2]*.6
    w=.116 if pagoda else .041 if hedge else .076
    def axis(z):
        return Z*z+polar(1.68*z)*(.215*w*sin(z*1.23))
    n=max(5,int(height*3))
    m.tube([axis(i*height/n-.14) for i in range(n+1)],
           [w*(1.+.65*max(0.,1-i/2)-.815*i/n) for i in range(n+1)],wood,11,.63)
    for k,(h,r,b) in enumerate(levels):
        az=u(0,tau);pos=axis(h)
        # Radial scaffold visible through the underside of each cut crown.
        m.use('Cortex')
        arms=int(r*9+4)
        for j in range(arms):
            a=az+j*tau/arms+u(-.09,.09);d=polar(a)
            base=axis(h-b*.82+u(-.056,.056))
            bend=pos+d*(r*.33)-Z*(b*.73)
            end=pos+d*(r*.826)-Z*(b*u(.17,.51))
            q=w*(.219+.23*r)
            m.tube([base,bend,end],[q,q*.69,q*.148],wood,5)
            for sign in (-1,1):
                m.tube([bend,bend.lerp(end,.62)+polar(a+sign*1.45)*r*.186+Z*b*.15],
                       [q*.41,q*.093],wood,4)
        m.use('Salix')
        low,high=((.035,.073,.019),(.135,.224,.038)) if hedge else ((.014,.043,.027),(.069,.145,.045))
        # Coarse woody inner growth lies below the individual terminal fans.
        def leafbase(a,z):
            wing=sqrt(max(.0,1.-z*z))
            dr=wing**.88*(1.-.162*z)*r*(1.+.037*sin(5*a+az)+.026*sin(9*a-4*z)+.029*cos(13*a+z))
            return polar(a)*dr+Z*b*(z+.083*wing*sin(7*a+az)+.053*wing*cos(4*a+z))
        n=26 if pagoda else 15
        bottom=m.p(pos-Z*b*.74,mul(low,.49))
        for j in range(1,7):
            t=-cos(j*pi/7)
            start=len(m.v)
            for i in range(n):
                a=az+(i+.236*j)*tau/n
                m.p(pos+leafbase(a,t)*u(.728,.879),mul(mix(low,high,.21+.14*t),u(.46,.891)))
            for i in range(n):
                a=start+i;d=start+(i+1)%n
                if j==1:m.face(bottom,d,a)
                else:m.face(a-n,d-n,d,a)
        tip=m.p(pos+Z*b*.78,mix(low,high,.427))
        for i in range(n):m.face(tip,start+i,start+(i+1)%n)
        count=int((296 if pagoda else 109 if not hedge else 246)*(r*r+1.414*r*b)+54)
        size=.139 if pagoda else .178 if not hedge else .117
        for j in range(count):
            a=j*2.399963+az+u(-.063,.063)
            z=(j+u(.09,.91))/count*2-1.
            d=polar(a);cross=polar(a+pi/2)
            head=pos+leafbase(a,z)*u(.915,1.052)
            normal=(d*sqrt(1-z*z)+Z*(z*r/b)).normalized()
            lift=(normal*.68+Z*.44+d*.18+cross*u(-.42,.42)).normalized()
            length=size*u(.77,1.37)
            base=head-lift*(length*.87)
            tint=mul(mix(low,high,.467+.296*z+.121*sin(4*a+az+3*z)),u(.712,1.276))
            # Staggered, folded terminal shoots around a central rachis.
            for side in (0,-1,1):
                start=base if side==0 else base+lift*length*u(.09,.32)
                point=head+length*(cross*(side*u(.31,.63))+lift*(u(-.21,.039) if side else .11)+Z*u(-.12,.13))
                middle=start.lerp(point,.536)+Z*u(-.021,.019)
                width=(cross+Z*u(-.771,.771))*(length*u(.101,.187) if pagoda else length*u(.169,.276))
                i=m.p(start,mul(tint,.55));m.p(middle+width,tint)
                m.p(point,mul(tint,u(1.13,1.49)));m.p(middle-width,mul(tint,.90))
                m.face(i,i+1,i+2,i+3)
                if pagoda and not side:
                    for sign,idx in ((1,i+1),(-1,i+3)):
                        for f in (.36,.72):
                            j0=m.p(start.lerp(point,f-.151),mul(tint,.84))
                            m.p(middle.lerp(point,f*.739)+width*sign*u(1.53,2.19)+Z*u(-.012,.014),mul(tint,u(1.21,1.64)))
                            m.face(j0,j0+1,idx)
    return m.done(name)

def roses():
    """Small recurrent-flowering roses in the open part of the two kerbed beds."""
    name='修剪  月季'
    cached=bpy.data.meshes.get(name)
    if cached:return cached
    s=Random(1669);u=s.uniform;m=Mesh()
    green=(.047,.111,.028)
    for i in range(18):
        az=i*2.4+u(-.17,.17);r=u(.14,.453);h=u(.716,1.068)-r*.514
        d=polar(az);tip=d*r+Z*h
        stem=[tip*(j/5)+d*(.073*sin(pi*j/5))-Z*.078*(1-j/5) for j in range(6)]
        m.use('Culm');m.tube(stem,[.007,.0058,.0043,.0037,.0027,.0018],green,5)
        m.use('Salix')
        for j in range(7):
            e=polar(az+j*2.417);a=stem[j//2+1].lerp(stem[j//2+2],.49*(j%2))
            end=a+e*u(.116,.185)+Z*u(.014,.089)
            v=e.cross(Z)
            tint=mul(green,u(.51,1.38))
            m.tube([a,end],[.00162,.00071],green,3)
            for k in range(5):
                base=a.lerp(end,.221+.161*k)
                side=0 if k==4 else (-1)**k
                head=base+(end-a)*.443+v*(side*.068)-Z*.013
                wing=(head-base).cross(Z).normalized()*.026
                mid=base.lerp(head,.59)+Z*.011
                a0=m.p(base,mul(tint,.73));m.p(mid+wing,tint);m.p(head,mul(tint,1.28));m.p(mid-wing,tint)
                m.face(a0,a0+1,a0+2,a0+3)
        if i%4==3:continue
        m.use('Petal')
        angle=Z.rotation_difference((Z+polar(az)*u(.19,1.14)).normalized())
        color=s.choice([(.58,.041,.047),(.81,.109,.124),(.637,.11,.128)])
        scale=u(.67,1.15)
        for j in range(16):
            a=az+j*2.39996;t=j/16;fan=polar(a);across=polar(a+pi*.5)
            rad=.066*(1.-t*.84);h=.038+t*.016
            i0=len(m.v)
            for v in (0,.55,1.):
                for q in (-1.,0.,1.):
                    offset=fan*rad*(v*(1-.19*q*q)+.1)+across*rad*q*(.148+.62*v)+Z*(h*v**.5+.007*q*q*v)
                    m.p(tip+angle@offset*scale,mul(color,(.51+.63*v)*(1-.38*t)*u(.91,1.17)))
            for k in (0,1,3,4):
                a0=i0+k;m.face(a0,a0+3,a0+4,a0+1)
    return m.done(name)

def whitepine(index):
    """The crown is shared in form with the other grove. Recolour only wood."""
    name='Grove.bungeana.1.'+str(index)
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    me=groves._tree('pine',index,1).copy();me.name=name
    col=me.color_attributes.get('Pigment')
    for v,p in zip(me.vertices,col.data):
        if p.color[0]<p.color[1]*1.19:continue
        x,y,z=v.co
        pat=sin(13.6*x+6.1*z+1.9*sin(17.1*y))+sin(5.1*z-8.7*y+4.5*x)
        f=.69+.274*min(1.,max(-1.,pat))
        p.color=(*mul((.546,.482,.391),f),1.)
    return me

def zone(x,y):
    if 1564<x<1849 and 439<y<613:return '洋楼外缘'
    if 178<x<377 and -581<y<-427:return '宫门两翼'
    if hypot((x-1456)*.967,y+776)<99.4:return '鉴碧对岸'
    return None

# Two shoreline bands. Each control follows the water's edge, in world metres.
# At the lake scale the ordinary grove LOD cuts away before reaching these
# banks. Keep groups of shoots broad enough to survive subpixel sampling.
BANKS=(
    ('海岳西北岸',19.,((1415,185),(1415,209),(1408,248),(1418,320),
                      (1455,358),(1504,390),(1562,384),(1596,355))),
    ('方壶外岸',16.8,((1151,540),(1146,608),(1156,637),(1217,681),
                     (1277,660),(1318,614),(1320,561),(1329,536),(1342,511))))

def bank_zone(x,y):
    if not (1090<x<1630 and 150<y<710):return None
    for label,r,points in BANKS:
        for (xa,ya),(xb,yb) in zip(points,points[1:]):
            dx=xb-xa;dy=yb-ya
            t=min(1.,max(0.,((x-xa)*dx+(y-ya)*dy)/(dx*dx+dy*dy)))
            if hypot(x-xa-t*dx,y-ya-t*dy)<r:return label
    return None

def bank_mesh(species,variant):
    kind='pine' if species in ('柏','松') else 'locust'
    if kind=='locust':variant=int(species=='柳')
    name=f'Woodland.bank.{kind}.{variant}'
    cached=bpy.data.meshes.get(name)
    if cached:return cached
    me=groves._tree(kind,variant,2).copy()
    me.name=name
    leaves=next(i for i,m in enumerate(me.materials) if m.name.startswith('Flora  Salix'))
    # Every LOD 2 blade has its own four vertices, rooted in the first corner.
    # Expand the lateral pair about its own rachis without stretching the trunk.
    willow=species=='柳'
    for face in me.polygons:
        if face.material_index!=leaves or len(face.vertices)!=4:continue
        a,b,d,e=[me.vertices[i] for i in face.vertices]
        mid=(b.co+e.co)*.5
        wing=(b.co-e.co)*(.997 if kind=='pine' else .881)
        axis=(d.co-a.co)*(1.64 if willow else 1.40)
        if willow:axis.z-=.453
        center=a.co+axis*.55+(mid-a.co-(d.co-a.co)*.55)
        b.co=center+wing;e.co=center-wing;d.co=a.co+axis
    me.update()
    return me

def build(seed=186022):
    sc=bpy.context.scene
    if sc.collection.children.get(LABEL):return sc.collection.children[LABEL]
    targets=list(sc.objects)
    bpy.context.view_layer.update()
    relief=sc.objects.get('三园  地形与河床')
    if relief:
        graph=bpy.context.evaluated_depsgraph_get()
        geo=relief.evaluated_get(graph)
        def H(x,y):
            ok,p,_,_=geo.ray_cast((x,y,48.),(0,0,-1),distance=64.,depsgraph=graph)
            return p.z if ok else -1.
    else:H=terrain.height
    c=bpy.data.collections.new(LABEL);sc.collection.children.link(c)
    s=Random(seed);u=s.uniform
    counts=Counter();hidden=[];patterns={};banks=[]
    def add(name,me):
        o=bpy.data.objects.new(name,me);c.objects.link(o);counts[name]+=1
        return o
    def swap(name,old,me):
        o=add(name,me);o.matrix_world=old.matrix_world.copy()
        hidden.append(old)
    def sapling(name,kind,x,y,z,grade,r,h,v):
        ob=add(name,groves._tree(kind,v,grade))
        ob.location=(x,y,z-.04)
        ob.rotation_euler=(u(-.042,.042),u(-.061,.061),u(0,tau))
        ob.scale=(r*u(.884,1.134),r*u(.831,1.097),h)
    import membership
    owner=membership.index()
    for ob in targets:
        if ob.type!='MESH' or ob.hide_render or ob not in owner:continue
        dataset=owner[ob][:2]
        if dataset=='17' and ob.data.name.startswith('西洋园  '):
            kind=ob.data.name.split('  ',1)[1]
            if kind in CUT:swap('花畦  '+kind,ob,topiary(kind))
            if kind=='层伞塔树':
                x,y,z=ob.location;side=1 if x>1771 else -1
                for j in (-1,0,1):
                    flower=add('花畦  月季',roses())
                    flower.location=(x-side*(2.388+.081*j*j),y+.926*j,z+.097)
                    flower.rotation_euler.z=side*1.282+j*2.842
                    flower.scale=(.944,.989,.965-j*.079)
        elif dataset=='21' and ob.data.name.startswith('海岳  湖石间白皮松'):
            swap('海岳  白皮松',ob,whitepine(int(ob.data.name[-1])%2))
        elif dataset=='14' and ob.data.name.startswith('Woodland.'):
            label=zone(*ob.location.xy)
            if not label:
                strip=bank_zone(*ob.location.xy)
                if strip:banks.append((ob,strip))
                continue
            if ob.data.name not in patterns:
                patterns[ob.data.name]=woodland._pattern(*map(int,ob.data.name.split('.')[1:3]))
            hidden.append(ob)
            for dx,dy,species,scale,_ in patterns[ob.data.name]:
                counts['source']+=1
                x,y,_=ob.matrix_world@Vector((dx,dy,0))
                z=H(x,y)
                if z<.139:continue
                near=(label=='宫门两翼' and abs(x-279)<63) or (label=='鉴碧对岸' and hypot(x-1456,y+772)<58) or (label=='洋楼外缘' and 467<y<565)
                kind='pine' if species in ('松','柏') else 'locust'
                h={'柏':1.105,'松':1.267,'槐':1.117,'桃':.79,'柳':.993}[species]
                w={'柏':.715,'松':.986,'槐':.98,'桃':.728,'柳':.988}[species]
                sapling(label,kind,x,y,z,1 if near else 2,scale*ob.scale.x*w,scale*ob.scale.z*h,s.randrange(2))
                counts['canopy']+=1
                if s.random()>(.46 if near else .214):continue
                az=u(0,tau)
                for k in range(s.randint(2,4)):
                    a=az+.716*k;r=u(.961,2.357)
                    X=x+cos(a)*r;Y=y+sin(a)*r
                    if (abs(X-279)<48 and -568<Y<-421) or (abs(X-279)<62 and -527<Y<-514):continue
                    if (1603<X<1806 and 475<Y<572) or hypot(X-1456,Y+772)<23:continue
                    level=H(X,Y)
                    if level<.177:continue
                    sapling('树下  灌丛','shrub',X,Y,level,1,u(.557,1.146),u(.411,1.057),s.randrange(2))
    # Independent sequence keeps all previously planted regions unchanged.
    s=Random(seed+991);u=s.uniform
    for ob,label in banks:
        pattern=woodland._pattern(*map(int,ob.data.name.split('.')[1:3]))
        site=[]
        for dx,dy,species,scale,_ in pattern:
            x,y,_=ob.matrix_world@Vector((dx,dy,0))
            site.append((x,y,H(x,y),species,scale))
        if any(pt[2]<.139 for pt in site):continue
        hidden.append(ob)
        for x,y,z,species,scale in site:
            o=add(label,bank_mesh(species,s.randrange(2)))
            o.location=(x,y,z-.053)
            o.rotation_euler=(u(-.059,.059),u(-.070,.070),u(0,tau))
            w=scale*ob.scale.x*{'柏':.791,'松':1.139,'槐':1.167,'桃':.829,'柳':1.112}[species]
            h=scale*ob.scale.z*{'柏':1.159,'松':1.362,'槐':1.239,'桃':.817,'柳':1.107}[species]
            o.scale=(w*u(.93,1.15),w*u(.91,1.10),h)
            counts['source']+=1;counts['canopy']+=1
    for ob in hidden:
        ob.hide_render=True;ob.hide_viewport=True;ob['foreground']=True
    c['stems']=counts['canopy'];c['replaced_stems']=counts['source']
    c['source_objects']=len(hidden);c['seed']=seed
    print('FOREGROUND',len(c.objects),'objects,',len(hidden),'sources,',dict(counts),flush=True)
    return c
