# SPDX-License-Identifier: GPL-3.0-or-later
"""Wan Fang An He | movable furnishings. Local coordinates in metres, south = -Y.
Use build() after resetting Blender. See research/万方安和.md for dates and limits.
"""
import bpy
import random
from math import sin, cos, pi, tau, sqrt, copysign
from mathutils import Vector

Z = 1.15
P = {}
C = None

def finish(key, title, base, rough=.45, metal=0, scale=(28,28,28), coat=0, bump=.00012):
    mat = bpy.data.materials.new('陈设  '+title)
    mat.diffuse_color = (*base,1)
    mat.roughness=rough;mat.metallic=metal
    mat.use_nodes=True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    shader=nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Coat Weight'].default_value=coat
    shader.inputs['Coat Roughness'].default_value=rough*.64
    if key in ('silk','jade_silk','piping'):
        shader.inputs['Sheen Weight'].default_value=.28
    coord=nodes.new('ShaderNodeTexCoord')
    coord.location=(-950,20)
    extent=nodes.new('ShaderNodeVectorMath')
    extent.operation='MULTIPLY'
    extent.inputs[1].default_value=scale
    extent.location=(-760,20)
    link(coord.outputs['Object'],extent.inputs[0])
    noise=nodes.new('ShaderNodeTexNoise')
    noise.location=(-560,20)
    link(extent.outputs[0],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=4
    noise.inputs['Distortion'].default_value=.17
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.location=(-315,160)
    link(noise.outputs['Fac'],ramp.inputs[0])
    ratio=.42 if min(scale)<10 else .13 if key in ('ground','jade','ivory','silver') else .20
    for idx,sgn in enumerate((-1,1)):
        ramp.color_ramp.elements[idx].position=.5+sgn*.21
        ramp.color_ramp.elements[idx].color=tuple(min(1,c*(1+ratio*sgn)) for c in base)+(1,)
    link(ramp.outputs[0],shader.inputs['Base Color'])
    relief=nodes.new('ShaderNodeBump')
    relief.location=(-310,-180)
    relief.inputs['Strength'].default_value=.32
    relief.inputs['Distance'].default_value=bump
    link(noise.outputs['Fac'],relief.inputs['Height'])
    link(relief.outputs[0],shader.inputs['Normal'])
    P[key]=mat

def materials():
    finish('zitan','紫檀  横材',(.066,.016,.011),.34,0,(3,95,130),.25)
    finish('upright','紫檀  立材',(.060,.015,.010),.33,0,(96,82,4),.25)
    finish('nan','楠木  花心',(.162,.061,.022),.39,0,(5,74,93),.22)
    finish('gold','錾花鎏金',(.79,.395,.091),.32,.85,(47,47,47),.23)
    finish('brass','仿古铜',(.193,.079,.022),.37,.76,(94,94,94),.23)
    finish('silver','银母',(.75,.705,.59),.32,.55,(17,17,17),.3)
    finish('enamel','点蓝',(.013,.108,.127),.25,.17,(39,39,39),.51)
    finish('jade','仿汝青釉',(.239,.486,.414),.23,0,(53,53,53),.45)
    finish('green','松绿',(.024,.204,.138),.26,.14,(28,28,28),.45)
    finish('red','胭脂红',(.583,.085,.038),.26,.18,(33,33,33),.45)
    finish('ivory','象牙白釉',(.752,.643,.438),.23,0,(43,43,43),.46)
    finish('ground','金地',(.58,.346,.106),.48,.33,(38,47,34),.1)
    finish('silk','秋香缎',(.674,.306,.047),.48,0,(142,392,245))
    finish('jade_silk','湖色织锦',(.023,.16,.163),.52,0,(297,186,329))
    finish('piping','绦边',(.775,.528,.201),.52,0,(252,354,283))
    finish('paper','宣纸',(.745,.635,.438),.84,0,(188,180,57))
    finish('book','靛蓝函套',(.017,.055,.096),.69,0,(140,213,93))
    finish('ink','砚石',(.018,.014,.022),.31,0,(53,172,45),.17)

def entity(name,loc=(0,0,0),rotation=0,parent=None,mesh=None):
    o=bpy.data.objects.new(name,mesh)
    C.objects.link(o)
    if parent: o.parent=parent
    o.location=loc
    o.rotation_euler.z=rotation
    if mesh is None:
        o.empty_display_type='PLAIN_AXES'
        o.empty_display_size=.1
    return o

class Work:
    def __init__(self,parent,name):
        self.p=parent
        self.name=name
        self.v=[]; self.f=[]; self.mi=[]; self.s=[]; self.keys=[]
    def add(self,face,mat,smooth=False):
        self.f.append(face)
        if mat not in self.keys: self.keys.append(mat)
        self.mi.append(self.keys.index(mat))
        self.s.append(smooth)
    def finish(self,bevel=0):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v,[],self.f)
        for key in self.keys: mesh.materials.append(P[key])
        mesh.polygons.foreach_set('material_index',self.mi)
        mesh.polygons.foreach_set('use_smooth',self.s)
        mesh.update()
        obj=entity(self.name,parent=self.p,mesh=mesh)
        if bevel:
            mod=obj.modifiers.new('线脚磨圆','BEVEL')
            mod.width=bevel; mod.segments=3; mod.harden_normals=True
            mod.use_clamp_overlap=True
        return obj
    def band(self,start,n,surfaces,material,smooth=True,seal=False):
        for j in range(surfaces):
            for i in range(n):
                a=start+n*j+i; b=start+n*j+(i+1)%n
                self.add((a,b,b+n,a+n),material,smooth)
        if seal:
            self.add(tuple(reversed(range(start,start+n))),material)
            self.add(tuple(range(start+n*surfaces,start+n*(surfaces+1))),material)
    def box(self,x,y,z,w,d,h,mat='zitan'):
        start=len(self.v)
        self.v.extend((x+i*w*.5,y+j*d*.5,z+k*h*.5) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)))
        self.band(start,4,1,mat,False,True)
    def lathe(self,x,y,z,profile,m,n=28,aspect=1):
        start=len(self.v)
        for h,r in profile:
            self.v.extend((x+r*cos(tau*i/n),y+aspect*r*sin(tau*i/n),z+h) for i in range(n))
        self.band(start,n,len(profile)-1,m,True,True)
    def tube(self,path,r,m,n=6,loop=False):
        # Parallel transport keeps mouldings and inlay wires free of sudden flips.
        p=list(map(Vector,path))
        if loop:p.append(p[0])
        start=len(self.v)
        axis=None
        for j,v in enumerate(p):
            tangent=(p[min(j+1,len(p)-1)]-p[max(0,j-1)]).normalized()
            if axis is None: axis=tangent.orthogonal().normalized()
            axis=(axis-tangent*axis.dot(tangent)).normalized()
            normal=tangent.cross(axis)
            rad=r[j] if isinstance(r,(list,tuple)) else r
            for k in range(n):
                a=tau*k/n
                self.v.append(tuple(v+rad*(cos(a)*axis+sin(a)*normal)))
        self.band(start,n,len(p)-1,m,True,not loop)
    def oval(self,x,y,z,w,h,m,wire=.004,n=32):
        self.tube([(x+w*cos(tau*i/n),y,z+h*sin(tau*i/n)) for i in range(n)],wire,m,6,True)
    def leaf(self,x,y,z,angle,length,width,m,depth=.003):
        # Enamel inlay divided by a rounded raised vein.
        start=len(self.v)
        for i in range(7):
            t=i/6
            for j in (-1,0,1):
                r=width*sin(t*pi)**.81*j
                s=length*t
                self.v.append((x+cos(angle)*s-sin(angle)*r,y-depth*sin(t*pi)*(1.6-abs(j)),z+sin(angle)*s+cos(angle)*r))
        for i in range(6):
            for j in range(2):
                a=start+i*3+j
                self.add((a,a+3,a+4,a+1),m,True)
    def rosette(self,x,y,z,r,m,petals=8):
        for i in range(petals):
            self.leaf(x,y,z,tau*i/petals+.14,r,.29*r,m,r*.112)
        self.oval(x,y-r*.109,z,r*.18,r*.18,'gold',r*.079,12)
    def rail(self,x,y,z,w,h,mm,m='gold'):
        for a in [-1,1]:
            self.box(x+a*(w-mm)*.5,y,z,mm,mm,h,m)
            self.box(x,y,z+a*(h-mm)*.5,w-mm*2,mm,mm,m)

