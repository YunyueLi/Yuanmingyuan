# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable, meter-scale summer flora. All local origins are at soil / water level."""
import bpy
from math import sin, cos, pi, tau, sqrt, exp
from mathutils import Vector as V
from random import Random
from array import array

Z = V((0,0,1))
def polar(a): return V((cos(a),sin(a),0))
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def mul(c,t): return tuple(x*t for x in c)

def _link(name,data,where,parent=None):
    root=bpy.context.scene.collection
    coll=root.children.get('Flora')
    if not coll:
        coll=bpy.data.collections.new('Flora')
        root.children.link(coll)
    obj=bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    if parent: obj.parent=parent
    if data is None: obj.empty_display_size=.1
    obj.location=where
    return obj

def _skin(kind):
    name='Flora  '+kind
    old=bpy.data.materials.get(name)
    if old: return old
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nodes=mat.node_tree.nodes
    ln=mat.node_tree.links.new
    if kind=='Dew':
        bs=nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(.985,.998,.989,1.)
        bs.inputs['Transmission Weight'].default_value=1.
        bs.inputs['Roughness'].default_value=.018
        bs.inputs['IOR'].default_value=1.333
        return mat
    def add(type,x,y):
        n=nodes.new('ShaderNode'+type);n.location=(x,y);return n
    rough,trans,scale,dist,default={
        'Petal':(.42,.41,620,.00013,(.85,.39,.52)),
        'Folium':(.45,.19,58,.00047,(.036,.15,.048)),
        'Salix':(.51,.23,85,.00023,(.093,.19,.032)),
        'Floret':(.53,.12,403,.00014,(.79,.42,.026)),
        'Cortex':(.81,0,14,.021,(.09,.059,.033)),
        'Culm':(.47,.08,130,.00034,(.12,.21,.035)),
        'Sedge':(.52,.22,105,.00033,(.1,.17,.025))
    }[kind]
    mat.diffuse_color=(*default,1.)
    bs=nodes.get('Principled BSDF'); out=nodes.get('Material Output')
    out.location=(830,200);bs.location=(315,200)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['IOR'].default_value=1.39
    tex=add('TexCoord',-950,-40)
    vertex=add('VertexColor',-540,235);vertex.layer_name='Pigment'
    noise=add('TexNoise',-480,-40)
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=5
    if kind=='Cortex':
        vec=add('VectorMath',-732,-35);vec.operation='MULTIPLY'
        vec.inputs[1].default_value=(3.5,3.5,.4)
        ln(tex.outputs['Object'],vec.inputs[0]);ln(vec.outputs[0],noise.inputs[0])
        noise.inputs['Distortion'].default_value=.42
    else: ln(tex.outputs['Object'],noise.inputs[0])
    tint=add('MixRGB',28,245);tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=.93 if kind=='Cortex' else .42
    ramp=add('ValToRGB',-226,-183)
    a,b=ramp.color_ramp.elements
    a.position=.24;b.position=.73
    a.color=(.14,.13,.12,1) if kind=='Cortex' else (.49,.5,.46,1)
    b.color=(1.45,1.34,1.31,1)
    ln(noise.outputs[0],ramp.inputs[0]);ln(ramp.outputs[0],tint.inputs[2])
    ln(vertex.outputs[0],tint.inputs[1]);ln(tint.outputs[0],bs.inputs['Base Color'])
    bump=add('Bump',45,-95)
    bump.inputs['Strength'].default_value=.76 if kind=='Cortex' else .26
    bump.inputs['Distance'].default_value=dist
    ln(ramp.outputs[0],bump.inputs['Height']);ln(bump.outputs[0],bs.inputs['Normal'])
    if trans:
        tr=add('BsdfTranslucent',312,415)
        branch=add('MixShader',600,300)
        branch.inputs[0].default_value=trans
        ln(tint.outputs[0],tr.inputs[0]);ln(bs.outputs[0],branch.inputs[1]);ln(tr.outputs[0],branch.inputs[2]);ln(branch.outputs[0],out.inputs[0])
    return mat

