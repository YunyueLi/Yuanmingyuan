# SPDX-License-Identifier: GPL-3.0-or-later
"""南池西缘。坐标沿用水殿米制，花、叶、果局部构件用毫米构造。"""
from math import pi,tau,sin,cos,sqrt,exp,ceil,floor
from random import Random
import bpy
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
from flora import Mesh,Z,polar,mul,mix

LABEL='32  南池  荷塘'
BLOOM=(3.210,-25.342,.651)
FRUIT=(3.398,-25.341,.601)
LEAF=(3.336,-25.627,.352)
GOLD=(.986,.425,.009)
IVORY=(.887,.763,.536)
def _join(m,a,b):
    for i in range(len(a)):
        m.face(a[i-1],a[i],b[i],b[i-1])

def _finish(c,m,title,key,base,tilt=None):
    m.v=[(x*.001,y*.001,z*.001) for x,y,z in m.v]
    data=m.done(key+'.Jade.'+title)
    for j,mat in enumerate(list(data.materials)):
        k=mat.name.split('  ')[-1]
        if k not in ('Petal','Floret','Culm','Folium'):continue
        name='Flora  南池微距  '+k
        fresh=bpy.data.materials.get(name)
        if not fresh:
            fresh=mat.copy();fresh.name=name
            for node in fresh.node_tree.nodes:
                if node.type=='TEX_NOISE':
                    node.inputs['Scale'].default_value={'Petal':1430,'Floret':1870,'Culm':436,'Folium':741}[k]
                if node.type=='BUMP':
                    node.inputs['Distance'].default_value=.000072 if k!='Culm' else .000119
                if node.type=='BSDF_PRINCIPLED':
                    node.inputs['Roughness'].default_value={'Petal':.394,'Floret':.505,'Culm':.486,'Folium':.512}[k]
                    if k=='Petal':
                        node.inputs['Sheen Weight'].default_value=.132
                        node.inputs['Sheen Roughness'].default_value=.624
                if node.type=='MIX_SHADER' and k=='Petal':node.inputs[0].default_value=.36
        data.materials[j]=fresh
    ob=bpy.data.objects.new(title,data);c.objects.link(ob)
    ob.location=base
    if tilt:ob.rotation_euler=Z.rotation_difference(V(tilt).normalized()).to_euler()
    return ob

def _pedicel(c,base,seed,bend):
    # Minute prickles emerge from the fluted surface of a curved petiole.
    m=Mesh();m.use('Culm');s=Random(seed);u=s.uniform
    r=4.85 if seed==9 else 4.39
    h=base[2]*1000;d=V(bend)
    def axis(t):return d*t**1.23-Z*(h+2070)*t+polar(seed)*sin(4.01*t)*12
    def radius(t):return r*(1.02+.279*t+.407*exp(-t*117))
    def skin(a,t):return axis(t)+polar(a)*radius(t)*(1.+.038*sin(11*a+4*t))
    for j in range(50):
        t=1-j/49
        row=[]
        for i in range(24):
            a=tau*i/24
            tint=mix((.052,.094,.013),(.226,.316,.048),(.74-.31*t+.074*cos(a*5)+.096*sin(11*a)))
            row.append(m.p(skin(a,t),tint))
        if j:_join(m,prev,row)
        prev=row
    m.face(*row)
    for i in range(97):
        a=u(0,tau);t=u(.027,h/(h+2070));o=skin(a,t);d1=polar(a)
        m.tube([o-d1*.23,o+d1*.23,o+d1*u(.53,.97)-Z*.45],[.49,.307,.024],(.113,.142,.014),5)
    _finish(c,m,('青梗  花','青梗  果','青梗  叶','青梗  背叶')[seed-7],'Nelumbo',base)

