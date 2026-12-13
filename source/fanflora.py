# SPDX-License-Identifier: GPL-3.0-or-later
"""扇湖草木。接在 fanlake.build() 后执行。米制，水面为零。"""
from math import cos, sin, pi, tau, atan2, hypot, sqrt
from collections import Counter
from random import Random
import bpy
from mathutils import Vector as V
from flora import Mesh, Z, polar, mul, mix

LABEL='37  扇子湖  堤柳与风荷'
BARK=(.079,.053,.031)
GILT=(.953,.543,.014)

def _stem(m,p,u,fine):
    # High-detail flowers and blades each start with 12 rings of 9 vertices.
    # This is the same root-to-cup attachment as flora and web/breeze.js.
    m.use('Culm')
    side=polar(u(0,tau))*u(.034,.118)
    if fine:
        m.tube([p+side*t**1.617-Z*((p.z+2.41)*t) for t in (i/11 for i in range(12))],
               [.0065 if i==0 else .0058 for i in range(12)],(.132,.234,.036),9)
    else:m.tube([p+side-Z*(2.23+p.z),p],[.009,.006],(.101,.186,.031),3)

def _blade(m,p,r,s,detail=0,floating=False):
    """Peltate leaf with a central boss, local radial folding and a free lip."""
    u=s.uniform
    _stem(m,p,u,detail>0)
    m.use('Folium')
    tilt=u(-.34,.29)
    phi=u(0,tau)
    count=s.choice((17,19,20))
    n=(11,34,count*5)[detail]
    steps=(2,5,10)[detail]
    green=mix((.026,.098,.042),(.101,.233,.047),u(.112,.959))
    boss=mix(green,(.295,.318,.061),.45 if detail else .18)
    center=m.p(p,boss)
    skin=[]
    for j in range(1,steps+1):
        t=j/steps;row=[]
        for i in range(n):
            a=i*tau/n
            d=polar(a)
            reach=t*(1+.063*cos(a*4+phi+t*.39)+.036*sin(a*7+phi*t))
            lip=.154*sin(3*a+phi)*t**1.43+.067*cos(6*a-phi)*t**3+.027*sin(a*13+phi)*t**7
            rib=cos(a*count+.44*t)
            lift=.36*t**.89-.214*t**5+tilt*t*sin(a)+lip-.011*rib*sin(t*pi)
            v=p+d*(r*reach)+Z*r*lift*(.069 if floating else 1.)
            tone=.89+.071*cos(7*a-t)+.096*t+.062*rib
            edge=(.16+.113*sin(a*15+phi))*t**21
            col=mix(mul(green,tone),(.264,.178,.022),edge)
            row.append(m.p(v,col))
        for i in range(n):
            if j==1:m.face(center,row[i-1],row[i])
            else:m.face(prev[i-1],row[i-1],row[i],prev[i])
        prev=row;skin.append(row)
    if detail==2:
        # Veins interpolate actual radial mesh edges, avoiding floating lines.
        for i in range(count):
            a=5*i
            path=[V(m.v[row[a]]) for row in skin[:-1]]
            m.tube(path,[.00122-.000128*j for j in range(len(path))],mul(green,1.481),4)
            for side in (-1,1):
                for j in (2,4,6):
                    path=[V(m.v[skin[j+l][(a+l*side)%n]]) for l in range(3)]
                    m.tube(path,[.000531,.000363,.000117],mul(green,1.327),3)

