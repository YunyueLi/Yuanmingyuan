"""Summer plant assets for the Three Gardens. Local Z up, metres, soil at Z=0.

make(kind, seed, quality=1.0) returns a shared, editable Mesh, not an object.
For a different stature, uniformly scale by desired_height / mesh['Height'].
Do not use a Grove.* name: those older prototypes have a different topology.
Only real, connected stems and folded blades. Compound needles are grouped
in small divided sprays at middle distances; outer fascicles stay separate.
Architecture and planting are interpretive; no individual tree is surveyed.
"""
from array import array
from math import sin, cos, pi, tau, sqrt, exp, hypot
from random import Random
import bpy
import numpy as np
from mathutils import Vector as V

HEIGHT=dict(pine=11.8,white=10.4,willow=9.6,locust=11.2,cypress=10.6,
            bamboo=5.8,shrub=1.65,reed=1.38)
# Linear reflectances. First pair is old shaded and young exposed foliage.
PALETTE={
    'pine':((.022,.064,.034),(.115,.203,.046),(.117,.061,.033)),
    'white':((.027,.082,.044),(.145,.253,.068),(.337,.308,.227)),
    'willow':((.052,.121,.049),(.225,.348,.089),(.083,.061,.039)),
    'locust':((.027,.087,.027),(.172,.298,.060),(.088,.067,.044)),
    'cypress':((.015,.055,.032),(.094,.179,.057),(.134,.078,.044)),
    'bamboo':((.031,.103,.037),(.164,.306,.068),(.119,.209,.049)),
    'shrub':((.021,.072,.034),(.138,.245,.041),(.096,.060,.036)),
    'reed':((.058,.136,.039),(.232,.316,.061),(.225,.278,.052))}
Z=V((0.,0.,1.))
O=V((0.,0.,0.))
GOLD=2.399963229728653
VERSION=3

def ray(a):
    return V((cos(a),sin(a),0.))

def mix(a,b,t):
    t=min(1.,max(0.,t));s=1.-t
    return a[0]*s+b[0]*t,a[1]*s+b[1]*t,a[2]*s+b[2]*t

def tint(a,x):
    return a[0]*x,a[1]*x,a[2]*x

def along(path,t):
    a=max(0.,min(1.,t))*(len(path)-1)
    i=min(len(path)-2,int(a))
    return path[i].lerp(path[i+1],a-i)