def _petals(c,axis):
    s=Random(30418);u=s.uniform
    m=Mesh();m.use('Petal')
    # Spiral sequence. The lower sepals cup the base of the outermost petals.
    for j in range(-4,18):
        sepal=j<0
        az=2.39996323*j+u(-.055,.055)+.09
        d,q=polar(az),polar(az+pi/2)
        if sepal:
            length=u(41,56);width=u(10,15);pitch=u(-.34,-.139);sh,sw=16,20
        else:
            length=92.5-j*1.58+u(-2.13,3.11);width=u(19.78,24.7)-.297*j
            pitch=-.114+.067*j+u(-.135,.133);sh,sw=31,40
        curl=u(-7.8,7.81);skew=u(-.51,.46)
        edge=u(.815,1.01)
        phase=u(0,tau)
        for i in range(sh+1):
            t=i/sh
            amp=max(.014,sin(t*pi)**.724)*(.745+.526*t)
            # An open, nearly flat collar keeps filament shafts above the
            # inner petals. The outer two thirds carry most of the turn.
            q0=length*t
            bend=.5*(q0-22.+sqrt((q0-22.)**2+98.)) if not sepal else q0
            rad=4.9+q0-bend*(1-cos(pitch))+3.15*sin(pi*t)
            rise=(-7.69 if sepal else -3.61+j*.181)+bend*(.791+.276*t)*sin(pitch)
            rise+=2.16*t*sin(pi*t)+curl*t**4-.91*(t-.27)**2
            row=[]
            for k in range(sw+1):
                v=k*2/sw-1.
                # Longitudinal, slightly divergent capillary ribs. Roll the
                # margins under at the outside of the bowl.
                warp=v+.026*sin(7*t+az)*(1-v*v)+.022*sin(v*5.13+phase)
                vein=cos(53*warp-1.41*t+.58*sin(t*6+phase))
                micro=cos(101*warp+1.13*t+az)
                furrow=.27*vein+.087*micro
                fold=amp*(.321 if sepal else .129+.871*min(1.,bend/17.))*(10.19*v*v+skew*v*14+furrow+v**6*(1.42*sin(11*t+phase)-.92))
                p=d*(rad-fold*sin(pitch))+q*(v*width*amp+12.1*t*t*skew)+Z*(rise+fold*cos(pitch))
                base=mix((.977,.58,.174),(1.,.914,.874),min(1,t*4.12))
                ink=min(1.,edge*(.237*t+.422*t**2.3+.369*t**7+.234*v**6+.033*vein+.018*micro))
                col=mix(base,(.69,.009,.161),max(0.,ink))
                if sepal:col=mix((.097,.166,.026),col,.812*t**2)
                if k in (0,sw):col=mix(col,(.573,.014,.103) if not sepal else (.113,.125,.031),.237)
                row.append(m.p(p,mul(col,.957+.035*vein+.014*micro)))
            if i:
                for k in range(sw):m.face(prev[k],row[k],row[k+1],prev[k+1])
            prev=row
    _finish(c,m,'十八瓣与四萼','Nelumbo',BLOOM,axis)

def _androecium(c,axis):
    m=Mesh();m.use('Floret');s=Random(71194);u=s.uniform
    m.tube([Z*t for t in (-8.21,-5.8,-2.,.4,2.81)],
           [5.44,8.61,11.894,11.141,6.2],(.662,.413,.056),33)
    # Anthers have two lobes, a connective between them and a pale appendage.
    # The white tip bends back towards the floral axis.
    for i in range(164):
        t=(i+.5)/164.
        ang=i*2.39996+u(-.034,.038)
        d=polar(ang);q=polar(ang+pi/2)
        root=d*(8.+t*2.4)+Z*u(-1.,1.)
        a=d*(16.73+7.813*t)+q*u(-1.,1.)+Z*(u(12.4,16.38)-t*4.43)
        delta=d*(.067+.267*t+u(-.072,.117))+q*u(-.184,.174)+Z
        b=a+delta.normalized()*u(15.78,16.56)
        elbow=root.lerp(a,.54)+d*(1.36+t*1.5)-Z*1.74
        m.tube([root,elbow,a],[.41,.511,.365],(.969,.574,.082),5)
        hue=mix((.904,.243,.007),(1.,.69,.031),s.random())
        mid=a.lerp(b,.48)+d*u(.22,.831)
        m.tube([a,mid,b],[.299,.397,.226],(.902,.447,.033),4)
        for sign in (-1,1):
            side=q*sign
            path=[a+side*.192,a.lerp(mid,.39)+side*.282,mid+side*.294,mid.lerp(b,.81)+side*.301,b+side*.224]
            m.tube(path,[.179,.307,.328,.289,.119],mul(hue,u(.919,1.019)),5)
        end=b+(delta-d*.574).normalized()*u(4.72,5.08)
        m.tube([b-Z*.127,b.lerp(end,.21)+d*.274,b.lerp(end,.68)+d*.24,end],
               [.277,.713,.689,.168],mix(IVORY,(1.,.578,.547),s.random()*.186),7)
        if not i%2:
            # Discrete flecks of pollen adhering to the dehiscing anther.
            for j in range(4):
                p=mid+q*u(-.43,.43)+d*.317+Z*u(-.91,.91)
                m.tube([p-Z*.067,p,p+Z*.061],[.018,.078,.026],(.961,.574,.036),4)
    _finish(c,m,'花丝、双药室与乳白药隔附属物','Nelumbo',BLOOM,axis)

