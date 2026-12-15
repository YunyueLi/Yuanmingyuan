# SPDX-License-Identifier: GPL-3.0-or-later
"""午马近景。保持原喷口、耳部方向、马鬃走向、石衣姿态与铜首总高。
在载入含十二辰的工程后调用 enhance()。全部形塑为局部三维网格。
"""
import sys
from math import pi, tau, sin, cos, exp, sqrt
from pathlib import Path
from types import FunctionType
from random import Random
import bpy
from mathutils import Vector as V

# All modelling dimensions below use the centimetre system of zodiac.py.
def specialize(fn, **borrow):
    """Run one survey function with local detail builders, without monkeypatching."""
    g = dict(fn.__globals__)
    g.update(borrow)
    return FunctionType(fn.__code__, g, fn.__name__, fn.__defaults__, fn.__closure__)

def gauss(x):
    return exp(-x*x)

def cheek(row, theta):
    y, w, a, b = row
    h = (b-a)*.5
    z = (b+a)*.5 + h*sin(theta)
    # The swell of the masseter stops short of the bony facial crest.
    d = (1.74*gauss((y-34.8)/6.5)*gauss((z-7.5)/7.9)
        +.61*gauss((y-22)/7.1)*gauss((z-10-.38*(y-22))/1.32)
        -.62*gauss((y-24.5)/6.8)*gauss((z-6-.38*(y-22))/2.)
        -.57*gauss((y-28.1)/3.69)*gauss((z-16.15)/2.36)
        +1.09*gauss((y-29.6)/5.35)*gauss((z-19.18-.12*(y-29.6))/1.98)
        +.42*gauss((y-13)/6.)*gauss((z-6.3-.22*(y-13))/1.4)
        +.42*gauss((y-6)/4.)*gauss((z-5.8)/1.79))
    x = (w + d)*cos(theta)
    z += (.57*gauss(x/3.4)*gauss((y-18)/10.5)
        -.42*gauss((abs(x)-4.4)/1.6)*gauss((y-21.1)/7.3))*max(0,sin(theta))
    return V((x,y,z))

def sample(y):
    rows=Z.PROFILES[6]
    j=next((j for j in range(9) if rows[j+1][0]>=y),8)
    a,b=float(j),j+1.
    for _ in range(10):
        k=(a+b)*.5
        if Z.spline(rows,k)[0]<y:a=k
        else:b=k
    return Z.spline(rows,(a+b)*.5)

def side_pt(side,y,z,lift=0):
    from math import asin
    row=sample(y)
    t=asin(max(-.999,min(.999,(2*z-row[2]-row[3])/(row[3]-row[2]))))
    p=cheek(row,t)
    return V((side*(p.x+lift),y,z))