class Mesh:
    def __init__(self):
        self.v=[];self.c=array('f');self.f=[];self.kinds=[];self.which=array('i')
    def p(self,p,c):
        i=len(self.v)
        self.v.append(tuple(p));self.c.extend((*c,1.))
        return i
    def use(self,name):
        if name not in self.kinds:self.kinds.append(name)
        self.current=self.kinds.index(name)
    def face(self,*v):
        self.f.append(v);self.which.append(self.current)
    def tube(self,path,rads,col,n=6,flute=0):
        right=None
        for j,(pt,r) in enumerate(zip(path,rads)):
            dz=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
            if right is None:right=dz.orthogonal().normalized()
            other=dz.cross(right).normalized();right=other.cross(dz)
            start=len(self.v)
            for i in range(n):
                t=tau*i/n
                f=flute*(.068*cos(t*7+j*.13)+.026*sin(11*t-j*.23))
                self.p(pt+(right*cos(t)+other*sin(t))*r*(1+f),mul(col,1+2*f))
                if j:
                    a=start+i;b=start+(i+1)%n
                    self.face(a-n,b-n,b,a)
            if j==0:self.face(*range(start+n-1,start-1,-1))
        self.face(*range(start,start+n))
    def done(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f,shade_flat=False)
        for k in self.kinds:mesh.materials.append(_skin(k))
        mesh.polygons.foreach_set('material_index',self.which)
        c=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        c.data.foreach_set('color',self.c)
        mesh.color_attributes.active_color=c
        mesh.update()
        return mesh

def _stalk(m,top,s,r=.0052):
    m.use('Culm')
    edge=polar(s.uniform(0,tau))*s.uniform(.025,.108)
    pts=[top+edge*(1-j/11)**1.45-Z*(top.z+.34)*(1-j/11) for j in range(12)]
    m.tube(pts,[r*(1.19-.025*j) for j in range(12)],(.14,.245,.038),9)