def _receptacle(c,base,axis,young):
    # Holes are geometry. A constrained triangulation links the outer rim to
    # each aperture. Inner walls turn down to the buried rounded base of the fruit.
    m=Mesh();m.use('Floret');s=Random(8310+young);u=s.uniform
    pigment=(.992,.588,.024) if young else (.121,.267,.027)
    r=17.21 if young else 41.82
    h=27.33 if young else 42.26
    def height(x,y):
        return h+.021*x-.034*y+.006*r*sin(x*.321)*sin(y*.279)+.071*r*(1.-(x*x+y*y)/r**2)
    def outer(a,t):
        return polar(a)*r*(t+.013*t*cos(9*a)+.008*t*sin(21*a)+.022*t*cos(a*5-.19))
    n=104
    for j,(t,f) in enumerate(((.11,-.248),(.225,-.115),(.344,.044),(.572,.316),(.81,.624),(.968,.861),(1.,.953),(.996,.991),(.967,1.))):
        row=[]
        for i in range(n):
            a=i*tau/n;xy=outer(a,t)
            z=f*height(xy.x,xy.y)
            tone=mix((.071,.136,.025),pigment,min(1.,.68+f) if young else max(.071,f))
            tone=mul(tone,u(.946,1.052)*(.924+.112*sin(12*a)+.062*cos(23*a)))
            row.append(m.p(xy+Z*z,tone))
        if not j:m.face(*reversed(row))
        else:_join(m,prev,row)
        prev=row
    # Two irregular whorls around a central carpel.
    sites=[]
    for i,count in enumerate((1,6,12)):
        for j in range(count):
            a=tau*j/count+i*.633+u(-.032,.032)
            xy=polar(a)*(r*(.022,.368,.718)[i]*u(.978,1.022))
            sites.append((xy,r*(u(.076,.127) if young else u(.127,.147))))
    rings=[row]
    fruit=Mesh();fruit.use('Floret')
    for idx,(center,w) in enumerate(sites):
        col=mul(pigment,u(.871,1.063))
        x,y=center.x,center.y;seat=center+Z*height(x,y)
        count=19 if young else 26
        for j,(t,dark,delta) in enumerate(((1.,1.,0.),(.889,1.25,.082),(.8,1.041,.039),(.79,.724,-.084),(.801,.43,-.513),(.81,.286,-1.39),(.53,.45,-2.01))):
            loop=[]
            for i in range(count):
                a=tau*i/count
                xy=center+polar(a)*w*t
                z=height(xy.x,xy.y)+delta*w
                loop.append(m.p(xy+Z*z,mul(col,dark*u(.922,1.042))))
            if j:_join(m,last,loop)
            else:rings.append(loop)
            last=loop
        m.face(*last)
        apex=seat+Z*(u(.109,.496)*w)
        if not young and idx in (6,14):apex-=Z*(.611*w)
        size=w*u(.718,.772)
        color=mul((.992,.658,.031) if young else (.186,.308,.056),u(.682,1.17))
        # Longitudinal curvature of the nut. A short style and a dark stigma
        # scar remain at the tip. Exposed material here is pericarp.
        shift=polar(u(0,tau))*.074*w
        points=[apex+Z*(w*t)+shift*(.98+t*.46) for t in (-2.2,-1.91,-1.18,-.69,-.32,-.104,0.)]
        fruit.tube(points,[size*t for t in (.27,.697,1.,.966,.779,.497,.189)],color,16)
        tip=points[-1]
        fruit.tube([tip-Z*.049*w,tip+Z*.048*w,tip+Z*.076*w],[.242*w,.17*w,.128*w],
                   (.476,.263,.026) if young else (.179,.067,.014),13)
        fruit.tube([tip+Z*.073*w,tip+Z*.112*w],[.145*w,.079*w],(.121,.058,.016),9)
    indices=[];edges=[]
    for ring in rings:
        start=len(indices);indices.extend(ring)
        edges.extend((start+i,start+(i+1)%len(ring)) for i in range(len(ring)))
    for i in range(141):
        a=u(0,tau);xy=polar(a)*sqrt(s.random())*r*.848
        if any((xy-point).length<rad*1.11 for point,rad in sites):continue
        indices.append(m.p(xy+Z*height(xy.x,xy.y),mul(pigment,u(.838,1.06))))
    points=[V(m.v[i][:2]) for i in indices]
    verts,_,faces,orig,_,_=delaunay_2d_cdt(points,edges,[],1,.00001)
    if not all(len(ids)==1 for ids in orig):raise ValueError('果托孔沿发生交叠')
    for tri in faces:
        a,b,d=(indices[orig[k][0]] for k in tri)
        center=(V(m.v[a])+V(m.v[b])+V(m.v[d]))/3.
        center.z=0.
        if any((center-point).length<rad*.995 for point,rad in sites):continue
        m.face(a,b,d)
    _finish(c,m,'花托  离生心皮孔' if young else '莲蓬  孔穴内壁','Nelumbo',base,axis)
    _finish(c,fruit,'雌蕊  柱头' if young else '小坚果  果皮和残存花柱','Nelumbo',base,axis)
    if not young:
        dry=Mesh();dry.use('Culm')
        for i in range(43):
            a=i*2.4
            v=polar(a);p=v*u(8.,10.)-Z*3
            end=v*u(11.7,16.4)-Z*u(6.,15.)
            arc=polar(a+pi/2)*u(-2.5,2.9)
            dry.tube([p,p.lerp(end,.34)+arc*.54+Z*1.3,p.lerp(end,.631)+arc,end],[.279,.203,.145,.067],(.122,.046,.019),5)
        _finish(c,dry,'果托  残丝','Nelumbo',base,axis)