def _flower(m,p,r,s,variant,fine=True):
    """Four different openings: rose, ivory, half-open and a closed bud."""
    _stem(m,p,s.uniform,fine)
    u=s.uniform
    bud=variant==3;pod=variant==4
    m.use('Floret')
    axis=V((u(-.19,.28),u(-.31,.114),1.)).normalized()
    turn=Z.rotation_difference(axis)
    def pt(v):return p+turn@v*r
    def tube(vs,rad,col,n=5):
        m.tube([pt(v) for v in vs],[v*r for v in rad],col,n)
    if not bud:
        w=.371 if pod else .167
        h=.319 if pod else .256
        tube([Z*z for z in (-.05,.015,h*.74,h*.956,h)],[.064,.121,w*.937,w,w*.96],
             (.147,.28,.033) if pod else GILT,22 if fine else 7)
        if fine:
            for j in range(18):
                a=j*2.4
                disk=polar(a)*w*sqrt((j+.36)/18)*.806+Z*h
                k=w*u(.081,.132)
                tube([disk-Z*k*.038,disk+Z*k*.33,disk+Z*k*.591,disk+Z*k*.673],
                     [k*1.12,k*.981,k*.74,k*.223],(.298,.412,.04) if pod else (1.,.718,.091),7)
                tube([disk+Z*k*.66,disk+Z*k*.832],[k*.255,k*.177],(.19,.074,.012),4)
        if pod:return
    if fine and not bud:
        for j in range(62):
            a=j*2.4;d=polar(a)
            base=d*u(.09,.125)
            end=d*u(.19,.284)+Z*u(.208,.319)
            tube([base,d*.17+Z*.089,end],[.006,.009,.007],(.953,.476,.034),3)
            tube([end-Z*.013,end+Z*.014,end+Z*.046],[.005,.013,.004],(.968,.801,.52),4)
    m.use('Petal')
    rose=((.738,.013,.166),(.903,.464,.435),(.814,.063,.186),(.64,.023,.089))[variant]
    sh,sw=(8,7) if fine else (3,2)
    for j in range((8 if bud else 16) if fine else 8):
        a=j*2.39996+u(-.09,.087);d=polar(a);q=polar(a+pi/2)
        pitch=u(-.148,.129)+.061*j+(.491 if variant==2 else 0.)
        length=u(.91,1.057)-j*.014
        width=u(.196,.285)
        skew=u(-.061,.061)
        for i in range(sh+1):
            t=i/sh
            row=[];edge=max(.018,sin(t*pi)**.72)
            for l in range(sw+1):
                v=2*l/sw-1.
                f=edge*(.079*v*v+skew*v+.009*cos(v*19))
                if bud:
                    b=a+v*(.92-.76*t**4)
                    height=t*(.863+.016*j)-.039*v*v*t
                    pos=polar(b)*(.076-.066*t+(.224-.009*j)*edge)+Z*height
                else:
                    bend=max(0.,length*t-.18)
                    radial=.047+length*t-bend*(1-cos(pitch))
                    height=-.048+j*.0034+bend*sin(pitch)+.036*t**3
                    pos=d*(radial-f*sin(pitch))+q*(v*width*edge+skew*t*t)+Z*(height+f*cos(pitch))
                tint=mix((.968,.807,.681),rose,min(1.,.754*t**1.9+.257*v**6+.16*t**8))
                if bud:tint=mix((.127,.246,.024),tint,min(1.,t**1.47*(.763 if j<3 else 1.59)))
                row.append(m.p(pt(pos),mul(tint,.933+.063*cos(18*v+j+t))))
            if i:
                for k in range(sw):m.face(prev[k],row[k],row[k+1],prev[k+1])
            prev=row

def _stand(index):
    # Off-centre linked patches. Lower floating leaves and a few tall petioles
    # interlock, but leave open notches at the ends of each rhizome run.
    m=Mesh();s=Random(734228+index*957);u=s.uniform
    offset=u(0,tau);base=u(.268,.536)
    n=(27,17,31,25,18,28)[index]
    for j in range(n):
        a=offset+j*2.4;d=sqrt(j/n)*u(.863,1.19)
        x=cos(a)*d*2.225;y=sin(a)*d*1.38+.341*sin(a+1.34)
        flag=j%6==3
        h=.024 if flag else u(.132,.471)+base*(1.-.55*d)
        _blade(m,V((x,y,h)),u(.176,.338),s,0,flag)
        if j in ((3,16,21) if index in (0,2) else (4,) if index in (1,4) else ()):
            _flower(m,V((x+.21,y+.146,u(.77,1.04))),u(.085,.116),s,s.choice((0,1,2)),False)
    return m.done('Fan.lotus.%d'%index)

