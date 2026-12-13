# SPDX-License-Identifier: GPL-3.0-or-later
"""Linked, low-overhead woodland for the landscape outside Wanfang Anhe.
Run inside Blender with project root on sys.path. See research/三园林地.md.
"""
from array import array
from collections import Counter
from math import pi, tau, cos, sin, atan2, hypot, sqrt, floor
from random import Random
import bpy
import numpy as np
from mathutils import Vector
from atlas import terrain

LABEL='14  三园  林木'
TYPES=('柳岸','坡松','疏槐','松柏','桃林')
# All pigment samples are in linear light. Variance occurs at branch, tuft and
# vertex scale, so individual clusters read in either Cycles or a web viewer.
SWATCH={
 '松':(.027,.074,.031),'柏':(.033,.081,.045),
 '槐':(.074,.137,.037),'柳':(.123,.209,.049),
 '桃':(.093,.157,.038),'地被':(.102,.146,.028)}
Z=Vector((0,0,1))
def _dir(a):
    return Vector((cos(a),sin(a),0))
def _shade(rgb,f):
    return (rgb[0]*f,rgb[1]*f,rgb[2]*f)

class _Geometry:
    def __init__(self):
        self.points=[]
        self.pigment=array('f')
        self.faces=[]
    def point(self,p,col):
        self.points.append(tuple(p));self.pigment.extend((*col,1.))
        return len(self.points)-1
    def ring(self,ring1,ring2):
        n=len(ring1)
        for i in range(n):
            j=(i+1)%n
            self.faces.append((ring1[i],ring1[j],ring2[j],ring2[i]))
    def wood(self,path,radii,col,n=4):
        right=None
        for j,(pt,r) in enumerate(zip(path,radii)):
            axis=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
            if right is None:right=axis.orthogonal().normalized()
            cross=axis.cross(right).normalized()
            right=cross.cross(axis)
            ring=[self.point(pt+r*(right*cos(i*tau/n)+cross*sin(i*tau/n)),
                             _shade(col,.73+.47*j/len(path)+.14*sin(i*2.7))) for i in range(n)]
            if j:self.ring(prev,ring)
            else:self.faces.append(tuple(reversed(ring)))
            prev=ring
        self.faces.append(tuple(ring))
    def tuft(self,o,kind,tint,r,h,az,rng,n=7,small=False):
        # Organic off-axis closed volumes with a serrated skirt, never cards.
        u=rng.uniform
        pine=kind=='松';willow=kind=='柳'
        delta=_dir(az)
        bottom=self.point(o-Z*h*.41,_shade(tint,.38))
        jag=[u(.85,1.23) if i%2 else u(.51,.91) for i in range(n)]
        prev=None
        bands=[(.0,.97,.79),(.64,.71,1.09)] if small else [
            (-.175,1.12,.69),(.593,.82,1.12)]
        for j,(lift,width,value) in enumerate(bands):
            ring=[]
            for i in range(n):
                a=az+(i+.33*j+u(-.169,.169))*tau/n
                lateral=_dir(a)
                lateral.y*=.85
                dr=r*width*jag[i]*u(.89,1.09)
                z=h*(lift+u(-.291,.244))
                if willow and not j:z-=h*u(.278,.93)
                if pine:z+=h*.297*cos(a-az)
                pos=o+dr*lateral+Z*z+delta*r*lift*.339
                ring.append(self.point(pos,_shade(tint,value*u(.47,1.43))))
            if prev is None:
                for i in range(n):self.faces.append((bottom,ring[(i+1)%n],ring[i]))
                skirt=ring
            else:self.ring(prev,ring)
            prev=ring
        top=self.point(o+delta*(r*.231)+Z*h*u(.705,1.0),_shade(tint,1.14))
        for i in range(n):self.faces.append((top,prev[i],prev[(i+1)%n]))
        if not small:
            # Tapered hanging shoots and broken skirts avoid a sphere silhouette.
            for i in range(0,n,1 if willow else 2):
                a=skirt[i];b=skirt[(i+1)%n]
                p,q=Vector(self.points[a]),Vector(self.points[b])
                tip=p.lerp(q,.52)
                tip+=((tip-o)*u(.38,.64)+Z*u(-.14,.45)) if not willow else delta*r*.15-Z*u(.69,1.659)
                idx=self.point(tip,_shade(tint,u(.51,1.12)))
                self.faces.append((a,b,idx))
            for i in range(0,n,3):
                a=prev[i];b=prev[(i+1)%n]
                p,q=Vector(self.points[a]),Vector(self.points[b])
                tip=p.lerp(q,u(.17,.83))
                tip+=((tip-o)*u(.18,.66)+_dir(az+i*1.09)*r*.26)
                idx=self.point(tip,_shade(tint,u(.72,1.42)))
                self.faces.append((b,a,idx))
    def tree(self,x,y,kind,scale,seed,groundcover=False):
        s=Random(seed);u=s.uniform
        p=Vector((x,y,0))
        pine=kind=='松';willow=kind=='柳';cypress=kind=='柏'
        h={'松':13.3,'柏':10.75,'槐':11.65,'柳':9.82,'桃':6.96}[kind]*scale
        spread={'松':.348,'柏':.174,'槐':.413,'柳':.445,'桃':.484}[kind]*h
        radius=h*u(.018,.027)
        tint=_shade(SWATCH[kind],u(.76,1.28))
        bark=(.096,.053,.029) if pine else (.07,.048,.032)
        lean=_dir(u(0,tau))*h*u(.011,.115)
        if willow:lean.y=-abs(lean.y)-.41
        def stem(t):
            return p+lean*t+Z*h*t+_dir(seed%97)*(.24*sin(pi*t))
        base=p-Z*1.28
        trunk=[base,stem(.075),stem(.335),stem(.572),stem(.812)]
        self.wood(trunk,[radius*1.19,radius,radius*.82,radius*.58,radius*.18],bark,5)
        count=5 if not cypress else 4
        for i in range(count):
            f=i/(count-1)
            az=seed*.83+2.4*i+u(-.27,.27)
            a=_dir(az)
            z=.39+.325*f if pine else .456+.221*f if not cypress else .23+.412*f
            # Interpolate on the actual segmented bole, including at its lean.
            levels=(.075,.335,.572,.812)
            z0=z-.136
            seg=next(j for j in range(3) if z0<=levels[j+1])
            start=trunk[seg+1].lerp(trunk[seg+2],(z0-levels[seg])/(levels[seg+1]-levels[seg]))
            arm=spread*u(.496,.745)*(1-.385*f if pine else 1.)
            if cypress:arm*=.64
            end=stem(z)+a*arm+Z*h*u(-.023,.048)
            self.wood([start,end],[radius*(.43-.16*f),radius*.12],bark,3)
            r=spread*u(.487,.692)
            rise=r*(.405 if pine else .89 if willow else 2.24 if cypress else .795)
            self.tuft(end,kind,_shade(tint,.762+.331*f),r,rise,az,s,7 if not willow else 6)
        self.tuft(trunk[-1],kind,_shade(tint,1.07),spread*.578,h*(.122 if pine else .192),
                  u(0,tau),s,7)
        if groundcover:
            # Small, low outgrowths and clustered blades at the anchored root.
            for j in range(3):
                az=u(0,tau)
                pt=p+_dir(az)*u(.61,1.64)+Z*.093
                col=_shade(SWATCH['地被'],u(.71,1.26))
                self.tuft(pt,'地被',col,u(.79,1.77),u(.77,1.84),az,s,5,True)
                for k in range(7):
                    q=_dir(az+.8*k)
                    center=p+q*u(.46,1.33)-Z*.32
                    across=q.cross(Z)*u(.043,.122)
                    ind=self.point(center-across,_shade(col,.42))
                    self.point(center+across,_shade(col,.42))
                    self.point(center+Z*u(.54,1.19)+q*u(.24,.58),_shade(col,1.48))
                    self.faces.append((ind,ind+1,ind+2))
    def finish(self,name,material):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.points,[],self.faces,shade_flat=False)
        mesh.materials.append(material)
        pg=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        pg.data.foreach_set('color',self.pigment)
        mesh.color_attributes.active_color=pg
        mesh.update()
        return mesh