def seat_frame(parent,x,y,z,w,d,h,caption,wood='zitan',accent='nan'):
    a=Work(parent,caption+'  束腰与托泥')
    for height,extra,t,m in [(h-.026,.0,.052,wood),(h-.063,-.017,.022,accent),(h-.079,-.009,.01,wood),(h-.109,-.032,.05,wood)]:
        a.box(x,y,z+height,w+extra,d+extra,t,m)
    for side in (-1,1):
        a.box(x+side*(w/2-.056),y,z+.027,.076,d-.026,.038,wood)
        a.box(x,y+side*(d/2-.056),z+.027,w-.185,.076,.038,wood)
        a.box(x,y+side*(d/2-.009),z+h-.061,w-.05,.007,.006,'brass')
    a.finish(.003)
    b=Work(parent,caption+'  曲足卷云')
    for i in [-1,1]:
        for j in [-1,1]:
            X=x+i*(w/2-.079); Y=y+j*(d/2-.079)
            shape=[(.025,.024,.04),(.05,.028,.051),(.072,.021,.057),(.10,.002,.046),(.17,-.016,.039),(.28,-.033,.034),(.46,-.027,.039),(.60,-.007,.055),(.68,.004,.076),(.76,.003,.072),(.81,0,.061),(.84,0,.04)]
            start=len(b.v)
            for ht,off,r in shape:
                for k in range(16):
                    th=tau*k/16
                    r1=r*min(1,d/.76)
                    b.v.append((X+i*off+cos(th)*r1,Y+j*off+sin(th)*r1,z+.012+ht*h))
            b.band(start,16,len(shape)-1,'upright',True,True)
            ran=min(1,d/.76)
            b.lathe(X+i*.019,Y+j*.017,z,[(0,.031*ran),(.005,.036*ran),(.011,.038*ran)],'upright',16)
            # A volute is carved into the outside of the foot.
            pts=[]
            for q in range(19):
                a=tau*q/16
                r=(.004+.018*q/18)*ran
                pts.append((X+i*(.018+cos(a)*r),Y+j*(.013+.05*ran),z+.012+.076*h+sin(a)*r))
            b.tube(pts,.003,'brass')
            b.lathe(X+i*.013,Y+j*.018,z+.012+.043*h,[(0,.044*ran),(.036*h,.057*ran),(.082*h,.045*ran)],'upright',16)
    for i in range(max(2,round(w/.22))):
        cx=x-w*.5+w*(i+.5)/round(w/.22)
        b.rosette(cx,y-d*.5+.015,z+h-.11,.023,accent,6)
        for s in [-1,1]:
            b.tube([(cx+s*(.018+.068*t),y-d*.5+.014,z+h-.108+.014*sin(tau*t)) for t in [k/10 for k in range(11)]],.003,'brass')
            b.leaf(cx+.039*s,y-d*.5+.014,z+h-.12,.62 if s>0 else 2.52,.033,.006,'nan')
    b.finish()