def _flower(seed,kind,h,r,close):
    name=f'Nelumbo.{kind}.{seed}.{h:.4f}.{r:.4f}.{close}'
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    m=Mesh();s=Random(seed);u=s.uniform
    origin=Z*h
    _stalk(m,origin,s)
    pod=kind=='pod';bud=kind=='bud'
    rot=Z.rotation_difference(V((u(-.14,.14)+(0.09 if close else 0),u(-.14,.14)-(.19 if close and not pod else 0),1)).normalized())
    def pt(x):return origin+rot@x*r
    def shaft(coords,rs,col,n=8):
        m.tube([pt(q) for q in coords],[v*r for v in rs],col,n)
    m.use('Floret')
    R=.336 if pod else .139
    H=.204 if pod else .163
    gold=(.95,.493,.014) if not pod else (.232,.401,.045)
    if close and pod:
        # The top of the receptacle has true concave sockets. The nutlets
        # rise separately inside them, retaining a narrow annulus of shadow.
        sites=[]
        for i in range(23):
            c=polar(i*2.39996+u(-.033,.033))*R*.823*sqrt((i+.27)/23)
            sites.append((c.x,c.y,R*u(.106,.145)))
        n=180
        start_head=len(m.v)
        def rung(rho,z0,top=False):
            start=len(m.v)
            for a in range(n):
                theta=tau*a/n
                wave=.03*sin(5*theta+1.14)+.017*sin(11*theta)+.009*sin(19*theta+.13)
                x,y=rho*R*cos(theta)*(1+rho*wave),rho*R*sin(theta)*(1+rho*wave)
                z1=z0+rho**2*.011*sin(3*theta+.419)
                tone=.84+.07*sin(7*theta+rho)*rho+.041*cos(23*theta+rho)*rho
                if top:
                    d=sqrt(min(((x-X)**2+(y-Y)**2)/(W*W) for X,Y,W in sites))
                    z1+=R*(.031*exp(-((d-1.018)/.241)**2)-.139*exp(-(d/.91)**6))
                    tone*=.28+.76*min(1,d**2)
                p=m.p(pt(V((x,y,z1))),mul(gold,tone))
                if start>start_head:
                    q=start+(a+1)%n
                    m.face(p-n,q-n,q,p)
        for rho,z0 in [(.098,-.063),(.28,-.026),(.52,.018),(.74,H*.38),(.901,H*.671),(.98,H*.905),(1,H),(.97,H+.018)]:
            rung(rho,z0)
        m.face(*range(start_head+n-1,start_head-1,-1))
        for j in range(77):rung(.962*(1-j/76.42),H+.022,True)
        m.face(*range(len(m.v)-n,len(m.v)))
        for X,Y,w in sites:
            center=V((X,Y,H+.022))
            pale=u(.18,.47)
            color=mix((.174,.274,.032),(.49,.67,.12),pale)
            shaft([center+Z*t*w for t in [-1.6,-.56,-.19,.09,.24,.31]],[w*t for t in [.48,.78,.746,.609,.395,.11]],color,22)
            shaft([center+Z*.29*w,center+Z*.391*w,center+Z*.422*w],[w*.19,w*.132,w*.04],(.178,.067,.005),9)
        for i in range(86):
            a=u(0,tau);base=polar(a)*u(.061,.085)
            tip=polar(a)*u(.103,.147)-Z*u(.011,.087)
            shaft([base,base.lerp(tip,.5)+Z*.016,tip],[.0038,.0029,.0014],(.32,.143,.021),4)
    else:
        shaft([Z*z for z in [-.047,.003,.43*H,.85*H,H,H+.009]], [.035,R*.46,R*.74,R,R*.992,R*.91],gold,44 if close else 20)
        for i in range(23 if close or pod else 11):
            center=polar(i*2.39996)*R*.81*sqrt(i/23)+Z*(H+.008)
            w=R*u(.073,.10)
            shaft([center+Z*t*w for t in [-.08,.14,.33,.47]], [w*1.1,w,w*.7,w*.43],(.38,.49,.05) if pod else (.99,.69,.035),10 if close else 5)
            shaft([center+Z*.45*w,center+Z*.62*w],[w*.39,w*.21],(.17,.074,.012),7 if close else 4)
    if not (pod or bud):
        for i in range(152 if close else 40):
            a=i*2.39996;q=polar(a);f=u(0,1)
            path=[q*.086-Z*.023,q*(.123+.023*f)+Z*.04,q*(.16+.098*f)+Z*(.146-f*.058+u(-.02,.014))]
            shaft(path,[.0026,.0039,.0031],(.94,.58,.033),5 if close else 3)
            tip=path[-1]
            tip2=tip+Z*u(.028,.049)+q*u(.003,.028)+polar(a+1.57)*u(-.011,.011)
            shaft([tip,tip.lerp(tip2,.5),tip2],[.006,.009,.0044],(.96,u(.29,.57),.008),6 if close else 4)
            if close:shaft([tip2,tip2+Z*.011],[.0046,.0031],(1,.861,.491),5)
    if not pod:
        m.use('Culm')
        shaft([Z*v for v in [-.089,-.071,-.047,-.019,.001]],[.038,.051,.084,.079,.056],(.183,.248,.027),20 if close else 10)
        m.use('Petal')
        N,W=(37,54) if close else (10,8)
        offset=u(0,tau)
        for j in range(14 if not bud else 8):
            ang=j*2.39996+offset+u(-.095,.095)
            radial=polar(ang);across=polar(ang+pi/2)
            length=u(.91,1.045)-j*.0205
            width=u(.228,.305)*(1-j*.012)
            slope=.022+j*.086+u(-.082,.071)
            twist=u(-.25,.22)
            tint=u(.78,1.02)
            if bud:
                length=.76-u(.04,.16) if j<3 else .754+u(-.019,.023)
                width=.139
            for i in range(N+1):
                t=i/N;shp=max(.008,sin(pi*t)**.767)*(.68+.62*t)
                if bud:
                    zz=t*length-.019
                    # Outer sepals and the inner corolla close on a common axis.
                    u0=t*length/.785
                    rr=.043+(.181-.0054*j)*sin(pi*u0)**.72-.038*u0
                else:
                    rr=.046+(length-.194)*t*cos(slope)+.197*(1-exp(-9*t))
                    zz=-.051+.0028*j+length*(.67*t+.33*t*t)*sin(slope)+.034*sin(pi*t)+.028*t**4
                for k in range(W+1):
                    v=2*k/W-1
                    fold=shp*(.088*v*v+twist*v*.105+.0041*cos(v*15+j+t*.57)+.00137*cos(49*v+j+t*.811))
                    if bud:
                        ang1=ang+(.93 if j>2 else .72)*v*(1-.84*t**8)+.13*t
                        p=polar(ang1)*(rr+.008*v*shp+.039*(1-u0)*max(0,1-j*.4))+Z*(zz-.049*v*v*t)
                    else:p=radial*(rr-fold*sin(slope))+across*(width*shp*v+twist*t*.119)+Z*(zz+fold*cos(slope))
                    pink=min(1,t**1.35*.724+t**9*.372+v**6*.28)
                    c=mix((.91,.723,.325),(.952,.804,.833),min(1,4*t))
                    c=mix(c,(.604,.017,.197),pink)
                    if bud:c=mix((.129,.196,.036),c,min(1,t**1.18*(.79 if j<3 else 1.61)))
                    c=mul(c,tint*(.96+.036*cos(53*v+.3*sin(t*7+j))+.021*cos(22*v-j)))
                    idx=m.p(pt(p),c)
                    if i and k:m.face(idx-W-2,idx-1,idx,idx-W-1)
    return m.done(name)