def fuse(m,mat,pitch,steps):
    # OpenVDB union on the substratum only. Engraving is laid on after fairing.
    import numpy as np
    mesh=bpy.data.meshes.new('合模')
    mesh.from_pydata(m.v,[],m.f);mesh.update()
    obj=bpy.data.objects.new('合模',mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    mesh.remesh_voxel_size=pitch;mesh.remesh_voxel_adaptivity=0.
    if 'FINISHED' not in bpy.ops.object.voxel_remesh():raise ValueError('合模失败')
    me=obj.data
    xyz=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
    ed=np.empty((len(me.edges),2),'i');me.edges.foreach_get('vertices',ed.ravel())
    i,j=ed.T
    ix=np.r_[i,j];jx=np.r_[j,i];den=np.bincount(ix,minlength=len(xyz)).clip(min=1)[:,None]
    for _ in range(steps):
        adj=np.column_stack([np.bincount(ix,weights=a[jx],minlength=len(xyz)) for a in xyz.T])
        xyz+=.68*(adj/den-xyz)
    m.__init__();m.v=xyz.tolist()
    for poly in me.polygons:m.face(mat,tuple(poly.vertices),True)
    print('FAIRING',len(xyz),len(m.f),flush=True)
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(me)

def skull(m,i):
    rows=Z.PROFILES[i]
    Z.surface(m,Z.CU,[[cheek(row,k*tau/152) for k in range(152)] for row in Z.curve(rows,16)],True)
    # The neck sinks into the inside of the stone socket. Slightly visible
    # tendons rise forward of the mane and die away below the ramus.
    rings=[]
    for z,y,w,d in Z.curve([(-16,30,10.4,10.9),(-11.3,30,12.2,12.4),(-8,30.7,12.39,13.41),
                              (-4.4,33.4,12.13,14.9),(.8,36.6,12.51,14.19),(9,38.5,9.4,10.2)],7):
        A=[]
        for k in range(96):
            t=tau*k/96
            s=.21*cos(12*t-.16*z)+.44*cos(6*t+.19*z)
            A.append(((w+s)*cos(t),y+(d+s)*sin(t),z))
        rings.append(A)
    Z.surface(m,Z.CU,rings)
    jaw=[(3.67,1.3,-5.52,-4.4),(4.79,4.5,-7.34,-3.5),(7.5,6.4,-8.17,-2.9),
         (11.,7.26,-7.65,-1.91),(16.,8.21,-7.08,1.71),(24.,9.47,-5.51,6.54),
         (30.9,10.11,-2.62,10.38),(37.87,6.,1.33,15.7)]
    Z.surface(m,Z.CU,[[Z.coord(row,tau*n/88) for n in range(88)] for row in Z.curve(jaw,9)],True)
    fuse(m,Z.CU,.189,14)
    rng=Random(162018)
    for side in (-1,1):
        # Raised facial vein and the broad shallow relief beside the jaw.
        def stripe(knots,r,mat):
            pts=Z.curve(knots,5)
            pp=[side_pt(side,y,z,-.018) for y,z in pts]
            Z.stroke(m,mat,pp,[.018+r*sin(pi*j/(len(pp)-1))**.82 for j in range(len(pp))],8,1)
        stripe([(9.22,6.94),(14.,6.77),(17.46,6.92),(20.,7.93),(22.4,10.62),(23.85,12.15),(25.8,13.81)],.158,Z.CU)
        stripe([(16.19,6.84),(17.1,6.47),(18.24,5.41),(19.3,4.67)],.085,Z.CU)
        stripe([(21.2,3.27),(23.64,4.05),(25.8,5.12),(27.62,7.81),(30.84,9.42),(34.71,9.79)],.32,Z.CU)
        # Short, directional incisions vary in length and follow each patch.
        # The fine line is embedded at its root rather than suspended over it.
        for patch in range(3):
            count=(76,80,34)[patch]
            for k in range(count):
                u=(k+.5+rng.uniform(-.24,.24))/count
                a=(2.47,5.21,4.07)[patch]+.57*u+rng.uniform(-.31,.29)
                t=(1.42,.12,1.45)[patch]-(1.79,1.29,.78)[patch]*u
                length=rng.uniform(.6,1.63)
                rr=rng.uniform(.018,.032)
                P=[];R=[]
                for j in range(12):
                    v=j/11
                    q=cheek(Z.spline(rows,a+v*length),
                        t-(.14,.47,.13)[patch]*v+.04*sin(5.3*v+u))
                    q.x*=side
                    P.append(q)
                    R.append(.008+rr*(sin(pi*v)**.84))
                Z.stroke(m,Z.DARK if k%4 else Z.CU,P,R,5,1)

def eye(m,i,side):
    # Relief of the eye: sloping canthi, almond-shaped lids and a gently
    # convex polished pupil, all fitted to the side of the skull.
    def P(t,u,h=0):
        y=28.33+3.04*t
        z=16.13+.36*t+u
        return side_pt(side,y,z,h)
    def ring(w,b,h,n=64):
        return [P(w*cos(t),b*sin(t)*(.74+.26*abs(sin(t))),h)
                for t in (tau*j/n for j in range(n))]
    Z.surface(m,Z.CUT,[ring(*v) for v in [(1.29,2.55,-.57),(1.19,2.32,.12),(.945,1.89,.46),(.84,1.44,.39)]],side<0)
    Z.surface(m,Z.EYE,[ring(*v) for v in [(.987,1.79,.28),(.88,1.49,.72),
                (.64,1.21,1.18),(.44,.83,1.38),(.13,.32,1.46),(.032,.076,1.468)]],side<0)
    for j in (-1,1):
        for n in range(3):
            path=[];r=[]
            for k in range(42):
                t=k/41;w=sin(pi*t)
                path.append(P((2*t-1)*(1.2+.17*n),j*((1.69+.57*n)*w**1.32+.08*n),
                           -.21+(.97-.19*n)*w**.55))
                r.append(.036+(.295,.175,.087)[n]*(w**.7)*(1.12 if j>0 else .91))
            Z.stroke(m,(Z.HIGH,Z.CU,Z.DARK)[n],path,r,9,1)
    Z.surface(m,Z.DARK,[ring(*v) for v in [(.405,.71,1.26),(.384,.58,1.416),(.28,.41,1.486),(.05,.12,1.515)]],side<0)
    for j in range(3):
        path=[P(1.1+.76*t/12,.33+j*.16+(j-1)*t/19,-.042-.106*(t/12)**3) for t in range(13)]
        Z.stroke(m,Z.CU,path,[.04+.091*sin(pi*t/12) for t in range(13)],6,1)

def lock(m,path,width,col=None,n=4):
    # Each lock is a sectioned casting, with ridges chased longitudinally.
    # The radii and rotation of the grooves follow the changing section.
    w=(.72,1.,.81,.58,.33,.031)
    C=Z.curve([(*p,r*width) for p,r in zip(path,w)],7)
    pts=[V(row[:3]) for row in C]
    count=64; A=None;rings=[]
    phase=1.74*path[0][0]+path[-1][1]
    for k,o in enumerate(pts):
        u=k/(len(pts)-1)
        N=(pts[min(len(pts)-1,k+1)]-pts[max(0,k-1)]).normalized()
        if A is None:A=N.orthogonal().normalized()
        A=(A-N*N.dot(A)).normalized();B=N.cross(A)
        R=max(.028,C[k][3])
        ring=[]
        for j in range(count):
            t=tau*j/count
            a=t+.19*u+.1*sin(4.45*u+phase)
            q=.068*cos(7*a+phase)+.035*cos(13*a+phase)+.014*sin(21*a+.09*phase)
            ring.append(o+(A*cos(t)+.806*B*sin(t))*R*(1.+q))
        rings.append(ring)
    Z.surface(m,col or Z.CU,rings)

def plumage(m,i):
    specialize(Z.plumage,lock=lock)(m,i)
    # Chased longitudinal flutes continue around the outside of the nape.
    for side in (-1,1):
        for j in range(13):
            u=j/12
            sign=side
            lock(m,[(sign*(7+u),38+3*u,16.2-7*u),
                (sign*(11.91-.75*u),40.8+1.65*u,14.8-8*u),
                (sign*(10.9+.96*sin(j)),44.8+2.05*u,9.8-11*u),
                (sign*(10.1+1.9*sin(j)),47.4+4.4*u,5.9-12.1*u),
                (sign*(10.2-1.7*u),49.63+7.41*u,2.24-9.7*u),
                (sign*(9.2-3*u),49.79+11*u,-2.5-9.5*u+.93*sin(4.2*j))],
                1.97-.39*u,Z.DARK if j%4==2 else Z.CU)
def ear(m,side,control):
    curves=Z.curve(control,11)
    rings=[]
    for i,(x,y,z,r,d) in enumerate(curves):
        o=V((x,y,z))
        tangent=V(curves[min(i+1,len(curves)-1)][:3])-V(curves[max(0,i-1)][:3])
        wide=V((tangent.z,0,-tangent.x)).normalized()
        Q=[]
        for j in range(64):
            t=tau*j/64
            q=cos(t)
            # Wide secondary fold in the concha and a rolled rim.
            h=(.39*sin(t)-.84*q*q+.16*gauss((q+.37)/.19)*max(0.,-sin(t)))
            p=o+V((0,d*h,0))+wide*q*r;p.x*=side;Q.append(p)
        rings.append(Q)
    Z.surface(m,Z.CU,rings,side<0)
    for j in (0,32):
        Z.stroke(m,Z.HIGH,[q[j] for q in rings],[.07+.24*sin(pi*i/(len(rings)-1)) for i in range(len(rings))],9,1)
    for j in range(38,58,2):
        k=11+(j*7)%16
        Z.stroke(m,Z.CU,[q[j] for q in rings[1:1+k]],[.013+.085*sin(pi*i/(k-1)) for i in range(k)],6,1)

def mouth(m,i):
    # The original pipe and fitting are retained. The lower jaw, muzzle and
    # rolled nostrils get a finer section and larger facial transitions.
    Z.ell(m,Z.CORE,(0.,10,-.27),5.1,3.2,4.11,36,23)
    Z.socket(m,(0,1.85,-.27),(0,-1,.25),3.18,3.16,6,.35,Z.DARK,56)
    for s in (-1,1):
        Z.stroke(m,Z.CU,[(s*1.9,1.71,4.16),(s*5.84,3.81,3.76),
                         (s*7.18,8.21,3.44),(s*7.39,12.63,.6),(s*8.12,15.4,1.4)],
                         [.41,1.23,1.44,1.16,.09],18,7)
        Z.stroke(m,Z.CU,[(0,4.21,-4.31),(s*3.92,5.31,-3.72),(s*6.65,7.98,-2.91),
                   (s*7.51,11.36,-1.48),(s*8.04,14,.81)],[.58,.78,.88,1.02,.41],16,7)
        Z.stroke(m,Z.HIGH,[(s*.21,-1.1,5.27),(s*1.43,-.76,4.62),(s*4.88,.43,4.89),
              (s*7.52,2.76,5.46),(s*8.77,6.82,5.29)],[.091,.52,.61,.53,.041],13,6)
        for j in range(3):
            Z.ell(m,Z.TEETH,(s*(3.6+.78*j),7.64+j*.84,-3.26),.511,.625,.978,16,11)
        centre=V((s*5.27,3.39,10.61))
        N=V((s*.68,-.57,.92)).normalized()
        U,_,W=Z.oriented(N)
        def nostril(r,h):
            A=[]
            for j in range(56):
                t=tau*j/56; sx=cos(t);sy=sin(t)
                x=1.47*sx*(1.-.19*sy)+s*.57*sy
                z=2.32*sy
                A.append(centre+N*(h+.12*sy)+U*(r*x)+W*(r*z))
            return A
        # Turn progressively into a true recess, shading only the throat dark.
        rings=[nostril(*v) for v in [(2.06,-1.66),(1.99,-.45),(1.81,.77),
             (1.57,1.72),(1.34,2.28),(1.16,2.36),(1.,2.14),(.901,1.59),(.854,.93),(.73,-.16)]]
        Z.surface(m,Z.CU,rings[:5],caps=False)
        Z.surface(m,Z.HIGH,rings[4:7],caps=False)
        Z.surface(m,Z.DARK,rings[6:8],caps=False)
        Z.surface(m,Z.CORE,rings[7:],caps=False)
        k=m.verts(rings[-1]);m.face(Z.CORE,tuple(range(k,k+56)))
        for j in range(3):
            origin=nostril(1.8+.051*j,.49-.27*j)
            Z.stroke(m,Z.CU,origin[0:25],[.02+.08*sin(pi*n/24) for n in range(25)],7,1)

def chisel(m,col,pts,radii,n=6,res=3,aspect=1,axis=None):
    # The original independent shoulder, elbow and hem cords can break free
    # of the robe at their tips. Integrate the relief in the sleeve itself.
    if n==8 and col==Z.PALE and len(pts) in (5,6):return
    if n!=22 or col!=Z.PALE:
        return Z.stroke(m,col,pts,radii,max(n,10),max(res,3),aspect,axis)
    C=Z.curve([(*p,r) for p,r in zip(pts,radii)],16)
    P=[V(v[:3]) for v in C];A=None;Q=[]
    for k,o in enumerate(P):
        t=k/(len(P)-1)
        N=(P[min(k+1,len(P)-1)]-P[max(k-1,0)]).normalized()
        if A is None:A=N.orthogonal().normalized()
        A=(A-N*A.dot(N)).normalized();B=N.cross(A)
        ring=[]
        for j in range(96):
            a=tau*j/96
            # Folds originate at the shoulder or knee and curl into the joint.
            q=t+.038*cos(a-.88)+.019*sin(a*2+4*t)
            D=.41*cos(7*a+.74*sin(t*5.6))+.19*sin(12*a+2*t)
            for i,y in enumerate([.154,.239,.335,.411,.497,.592,.677,.785,.879]):
                d=q-y-.032*sin(a*2+t*4+i*.67)
                f=.62+.38*cos(a-.81*i+1.6*t)
                D+=f*(1.09*gauss(d/.033)-.64*gauss((d-.032)/.017))
            D*=1.42*sin(pi*t)**.55
            ring.append(o+(A*cos(a)+B*aspect*sin(a))*(C[k][3]+D))
        Q.append(ring)
    Z.surface(m,col,Q)

def robe():
    # Use the original right-hand-over-left garment and lapels of the horse.
    stone=Z.Mesh()
    def base(m,col,rows,*a,**kw):
        target=stone if col==Z.PALE and len(rows[0])==104 else m
        Z.surface(target,col,rows,*a,**kw)
    def sleeve(m,col,pts,radii,n=6,res=3,aspect=1,axis=None):
        if n==22 and pts[0][2]>60:
            chisel(stone,col,pts,radii,n,res,aspect,axis)
        else:chisel(m,col,pts,radii,n,res,aspect,axis)
    m=specialize(Z.robe,stroke=sleeve,surface=base)(1)
    fuse(stone,Z.PALE,.468,15)
    offset=len(m.v);m.v.extend(stone.v)
    for f in stone.f:m.face(Z.PALE,tuple(v+offset for v in f),True)
    # The running border is shallow, in white stone. Its two edge beads
    # follow the changing diameter of the collar and sink into the return.
    def bead(z,r,d,mat):
        pts=[(r*cos(a),r*sin(a)-1.8,z) for a in (j*tau/192 for j in range(193))]
        Z.stroke(m,mat,pts,d,8,1)
    bead(94.92,18.70,.12,Z.RIM)
    bead(97.04,18.67,.105,Z.RIM)
    bead(99.33,17.89,.126,Z.PALE)
    bead(101.89,16.89,.10,Z.RIM)
    for j in range(48):
        a=tau*j/48
        Z.ell(m,Z.RIM,(18.71*cos(a),18.71*sin(a)-1.8,95.97),.257,.257,.269,10,6)
        # The crests of waterleaf forms tuck into both turned fillets.
        for s in (-1,1):
            pts=[];radii=[]
            for k in range(13):
                t=k/12
                theta=a+s*.0617*sin(pi*t/2)**1.08
                z=99.47+1.96*t
                r=17.89-.872*t
                pts.append((r*cos(theta),r*sin(theta)-1.8,z))
                radii.append(.05+.075*sin(pi*t))
            Z.stroke(m,Z.PALE,pts,radii,7,1)
    from math import atan2
    def drape(v):
        x,y,z=v;a=atan2(y+1.8,x)
        # Lower the front of the placket. Keep the socket around the neck.
        w=max(0,min(1,(z-81.)/12.))
        s=w*w*(3-2*w)
        dip=max(0,-sin(a))
        r=1+s*(-.044+.018*cos(a*3)+.015*sin(5*a+.32*(z-90)))
        z-=s*(1.1+2.42*dip**4+1.06*cos(2*a+.54)+.43*sin(4*a))
        return x*r*.01,((y+1.8)*r-1.8)*.01,z*.01
    m.v=[drape(v) for v in m.v]
    return m

# Material colours in display sRGB. The three polished values form the
# highlight rolloff. Small, discontinuous patches of copper salts are matte.
def finish(tag,base,rough,metal,coat,oxide=1.):
    name='午马近景  '+tag
    old=bpy.data.materials.get(name)
    if old:return old
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    graph=mat.node_tree
    mat.diffuse_color=(*Z.rgb(base),1)
    mat.metallic=metal;mat.roughness=rough
    N=graph.nodes; wire=graph.links.new
    bs=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    bs.location=(840,120)
    next(n for n in N if n.type=='OUTPUT_MATERIAL').location=(1150,200)
    def node(kind,x,y):
        a=N.new('ShaderNode'+kind);a.location=(x,y);return a
    def feed(value,sock):
        if isinstance(value,(float,int,tuple)):sock.default_value= (value,value,value,1.0) if sock.type=="RGBA" and isinstance(value,(float,int)) else value
        else:wire(value,sock)
    def mix(x,y,amount,base,over,op='MIX'):
        q=node('MixRGB',x,y);q.blend_type=op
        feed(amount,q.inputs[0]);feed(base,q.inputs[1]);feed(over,q.inputs[2])
        return q.outputs[0]
    def remap(x,y,a,lo,hi,u,v):
        n=node('MapRange',x,y);n.clamp=True
        for i,c in enumerate((a,lo,hi,u,v)):feed(c,n.inputs[i])
        return n.outputs[0]
    tc=node('TexCoord',-1590,0).outputs['Object']
    def noise(scale,y,detail=4,aspect=None):
        coord=tc
        if aspect:
            v=node('VectorMath',-1390,y);v.operation='MULTIPLY'
            wire(tc,v.inputs[0]);v.inputs[1].default_value=aspect
            coord=v.outputs[0]
        n=node('TexNoise',-1180,y)
        wire(coord,n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.68
        return n.outputs[0]
    def bump(x,y,height,dist,strength,prev=None):
        n=node('Bump',x,y)
        n.inputs['Strength'].default_value=strength
        n.inputs['Distance'].default_value=dist
        wire(height,n.inputs['Height'])
        if prev is not None:wire(prev,n.inputs['Normal'])
        return n.outputs[0]
    def tint(t):
        return tuple(min(1,v*t) for v in Z.rgb(base))+(1.,)
    # Avoid large contrast fluctuations on lit and shadowed areas.
    if metal:
        broad=noise(9.,960,5)
        pits=noise(165.,540,3)
        flow=noise(32.,160,5,(1.,1.,.29))
        grain=noise(840.,-220,3)
        polish=noise(671.,-580,2,(1.,.26,1.))
        brown=mix(-590,930,remap(-900,990,broad,.24,.78,0.,1.),tint(.56),tint(1.36))
        fleck=mix(-590,700,.29,flow,pits)
        pat=remap(-330,690,fleck,.54,.676,0.,.84*oxide)
        color=mix(-75,840,pat,brown,(*Z.rgb('427466'),1.))
        color=mix(136,825,.16,color,grain,'MULTIPLY')
        wire(remap(210,520,pat,0.,1.,metal,.19),bs.inputs['Metallic'])
        roughness=remap(-120,412,polish,.28,.75,max(.11,rough-.097),rough+.14)
        roughness=mix(106,272,pat,roughness,.71)
        # A water-worn lower lip, using distance to the real outlet centre.
        q=node('VectorMath',-686,-376);q.operation='DISTANCE'
        wire(tc,q.inputs[0]);q.inputs[1].default_value=(0,-.304,1.115)
        wet=remap(-399,-320,q.outputs['Value'],.045,.179,1.,0.)
        roughness=mix(361,298,wet,roughness,max(.16,rough-.122))
        normal=bump(-562,-56,pits,.00036,.48*oxide+.064)
        normal=bump(-240,-36,grain,.000107,.5*oxide+.09,normal)
        normal=bump(49,-147,polish,.000039,.27,normal)
        wire(remap(363,-66,wet,0.,1.,coat,min(.59,coat+.258)),bs.inputs['Coat Weight'])
        bs.inputs['Coat Roughness'].default_value=.174
    else:
        broad=noise(6.,826,4,(1.,1.,.54))
        flecks=noise(65.,403,5)
        tooth=noise(627.,-89,3)
        cut=noise(316.,-501,2,(1.1,.9,.235))
        color=mix(-621,813,remap(-879,810,broad,.27,.74,0.,1.),tint(.674),tint(1.09))
        color=mix(-329,727,.21,color,flecks,'MULTIPLY')
        roughness=remap(-607,411,flecks,.24,.8,rough-.155,rough+.11)
        normal=bump(-616,-25,tooth,.00048,.52)
        normal=bump(-321,-59,cut,.00028,.37,normal)
        # Reuse the embedded masonry scan at a finer pitch, with restrained
        # relief so that the carving stays clean under direct sunlight.
        src=bpy.data.node_groups.get('表面  ashlar')
        if src:
            key='午马近景  汉白玉石理'
            scan=bpy.data.node_groups.get(key)
            if not scan:
                scan=src.copy();scan.name=key
                for a in scan.nodes:
                    if a.type=='BUMP':
                        a.inputs['Strength'].default_value=.31
                        a.inputs['Distance'].default_value=.000421
                    if a.type=='VECT_MATH' and a.operation=='SCALE':
                        a.inputs['Scale'].default_value=1/.433
            group=N.new('ShaderNodeGroup');group.node_tree=scan;group.location=(291,555)
            for k,c in enumerate((color,roughness,normal)):wire(c,group.inputs[k])
            color,roughness,normal=(group.outputs[j] for j in range(3))
        bs.inputs['Metallic'].default_value=0
        bs.inputs['Coat Weight'].default_value=coat
        bs.inputs['Coat Roughness'].default_value=.36
    for c,key in [(roughness,'Roughness'),(color,'Base Color'),(normal,'Normal')]:
        wire(c,bs.inputs[key])
    return mat

def enhance():
    """Refresh the horse and its individual stone robe. Return their objects."""
    global Z
    head=bpy.data.objects.get('铜兽首  午马')
    body=bpy.data.objects.get('石衣  午马')
    if not head or not body:
        raise RuntimeError('场景缺少 27  海晏堂  十二辰 的午马铜首或石衣')
    if head.get('细雕版本')==3 and body.get('细雕版本')==3:
        return head,body
    source=Path(bpy.data.filepath).resolve().parents[1]/'source'
    if (source/'zodiac.py').exists() and str(source) not in sys.path:sys.path.insert(0,str(source))
    import zodiac as Z
    plume=plumage
    face=specialize(Z.head,skull=skull,eye=eye,mouth=mouth,ear=ear,plumage=plume)(6)
    drape=robe()
    recipes={
        Z.CU:('红铜','825139',.346,.876,.089,.93),
        Z.HIGH:('磨亮铜棱','A56848',.266,.904,.174,.52),
        Z.DARK:('栗铜','72472F',.38,.86,.093,.97),
        Z.CUT:('沉铜','4E3224',.42,.756,.085,1.),
        Z.CORE:('管内暗铜','231C18',.627,.42,.045,.87),
        Z.EYE:('磨铜眼','542E1C',.213,.87,.286,.21),
        Z.TEETH:('铜牙','AE8157',.312,.86,.17,.45),
        Z.PALE:('白石','DFD7C6',.575,0.,.042),
        Z.RIM:('细磨石','ECE4D3',.471,0.,.079),
        Z.SHADE:('阴刻石','BDB09C',.662,0.,.021),
        Z.BASE:('青石','BCB29F',.695,0.,.013)}
    result=[]
    for ob,m in [(head,face),(body,drape)]:
        for original in m.ms:
            if original not in recipes:raise ValueError(original.name)
        me=bpy.data.meshes.new(ob.name+'  近景雕刻')
        me.from_pydata(m.v,[],m.f)
        for original in m.ms:me.materials.append(finish(*recipes[original]))
        me.polygons.foreach_set('material_index',m.mi)
        me.polygons.foreach_set('use_smooth',m.sm)
        me.update()
        result.append((ob,me))
    for ob,me in result:
        old=ob.data
        ob.data=me
        # Existing six shared robe instances keep their original mesh.
        if not old.users:bpy.data.meshes.remove(old)
        ob['细雕版本']=3
        Z.pigment(ob)
        print('HORSE',ob.name,len(me.vertices),len(me.polygons),flush=True)
    bpy.context.view_layer.update()
    source=head.matrix_world@Z.PORT
    if (V(Z.palace.jets()[6][0])-source).length>.00028:
        raise RuntimeError('马首与原喷口位置不符')
    print('HORSE PORT',tuple(source),flush=True)
    return head,body