def cushion(p,x,y,z,w,d,h,mat='silk'):
    a=Work(p,'软屉  织锦坐垫')
    def pow8(v):return copysign(abs(v)**.18,v)
    loop=[]
    for i in range(64):
        q=tau*i/64
        loop.append((pow8(cos(q))*w/2,pow8(sin(q))*d/2))
    for ht,r in ((0,.94),(.08,.98),(.27,1),(.57,1.002),(.76,.996),(.91,.97),(.97,.89),(1,.64)):
        a.v.extend((x+r*u,y+r*v,z+h*ht+h*.015*sin(u*32+v*12)) for u,v in loop)
    a.band(0,64,7,mat,True,True)
    a.tube([(x+1.002*u,y+1.002*v,z+h*.64) for u,v in loop],.0035,'piping',7,True)
    a.finish()

def throne(p,y,z):
    seat_frame(p,0,y,z,1.77,.805,.485,'紫檀嵌楠木座')
    cushion(p,0,y-.017,z+.485,1.63,.72,.075)
    a=Work(p,'三围  攒框与楠木心')
    Y=y+.37
    a.box(0,Y,z+.714,1.73,.067,.49)
    a.box(0,Y,z+.99,.76,.065,.17)
    a.box(0,Y-.036,z+.742,1.612,.016,.36,'nan')
    a.box(0,Y-.037,z+.971,.66,.017,.108,'nan')
    for side in (-1,1):
        a.box(side*.846,y-.011,z+.628,.068,.715,.292,'upright')
        a.box(side*.882,y-.011,z+.63,.012,.628,.203,'nan')
        a.box(side*.846,y-.011,z+.79,.078,.716,.047)
        a.box(side*.846,y+.162,z+.822,.078,.365,.062)
    a.finish(.006)
    b=Work(p,'卷草  贴雕')
    for s in (-1,1):
        b.tube([(0,Y-.047,z+1.026),(s*.316,Y-.047,z+1.026),(s*.366,Y-.047,z+.918),(s*.811,Y-.047,z+.918),(s*.811,Y-.047,z+.56),(0,Y-.047,z+.56)],.006,'brass')
        for j in range(4):
            x=s*(.163+j*.177);q=z+.742
            b.tube([(x+.093*s*t,Y-.048,q+.061*sin(t*pi)) for t in [k*.125 for k in range(-8,9)]],.008,'brass')
            for k in (-1,1):
                b.leaf(x,Y-.049,q+k*.009,k*1.16,.116,.02,'nan',.008)
                for u in [-1,1]:
                    angle=pi*.5*k+.79*u
                    b.leaf(x,Y-.052,q+k*.063,angle,.077,.014,'brass',.009)
                b.rosette(x,Y-.053,q+k*.138,.024,'ground',6)
            b.rosette(x,Y-.052,q,.049,'ground',8)
            b.oval(x,Y-.049,q,.073,.121,'brass',.004)
        for j in (0,1):
            b.rosette((.17+.083*j)*s,Y-.051,z+.963,.036,'brass',7)
    b.oval(0,Y-.051,z+.81,.108,.156,'brass',.011)
    b.rosette(0,Y-.052,z+.81,.10,'brass',12)
    b.rosette(0,Y-.064,z+.81,.056,'ground',9)
    b.finish()