def lotus(x,y,z=0,seed=1,kind='bloom',height=.69,radius=.112):
    """Single high-detail blossom, bud or seed pod. Center at water + height."""
    return _link('莲  '+kind,_flower(seed,kind,height,radius,True),(x,y,z))

def _leaf(seed,floating=False,detail=False,dew=False):
    name=f'Peltate.{seed}.{floating}.{detail}.{dew}'
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    s=Random(seed);u=s.uniform;m=Mesh()
    h=.012 if floating else u(.17,.515)
    r=u(.173,.285)
    center=Z*h;_stalk(m,center,s)
    count=s.randint(17,23)
    n=count*(12 if detail else 4);k=44 if detail else 11
    pigment=mix((.019,.107,.052),(.093,.241,.046),u(.07,.93))
    fade=u(.55,.94)
    phi=u(.17,pi)
    tilt=u(-.245,.245)
    def p(a,t):
        cells=cos(a*count+.68*sin(a*4+t))
        rho=r*t*(1+.053*sin(a*3+phi)+.03*cos(7*a-t)+.019*sin(11*a+phi)*t**2)
        waves=.127*sin(3*a+phi)*t**1.8+.062*cos(8*a+phi+t)*t**3+.037*sin(a*17+phi)*t**8
        height=(.32*t**.72+.05*t-.22*t**6 + tilt*t*cos(a)+waves)
        if floating:height=height*.145
        return center+polar(a)*rho+Z*r*(height-.011*(1-cells)*sin(t*pi))
    m.use('Folium')
    c=m.p(center,mix(pigment,(.31,.36,.1),.47))
    for j in range(1,k+1):
        t=j/k;start=len(m.v)
        for i in range(n):
            a=i*tau/n
            tone=1+.08*cos(a*count+t+phi)+.043*cos(a*7-t)+.13*t
            wear=.26+.13*cos(15*a+phi)+.09*cos(7*a+phi)
            color=mix(mul(pigment,tone),(.207,.183,.029),(.16+fade*wear)*t**21)
            idx=m.p(p(a,t),color)
            nxt=start+(i+1)%n
            if j==1:m.face(c,idx,nxt)
            else:m.face(idx-n,idx,nxt,nxt-n)
    if detail:
        for i in range(count):
            a=i*tau/count
            path=[p(a,j/k)+Z*.00019 for j in range(1,k-2)]
            m.tube(path,[.00085*(1.02-j/k) for j in range(len(path))],mul(pigment,1.82),5)
            for j in range(3,11):
                t0=(j+u(-.31,.31))/12
                for sign in (-1,1):
                    arc=sign*pi/count*u(.67,1.03)
                    path=[p(a+arc*sin(l*pi*.055),t0+l*.009)+Z*.000085 for l in range(8)]
                    m.tube(path,[.00035*(1-l*.105) for l in range(8)],mul(pigment,1.39),3)
    if dew:
        m.use('Dew')
        # Hydrophobic surface. Each drop has a contact plane on a leaf facet.
        drops=[]
        for j in range(74):
            angle=u(0,tau);u1=u(.101,.811)
            base=p(angle,u1)
            radius=.00054+.0037*s.random()**5
            if any((base-v).length<(radius+r0)*1.08 for v,r0 in drops):continue
            drops.append((base,radius))
            du=p(angle,u1+.003)-p(angle,u1-.003)
            dv=p(angle+.004,u1)-p(angle-.004,u1)
            normal=du.cross(dv).normalized()
            cr=[-.88,-.68,-.38,-.03,.32,.63,.84,.95,.998]
            m.tube([base+normal*radius*(.77+t) for t in cr],[sqrt(1-t*t)*radius for t in cr],(.89,.94,.98),14)
    return m.done(name)