def _shield(c):
    # The undulating blade, raised ribs and contact points all use this same
    # surface. Dot and branch roots interpolate the actual mesh triangles.
    m=Mesh();m.use('Folium');s=Random(2336);u=s.uniform
    main=20;n=main*16;k=59
    r=192.
    angles=[tau*(i+u(-.131,.131))/main for i in range(main)]
    offsets=[u(-.039,.044) for _ in range(main)]
    def blade(a,t):
        width=r*(1+.041*sin(5*a+t*.37)+.024*cos(2*a-.39)+.018*sin(13*a-.186*t)*t**2)
        full=a*main-.64*t+.38*sin(a*3+t)
        ribs=sin(pi*t**.83)*(-.0063*cos(full)+.0017*sin(full*2))
        curl=.114*sin(4*a+.343)*t**1.713+.057*cos(9*a-.271)*t**2.29+.019*sin(17*a+1.467*t)*t**5
        lift=.317*t**.893+.046*t**.41-.239*t**5+.113*t*sin(a-.07)
        height=r*(lift+curl+ribs)
        xy=polar(a)*(t*width)
        # The leaf's central boss slopes to a shallow basin.
        return xy+Z*(height+3.97*exp(-(t/.054)**2)-.89*exp(-((t-.071)/.041)**2))
    core=m.p(blade(0,0),(.273,.291,.078))
    for j in range(1,k+1):
        t=j/k;row=[]
        for i in range(n):
            a=tau*i/n
            p=blade(a,t)
            haze=.39+.26*sin(4*a+t*2.4)+.116*cos(a*7-t)+.105*cos(a*13+t*11)
            c0=mix((.053,.134,.053),(.112,.244,.074),haze)
            c0=mix(c0,(.304,.333,.062),exp(-(t/.062)**2)*.83)
            wear=(.259+.213*sin(13*a)+.167*cos(21*a))*t**32
            col=mix(c0,(.377,.202,.031),max(0,wear))
            tone=.961+.045*cos(20*a-.64*t)+.031*cos(a*29+t*18)+u(-.022,.022)
            row.append(m.p(p,mul(col,tone)))
        for i in range(n):
            if j==1:m.face(core,row[i-1],row[i])
            else:
                m.face(prev[i-1],row[i-1],row[i])
                m.face(prev[i-1],row[i],prev[i])
        prev=row
    mm=m.v
    def pt(a,t):
        x=a*n/tau%n;i=int(x);x-=i
        y=min(k-1e-5,max(0,t*k));j=int(y);y-=j
        def get(i,j):return V(mm[0 if j<1 else 1+(j-1)*n+i%n])
        sw,se,nw,ne=get(i,j),get(i+1,j),get(i,j+1),get(i+1,j+1)
        return (sw*(1-x)+ne*y+se*(x-y)) if x>=y else (sw*(1-y)+ne*x+nw*(y-x))
    _finish(c,m,'盾叶  蜡质上表面','Peltate',LEAF)
    v=Mesh();v.use('Folium')
    def vein(path,width,col,num=5):
        # Subdivide at each crossing of a blade edge in the parameter grid,
        # including its diagonal. Short vein segments otherwise disappear
        # inside a curved leaf when seen through a macro lens.
        points=[];radii=[]
        for j,((a0,t0),(a1,t1)) in enumerate(zip(path,path[1:])):
            x,y=n*a0/tau,k*t0
            X,Y=n*a1/tau,k*t1
            stops=[0.]
            for A,B in ((x,X),(y,Y),(x-y,X-Y)):
                if abs(A-B)<1e-7:continue
                for i in range(floor(min(A,B))+1,ceil(max(A,B))):
                    stops.append((i-A)/(B-A))
            if j==len(path)-2:stops.append(1.)
            for f in sorted(stops):
                rad=width[j]*(1.-f)+width[j+1]*f
                p=pt(a0+(a1-a0)*f,t0+(t1-t0)*f)-Z*rad*.687
                if points and (points[-1]-p).length<.014:continue
                radii.append(rad);points.append(p)
        v.tube(points,radii,col,num)
    for i,ang in enumerate(angles):
        fork=u(.409,.617);q=offsets[i];col=mul((.116,.229,.081),u(.811,1.139))
        def primary(t):return ang+q*sin(t*pi)
        count=28
        path=[(primary(t),t) for t in [.018+(fork-.018)*j/count for j in range(count+1)]]
        vein(path,[1.04-.627*j/count for j in range(count+1)],col,7)
        # Forks diverge to either side. Fine secondaries loop outwards.
        for side in (-1,1):
            arc=u(.077,.108)
            def theta(t):
                return primary(t)+side*arc*max(0,(t-fork)/(1.-fork))**.837
            path=[(theta(t),t) for t in [fork+(.96-fork)*j/21 for j in range(22)]]
            vein(path,[.437-.393*j/21 for j in range(22)],mul(col,.857))
            for h in range(9):
                t=.106+h*.087+u(-.016,.016)
                a=theta(t);extend=u(.114,.181)*(1.-.37*t)
                path=[(a+side*extend*sin(j*.251),t+j*.016) for j in range(7)]
                vein(path,[.235-.034*j for j in range(7)],mul(col,.901),4)
    _finish(c,v,'放射脉与叶背分叉','Peltate',LEAF)
    dew=Mesh();dew.use('Dew')
    drops=[]
    def bead(a,t,R):
        p=pt(a,t)
        if any((p-q).length<1.092*(R+r1) for q,r1 in drops):return
        tangent=pt(a,t+.001)-pt(a,t-.001)
        N=tangent.cross(pt(a+.001,t)-pt(a-.001,t)).normalized()
        rings=(-.906,-.762,-.51,-.218,.068,.331,.597,.797,.923,.989,.9999)
        dew.tube([p+N*R*(.855+h)*(1.014-.059*min(1.,R/3.)) for h in rings],
                 [R*sqrt(1-h*h) for h in rings],(.177,.309,.126),20 if R>1 else 9)
        drops.append((p,R))
    bead(3.016,.297,3.371)
    bead(3.18,.321,1.83)
    for i in range(55):bead(u(0,tau),u(.11,.762),.38+2.61*s.random()**4)
    obj=_finish(c,dew,'叶上凝珠','Peltate',LEAF)
    # Approximate transmitted light on the blade at low sample counts. Eye,
    # reflection and transmission rays still see the closed dielectric drop.
    mat=obj.data.materials[0].copy();mat.name='积水  荷珠'
    nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
    path=nodes.new('ShaderNodeLightPath');path.location=(-276,407)
    direct=nodes.new('ShaderNodeBsdfTransparent');direct.location=(41,327)
    direct.inputs[0].default_value=(.839,.836,.819,1.)
    branch=nodes.new('ShaderNodeMixShader');branch.location=(329,127)
    output=nodes.get('Material Output');output.location=(604,127)
    link(path.outputs['Is Shadow Ray'],branch.inputs[0])
    link(nodes.get('Principled BSDF').outputs[0],branch.inputs[1])
    link(direct.outputs[0],branch.inputs[2]);link(branch.outputs[0],output.inputs[0])
    obj.data.materials[0]=mat
    return V(LEAF)+pt(3.016,.297)*.001+Z*.0033