def orchard(a,width,z0,z1,side,variant):
    """Enamel branches and blossom in relief. Scaled into each screen leaf."""
    rnd=random.Random(318+side+10*variant)
    W=width-.17
    def place(u,v):
        return (u*W,-.046,z0+v*(z1-z0))
    def spray(u,v,angle,size,order):
        Bend=rnd.uniform(-.5,.5)
        pts=[]
        for j in range(8):
            q=j/7; t=angle+Bend*q
            x=u+size*q*cos(t); z=v+size*q*sin(t)*W/(z1-z0)
            if abs(x)>.437 or z>.925 or z<.003: break
            pts.append(place(x,z))
        if len(pts)<2: return
        r=(.0028,.005,.008,.014,.019)[order]
        a.tube(pts,[r*(1-.57*i/len(pts)) for i in range(len(pts))],'brass',6)
        if order:
            for j,turn in ((-1,.24),(-2,-.49),(len(pts)//2,.94)):
                xx,_,zz=pts[j]
                spray(xx/W,(zz-z0)/(z1-z0),angle+Bend*.67+turn+rnd.uniform(-.25,.25),size*rnd.uniform(.54,.82),order-1)
        else:
            x,y,z=pts[-1]
            for j in range(3):
                angle+=rnd.uniform(.81,1.9)
                a.leaf(x,y-.002,z,angle,rnd.uniform(.049,.074)*min(W,1),.012*min(1,W),rnd.choice(('green','enamel','jade')))
            if rnd.random()<.62:a.rosette(x,y-.008,z,rnd.uniform(.018,.041)*min(W,1),rnd.choice(('ivory','ivory','red')),5)
    if side==0:
        spray(.31,.005,2.1,.565,4)
        spray(.31,.005,1.62,.413,3)
        spray(-.35,.005,1.24,.325,3)
        # A pair of swifts and a small sun, kept clear of the branches.
        for dx,dz,sz,tilt in [(.186,.789,1,.14),(.29,.86,.72,-.15)]:
            def pt(xx,zz):
                return dx*W+(cos(tilt)*xx-sin(tilt)*zz)*sz,-.053,z0+dz*(z1-z0)+(cos(tilt)*zz+sin(tilt)*xx)*sz
            for s in [-1,1]:
                a.tube([pt(s*x,h) for x,h in [(0,0),(.02,.022),(.048,.032),(.079,.034),(.11,.028)]],[.007*sz,.009*sz,.009*sz,.004*sz,.0004],'enamel')
                a.tube([pt(0.,.009),pt(.005*s,-.006),pt(.019*s,-.042)],[.011*sz,.008*sz,.001],'enamel')
        a.oval(.115*W,-.048,z0+.83*(z1-z0),.125,.125,'gold',.003)
    else:
        spray(-side*.31,.005,1.5+side*.22,.895,3)
        spray(side*.32,.005,1.58,.65,2)
        spray(-side*.16,.005,1.58,1.04,3)
    for i in range(7):
        amp=.025+i*.007
        path=[]
        for j in range(41):
            t=j/40
            x=(t-.5)*W*.97
            dz=.014+i*.021+amp*(1+sin(t*13+side*3+i*.35))*.65
            path.append((x,-.055,z0+dz))
        a.tube(path,.005 if i%2==0 else .008,'enamel' if i%2==0 else 'green')
    for i in range(3):
        x=W*(.30-i*.30)
        for j in range(6):
            a.leaf(x,-.059,z0+.046,.51+.41*j,rnd.uniform(.09,.18),.012,'jade',.005)

def screen(p,y,z,variant):
    for side in (-1,0,1):
        w=.805 if side else 1.47
        phi=-.615*side
        H=2.115 if side else 2.31
        x=side*(.741+w*.5*cos(phi))
        part=entity('八字屏  '+('左翼','屏心','右翼')[side+1],(x,y+side*.5*w*sin(phi),z),phi,p)
        a=Work(part,'须弥式屏座  眉板与裙板')
        core='ground' if variant==0 else 'jade'
        for ht,ww,d,t,m in [(.037,w-.042,.245,.074,'zitan'),(.092,w-.065,.201,.036,'brass'),(.173,w-.091,.133,.131,'zitan'),(.249,w-.052,.196,.022,'brass'),(.286,w-.035,.202,.052,'zitan')]:
            a.box(0,0,ht,ww,d,t,m)
        a.box(0,0,(H+.27)/2,w-.052,.062,H-.27,'zitan')
        for i in (-1,1):
            a.box(i*(w/2-.037),0,H/2,.065,.09,H,'upright')
            a.box(i*(w/2-.035),-.045,H*.54,.007,.006,H*.887,'brass')
        for ht,hh,m in ((.419,.137,'enamel'),(H-.151,.134,'enamel'),((H+.322)/2,H-.782,core)):
            a.box(0,-.031,ht,w-.154,.02,hh,m)
            a.rail(0,-.043,ht,w-.13,hh+.02,.013,'brass')
            a.rail(0,-.045,ht,w-.161,hh-.006,.006,'gold')
        a.box(0,0,H-.021,w,.093,.046)
        a.box(0,0,H+.015,w*.58,.076,.061)
        a.box(0,.031,(H+.322)/2,w-.157,.018,H-.782,'upright')
        a.rail(0,.043,(H+.322)/2,w-.128,H-.763,.009,'brass')
        if side:
            # Open fret brackets at the outside of the standing screen.
            for k,wide in enumerate((.118,.091,.062)):
                mid=side*(w/2+wide*.47)
                ht=.378+k*.174
                a.rail(mid,0,ht,wide,.174,.016,'zitan')
                a.rail(mid,-.011,ht,wide*.6,.12,.006,'brass')
                a.box(side*w*.5,0,ht,.036,.092,.18)
            a.box(side*w*.5,0,.067,.19,.186,.134)
            a.box(side*w*.5,0,.20,.17,.154,.143,'upright')
            a.box(side*w*.5,0,.28,.23,.171,.029)
        a.finish(.002)
        b=Work(part,'折枝花木  点蓝与铜丝')
        orchard(b,w,.552,H-.23,side,variant)
        for ht in (.419,H-.151):
            count=4 if side else 8
            for i in range(count):
                X=(w-.18)*((i+.5)/count-.5)
                b.rosette(X,-.047,ht,.042,'gold',8)
                b.oval(X,-.047,ht,.058,.051,'ground',.003,20)
        b.finish()
        if variant:
            # 15 × (8 + 14 + 8) = 450. Geometric shou emblems on reverse only.
            g=Work(part,'屏背  银母团寿')
            for path in [
                [(-.3,.29),(.3,.29)],[(0,.395),(0,.16)],
                [(-.26,.16),(.265,.16),(.25,.04),(-.235,.04),(-.235,-.05),(.32,-.05)],
                [(-.27,-.15),(-.115,-.15),(-.115,-.295),(-.27,-.295),(-.27,-.15)],
                [(-.045,-.15),(.28,-.15)],[(.172,-.081),(.172,-.345),(.076,-.345)],[(.004,-.225),(.07,-.286)]]:
                g.tube([(-.068*a,.043,.068*b) for a,b in path],.00122,'silver',4)
            g.oval(0,.043,0,.031,.031,'silver',.0011,20)
            ob=g.finish()
            columns=8 if side else 14
            dx=(w-.20)/columns; dz=(H-.83)/15
            ob.location=(-(columns-1)*dx/2,0,.576+dz/2)
            for cnt,offset in [(columns,(dx,0,0)),(15,(0,0,dz))]:
                mod=ob.modifiers.new('银母嵌字','ARRAY')
                mod.count=cnt; mod.use_relative_offset=False; mod.use_constant_offset=True; mod.constant_offset_displace=offset

def vessels(p,x,y,z,style):
    a=Work(p,('青釉长颈瓶','双耳铜熏炉','白釉茶盏')[style])
    if style==0:
        a.lathe(x,y,z,[(0,.079),(.012,.078),(.024,.074),(.041,.091),(.073,.114),(.118,.128),(.155,.123),(.194,.105),(.218,.081),(.242,.052),(.267,.042),(.317,.04),(.349,.043),(.373,.052),(.38,.056),(.387,.054),(.387,.049),(.377,.047),(.349,.038),(.319,.035),(.278,.036),(.254,.042),(.223,.076),(.184,.107),(.11,.121),(.06,.099),(.024,.065)],'jade',48)
        for r,hh in ((.079,.011),(.043,.29),(.042,.302),(.056,.38)):
            a.lathe(x,y,z+hh,[(0,r),(.002,r+.0008),(.004,r)],'gold',48)
        for i in (-1,1):
            a.lathe(x+i*.055,y,z+.256,[(0,.011),(.008,.016),(.017,.015),(.064,.015),(.072,.016),(.08,.012),(.081,.009),(.006,.009)],'jade',20)
    elif style==1:
        for i in range(3):
            t=tau*i/3-pi/2
            a.lathe(x+.07*cos(t),y+.07*sin(t),z,[(0,.017),(.014,.019),(.023,.013),(.045,.015),(.061,.021)],'brass',20)
        a.lathe(x,y,z,[(.032,.055),(.043,.073),(.057,.092),(.079,.102),(.098,.098),(.113,.085),(.123,.082),(.135,.088),(.143,.09),(.145,.079),(.117,.077),(.092,.088),(.059,.071)],'brass',40)
        for i in (-1,1):
            a.oval(x+i*.099,y,z+.125,.021,.038,'gold',.006)
            a.oval(x+i*.11,y-.004,z+.09,.022,.024,'brass',.004)
        for h,r in ((.132,.088),(.117,.084),(.083,.102),(.042,.074)):
            a.lathe(x,y,z+h,[(0,r),(.0015,r+.001),(.003,r)],'gold',40)
        # A pierced cover with independent ribs. The air gaps are actual holes.
        for i in range(18):
            q=tau*i/18
            a.tube([(x+cos(q+.6*t)*(.08-.062*t),y+sin(q+.6*t)*(.08-.062*t),z+.143+.048*sin(t*1.57)) for t in [k/10 for k in range(11)]],.004,'brass')
        a.lathe(x,y,z,[(.188,.025),(.193,.026),(.195,.012),(.201,.011),(.208,.023),(.221,.018),(.239,.004)],'gold',24)
    else:
        a.lathe(x,y,z,[(0,.035),(.007,.037),(.011,.067),(.018,.07),(.012,.044),(.010,.024)],'ivory',36)
        a.lathe(x,y,z+.011,[(0,.021),(.009,.02),(.02,.033),(.04,.04),(.059,.049),(.06,.047),(.043,.039),(.028,.034),(.013,.021)],'ivory',36)
        a.lathe(x,y,z+.052,[(0,.04),(.001,.041)],'nan',32)
        a.lathe(x,y,z+.071,[(0,.049),(.001,.05),(.002,.047)],'gold',36)
    a.finish()

def tools(p,z):
    a=Work(p,'案头  砚台与线装书')
    a.box(.0,0,z+.002,.67,.35,.004,'jade_silk')
    for side in [-1,1]:
        a.box(.315*side,0,z+.004,.015,.35,.001,'piping')
        a.box(.0,.157*side,z+.004,.615,.015,.001,'piping')
    a.box(-.02,.0,z+.005,.488,.291,.002,'paper')
    for side in [-1,1]:
        a.box(.215*side,0,z+.021,.017,.232,.03,'brass')
        a.box(.215*side,0,z+.037,.011,.213,.004,'jade')
    for j in range(3):
        h=z+.024*j; x=-.524+.009*j
        a.box(x,0,h+.012,.187,.262,.019,'paper')
        for zz in [.001,.023]:a.box(x,0,h+zz,.192,.267,.002,'book')
        a.box(x+.057,.061,h+.024,.035,.104,.001,'paper')
        for k in range(5):
            yy=.055*k-.11
            a.tube([(x-.086,yy,h+.0246),(x-.099,yy,h+.0246),(x-.099,yy,h),(x-.086,yy,h)],.0011,'piping')
    # A horizontal brush rests on a low ceramic brush mountain.
    a.tube([(.075,.055,z+.010),(.075,.065,z+.031),(.075,.092,z+.022),(.075,.107,z+.036),(.075,.128,z+.011)],[.007,.007,.008,.007,.007],'jade',12)
    a.tube([(-.148,.089,z+.011),(.113,.089,z+.039)],.005,'nan',10)
    a.tube([(.112,.089,z+.039),(.125,.089,z+.0404)],.006,'gold',12)
    a.tube([(.124,.089,z+.04),(.14,.089,z+.042),(.177,.092,z+.047)],[.006,.0075,.0003],'ink',12)
    a.box(.447,-.02,z+.016,.159,.17,.032,'zitan')
    a.box(.447,-.02,z+.032,.141,.151,.018,'ink')
    a.finish(.00038)
    a=Work(p,'案头  笔筒和笔洗')
    x=.62;y=.093
    a.lathe(x,y,z,[(0,.049),(.015,.055),(.018,.05),(.135,.05),(.146,.054),(.148,.045),(.141,.044),(.025,.044)],'nan')
    for h in [.008,.139]:a.lathe(x,y,z+h,[(0,.052),(.004,.054)],'brass')
    rnd=random.Random(831)
    for i in range(7):
        ang=i*tau/7
        vx=cos(ang);vy=sin(ang);ht=rnd.uniform(.213,.304)
        a.tube([(x+vx*r,y+vy*r,z+v*ht) for r,v in ((.008,.112),(.055,.955),(.058,1))],.0055,'nan' if i%3 else 'ink',10)
        a.tube([(x+vx*r,y+vy*r,z+ht+v) for r,v in ((.056,-.004),(.057,.012),(.06,.016))],.006,'brass',10)
        a.tube([(x+vx*r,y+vy*r,z+ht+v) for r,v in ((.06,.016),(.062,.03),(.07,.05))],[.006,.007,.0006],'ink',10)
    a.lathe(.447,-.018,z+.041,[(0,.049),(.001,.048)],'ink',24,.75)
    a.lathe(-.672,.114,z,[(0,.032),(.018,.045),(.03,.041),(.035,.036),(.035,.032),(.019,.04),(.006,.03)],'jade',28)
    a.finish()

def desk(p):
    d=entity('书案  陈设推演',(0,-.58,0),0,p)
    seat_frame(d,0,0,0,1.49,.54,.752,'紫檀御案')
    tools(d,.752)

def dais(x,y,variant):
    p=entity(('万方安和  南一路明间','四方宁静  中宇北一间')[variant],(x,y,Z))
    p['evidence']='刘仁皓等 2016 图十九与图二十一，器形和具体纹样为类比推演'
    a=Work(p,'低地平  木边脚踏')
    a.box(0,0,.052,3.01,2.005,.104)
    a.box(0,0,.112,3.06,2.035,.022)
    a.box(0,0,.129,2.98,1.96,.012,'jade_silk' if variant else 'silk')
    for side in (-1,1):
        for offset,thick in ((.041,.022),(.077,.007),(.103,.003)):
            a.box(side*(1.49-offset),0,.135,thick,1.96-2*offset,.002,'piping')
            a.box(0,side*(.98-offset),.135,2.98-2*offset,thick,.002,'piping')
        a.box(0,side*1.003,.081,2.965,.006,.008,'brass')
    a.finish(.001)
    screen(p,.804,.136,variant)
    throne(p,.215,.136)
    if not variant:
        q=entity('明间  文房',(0,0,.136),0,p)
        desk(q)
    else:
        a=Work(p,'脚踏  雕边')
        for h,w,d,m in ((.161,1.12,.306,'zitan'),(.208,1.07,.264,'nan'),(.24,1.127,.316,'zitan'),(.262,1.08,.292,'silk')):
            a.box(0,-.359,h,w,d,.043 if h<.25 else .013,m)
        a.finish(.003)
    for i in [-1,1]:
        q=entity('香几' if i<0 else '花几',(i*1.146,-.343,.136),0,p)
        seat_frame(q,0,0,0,.391,.35,.675,'方几')
        vessels(q,0,0,.675,1 if i<0 or variant else 0)

def kang():
    p=entity('佳气迎人  西墙炕床',(-1.39,-13.44,Z),pi/2)
    a=Work(p,'炕床  矮围')
    a.box(0,0,.211,2.6,1.207,.422)
    a.box(0,0,.447,2.66,1.233,.05,'nan')
    a.box(0,.56,.668,2.59,.072,.41)
    for x in [-.94,-.47,0,.47,.94]:
        a.box(x,-.606,.231,.439,.027,.269,'nan')
        a.rail(x,-.625,.231,.382,.215,.01,'brass')
    a.finish(.004)
    cushion(p,0,-.035,.472,2.58,1.106,.069,'jade_silk')
    for s in [-1,1]:
        cushion(p,s*.99,.263,.54,.421,.347,.134,'silk')
    # Dimensions after the zitan copy ordered during Yongzheng 7.
    seat_frame(p,0,.025,.54,.9936,.376,.2848,'如意式炕桌')
    vessels(p,.289,.021,.8248,2)
    vessels(p,-.317,.011,.8248,2)

def build():
    global C
    C=bpy.data.collections.new('06  内檐  屏座与器玩')
    bpy.context.scene.collection.children.link(C)
    materials()
    dais(8.96,-17.92,0)
    dais(0,3.46,1)
    kang()
    return C