def _material():
    name='林地  随枝明暗'
    cached=bpy.data.materials.get(name)
    if cached:return cached
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    mat.diffuse_color=(.067,.124,.035,1.)
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    col=tree.nodes.new('ShaderNodeVertexColor')
    col.layer_name='Pigment';col.location=(-320,265)
    # Fine-scale lacunae depend on object coordinates, never the camera or an
    # image. Keep the envelope geometry intact for navigation and plain exports.
    link=tree.links.new
    def node(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind);n.location=(x,y)
        return n
    col.location=(-1050,185)
    xyz=node('TexCoord',-1350,-160)
    noise=node('TexNoise',-1060,-120)
    noise.inputs['Scale'].default_value=6.43
    noise.inputs['Detail'].default_value=4
    noise.inputs['Roughness'].default_value=.693
    link(xyz.outputs['Object'],noise.inputs[0])
    tint=node('ValToRGB',-668,-78)
    for step,pos,value in zip(tint.color_ramp.elements,(.383,.688),(.169,1.593)):
        step.position=pos;step.color=(value,value,value,1.)
    link(noise.outputs[0],tint.inputs[0])
    mix=node('MixRGB',-272,228);mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.95
    link(col.outputs[0],mix.inputs[1]);link(tint.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    split=node('SeparateColor',-855,514)
    link(col.outputs[0],split.inputs[0])
    foliage=node('Math',-574,548);foliage.operation='GREATER_THAN'
    link(split.outputs[1],foliage.inputs[0]);link(split.outputs[0],foliage.inputs[1])
    cut=node('Math',-578,-288);cut.operation='LESS_THAN'
    link(noise.outputs[0],cut.inputs[0]);cut.inputs[1].default_value=.471
    opacity=node('Math',-289,467);opacity.operation='MULTIPLY'
    link(foliage.outputs[0],opacity.inputs[0]);link(cut.outputs[0],opacity.inputs[1])
    inv=node('Math',-61,420);inv.operation='SUBTRACT'
    inv.inputs[0].default_value=1.
    link(opacity.outputs[0],inv.inputs[1]);link(inv.outputs[0],bs.inputs['Alpha'])
    bump=node('Bump',-270,-116);bump.inputs['Distance'].default_value=.106
    bump.inputs['Strength'].default_value=.66
    link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=.728
    bs.inputs['IOR'].default_value=1.36
    return mat

def _pattern(kind,j):
    """Local offsets and species. The first tree always roots at the pivot."""
    s=Random(871*kind+541*j+81);u=s.uniform
    species=('柳柳柳桃','松松松柏槐','槐槐槐松桃','柏柏柏松','桃桃桃槐')[kind]
    positions=[(0.,0.)]
    if kind==0:
        positions.extend([(u(4.3,6.7),u(.2,1.4)),(u(-6.6,-4.1),u(.36,2.3))])
        if j%2:positions.append((u(-1.6,2.4),u(4.2,6.7)))
    else:
        n=(3+j%3 if kind==1 else 4+j%3)
        for i in range(n-1):
            a=i*tau/(n-1)+u(-.19,.19);r=u(5.29,8.28)
            positions.append((r*cos(a),r*sin(a)*u(.75,1.07)))
    return [(x,y,species[0] if not i else s.choice(species),u(.78,1.14),s.randrange(134688))
            for i,(x,y) in enumerate(positions)]

def _reserve(H):
    """A grid of precincts, shore candidates, historical controls and clearances."""
    precincts=terrain.CONTROLS['precincts']
    ownership=np.zeros(H.shape,dtype=np.uint8)
    for k,ring in enumerate(precincts.values(),1):
        edges=list(zip(ring,ring[1:]+ring[:1]))
        for j in range(H.shape[0]):
            y=820-2*j
            xs=sorted(x0+(x1-x0)*(y-y0)/(y1-y0) for (x0,y0),(x1,y1) in edges
                      if (y0<=y<y1 or y1<=y<y0))
            for a,b in zip(xs[::2],xs[1::2]):
                ownership[j,int((a+500)/2)+1:int((b+500)/2)]=k
    for axis in (0,1):
        a=ownership.copy()
        ownership[(np.roll(a,-1,axis)!=a)|(np.roll(a,1,axis)!=a)]=0
    def rect(x0,y0,x1,y1):
        ownership[floor((820-y1)/2):floor((820-y0)/2)+2,
                  floor((500+x0)/2):floor((500+x1)/2)+2]=0
    # Keep the gate plaza, main walls, imperial line of approach and lake landing open.
    # The more precise gate precinct extends beyond the schematic neck of the
    # regional map. Keep narrow stands only along the two outer flanks.
    for xa,xb in ((214,231),(327,344)):
        ownership[663:690,(500+xa)//2:(500+xb)//2]=1
    rect(248,-780,310,-642)
    rect(190,-656,368,-561)
    rect(230,-573,328,-421)
    rect(218,-527,340,-514)
    rect(259,-426,299,-348)
    rect(242,-354,310,-218)
    rect(247,-430,257,-417)
    walk=((279,-430),(250,-428),(223,-427),(207,-418),(206,-361),
          (206,-341),(228,-341),(245,-346),(276,-346))
    for (xa,ya),(xb,yb) in zip(walk,walk[1:]):
        dx=xb-xa;dy=yb-ya
        for y in range(min(ya,yb)-6,max(ya,yb)+7):
            for x in range(min(xa,xb)-6,max(xa,xb)+7):
                t=max(0.,min(1.,((x-xa)*dx+(y-ya)*dy)/(dx*dx+dy*dy)))
                if (x-xa-t*dx)**2+(y-ya-t*dy)**2<5.6**2:
                    ownership[(820-y)//2,(500+x)//2]=0
    rect(1587,475,1818,556)
    rect(1433,-795,1479,-749)
    rect(1160,496,1306,627)
    # The detailed linked stands beside the Front Lake are planted by avenue.py.
    rect(198,-429,336,-343)
    rect(1736,493,1809,584)
    rect(1613,477,1719,556)
    rect(1696,504,1774,527)
    # Sites marked by the bridge atlas. Bare lake labels are intentionally skipped.
    for key,(x,y) in terrain.CONTROLS['landmarks'].items():
        if key in ('前湖','后湖','福海','大宫门','出入贤良门','正大光明'):continue
        w,d={'安佑宫':(72,83),'九洲清晏':(58,49),'含经堂':(76,63),
             '正觉寺':(56,68),'方壶胜境':(66,61),'凤麟洲':(35,36),
             '海岳开襟':(50,50),'蓬岛瑶台':(76,62)}.get(key,(29,24))
        rect(x-w,y-d,x+w,y+d)
    Y,X=np.ogrid[:H.shape[0],:H.shape[1]]
    ownership[((X*2-500)**2+(820-Y*2)**2)<245**2]=0
    ownership[H<.278]=0
    return ownership

def _place(H,ownership,project,seed,limit):
    """Sample clustered habitat; every linked root is checked before acceptance."""
    rng=Random(seed);u=rng.uniform
    sam=np.random.default_rng(seed)
    nearby=np.minimum.reduce([np.roll(H,off,a) for off in (-3,3) for a in (0,1)])
    jj,ii=np.nonzero(ownership)
    X=2*ii-500;Y=820-2*jj
    relief=H[jj,ii]
    shore=nearby[jj,ii]<.08
    belt=(X>=211)&(X<=347)&(Y>=-559)&(Y<=-426)
    # Interleaved woodland, orchards and glades; a busy shore need not be a solid ring.
    shade=(.54+.2*np.sin(X*.036+Y*.021)+.172*np.cos(Y*.064-X*.025)
            +.131*np.sin(X*.15-Y*.129)+.079*np.cos(X*.304+Y*.184))
    # The open western meadow is intentionally thinly planted.
    meadow=((X+157)**2/134**2+(Y+216)**2/181**2)<1
    weight=np.clip(shade,.02,1.07)*np.where(meadow,.065,1.)*(1+np.minimum(1.2,relief*.28))
    weight+=.38*shore+.85*(relief>1.66)+2.6*belt
    order=np.argpartition((sam.random(len(ii))+.0001)/weight,min(62000,len(ii)-1))[:62000]
    sam.shuffle(order)
    patterns={(kind,v):_pattern(kind,v) for kind in range(5) for v in range(8)}
    poses=[];occupied=set();anchors={};counts=Counter();total=0
    for index in order:
        if total>=limit:break
        row=int(jj[index]);col=int(ii[index])
        x=float(X[index])+u(-.79,.79);y=float(Y[index])+u(-.79,.79)
        garden=int(ownership[row,col])
        if shore[index]:kind=0
        elif belt[index]:kind=3
        elif relief[index]>1.54:kind=1
        elif rng.random()<.145:kind=3
        elif rng.random()<.184:kind=4
        else:kind=2
        gx=int(x//14);gy=int(y//14)
        spacing=(9.7,11.6,13.4,11.4,12.84)[kind]
        if any((x-U)**2+(y-V)**2<spacing**2 for i in range(gx-1,gx+2) for j in range(gy-1,gy+2)
               for U,V in anchors.get((i,j),())):continue
        v=rng.randrange(8)
        scale=u(.78,1.23);hscale=scale*u(.83,1.18)
        if kind in (0,1):
            dx=float(H[row,col+2]-H[row,col-2]);dy=float(H[row-2,col]-H[row+2,col])
            a=atan2(dy,dx)-pi*.5+u(-.28,.28)
        else:a=u(0,tau)
        c=cos(a)*scale;s=sin(a)*scale
        roots=[];cells=[]
        for ox,oy,_,_,_ in patterns[kind,v]:
            px=x+c*ox-s*oy;py=y+s*ox+c*oy
            j=round((820-py)*.5);i=round((500+px)*.5)
            if ownership[j,i]!=garden:break
            cell=(round(px/3.66),round(py/3.66))
            if cell in occupied:break
            z=project(px,py)
            if z<.205 or (roots and abs(roots[0]-z)>.839*hscale):break
            roots.append(z);cells.append(cell)
        else:
            poses.append((garden,kind,v,x,y,roots[0]-.051,a,scale,hscale))
            anchors.setdefault((gx,gy),[]).append((x,y))
            occupied.update(cells)
            total+=len(roots);counts[garden,kind]+=len(roots)
    return patterns,poses,counts

def build(seed=186007,limit=24400):
    """Create linked geographical stands and return their parent collection."""
    import time
    t0=time.monotonic()
    scene=bpy.context.scene
    relief=scene.objects.get('三园  地形与河床')
    if relief is not None:
        relief=relief.evaluated_get(bpy.context.evaluated_depsgraph_get())
        def project(x,y):
            hit,pt,_,_=relief.ray_cast((x,y,48.),(0,0,-1),distance=64.)
            return pt.z if hit else -1.
    else:project=terrain.height
    with np.load(terrain.BASE/'relief.npz',allow_pickle=False) as data:
        H=data['far'].astype(np.float32)*.01
    ownership=_reserve(H)
    patterns,poses,counts=_place(H,ownership,project,seed,limit)
    mat=_material()
    root=bpy.data.collections.new(LABEL);scene.collection.children.link(root)
    groups={}
    for j,garden in enumerate(terrain.CONTROLS['precincts'],1):
        sub=bpy.data.collections.new(f'14  {garden}  远中景林地')
        root.children.link(sub);groups[j]=sub
    prototypes={}
    for region,kind,v,x,y,z,angle,scale,hscale in poses:
        key=(kind,v)
        if key not in prototypes:
            geo=_Geometry()
            for j,(dx,dy,tree,f,q) in enumerate(patterns[key]):
                geo.tree(dx,dy,tree,f,q,j==0)
            me=geo.finish(f'Woodland.{kind}.{v}',mat)
            me['stem_count']=len(patterns[key])
            prototypes[key]=me
        ob=bpy.data.objects.new(f'林簇  {TYPES[kind]}',prototypes[key])
        groups[region].objects.link(ob)
        ob.location=(x,y,z);ob.rotation_euler.z=angle;ob.scale=(scale,scale,hscale)
    root['stems']=sum(counts.values());root['seed']=seed
    print('WOODLAND',sum(counts.values()),'stems,',len(poses),'instances,',len(prototypes),
          'meshes,',round(time.monotonic()-t0,2),'s',dict(counts),flush=True)
    return root