def _reeds(index):
    """Tall, folded, arching riparian leaves. The clump's long axis is X."""
    m=Mesh();s=Random(1495+index*277);u=s.uniform
    tall=index<2
    for j in range(14 if tall else 21):
        x=u(-1.47,1.47);y=u(-.49,.485)
        p=V((x,y,-.18))
        h=u(.897,1.824) if tall else u(.37,.92)
        az=u(0,tau);d=polar(az)
        end=p+Z*(h+.18)+d*u(.14,.419)
        foot=p-d*.061-Z*.684
        col=mix((.069,.116,.021),(.196,.267,.047),s.random())
        m.use('Culm')
        m.tube([foot,p,end],[.014,.014,.0053],mul(col,1.19),4)
        m.use('Sedge')
        for k in range(7):
            a=az+pi*k+u(-.57,.54);d=polar(a);q=d.cross(Z)
            t0=.15+.107*k if tall else .19+k*.037
            base=p.lerp(end,t0);reach=u(.184,.549)
            lift=u(.067,.361) if tall else u(.287,.562)
            bend=u(.21,.51);width=u(.016,.038)
            c=mul(col,u(.671,1.177))
            if not k and s.random()<.39:c=(.196,.132,.049)
            for q0 in range(4):
                t=q0/3;pos=base+d*reach*t**1.33+Z*(lift*t+bend*sin(pi*t))
                w=q*width*(.57+.49*sin(tau*t*.61))
                if q0==3:
                    i=m.p(pos,mul(c,1.092));m.face(i-2,i-1,i)
                else:
                    i=m.p(pos-w,mul(c,.681+.43*t));m.p(pos+w+Z*.012,mul(c,.81+.29*t))
                    if q0:m.face(i-2,i-1,i+1,i)
    return m.done('Fan.reed.%d'%index)