def leaf(x,y,z=0,seed=1,floating=False,dew=False):
    return _link('荷叶  脉',_leaf(seed,floating,True,dew),(x,y,z))

def pond(x,y,rx,ry,z=0,seed=1,density=1,flowers=True):
    root=_link('荷塘',None,(x,y,z))
    s=Random(seed);u=s.uniform
    # Jittered exclusion disk. Links share leaf topology and shaders.
    N=int(rx*ry*pi*4*density+.5)
    grid={}; spacing=.312/sqrt(max(.05,density))
    for attempt in range(N*9):
        a=u(0,tau);d=sqrt(s.random())
        X=rx*d*cos(a);Y=ry*d*sin(a)
        if d>.7+.19*cos(3*a+seed)+.14*sin(5*a) and s.random()<.72:continue
        i=int(X//spacing);j=int(Y//spacing)
        if any((X-A)**2+(Y-B)**2 < spacing**2 for g in range(i-1,i+2) for f in range(j-1,j+2) for A,B in grid.get((g,f),())):continue
        grid.setdefault((i,j),[]).append((X,Y))
        m=_leaf(s.randrange(23),s.random()<.26)
        obj=_link('荷叶',m,(X,Y,0),root)
        obj.rotation_euler.z=a*2+u(-1,1);obj.scale=(u(.83,1.24),)*3
        if flowers and s.random()<.156:
            kind=s.choice(['bloom']*6+['bud']*3+['pod']*2)
            q=s.randrange(7)
            fl=_flower(q,kind,.59+.058*q,.095+.002*q,False)
            f=_link('莲  '+kind,fl,(X+.117*cos(a),Y+.117*sin(a),0),root)
            f.rotation_euler.z=u(0,tau)
        N-=1
        if N<=0:break
    return root

def _copses(variant,weeping):
    """Linked sprig geometry. Each shoot arcs continuously into its leaves."""
    name=f'Salix.tuft.{weeping}.{variant}'
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    m=Mesh();s=Random(variant*211+9136);u=s.uniform
    for j in range(15 if weeping else 21):
        a=u(-1.84,1.84)
        side=polar(a);tangent=polar(a+pi/2)
        scale=u(.52,1.05)
        length=(u(.84,2.64) if weeping else u(.51,1.23))*scale
        reach=u(.27,.97)*scale
        lift=u(.13,.54) if weeping else u(.03,.68)
        if weeping:
            def shoot(t):
                return side*reach*(1-exp(-3.8*t))+Z*(lift*sin(t*pi)**.72-length*t**1.3)+tangent*(.032*sin(9*t+a)*t)
        else:
            def shoot(t):
                return side*reach*t+Z*(lift*t+.118*sin(pi*t)-length*.41*t*t)+tangent*(.047*sin(6*t+a)*t)
        N=12
        path=[shoot(k/N) for k in range(N+1)]
        m.use('Culm')
        m.tube(path,[.0054*(1.11-k/N)**.83 for k in range(N+1)],(.128,.113,.036),4)
        m.use('Salix')
        shade=mix((.032,.085,.018),(.151,.28,.038),u(.08,.93))
        L=int((path[-1]-path[0]).length*28)+17
        for i in range(L):
            t=(i+u(.06,.91))/L
            t=.086+t*.914
            k=min(int(t*N),N-1)
            base=path[k].lerp(path[k+1],t*N-k)
            stem=(path[k+1]-path[k]).normalized()
            az=a+i*2.39996+u(-.31,.32)
            length_leaf=u(.087,.179)*(.94 if weeping else .85)
            width=length_leaf*u(.049,.079)
            dir=(stem*.53+polar(az)*u(.43,.94)-Z*u(.26,.68)).normalized()
            across=polar(az+pi/2)
            flat=dir.cross(across).normalized()
            twist=u(-.91,.7)
            wing=(across*cos(twist)+flat*sin(twist))*width
            mid=base+dir*(length_leaf*.49)
            col=mul(shade,u(.72,1.25)+.16*t)
            idx=m.p(base,mul(col,.65))
            m.p(mid+wing,col)
            m.p(mid-wing,mul(col,.88))
            m.p(base+dir*length_leaf-Z*(length_leaf*.126),mul(col,1.14))
            m.face(idx,idx+1,idx+2)
            m.face(idx+2,idx+1,idx+3)
    return m.done(name)

def willow(x,y,z=0,seed=1,height=8,weeping=False):
    """Tree with full branch structure and linked clusters of lanceolate foliage."""
    s=Random(seed);u=s.uniform;m=Mesh()
    m.use('Cortex')
    bark=(.102,.083,.057)
    lean=polar(u(0,tau))*u(.22,.91)
    trunk=[lean*(i/9)**1.29 + Z*h + polar(4*i)*.035 for i,h in enumerate([-.31,.01,.24,.53,.96,1.46,1.88,2.24,2.62,2.91])]
    m.tube(trunk,[.442,.391,.31,.278,.267,.232,.218,.16,.129,.071],bark,31,1.4)
    for i in range(8):
        a=i*tau/8+u(-.22,.22)
        root=polar(a)
        m.tube([trunk[3],trunk[2]+root*.203,root*.42+Z*.059,polar(a+.11)*u(.62,.93)-Z*.093,root*1.05-Z*.27],[.149,.163,.119,.067,.016],bark,12,.73)
    tips=[]
    def limb(start,dis,arc,width,K):
        axis=dis.cross(Z).normalized();phase=u(0,tau)
        path=[start]
        for k in range(1,K+1):
            t=k/K
            point=start+dis*t+arc*sin(pi*t)+axis*dis.length*(.021*sin(11*t+phase)+.006*cos(t*22+phase))
            path.append(point)
        m.tube(path,[width*(1-.904*(i/K)**.913) for i in range(K+1)],mul(bark,u(.72,1.28)),min(21,max(5,int(130*width))),.77)
        return path
    for i in range(10):
        a=i*2.39996+u(-.37,.34)
        root=trunk[5+i//2]
        span=(2.72-i*.194)*u(.84,1.14)
        rise=u(1.26,1.98)+.18*i
        if i==9:rise=3.65
        arm=limb(root,polar(a)*span+Z*rise,Z*.37-polar(a)*.312,.134-.005*i,13)
        for j in range(6):
            at=arm[4+int(j*1.75)]
            b=a+(-1)**j*u(.29,1.42)
            step=polar(b)*u(.52,1.33)+Z*u(.16,1.39)
            shoot=limb(at,step,Z*.193+polar(b+1.57)*u(-.17,.17),.054-.005*j,9)
            for k in range(4):
                c=b+(-1)**k*u(.26,1.66)
                dir=polar(c)*u(.31,.72)+Z*u(-.19,.53)
                twig=limb(shoot[3+k*2],dir,Z*.14,.017,6)
                tips.append((twig[-1],c))
    obj=_link('垂柳' if weeping else '旱柳',m.done(f'Salix.skeleton.{seed}'),(x,y,z))
    for p,a in tips:
        tip=_link('柳梢',_copses(s.randrange(13),weeping),p,obj)
        tip.rotation_euler.z=a+u(-.31,.31)
        tip.scale=(u(.77,1.34),u(.77,1.27),u(.75,1.11))
    obj.scale=(height/8,)*3
    return obj

def bank(x,y,z=0,seed=1,radius=.55,height=.65):
    """A group of arching shoreline monocots, including a few mature culms."""
    variant=seed%13
    name=f'Sedge.{variant}'
    if name in bpy.data.meshes:mesh=bpy.data.meshes[name]
    else:
        s=Random(variant*58+11);u=s.uniform;m=Mesh()
        for j in range(21):
            d=sqrt(s.random())*.46
            base=polar(u(0,tau))*d-Z*.065
            h=(.83-d*.531)*u(.53,1.08)
            m.use('Sedge')
            pigment=mix((.045,.097,.019),(.155,.239,.029),s.random())
            for i in range(13):
                a=u(0,tau);dir=polar(a);side=polar(a+pi/2)
                start=base+dir*u(.005,.083)
                L=h*u(.41,1.07)
                width=u(.004,.014);curl=u(.02,.93);twist=u(-2,2)
                col=mul(pigment,u(.68,1.39))
                if s.random()<.07:col=(.317,.201,.059)
                for k in range(15):
                    t=k/14
                    mid=start+Z*L*(sin(t*1.58)-curl*t**3*.91)+dir*(L*(t*.19+curl*t**1.72))
                    offset=polar(a+pi/2+twist*t)*width*(1-.985*t**1.65)
                    idx=m.p(mid-offset,mul(col,.33+t*.78))
                    m.p(mid+offset,mul(col,.45+t*.81))
                    if k:m.face(idx-2,idx,idx+1,idx-1)
            if s.random()<.175:
                stalk=base+Z*h*1.06+polar(j)*.055
                direction=Z+polar(j+1)*u(.019,.176)
                spike=u(.69,1.11)
                m.use('Culm')
                m.tube([base,stalk,stalk+direction*spike*.19],[.006,.004,.002],(.17,.236,.045),6)
                m.use('Floret')
                m.tube([stalk+direction*spike*q for q in [0,.006,.017,.085,.12,.13,.136]],[.006,.011,.0125,.0128,.0117,.009,.004],mul((.087,.032,.011),u(.75,1.36)),11)
        mesh=m.done(name)
    obj=_link('岸草',mesh,(x,y,z))
    obj.rotation_euler.z=seed*2.39996;obj.scale=(radius/.55,radius/.55,height/.65)
    return obj

def _bamboo(variant):
    """Linked patch of early garden bamboo (P. propinqua), one crown per culm."""
    name=f'Phyllostachys.{variant}'
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    s=Random(variant+713);u=s.uniform;m=Mesh()
    for j in range(9):
        a=j*2.39996+u(-.22,.22)
        d=polar(a)
        base=d*sqrt((j+.32)/9)*.69
        h=u(3.01,4.53)
        bend=d*u(.09,.83)
        radius=u(.012,.019)
        n=round(h/.195)
        tint=mix((.061,.121,.031),(.149,.186,.052),s.random())
        def axis(t):return base+Z*(h*t)+bend*(.36*t+.64*t*t)
        m.use('Culm')
        path=[base-Z*.57];rs=[radius]
        for k in range(n+1):
            t=k/n
            node=axis(t)
            w=radius*(1-.88*t**2)
            path.extend([node-Z*.009,node-Z*.003,node+Z*.005,node+Z*.013])
            rs.extend([w,w*1.16,w*1.1,w*.971])
        m.tube(path,rs,tint,8)
        for k in range(n//3,n):
            t=k/n
            angle=a+pi*(k%2)+u(-.43,.43)
            for offset in (-.61,.66):
                b=angle+offset
                reach=u(.26,.82)*(1-.63*t**3)
                forward=polar(b)
                pt=axis(t)
                stem=[pt+forward*(reach*v)+Z*reach*(.89*v-.48*v*v) for v in (0,.26,.52,.77,1)]
                m.use('Culm');m.tube(stem,[.0041,.0033,.0024,.0017,.00086],tint,4)
                for i in range(1,len(stem)):
                    az=b+(-1)**i*u(.29,1.22)
                    pivot=stem[i]+polar(az)*u(.057,.126)+Z*u(.026,.09)
                    m.use('Culm');m.tube([stem[i],pivot],[.0019,.00091],tint,3)
                    m.use('Salix')
                    for dangle in (-.66,.04,.74):
                        aa=az+dangle+u(-.14,.14)
                        side=polar(aa+pi/2)*u(.0052,.0106)
                        tip=(polar(aa)+Z*u(-.62,.19)).normalized()*u(.081,.167)
                        color=mix((.018,.052,.017),(.113,.213,.032),s.random())
                        idx=m.p(pivot,mul(color,.64))
                        m.p(pivot+tip*.34-side+Z*.0081,color)
                        m.p(pivot+tip*.41+side+Z*.0087,mul(color,.88))
                        m.p(pivot+tip*.73-side*.69,mul(color,1.17))
                        m.p(pivot+tip*.71+side*.59,mul(color,1.05))
                        m.p(pivot+tip-Z*.018,mul(color,1.34))
                        m.face(idx,idx+1,idx+2)
                        m.face(idx+1,idx+3,idx+4,idx+2)
                        m.face(idx+3,idx+5,idx+4)
    return m.done(name)

def bamboo(x,y,z=0,seed=1,height=4.2):
    """Small group of true culms with raised nodes, paired branches and leaves."""
    ob=_link('早园竹',_bamboo(seed%3),(x,y,z))
    ob.rotation_euler.z=seed*2.39996
    ob.scale=(height/4.2,)*3
    return ob