def skin(kind,wood):
    culm=kind in ('bamboo','reed')
    name='Flora  '+(('Culm ' if culm else 'Cortex ') if wood else '')+'Imperial '+kind
    old=bpy.data.materials.get(name)
    if old:return old
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    dark,bright,bark=PALETTE[kind]
    m.diffuse_color=(*(bark if wood else mix(dark,bright,.59)),1)
    nt=m.node_tree
    nt.nodes.clear()
    def add(ty,x,y):
        n=nt.nodes.new('ShaderNode'+ty)
        n.location=x,y
        return n
    link=nt.links.new
    vertex=add('Attribute',-1070,450)
    vertex.attribute_name='Pigment'
    bs=add('BsdfPrincipled',380,185)
    bs.inputs['Roughness'].default_value=.81 if wood and not culm else .533
    bs.inputs['IOR'].default_value=1.39
    if 'Specular IOR Level' in bs.inputs:bs.inputs['Specular IOR Level'].default_value=.26
    out=add('OutputMaterial',930,180)
    tex=add('TexCoord',-1270,0)
    def noise(pos,x,y,scale,detail,distortion):
        t=add('TexNoise',x,y)
        link(pos,t.inputs['Vector'])
        for key,value in [('Scale',scale),('Detail',detail),('Roughness',.645),('Distortion',distortion)]:
            t.inputs[key].default_value=value
        return t.outputs['Fac']
    def ramp(f,x,y,pairs,hard=False):
        t=add('ValToRGB',x,y)
        c=t.color_ramp
        if hard:c.interpolation='CONSTANT'
        for i,(p,color) in enumerate(pairs):
            a=c.elements[i] if i<2 else c.elements.new(p)
            a.position=p
            a.color=(*color,1.)
        link(f,t.inputs[0])
        return t.outputs[0]
    def product(a,b,x,y,fac):
        n=add('MixRGB',x,y);n.blend_type='MULTIPLY'
        n.inputs[0].default_value=fac
        link(a,n.inputs[1]);link(b,n.inputs[2])
        return n.outputs[0]
    def relief(f,x,y,amount,depth,normal=None):
        n=add('Bump',x,y)
        n.inputs['Strength'].default_value=amount
        n.inputs['Distance'].default_value=depth
        link(f,n.inputs['Height'])
        if normal is not None:link(normal,n.inputs['Normal'])
        return n.outputs[0]
    p=tex.outputs['Object']
    pigment=vertex.outputs['Color']
    if wood and not culm:
        # Fork-following longitudinal flutes live in the mesh. The two
        # short length scales below break their rims up without UV seams.
        stretch=add('VectorMath',-1070,0);stretch.operation='MULTIPLY'
        link(p,stretch.inputs[0]);stretch.inputs[1].default_value=(2.26,2.26,.59)
        plate=noise(stretch.outputs[0],-868,40,9.2,5.8,.59)
        grain=noise(p,-856,-360,167,3.8,.27)
        valley=ramp(plate,-601,84,[(.29,(.19,.175,.16)),(.69,(1.22,1.22,1.17)),
                    (.466,(.58,.54,.50)),(.502,(.94,.90,.86))])
        pigment=product(pigment,valley,-305,350,.69 if kind!='white' else .34)
        normal=relief(valley,-240,-158,.55,.011 if kind!='white' else .0035)
        normal=relief(grain,72,-215,.38,.00155,normal)
        link(normal,bs.inputs['Normal'])
        if kind=='white':
            peel=noise(p,-846,811,3.36,4.3,.328)
            patches=ramp(peel,-600,821,[(.18,(.48,.55,.42)),(.394,(.89,.74,.61)),
                (.489,(.63,.73,.57)),(.567,(1.41,1.46,1.49)),(.667,(.93,.99,.73))],True)
            pigment=product(pigment,patches,-26,535,.87)
    else:
        # Continuous, low-frequency chlorophyll variation includes world
        # position, so shared instances do not have identical colour.
        geom=add('NewGeometry',-1050,-278)
        broad=noise(geom.outputs['Position'],-820,-130,.96,3.4,.156)
        fleck=ramp(broad,-538,-30,[(.25,(.58,.72,.79)),(.76,(1.25,1.13,.91))])
        pigment=product(pigment,fleck,-211,263,.64)
        bs.inputs['Sheen Weight'].default_value=.09
    link(pigment,bs.inputs['Base Color'])
    if wood:link(bs.outputs[0],out.inputs[0])
    else:
        tr=add('BsdfTranslucent',386,452)
        link(pigment,tr.inputs['Color'])
        choose=add('MixShader',704,214)
        choose.inputs[0].default_value=dict(pine=.205,cypress=.18,white=.22,willow=.33,
                                             locust=.299,shrub=.27,bamboo=.28,reed=.29)[kind]
        link(bs.outputs[0],choose.inputs[1]);link(tr.outputs[0],choose.inputs[2])
        link(choose.outputs[0],out.inputs[0])
    return m