def _camera(c,title,start,target,length,aperture,ev=.37):
    cam=bpy.data.cameras.new(title)
    cam.lens=length;cam.clip_start=.0055;cam.clip_end=2500
    obj=bpy.data.objects.new('巡景  '+title,cam);obj.location=start
    diff=V(target)-V(start)
    obj.rotation_euler=diff.to_track_quat('-Z','Y').to_euler()
    cam.dof.use_dof=True;cam.dof.aperture_blades=9
    cam.dof.focus_distance=diff.length
    cam.dof.aperture_fstop=aperture
    obj['exposure']=ev;obj['朝向目标']=list(target)
    c.objects.link(obj)

def build():
    old=bpy.data.collections.get(LABEL)
    if old:return old
    c=bpy.data.collections.new(LABEL)
    bpy.context.scene.collection.children.link(c)
    for scene in bpy.data.scenes:
        if scene!=bpy.context.scene and scene.objects.get('三园  地形与河床') and scene.objects.get('三园  地形与河床')==bpy.context.scene.objects.get('三园  地形与河床'):
            if not scene.collection.children.get(LABEL):scene.collection.children.link(c)
    axis=(.178,-.093,1.)
    _pedicel(c,BLOOM,7,(-46.,32.,0.))
    _petals(c,axis);_androecium(c,axis)
    _receptacle(c,BLOOM,axis,True)
    _pedicel(c,FRUIT,8,(26.,26.,0.))
    _receptacle(c,FRUIT,(-.198,-.084,1.),False)
    _pedicel(c,LEAF,9,(26.,-48.,0.))
    focus=_shield(c)
    # An adjacent smaller leaf grows from its own stalk. The crown is
    # linked to the macro blade without duplicating the dew.
    base=(3.155,-25.030,.333)
    _pedicel(c,base,10,(13.,-14.,0.))
    for obj in list(c.objects):
        if obj.data.name.startswith(('Peltate.Jade.盾','Peltate.Jade.放')):
            back=bpy.data.objects.new('邻叶  '+obj.name,obj.data);c.objects.link(back)
            back.location=base;back.scale=(.914,.868,.919)
            back.rotation_euler=(.117,.186,-1.931)
    _camera(c,'荷脉',focus+V((.102,.142,.129)),focus,85,11,.47)
    _camera(c,'荷汀并影',(3.507,-26.096,1.278),(3.281,-25.344,.639),82,13)
    _camera(c,'荷心',(3.308,-25.629,.936),(3.216,-25.348,.675),116,12)
    _camera(c,'青房',(3.511,-25.729,.944),(3.401,-25.341,.632),117,16)
    return c