def _tree(index):
    """Upright drier willows, waterside downturned sprays and a few pagoda trees."""
    m=Mesh();s=Random(2867+index*1282);u=s.uniform
    locust=index>3
    lean=polar(u(0,tau))*u(.32,1.08)
    def branch(path,r,n=5):
        m.use('Cortex')
        m.tube(path,[r*(1.-.867*j/(len(path)-1)) for j in range(len(path))],BARK,n,1.13)
    trunk=[lean*t+Z*(-.48+5.61*t)+polar(4*t)*.164 for t in (0,.14,.27,.46,.561,.792,1)]
    branch(trunk,.313,10)
    breadth=(1.27,.86,1.19,1.04,1.24,1.36)[index]
    height=(.92,1.15,1.,1.041,.891,.92)[index]
    for i in range(10):
        a=i*2.4+u(-.32,.34);d=polar(a);q=d.cross(Z)
        root=trunk[3+i//3]
        tip=root+d*(u(1.6,3.65)*breadth)*(1.-.0032*i*i)+Z*(u(1.35,3.134)*height)
        knee=root.lerp(tip,.49)+q*u(-.44,.461)-Z*.37
        branch([root,knee,tip],.111,6)
        for j in range(5):
            b=a+(-1)**j*u(.46,1.529);v=polar(b)
            start=knee.lerp(tip,j*.25)
            end=start+v*u(.734,1.423)+Z*u(-.39,1.265)
            mid=start.lerp(end,.52)+Z*.26
            branch([start,mid,end],.047,4)
            for l in range(6):
                c=b+(-1)**l*u(.015,1.982)
                top=mid.lerp(end,l/5)
                shaft=polar(c)
                f=top+shaft*u(.31,.878)+Z*(u(-.591,.788) if locust else u(-2.14,.396))
                side=shaft.cross(Z)
                flex=top.lerp(f,.48)+shaft*.22+Z*.214
                m.use('Culm')
                g=m.p(top,BARK);m.p(flex-side*.023,BARK);m.p(flex+side*.023,BARK);m.p(f,BARK)
                m.face(g,g+1,g+2);m.face(g+1,g+3,g+2)
                m.use('Salix')
                hue=mix((.023,.062,.024),(.164,.231,.041),u(.09,.932))
                for k in range(11):
                    t=k/11
                    p=top.lerp(flex,2*t) if t<.5 else flex.lerp(f,2*t-1)
                    u0=polar(c+(-1)**k*u(.42,1.43))
                    leaf=u0*u(.217,.403)+Z*(u(-.19,.26) if locust else u(-.392,.014))
                    wing=u0.cross(Z)*u(.074,.154) if locust else u0.cross(Z)*u(.062,.121)
                    cen=p+leaf*.46+Z*.046
                    g=m.p(p,mul(hue,.564));m.p(cen-wing,hue);m.p(p+leaf,mul(hue,1.186));m.p(cen+wing,mul(hue,.817))
                    m.face(g,g+1,g+2,g+3)
    return m.done('Fan.tree.%d'%index)

def _along(line,step,s,closed=False):
    """Arc length, regardless of the spacing of the map control points."""
    cursor=s.uniform(0.,step)
    for (x,y),(a,b) in zip(line,line[1:]+line[:int(closed)]):
        length=hypot(a-x,b-y)
        if length<.001:continue
        dx,dy=(a-x)/length,(b-y)/length
        while cursor<length:
            yield x+dx*cursor,y+dy*cursor,dx,dy
            cursor+=s.uniform(.749,1.194)*step
        cursor-=length

def _detail(kind,index):
    skin=Mesh();s=Random(98471+index*89)
    if kind=='blossom':
        _flower(skin,Z*(.821,.943,.776,.834,.762)[index],(.106,.103,.093,.11,.108)[index],s,index)
        return skin.done('Nelumbo.fan.%d'%index)
    floating=index in (0,4)
    height=.026 if floating else (.581,.352,.648,.71,.487)[index%5]
    _blade(skin,Z*height,s.uniform(.209,.296),s,2 if index>=7 else 1,floating)
    return skin.done('Peltate.fan.%d'%index)

def build():
    import fanlake as site
    import banks,shorelife
    c=bpy.data.collections.get(LABEL)
    if c:return c
    g=bpy.data.objects.get('三园  地形与河床')
    if g is None:raise RuntimeError('先建立扇面湖岸线、浅水和御道。')
    geo=g.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def ground(x,y):
        hit,p,_,_=geo.ray_cast((x,y,40.),(0.,0.,-1.),distance=65.)
        return float(p.z) if hit else -99.
    c=bpy.data.collections.new(LABEL)
    bpy.context.scene.collection.children.link(c)
    meshes={};counts=Counter();s=Random(186037);u=s.uniform
    def add(kind,index,x,y,z,scale,angle,stretch=1.):
        k=kind,index
        if k not in meshes:
            if kind=='clump':m=_stand(index)
            elif kind in ('pad','blossom'):m=_detail(kind,index)
            elif kind=='tree':m=_tree(index)
            elif kind=='willow':m=shorelife._willow(index)
            elif kind=='marsh':m=_reeds(index)
            else:m=banks._patch(kind,index)
            meshes[k]=m
        name={'clump':'风荷','pad':'盾叶','blossom':'莲','tree':'岸木','willow':'斜柳','marsh':'菰芦'}.get(kind,banks.TYPES.get(kind,'苔草'))
        o=bpy.data.objects.new('扇湖  '+name,meshes[k])
        o.location=(x,y,z);o.rotation_euler.z=angle;o.scale=(scale,scale,scale*stretch)
        c.objects.link(o);counts[kind]+=1
    def protected(x,y):
        return (152<x<175 and -913<y<-891) or (198<x<219 and -882<y<-856)
    # The western lake remains open. Scattered wild rice and reeds occur
    # between bare mud and the stands of bank trees around both lakes.
    def shores():
        for bank in (site.WEST,site.EAST):
            for x,y,dx,dy in _along(bank,2.015,s,True):
                if protected(x,y) or (199<x<217 and y>-881):continue
                if x>532 and -1043<y<-1023:continue
                near=(403<x<466 and -989<y<-894) or (150<x<244 and y>-933)
                view=(428<x<454 and -952<y<-922)
                theta=atan2(dy,dx)
                # Both water polygons run clockwise. The left normal points
                # uphill. Conform to the triangulated soil, including small bays.
                left,right=-2.5,2.5
                if ground(x-left*dy,y+left*dx)>0 or ground(x-right*dy,y+right*dx)<0:continue
                for _ in range(7):
                    t=(left+right)*.5
                    if ground(x-t*dy,y+t*dx)>0:right=t
                    else:left=t
                x-=dy*right;y+=dx*right
                def strip(kind,index,off,scale,rotation,free=.81):
                    X=x-dy*off;Y=y+dx*off
                    if protected(X,Y) or site.road(X,Y)<free:return
                    z=ground(X,Y)
                    if z<-.53:return
                    if kind in ('marsh','reed'):z=max(z,-.16)
                    add(kind,index,X,Y,z-.055,scale,rotation,u(.786,1.167))
                wave=sin(x*.142+y*.065)+.63*cos(y*.177-x*.124)+.36*cos(x*.465+y*.252)
                if not view and wave>-.18 and s.random()<.856:
                    strip('marsh',s.randrange(4),u(-.667,.265),u(.857,1.194),theta+u(-.369,.295))
                    if near and wave>.52:strip('reed',s.randrange(3),u(-.439,.674),u(.86,1.18),u(0,tau))
                if (near or wave>.45) and s.random()<.708:
                    strip('sedge',s.randrange(3),u(.04,.655),u(.463,.787) if view else u(.71,1.19),u(0,tau))
                if near or (wave<.3 and s.random()<.371):
                    strip('gravel',s.randrange(3),u(.01,.33),u(.52,.974),u(0,tau))
                if view and s.random()<.66:strip('grass',s.randrange(3),u(.85,1.62),u(.43,.869),u(0,tau))
                if not view and wave<-.569 and s.random()<.471:
                    strip('scrub',s.randrange(3),u(2.25,5.06),u(.731,1.31),u(0,tau),2.5)
    def trees():
        planted=[]
        # Keep the sight-line from the imperial route to the eastern bank,
        # the inscription and the narrow west inlet clear.
        def tree(x,y,scale,angle,hero=False,locust=False):
            if protected(x,y) or 199<x<217 and -886<y<-861:return
            if 414<x<446 and -961<y<-930:return
            if 371<x<456 and -984<y<-868 and site.distance(x,y,[(422,-956.765),(405,-885)])<3.72:return
            if site.road(x,y)<2.35 or site.shore(x,y)<1.104:return
            if any((x-X)**2+(y-Y)**2<(2.38*(a+scale))**2 for X,Y,a in planted):return
            z=ground(x,y)
            if z<.186:return
            planted.append((x,y,scale))
            if hero:add('willow',s.randrange(3),x,y,z-.114,scale,angle,u(.88,1.186))
            else:add('tree',s.randrange(4,6) if locust else s.randrange(4),x,y,z-.124,scale,angle,u(.861,1.218))
        for x,y,dx,dy in _along(site.DIKE,15.6,s):
            if y>-821:break
            for sign in (-1,1):
                if s.random()<.123:continue
                off=sign*u(6.2,8.28)
                X=x-dy*off;Y=y+dx*off+u(-2.,2.)
                tree(X,Y,u(.91,1.31),atan2(dx*sign,-dy*sign)+u(-.65,.68),-1001<y<-891)
        for bank in (site.EAST,site.WEST):
            for x,y,dx,dy in _along(bank,18.81,s,True):
                off=u(2.23,5.87)
                if s.random()<.237:continue
                X=x-dy*off;Y=y+dx*off
                tree(X,Y,u(.843,1.38),atan2(-dx,dy)+u(-.61,.61),-922<y<-890 and x<198,s.random()<.294)
        # Cluster the ends of the south road in separate belts, preserving the
        # stone pavement and keeping the last stretch visible between trunks.
        for x,y,dx,dy in _along(site.SOUTH,14.81,s):
            end=x<41 or x>710
            if not end and s.random()<.691:continue
            for j in range(3 if end else 1):
                side=(j%2)*2-1 if end else s.choice((-1,1))
                off=side*(u(5.36,8.263) if j<2 else u(10.71,16.02))
                X=x-dy*off;Y=y+dx*off
                tree(X,Y,u(.819,1.437),u(0,tau),False,s.random()<.394)
                if end:
                    for k in range(2):
                        a=u(-3.24,3.04);xx=X+dx*a;yy=Y+dy*a
                        z=ground(xx,yy)
                        if z>.17 and site.road(xx,yy)>2.2:
                            add('scrub',s.randrange(3),xx,yy,z-.163,u(.957,1.614),u(0,tau))
    def waterplants():
        # A few groups of fine leaves and isolated blossoms on the soft shore
        # of the eastern lake. Stems, seed-heads and leaves have separate origins.
        used=[]
        def individual(x,y,variant=None,detail=False,scale=1.):
            if not -1.67<ground(x,y)<-.064:return
            spacing=.277 if variant is not None else .376
            if any((x-X)**2+(y-Y)**2<spacing**2 for X,Y in used):return
            used.append((x,y))
            if variant is None:
                v=s.randrange(7,10) if detail else s.randrange(7)
                add('pad',v,x,y,0,u(.873,1.124)*scale,u(0,tau),u(.864,1.085))
            else:add('blossom',variant,x,y,0,scale,u(0,tau),u(.963,1.088))
        for x,y,k in [(441.28,-943.32,0),(441.724,-943.108,3),(440.924,-942.974,4),
                      (442.409,-942.447,1),(443.469,-942.62,2),(444.51,-934.478,2)]:
            individual(x,y,k)
        for i,(ax,ay,rx,ry) in enumerate([(441.279,-943.27,2.14,1.381),(444.11,-941.22,2.93,1.398),
                (441.58,-936.17,2.03,2.223),(444.61,-934.7,2.628,2.166),(439.09,-932.86,2.28,1.618),
                (437.11,-929.8,2.23,2.168),(447.54,-948.51,2.16,1.89)]):
            for _ in range(121):
                a=u(0,tau);d=sqrt(s.random())*(1.+.143*sin(3*a))
                x=ax+rx*cos(a)*d;y=ay+ry*sin(a)*d
                if (x-440.874)**2+(y+944.336)**2<.78**2:continue
                bloom=s.random()<.079
                individual(x,y,s.choice((0,0,1,2,2,3,3,4)) if bloom else None,
                           i==0 and d<.684,1. if not bloom else u(.821,1.067))
        mats=[]
        for x,y,dx,dy in _along(site.EAST,3.52,s,True):
            signal=sin(.112*x+.136*y)+.7*cos(.315*x-.112*y)+.24*sin(y*.57)
            if signal<-.447:continue
            for j in range(1+(signal>.31)+(signal>.986)):
                d=u(3.03,5.44)+j*u(3.467,5.972)
                X=x+dy*d;Y=y-dx*d
                if site.distance(X,Y,site.EAST,True)>-2.26:continue
                if X>529 and -1042<Y<-1021:continue
                if any((X-p)**2+(Y-q)**2<2.921**2 for p,q in used):continue
                if any((X-p)**2+(Y-q)**2<2.776**2 for p,q in mats):continue
                if not -1.69<ground(X,Y)<-.115:continue
                mats.append((X,Y))
                add('clump',s.randrange(6),X,Y,0,u(.952,1.246),atan2(dy,dx)+u(-.56,.56),u(.783,1.095))
    waterplants();shores();trees()
    print('扇湖草木',dict(counts),len(meshes),'linked sources',flush=True)
    return c