class Tree:
    def __init__(self,kind,seed,q):
        self.kind=kind
        self.h=HEIGHT[kind]
        self.dark,self.sun,self.wood=PALETTE[kind]
        self.q=q
        self.rng=Random(f'Garden/{kind}/{seed}')
        self.u=self.rng.uniform
        self.phase=self.u(-pi,pi)
        self.wind=ray(self.phase)
        self.turn=self.u(-1.,1.)
        self.xyz=array('f')
        self.rgb=array('f')
        self.f=array('i')
        self.slots=array('i')
        self.blades=0

    def count(self,n):
        return max(1,round(n*self.q))

    def p(self,p,col,f=1.):
        i=len(self.xyz)//3
        self.xyz.extend(p)
        self.rgb.extend((col[0]*f,col[1]*f,col[2]*f,1.))
        return i

    def tri(self,a,b,c,slot=1):
        self.f.extend((a,b,c));self.slots.append(slot)

    def quad(self,a,b,c,d,slot=1):
        self.f.extend((a,b,c,a,c,d));self.slots.extend((slot,slot))

    def color(self,p,young=.0):
        reach=hypot(p.x,p.y)/self.h
        canopy=.47*p.z/self.h+.64*reach
        patch=.104*sin(p.z*2.14-p.x*1.74+self.phase)+.087*sin(p.x*2.6+p.y*2.02)
        return mix(self.dark,self.sun,canopy+patch+young+self.u(-.215,.112))

    def sweep(self,path,radii,sides,wood=None,fold=0.):
        # Parallel-transported rings with shared longitudinal bark seams.
        base=self.wood if wood is None else wood
        angle=self.phase+path[0].z
        unit=[(cos(j*tau/sides),sin(j*tau/sides)) for j in range(sides)]
        side=None
        for i,(p,r) in enumerate(zip(path,radii)):
            axis=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            if side is None:side=axis.orthogonal().normalized()
            normal=axis.cross(side).normalized()
            side=normal.cross(axis)
            start=len(self.xyz)//3
            for j,(a,b) in enumerate(unit):
                tone=.79+.21*b
                extra=0.
                if fold:
                    beta=tau*j/sides+angle+i*.029
                    extra=fold*(.087*sin(5*beta)+.052*cos(9*beta+.84)+.018*cos(15*beta-i*.22))
                    tone+=extra*1.8
                pt=p+(side*a+normal*b)*((1.+extra)*r)
                self.p(pt,base,max(.29,tone))
            if i:
                for j in range(sides):
                    a=start+j;b=start+(j+1)%sides
                    self.quad(a-sides,b-sides,b,a,0)
            else:
                for j in range(1,sides-1):self.tri(start,start+j+1,start+j,0)
        for j in range(1,sides-1):self.tri(start,start+j,start+j+1,0)
        return path

    def limb(self,p,q,w,end,bow,n=6,thin=6,wiggle=.041,col=None):
        u=self.u
        a=ray(u(0,tau))
        path=[p]
        for i in range(1,n):
            t=i/n
            wander=a*sin(9.1*t)+Z*u(-.43,.43)+ray(u(-pi,pi))*.54
            path.append(p.lerp(q,t)+(bow+wander*wiggle)*sin(t*pi))
        path.append(q)
        radii=[end+(w-end)*(1-i/n)**.82 for i in range(n+1)]
        return self.sweep(path,radii,thin,col,.62 if w>.055 else 0.)

    def trunk(self,base,high,r,lean,n=23,ancient=False):
        u=self.u
        side=ray(self.phase+pi/2)
        pts=[];radii=[]
        for j in range(n+1):
            t=j/n
            zig=.62*sin(t*5.8+self.phase)+.38*sin(t*12.3+self.phase-1)
            flex=side*(zig*.74*self.turn+.079*sin(t*24+self.phase))
            drift=.25*sin(t*8.3+self.phase)+.046*cos(29*t+1.)
            swelling=.073*sin(t*16.8+self.phase)+.038*sin(t*31.3)
            p=base+Z*high*t+lean*(t**1.23)+(flex+self.wind*drift)*min(1.,t*5)*min(1.,high/6)
            pts.append(p)
            radii.append(r*((1.-t)**.685*(1+swelling)+.083+.9*exp(-25*t)))
        self.sweep(pts,radii,26 if ancient else 13,fold=1.4 if ancient else .74)
        return pts

    def roots(self,r,trunk):
        u=self.u
        for j in range(9):
            a=j*GOLD+u(-.3,.3)
            x=ray(a);side=ray(a+pi/2)
            d=u(2.34,4.1)*r
            seat=along(trunk,(r*u(.97,2.4)-trunk[0].z)/(trunk[-1].z-trunk[0].z))
            path=[seat,x*.81*r+Z*.62*r,x*(r*1.33)+Z*.218*r,
                  x*(d*.74)+side*u(-.16,.16)-Z*.031,x*d-Z*u(.17,.35)]
            self.sweep(path,[r*v for v in (.49,.537,.359,.207,.068)],8,fold=.93)
            if j%2:
                self.limb(path[2],path[3]+ray(a+.96)*r*.75-Z*.12,r*.18,.019,
                          Z*.052,3,5,.027)

    def blade(self,p,d,bend,w,col,oval=False):
        # Narrow rolled lamina. A continuous folded midrib joins the two
        # lobes on broad leaves; each blade has a geometric tip and heel.
        axis=d.normalized()
        side=Z.cross(axis)
        if side.length<.0001:side=axis.orthogonal()
        side.normalize()
        norm=axis.cross(side)
        roll=self.u(-.916,.916)
        side=(side*cos(roll)+norm*sin(roll))*w
        crest=axis.cross(side)*.21
        q=p+d
        k=self.p(p,col,.66)
        self.blades+=1
        if oval:
            mid=p+d*.50+bend
            for t,v in ((.235,-.84),(.572,-1.),(.852,-.66),(1.,0),(.816,.70),(.53,1.),(.228,.76)):
                self.p(p+d*t+bend*(4*t*(1-t))+side*v,col,.74+t*.49)
            self.p(mid+crest,col,1.125)
            for i in range(8):self.tri(k+8,k+i,k+(i+1)%8)
        elif self.kind in ('willow','bamboo') and self.q>.8:
            # Pointed, rolled blade with a soft shoulder tapering to a
            # hanging tip, narrow enough to admit broken light between leaves.
            for t,v in ((.284,-.856),(.571,-1.),(.841,-.479),(1.,0),(.724,.769),(.416,.946),(.193,.562)):
                self.p(p+d*t+bend*(4*t*(1-t))+side*v,col,.719+t*.511)
            self.p(p+d*.493+bend+crest,col,1.11)
            for i in range(8):self.tri(k+8,k+i,k+(i+1)%8)
        else:
            mid=p+d*self.u(.392,.59)+bend
            self.p(mid-side,col,.858)
            self.p(q,col,1.24)
            self.p(mid+side*.91+d*.05,col,1.024)
            self.p(mid+crest,col,1.082)
            for i in range(4):self.tri(k+4,k+i,k+(i+1)%4)

    def brush(self,p,a,scale,cedar=False):
        # Flattened sprays on old conifer pads. Splits reach to the rachis;
        # never a closed tuft. The outer needles and tips break the skyline.
        u=self.u
        direction=ray(a)
        b=ray(a+pi*.5)
        q=p+direction*scale*u(.104,.237)+Z*scale*(u(-.11,.21) if cedar else u(.129,.287))
        path=self.limb(p,q,.006*scale,.0018*scale,Z*.024,2,3,.009,
                       tint(self.wood,1.27))
        n=self.count(11 if not cedar else 10)
        tone=self.color(q)
        for i in range(n):
            t=(i+u(.13,.92))/n
            root=along(path,t)
            az=a+i*GOLD+u(-.21,.21)
            if cedar:
                az=a+(-1)**i*u(.41,1.58)
                axis=ray(az)+Z*u(-.48,.67)
            else:
                axis=ray(az)*(1.-.52*t)+Z*(u(-.26,.746)+.94*t)
            axis.normalize()
            length=u(.139,.238)*scale*(1.11-.18*t)/sqrt(self.q)
            side=(ray(az+pi*.5)+Z*u(-.65,.38)).normalized()*length*u(.205,.317)/self.q**.23
            d=axis*length
            col=tint(tone,u(.81,1.09)+.194*t)
            # Toothed, double-bent pad of successive needle pairs.
            k=self.p(root,col,.55)
            c=root+d*.52+Z*.014*scale
            self.p(c-side*.69,col,.84)
            self.p(root+d*u(.69,1.)-side,col,1.11)
            self.p(c-side*.23+d*.084,col,.92)
            self.p(root+d*1.104,col,1.23)
            self.p(c+side*.346+d*.121,col,.97)
            self.p(root+d*u(.81,.97)+side,col,1.16)
            self.p(c+side*.79,col,.93)
            self.p(c+Z*.011*scale,col,1.03)
            for j in range(8):self.tri(k+8,k+j,k+(j+1)%8)
            self.blades+=1
        if not cedar:
            for i in range(3):
                axis=(ray(a+GOLD*i)*u(.22,.63)+Z*u(.35,1.07)).normalized()
                d=axis*(scale*u(.116,.18))
                for x in (-1,1):
                    k=self.p(q,tone,.65)
                    self.p(q+d+b*x*.019*scale,tone,1.28)
                    self.p(q+d*.48+b*x*.0047*scale,tone,.95)
                    self.tri(k,k+1,k+2)

    def pad(self,p,a,spread,cedar):
        u=self.u
        n=self.count(5 if cedar else 6)
        for i in range(n):
            az=a+(-1)**i*u(.26,1.985)
            dist=spread*u(.43,1.05)
            rise=u(.06,.39) if not cedar else u(-.20,.39)
            q=p+ray(az)*dist+Z*rise*spread
            path=self.limb(p,q,u(.009,.017),.0034,Z*u(-.08,.09),3,4,.025)
            for j in range(3):
                f=(.38,.708,1.)[j]
                self.brush(along(path,f),az+(-1)**j*u(.251,.91),u(.74,1.205),cedar)

    def conifer(self):
        u=self.u
        white=self.kind=='white'
        cedar=self.kind=='cypress'
        h=self.h
        radius=.465 if cedar else .365 if white else .408
        if white:
            # Bungeana forks low, each bole retaining its own light-facing crown.
            trunk=self.trunk(-Z*.42,2.04,radius,self.wind*.23,10,True)
            leaders=[]
            for j in range(3):
                root=along(trunk,.64+.175*j)
                direction=ray(self.phase+j*tau/3+u(-.26,.26))
                rise=h*u(.58,.71) if j<2 else h*.79
                leaders.append(self.trunk(root,rise,u(.13,.182),direction*u(1.32,2.48),17))
        else:
            trunk=self.trunk(-Z*.41,.89*h,radius,self.wind*(.619 if cedar else 1.146),29,True)
            leaders=[trunk]
            if cedar:
                for j in range(2):
                    root=along(trunk,u(.18,.32))
                    leaders.append(self.trunk(root,u(.38,.61)*h,.126,
                                             ray(self.phase+pi+j*2.79)*u(1.25,2.02),16))
        self.roots(radius,trunk)
        # The thin broken snags are deliberately confined to the older interior.
        for j in range(5):
            p=along(trunk,u(.25,.69))
            a=self.phase+j*GOLD
            q=p+ray(a)*u(.34,1.14)+Z*u(-.35,.32)
            line=self.limb(p,q,.052,.017,Z*-.083,5,6,.054)
            self.limb(line[3],line[3]+ray(a-.778)*.344+Z*.34,.024,.006,Z*.08,3,4,.025)
        for j,leader in enumerate(leaders):
            n=8 if white else (14 if j==0 else 6) if cedar else 19
            phase=self.phase+u(-.48,.87)+j*1.83
            for i in range(n):
                s=(i+u(.0,.71))/n
                t=(.306+.656*s) if not white else (.164+.81*s)
                p=along(leader,t)
                a=phase+GOLD*i+u(-.56,.56)
                out=ray(a);side=ray(a+pi*.5)
                windward=out.dot(self.wind)
                length=(u(2.0,2.84) if white else u(1.1,1.83) if cedar else u(2.75,4.56))
                length*=1.-.614*s**2.21+.126*windward
                vertical=u(.31,1.48) if cedar or white else u(-.43,.78)+.73*s
                q=p+out*length+Z*vertical+self.wind*(.162+u(.0,.41))
                sag=Z*u(-.671,-.066)+side*u(-.52,.52)
                primary=self.limb(p,q,(.082 if white or cedar else .132)*(1-.48*s),
                                 .014,sag,9,8,.097)
                count=5 if cedar or white else 7
                for k in range(count):
                    f=.275+.725*(k+u(.06,.956))/count
                    anchor=along(primary,f if k<count-1 else 1.)
                    sep=1.32-.82*f
                    az=a+(-1)**k*u(.586,1.45)*sep
                    e=ray(az)
                    reach=u(.642,1.49)*(1.-.28*s)
                    elevation=u(.16,.615) if not cedar else u(-.34,.864)
                    end=anchor+e*reach+Z*elevation
                    stem=self.limb(anchor,end,u(.025,.045),.008,
                                    Z*u(-.23,.07)+ray(az+.5*pi)*u(-.14,.14),5,5,.039)
                    outer=along(stem,u(.78,1.))
                    self.pad(outer,az,u(.536,.84),cedar)
                    # Some inner branches subdivide below the dominant pad.
                    if k%3==1 and not white:
                        self.brush(stem[2],a+.998,u(.81,1.27),cedar)
            top=leader[-1]
            for i in range(5):
                a=phase+GOLD*i
                tip=top+ray(a)*u(.27,.92)+Z*u(.41,1.021)
                self.limb(top,tip,.027,.008,Z*.094,4,5,.037)
                self.pad(tip,a,.648,cedar)

    def curtain(self,p,a,length):
        u=self.u
        # Hanging willow switches are sampled by length, with a short
        # outward cant before gravity dominates. Waterward tips gather in
        # neighbouring groups; lateral excursions shrink towards the stem.
        L=min(p.z-.15,length)
        if L<.29:return
        d=ray(a);b=ray(a+pi*.5)
        phase=u(-pi,pi)
        drift=u(.042,.185)
        reach=u(.152,.423)
        n=max(5,round(L*3.192))
        path=[]
        for i in range(n+1):
            t=i/n
            k=d*(1-exp(-6*t))*reach
            k+=b*(.069*sin(t*8+phase)+.028*sin(t*18+phase))*t**.56
            k+=self.wind*(drift*L*t**1.38)
            path.append(p+k-Z*L*(t-.066*t*(1-t)))
        tone=self.color(p,.18)
        self.sweep(path,[.0011+.0051*(1-i/n)**1.5 for i in range(n+1)],3,
                   mix((.146,.113,.047),tone,.31))
        n=self.count(max(9,round(L*u(11.3,15.2))))
        for i in range(n):
            t=(i+u(.019,.812))/n
            x=along(path,t)
            az=a+phase+i*GOLD+u(-.45,.45)
            axis=ray(az)*u(.32,.86)-Z*(u(.62,1.39)+t*.312)+self.wind*.275
            size=u(.137,.216)*(1.-.243*t**3)/sqrt(self.q)
            bend=ray(az)*size*u(.09,.269)+Z*size*.105
            tinting=tint(tone,(.737+.446*t)*u(.793,1.244))
            self.blade(x,axis.normalized()*size,bend,size*u(.098,.168),tinting)
        if L>1.3:
            # Same-year lateral offshoot, connected above the hanging tip.
            root=along(path,u(.17,.54))
            tip=root+ray(a+phase)*.223-Z*u(.379,.957)
            twig=self.limb(root,tip,.0027,.00094,ray(a)*.159,4,3,.018)
            for i in range(self.count(10)):
                pos=along(twig,(i+.64)/self.count(10))
                az=a+GOLD*i
                self.blade(pos,ray(az)*u(.043,.145)-Z*u(.094,.171),ray(az)*.031,
                           u(.012,.023),tint(tone,u(.82,1.134)))

    def compound(self,p,a,sz):
        u=self.u
        y=ray(a)
        b=ray(a+.5*pi)
        d=(y+Z*u(-.78,.39)).normalized()
        tip=p+d*sz
        twig=self.limb(p,tip,.0024,.001,Z*.053,3,3,.008,
                       (.144,.182,.041))
        n=self.rng.choice((4,5,5,6))
        tone=self.color(p,.108)
        for i in range(n):
            for s in (-1,1):
                t=.129+.755*(i+(.24 if s==1 else .051))/n
                root=along(twig,t)
                axis=(d*(.279+.594*t)+b*(s*u(.83,1.08))+Z*u(-.531,.649)).normalized()
                size=sz*u(.211,.316)
                self.blade(root,axis*size,Z*size*.131,size*u(.259,.354),
                           tint(tone,u(.73,1.13)+.106*t),True)
        self.blade(tip,d*(.238*sz)-Z*.017,Z*.012,sz*.071,tint(tone,1.115),True)

    def broadleaf(self):
        u=self.u
        willow=self.kind=='willow'
        h=self.h
        trunk=self.trunk(-Z*.4,h*.494,.488,self.wind*u(.63,1.28),16,True)
        self.roots(.49,trunk)
        # Split the main leader. Give each fork its own azimuthal sectors.
        primaries=[]
        for j in range(5):
            f=.47+j*.125
            p=along(trunk,f)
            a=self.phase+GOLD*j+u(-.37,.37)
            length=u(1.36,2.693)*(1.-.34*j/5)
            tip=p+ray(a)*length+Z*(h*u(.607,.80)-p.z)
            stem=self.limb(p,tip,u(.135,.253),.053,ray(a)*-.46+self.wind*.183,
                           10,11,.137)
            for k in range(2):
                root=along(stem,.514 if k==0 else 1.)
                az=a+(-1)**k*u(.27,1.145)
                reach=u(1.42,2.69) if k==0 else u(.861,1.772)
                lift=u(.51,1.621) if k==0 else u(.389,1.131)
                end=root+ray(az)*reach+Z*lift
                line=self.limb(root,end,.082,.016,Z*u(.095,.452)+ray(a)*-.164,
                               7,7,.08)
                primaries.append((line,az))
        for i,(arm,a) in enumerate(primaries):
            for j in range(7):
                t=.144+.856*j/6.
                p=along(arm,t)
                b=a+(-1)**j*u(.648,1.974)*(1.1-.43*t)
                q=p+ray(b)*u(.608,1.416)+Z*(u(-.431,.631) if willow else u(.059,1.12))
                stem=self.limb(p,q,.032,.008,Z*(.243 if willow else -.102)+
                               ray(b+.5*pi)*u(-.21,.21),5,5,.049)
                for k in range(5):
                    f=.236+k*.191
                    root=along(stem,f)
                    az=b+(-1)**k*u(.532,1.978)
                    top=root+ray(az)*u(.327,.804)+Z*u(.051,.557)
                    twig=self.limb(root,top,.011,.003,Z*(.11 if willow else -.017),3,4,.024)
                    if willow:
                        # Upper canopy keeps arching sun leaves even where
                        # pendulous growth is long enough to brush the water.
                        exposure=min(1.,hypot(top.x,top.y)/4.)
                        length=u(.92,3.37)+exposure*1.745
                        self.curtain(top,az,length)
                        if (k+j)%2==0:
                            self.curtain(twig[2],az+u(-1.48,1.48),length*u(.51,.89))
                        for f2 in range(6):
                            angle=az+f2*GOLD
                            self.blade(along(twig,(f2+.4)/6),ray(angle)*.169-Z*u(.01,.168),
                                       Z*.047,.022,self.color(top,.196))
                    else:
                        for g in range(self.count(6)):
                            self.compound(along(twig,(g+.9)/self.count(6)),az+g*GOLD,
                                          u(.284,.427)/sqrt(self.q))
        # Add upper, upright shoots across the light wells.
        for i in range(7):
            path,a=primaries[2*(i%5)+1]
            p=along(path,u(.22,.643))
            q=p+ray(a+2.21)*u(.52,1.24)+Z*u(.781,1.686)
            stem=self.limb(p,q,.032,.008,ray(a)*-.24,5,6,.042)
            for j in range(6):
                az=a+GOLD*j
                root=along(stem,.35+.13*j)
                end=root+ray(az)*u(.412,.817)+Z*u(.12,.548)
                twig=self.limb(root,end,.011,.003,Z*.11,3,4,.035)
                if willow:self.curtain(end,az,u(.86,2.259))
                else:
                    for l in range(4):self.compound(along(twig,(l+.85)*.25),az+l*GOLD,u(.32,.44))

    def bamboo(self):
        u=self.u
        for j in range(10):
            a=j*GOLD+self.phase
            base=ray(a)*u(.13,.883)-Z*.21
            h=self.h*u(.64,1.063)
            n=round(h/.31)
            r=u(.017,.043)
            bend=ray(a)*u(.139,.872)+self.wind*.306
            cane=[];radii=[]
            for i in range(n+1):
                t=i/n
                p=base+Z*(h*t)+bend*t**2.72+ray(a+1.7)*(.024*sin(t*7.48))
                width=r*(1-.72*t**1.989)
                cane.append(p);radii.append(width)
                if i and i<n:
                    self.sweep([p-Z*.011,p,p+Z*.008],[width,width+.004,width],8,
                               (.241,.273,.087))
            self.sweep(cane,radii,9,tint(self.wood,u(.63,1.14)))
            for k in range(round(n*.372),n+1):
                az=a+pi*k+u(-.528,.528)
                line=cane[k]
                end=line+ray(az)*u(.395,.87)+Z*u(.157,.671)
                stem=self.limb(line,end,.008,.0021,Z*u(.035,.16),5,4,.027)
                for i in range(4):
                    b=az+(-1)**i*u(.37,1.23)
                    root=along(stem,.295+.235*i)
                    tip=root+ray(b)*u(.159,.387)-Z*u(-.14,.17)
                    shoot=self.limb(root,tip,.004,.0011,Z*.045,3,3,.01)
                    tone=self.color(tip,.12)
                    for l in range(self.count(9)):
                        p=along(shoot,(l+.76)/self.count(9))
                        c=b+(-1)**l*u(.22,1.19)
                        d=ray(c)*u(.118,.236)-Z*u(-.106,.208)
                        self.blade(p,d,Z*u(.019,.057),u(.012,.024),
                                   tint(tone,u(.759,1.163)))

    def shrub(self):
        u=self.u
        for j in range(17):
            a=j*GOLD+self.phase
            p=ray(a)*u(.03,.169)-Z*.184
            end=ray(a)*u(.241,1.024)+Z*u(.352,1.287)
            main=self.limb(p,end,.022,.004,Z*.173-ray(a)*.158,5,5,.044)
            for k in range(6):
                az=a+(-1)**k*u(.42,1.67)
                start=along(main,.21+.154*k)
                tip=start+ray(az)*u(.138,.441)+Z*u(.096,.47)
                path=self.limb(start,tip,.007,.002,Z*.021,3,4,.027)
                for i in range(4):
                    b=az+i*GOLD
                    root=along(path,.29+.224*i)
                    top=root+ray(b)*u(.102,.236)+Z*u(-.039,.177)
                    twig=self.limb(root,top,.003,.0012,Z*.024,2,3,.007)
                    tone=self.color(top)
                    for f in range(self.count(9)):
                        d=ray(b+GOLD*f)*u(.049,.123)+Z*u(-.05,.083)
                        self.blade(along(twig,(f+.87)/self.count(9)),d,Z*.012,
                                   d.length*u(.218,.347),tint(tone,u(.719,1.232)),True)

    def reed(self):
        u=self.u
        for j in range(36):
            a=j*GOLD+self.phase
            p=ray(a)*u(.019,.658)-Z*.111
            h=u(.516,1.31)
            apex=p+Z*h+ray(a)*u(.051,.249)+self.wind*h*.18
            stalk=self.limb(p,apex,.0068,.0021,ray(a)*-.04,7,4,.009)
            for k in range(self.count(8)):
                b=a+GOLD*k
                y=ray(b)
                side=ray(b+pi*.5)
                start=along(stalk,.126+.736*k/self.count(8))
                length=u(.338,.713)
                width=u(.009,.024)
                drop=u(.32,.754)
                tone=self.color(start,.091)
                for i in range(8):
                    t=i/7
                    q=start+(y*(.577*t+.384*t*t)+Z*(.786*t-drop*t*t)
                           +self.wind*(.138*t*t))*length
                    arc=(side*cos(1.39*t)+Z*sin(t*1.39))*width*(1.-.985*t**1.46)
                    l=self.p(q-arc,tone,.66+.43*t)
                    self.p(q+Z*.004*(1-t),tone,.89+.47*t)
                    self.p(q+arc,tone,.74+.44*t)
                    if i:
                        self.quad(l-3,l,l+1,l-2)
                        self.quad(l-2,l+1,l+2,l-1)
                self.blades+=1
            if j%4==0 and h>.84:
                tip=apex+Z*.182+self.wind*.095
                self.sweep([apex,tip],[.0036,.001],4,(.391,.312,.137))
                for i in range(19):
                    t=i/20.
                    axis=ray(a+i*GOLD)
                    self.blade(apex.lerp(tip,t),Z*.07+axis*(.051*(1.-t)),
                               self.wind*.014,.009,(.362,.285,.133))

    def grow(self):
        if self.kind in ('pine','white','cypress'):self.conifer()
        elif self.kind in ('willow','locust'):self.broadleaf()
        elif self.kind=='bamboo':self.bamboo()
        elif self.kind=='reed':self.reed()
        else:self.shrub()

    def finish(self,name,seed):
        co=np.frombuffer(self.xyz,dtype='f4').reshape(-1,3)
        rgba=np.frombuffer(self.rgb,dtype='f4').reshape(-1,4)
        idx=np.frombuffer(self.f,dtype='i4')
        slots=np.frombuffer(self.slots,dtype='i4')
        assert len(co)==len(rgba) and len(idx)==3*len(slots)
        assert idx.min()>=0 and idx.max()<len(co) and np.isfinite(co).all()
        # Keep silhouettes and dimensions comparable between variants.
        scale=self.h*(1.+.043*sin(self.phase*3.11))/float(co[:,2].max())
        co*=scale
        np.clip(rgba,0.,1.,out=rgba)
        me=bpy.data.meshes.new(name)
        me.materials.append(skin(self.kind,True))
        me.materials.append(skin(self.kind,False))
        me.vertices.add(len(co));me.loops.add(len(idx));me.polygons.add(len(slots))
        me.vertices.foreach_set('co',co.ravel())
        me.loops.foreach_set('vertex_index',idx)
        me.polygons.foreach_set('loop_start',np.arange(0,len(idx),3,dtype='i4'))
        me.polygons.foreach_set('material_index',slots)
        me.polygons.foreach_set('use_smooth',np.ones(len(slots),dtype=bool))
        attr=me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        attr.data.foreach_set('color',rgba.ravel())
        me.color_attributes.active_color=attr
        me.update(calc_edges=True)
        me['Height']=float(co[:,2].max())
        me['Radius']=float(np.hypot(co[:,0],co[:,1]).max())
        me['Species']=self.kind
        me['Seed']=int(seed)
        me['Quality']=self.q
        me['Summer canopy']=VERSION
        return me


def make(kind,seed,quality=1.):
    if kind not in HEIGHT:raise ValueError(kind)
    q=round(max(.32,min(1.,float(quality))),3)
    key=f'Imperial.{kind}.{int(seed)}'+('' if q==1 else f'.q{q:g}')
    old=bpy.data.meshes.get(key)
    if old is not None and old.get('Summer canopy')==VERSION:return old
    plant=Tree(kind,int(seed),q)
    plant.grow()
    return plant.finish(key,seed)
