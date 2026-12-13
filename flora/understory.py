# SPDX-License-Identifier: GPL-3.0-or-later
"""万方安和池岸的夏季群落。全部几何以米为单位，共用原生 Pigment 着色。
岩畔蕨类的轮廓参考 https://www.iplant.cn/info/Athyrium%20sinense
柳荫、岸线和借景的依据见 research/西岸林下.md 及 flora/README.md。
草本、灌丛、林下幼树的株位和组合属于环境推演，未将类比植物认定为原栽品种。
完成岸坡塑形与建筑装配后运行 install()。再执行 refine_banks() 升级西岸旧草丛的叶片。
这两个操作均可重复执行，重导网页使用 PACK=region31。
"""
from math import sin,cos,pi,tau,sqrt,hypot,atan2,floor
from random import Random
from collections import Counter,defaultdict
import bpy
from mathutils import Vector as V
from . import Mesh,Z,polar,mix,mul

LABEL='31  万方安和  池岸复层草木'
NAMES={'rush':'溪边莎草','grass':'林缘芒丛','fern':'林下羽蕨','bush':'细枝灌丛','tree':'林隙幼树','tuft':'细叶草甸'}
PREFIX={'rush':'Bank.rush','grass':'Bank.blade','fern':'Bank.frond','bush':'Bank.briar','tree':'Shore.sapling','tuft':'Bank.sward'}
STEM=(.094,.153,.029)
def on(points,t):
    """Interpolate along the actual segments used to draw the supporting limb."""
    v=(len(points)-1)*min(1,max(0,t))
    i=min(len(points)-2,int(v))
    return points[i].lerp(points[i+1],v-i)

def ribbon(m,rows):
    """Two folded flanks. The keel is a geometric crease and a colour break."""
    a=None
    for p,w,h,c in rows:
        i=m.p(p-w,mul(c,.77))
        m.p(p+h,mul(c,1.185));m.p(p+w,mul(c,.94))
        if a is not None:
            m.face(a,a+1,i+1,i);m.face(a+1,a+2,i+2,i+1)
        a=i

def leaf(m,p,v,r,c,turn,sharp=False):
    # Midrib casts a shallow fold, with the tip sagging below the shoulder.
    right=Z.cross(v).normalized()
    right=(right+Z*turn).normalized()*r
    face=v.cross(right).normalized()
    a=m.p(p,mul(c,.64))
    b=p+v*(.41 if sharp else .48)+face*(r*.345)
    m.p(b-right,mul(c,.88));m.p(b+face*(r*.183),mul(c,1.20))
    m.p(b+right,mul(c,.96))
    m.p(p+v-face*(r*.195),mul(c,1.077))
    m.face(a,a+1,a+2);m.face(a,a+2,a+3)
    m.face(a+1,a+4,a+2);m.face(a+2,a+4,a+3)

def reeds(m,s,index,tall):
    u=s.uniform
    palette=[(.116,.207,.033),(.127,.193,.042),(.083,.137,.024),(.115,.179,.022),(.129,.183,.058)]
    if tall:palette=[(.181,.239,.044),(.11,.159,.026),(.086,.165,.056),(.19,.228,.064),(.127,.206,.025)]
    basal=palette[index%5]
    m.use('Sedge')
    for k in range(26 if tall else 20):
        t=(k+.35)/(26 if tall else 20)
        a=k*2.39996+u(-.29,.29)
        d=polar(a);w=polar(a+pi*.5)
        # Outer old blades droop over stones. Blades from a single collar
        # remain attached on steep banks, even after nonuniform scaling.
        bend=u(.14,.37)+t*(.4 if tall else .311)
        height=(u(.93,1.36) if tall else u(.49,.84))*(1-.355*t)
        dry=t>.58 and s.random()<.237
        tint=mul((.252,.149,.044) if dry else basal,u(.56,1.37))
        tip=(.355,.272,.081) if dry else mix(tint,(.331,.385,.094),.23)
        twist=u(-.65,.65);sweep=u(-.216,.216)*height
        width=u(.006,.016)*(1.23 if tall else .923)
        rows=[]
        for q in (0,.21,.47,.72,.91,1):
            pt=d*(.01+bend*q**1.74)+w*(sweep*q*q)+Z*(height*(q+.197*sin(pi*q)-(.51*t+.09)*q**3)-.011)
            span=width*(.042+(.87+.35*sin(q*4))*(1-q**3))*.87
            across=(w*cos(twist*q)+Z*sin(twist*q))*span
            colour=mix(mul(tint,.3),tint,min(1.,q*1.65))
            rows.append((pt,across,(-d*(1-q)+Z*q)*(.46*span),mix(colour,tip,q**4)))
        ribbon(m,rows)
    # Slender seed culms of sedge only. The taller grasses keep summer foliage.
    if tall or index%3==0:return
    for k in range(2+index%2):
        p=polar(k*2.4+u(-.19,.19));h=u(.52,.78)
        def stalk(t):return Z*h*t+p*(.015*t+.21*t*t)
        m.use('Culm')
        spine=[stalk(q) for q in (0,.45,.7,1.)]
        m.tube(spine,[.004,.0036,.0028,.0018],(.251,.278,.063),4)
        for j in range(3):
            q=.75+j*.077
            end=stalk(q+.118)+polar(j*2.4)*u(.014,.038)
            p0=on(spine,q)
            m.tube([p0,p0.lerp(end,.36),end],[.002,.009,.003],(.25+.029*j,.169,.034),5)

def frond(m,s,index):
    u=s.uniform
    base=s.choice([(.049,.127,.024),(.066,.156,.031),(.103,.193,.039),(.059,.149,.045)])
    for j in range(5):
        a=2.3999*j+u(-.25,.25)
        d,w=polar(a),polar(a+pi/2)
        length=u(.455,.742);h=u(.276,.45)+.037*j
        drift=u(-.115,.115)
        def axis(t):
            return Z*(h*(.89*sin(t*1.94)+.127*t)-.052*t**3)+d*(length*(.227*t+.773*t*t))+w*(drift*t*t*t)
        pts=[axis(k/12) for k in range(13)]
        m.use('Culm')
        m.tube(pts,[.005-.0044*k/12 for k in range(13)],(.166,.194,.031),4)
        m.use('Folium')
        c=mul(base,u(.69,1.215))
        count=9+(j+index)%2
        for n in range(count):
            side=(-1)**n
            for sign in (side,-side):
                q=(n+(.30 if sign==1 else 0))/count
                t=.196+q*.785
                p=on(pts,t)
                span=(.044+.082*sin((q**.74)*pi))*(1-q**4.6)
                v=(w*sign+d*(.17+.62*q)+Z*(.246-q*.31))*span
                tone=mul(c,.69+.583*q)
                if n<6:
                    # Pinnules on opposing rows. Alternating lengths keep
                    # neighbouring pinnae legible in the rippled reflection.
                    leaf(m,p,v,.013,tone,.25,True)
                    for k in range(1,3):
                        t0=k*.29
                        for side2 in (1,-1):
                            mid=p+v*.41+v.cross(Z.cross(v)).normalized()*(.013*.528)
                            tip=p+v-v.cross(Z.cross(v)).normalized()*(.013*.195)
                            a0=t0+.032*side2
                            q0=p.lerp(mid,a0/.41) if a0<=.41 else mid.lerp(tip,(a0-.41)/.59)
                            v0=v*.243+(d*side2+Z*.22)*(.021-.01*t0)
                            leaf(m,q0,v0,.007,mul(tone,u(.92,1.12)),.31*side2,True)
                else:leaf(m,p,v,.014*(1-q**5),tone,.14)
        leaf(m,on(pts,.94),axis(1.02)-on(pts,.94),.011,mul(c,1.27),.16)

def wood(m,s,index,tall):
    u=s.uniform
    base=[(.056,.133,.026),(.105,.16,.031),(.042,.105,.023),(.061,.167,.058),(.127,.181,.026),(.077,.131,.024)][index%6]
    bark=s.choice([(.088,.045,.021),(.119,.075,.035),(.094,.068,.052)])
    def limb(points,r,n=5):
        m.use('Cortex')
        m.tube(points,[r*(.144+.856*(1-k/(len(points)-1))**.81) for k in range(len(points))],bark,n,.76)
    drift=polar(u(0,tau))*u(.09,.44)
    size=u(2.87,4.23) if tall else u(.75,1.17)
    def trunk(q):return drift*q**1.46+Z*(q*size)+polar(q*8.4)*(.069*sin(q*pi))
    if tall:
        main=[trunk(i/10) for i in range(11)]
        limb(main,u(.065,.095),10)
        for k in range(5):
            d=polar(1.27*k)*u(.17,.29)
            limb([on(main,.062),d*.43+Z*.074,d-Z*.063],.042,6)
    for j in range(10 if tall else 5):
        q=(j+.35)/(10 if tall else 5)
        a=j*2.3999+u(-.43,.43)
        p=on(main,.25+.72*q) if tall else V((0,0,0))
        d,w=polar(a),polar(a+pi/2)
        span=(u(.88,1.72)*(1-.56*q*q) if tall else u(.32,.72))
        height=(u(.38,1.035) if tall else size*u(.43,.96))
        bend=w*u(-.28,.26)*span
        def b(t):return p+d*span*(.39*t+.61*t**1.3)+bend*t*t+Z*height*(t+.109*sin(t*pi))
        branches=[b(t) for t in (0,.27,.48,.8,1.)]
        limb(branches,(.026*(1-.38*q) if tall else .014),6)
        tone=mul(base,u(.69,1.19)*(.77+.31*q))
        for i in range(6 if tall else 3):
            f=(i+.41)/(6 if tall else 3)
            k=1 if i%2 else -1
            a1=a+u(.46,1.65)*k
            top=on(branches,.126+f*.87)
            L=u(.42,.85) if tall else u(.167,.394)
            twig=polar(a1)*L+Z*(L*u(.19,.82))
            def branch(t):return top+twig*t+Z*(.064*sin(t*pi))
            path=[branch(0),branch(.5),branch(1)]
            limb(path,.009 if tall else .005,4)
            for tip in range(3 if tall else 2):
                site=on(path,.37+tip*(.295 if tall else .59))
                axis=a1+u(-1.157,1.2)
                shoot=(polar(axis)+Z*u(.22,.97))*u(.157,.324)*(1 if tall else .82)
                # Woody tips are connected directly to the leaf-bearing axes.
                m.use('Culm')
                m.tube([site,site+shoot],[.0031,.0016],STEM,4)
                m.use('Folium')
                hue=mul(tone,u(.77,1.32))
                for n in range(11 if tall else 8):
                    r=(n+.15)/(10.5 if tall else 7.53)
                    radius=(u(.114,.196) if tall else u(.073,.156))*(1-.26*r*r*r)
                    vec=polar(axis+2.399*n+u(-.41,.27))
                    leaf(m,site+shoot*r,(vec+Z*u(-.48,.29))*radius,radius*u(.231,.399),mul(hue,.75+.57*r),u(-.74,.74))

def meadow(m,s,index):
    """Fine low-growing herbs between the taller grass clumps."""
    u=s.uniform
    base=[(.145,.194,.037),(.078,.123,.023),(.081,.163,.03),(.127,.151,.023),(.136,.215,.041)][index]
    m.use('Sedge')
    for j in range(17):
        t=j/17
        a=2.3999*j+u(-.49,.49)
        d,w=polar(a),polar(a+pi/2)
        r=u(.0036,.011);span=u(.073,.149)+.127*t;h=u(.21,.4)*(1-.41*t)
        basept=d*u(.005,.026)
        mid=basept+d*span*.275+Z*h*.574
        tip=basept+d*span*.7+Z*h*(.95-t*.27)
        c=mul(base if s.random()<.856 else (.21,.132,.034),u(.64,1.5))
        i=m.p(basept-w*r,mul(c,.38))
        m.p(basept+w*r,mul(c,.48))
        m.p(mid-w*r,mul(c,.84));m.p(mid+w*r,mul(c,1.06))
        m.p(tip-(w+Z*.4)*(.623*r),mul(c,.93));m.p(tip+(w+Z*.4)*(.623*r),mul(c,1.18))
        m.p(basept+d*span+Z*h*(1.12-.58*t),mix(c,(.43,.369,.086),.22))
        m.face(i,i+1,i+3,i+2);m.face(i+2,i+3,i+5,i+4);m.face(i+4,i+5,i+6)

def prototype(kind,i):
    name=f'{PREFIX[kind]}.wanfang.{i}'
    mesh=bpy.data.meshes.get(name)
    if mesh:return mesh
    m=Mesh()
    s=Random(70538+113*list(NAMES).index(kind)+i)
    if kind=='tuft':meadow(m,s,i)
    elif kind=='fern':frond(m,s,i)
    elif kind in ('bush','tree'):wood(m,s,i,kind=='tree')
    else:reeds(m,s,i,kind=='grass')
    return m.done(name)

def clear(x,y,pad):
    # Keep the three bridges, east causeway, the approach to Xinghua,
    # landing, west inlet and sightline from the study clear to the leaf tip.
    if abs(x)<22.62+pad and -22.66-pad<y<23.1+pad:return False
    if abs(x-8.96)<2.5+pad and -31-pad<y<-20:return False
    if x>18 and (abs(y-17.92)<2.76+pad or abs(y+18.9)<2.44+pad):return False
    if y>18 and abs(x+17.92)<2.45+pad:return False
    if x>18 and y<-14:
        path=26.65+.022*y
        if x>path:
            if not (-127<y<-29 and x-pad>path+1.7 and x+pad<(31.15 if y>-53 else 35.15)):return False
        elif x+pad>min(24.65,path)-1.61:return False
    if x>18 and y>-14:return False
    if x<-43 and abs(y+62.+max(0.,-x-64.)*.134)<3.75+pad:return False
    if x<-41 and abs(y-.38)<3.15+pad:return False
    if x>14 and -50<y<-23:
        if hypot(x-23.45,y+33.65)<1.3+pad:return False
        if abs(x-23.45+1.14*(y+33.65))<1.5+pad and y>-34:return False
    return True

def install():
    old=bpy.data.collections.get(LABEL)
    if old:return old
    scene=bpy.data.scenes.get('万方安和  三园') or bpy.context.scene
    target=scene.objects.get('三园  地形与河床')
    if not target:raise RuntimeError('请先构建三园地形与河床。')
    graph=bpy.context.evaluated_depsgraph_get()
    ground=target.evaluated_get(graph)
    def H(x,y):
        hit,q,*_=ground.ray_cast((x,y,35.),(0.,0.,-1.),distance=64.,depsgraph=graph)
        return float(q.z) if hit else -99.
    # The existing bank stones are kept in place. Reject root collars inside
    # the exposed surface of a boulder, and reserve the base of each old tree.
    rocks=defaultdict(list);trees=[]
    for ob in scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob.parent:continue
        x,y,z=ob.location
        if not (-86<x<39 and -176<y<42):continue
        name=ob.data.name
        if name.startswith(('水际叠石','Bank.rock.')):
            inv=ob.matrix_world.inverted_safe()
            reach=1+max(hypot(*(ob.matrix_world@V(b)-ob.location)[:2]) for b in ob.bound_box)
            for i in range(floor((x-reach)/3),1+floor((x+reach)/3)):
                for j in range(floor((y-reach)/3),1+floor((y+reach)/3)):
                    rocks[i,j].append((ob,inv,inv.to_3x3()@(-Z)))
        if name.startswith(('Grove.','Shore.','Salix.')) and 'shrub' not in name and ob.dimensions.z>1.6:
            trees.append((x,y))
    def blocked(x,y,z):
        for ob,inv,n in rocks.get((floor(x/3),floor(y/3)),()):
            hit,p,*_=ob.ray_cast(inv@V((x,y,z+7)),n,depsgraph=graph)
            if hit and (ob.matrix_world@p).z>z+.026:return True
        return False
    result=bpy.data.collections.new(LABEL)
    s=Random(187146);u=s.uniform
    used=defaultdict(list)
    stats=Counter();extents={};triangles=0
    def contour(x,y,dx,dy,limit):
        if H(x,y)>0:return
        for j in range(1,limit+1):
            if H(x+dx*j,y+dy*j)<=0:continue
            l,r=j-1,j
            for _ in range(6):
                t=(l+r)/2
                if H(x+dx*t,y+dy*t)>0:r=t
                else:l=t
            x+=dx*r;y+=dy*r
            a=atan2(H(x,y+.5)-H(x,y-.5),H(x+.5,y)-H(x-.5,y))
            return x,y,cos(a),sin(a)
    def mark(x,y,kind,scale):
        nonlocal triangles
        z=H(x,y)
        lower,upper,spacing={'rush':(-.084,.445,.141),'grass':(.123,1.83,.269),'fern':(.195,3.48,.246),'bush':(.275,4.32,.57),'tree':(.79,5.3,1.91),'tuft':(.037,3.61,.061)}[kind]
        if not lower<z<upper:return
        dx=H(x+.174,y)-H(x-.174,y);dy=H(x,y+.174)-H(x,y-.174)
        if hypot(dx,dy)>(.164 if kind=='tree' else .311):return
        if kind=='tree' and any((a-x)**2+(b-y)**2<2.43**2 for a,b in trees):return
        ix,iy=floor(x/4),floor(y/4)
        r=spacing*scale
        for i in range(ix-1,ix+2):
            for j in range(iy-1,iy+2):
                if any((x-a)**2+(y-b)**2<(.71*(r+k))**2 for a,b,k in used.get((i,j),())):return
        if blocked(x,y,z):return
        m=prototype(kind,s.randrange(4 if kind=='tree' else 5))
        if m.name not in extents:
            extents[m.name]=(max(hypot(v.co.x,v.co.y) for v in m.vertices),sum(len(f.vertices)-2 for f in m.polygons))
        radius,budget=extents[m.name]
        if not clear(x,y,radius*scale):return
        if kind=='tree':trees.append((x,y))
        ob=bpy.data.objects.new('南汀  '+NAMES[kind],m)
        depth=max(.038,.063*scale) if kind!='tree' else .102
        ob.location=x,y,z-depth
        ob.rotation_euler.z=u(0,tau)
        ob.scale=scale,scale*u(.78,.998),scale*u(.73,1.2)
        result.objects.link(ob)
        used[ix,iy].append((x,y,r))
        stats[kind]+=1;triangles+=budget
    def patch(point,edge):
        if not point:return
        x,y,dx,dy=point
        # Low frequency group boundaries and an independent broken wet line.
        cover=.61*sin(x*.227+y*.263)+.5*cos(x*.57-y*.113)+.31*sin(x*.45-y*.72)
        wet=sin(y*.511+x*.182)+.54*cos(y*.181-x*.624)
        def drift(kind,n,offset,along,r0,r1):
            for _ in range(n):
                a=offset+u(-.56,.56)*along;b=u(-1,1)*along
                mark(x+a*dx-b*dy,y+a*dy+b*dx,kind,u(r0,r1))
        if wet>-.32 and s.random()<.85:drift('rush',s.randint(3,7),u(.018,.283),.81,.57,1.251)
        if cover<-.34 and wet<.45:return
        if wet>-.78:drift('grass',s.randint(1,4),u(.566,1.75),1.12,.38,1.137)
        if edge=='east':return
        if cover>-.39 and s.random()<.76:drift('fern',s.randint(1,3),u(1.03,3.59),1.2,.65,1.26)
        if cover>-.45:drift('bush',s.randint(1,2),u(1.739,5.33),1.96,.632,1.429)
        if cover>.15 and edge!='north':
            if s.random()<.695:drift('tree',1,u(3.56,8.4),1.96,.796,1.37)
            drift('bush',1,u(4.,8.16),2.33,1.16,1.71)
        if cover>.05:drift('grass',2,u(2.1,4.12),1.176,.54,1.)
    for i in range(113):patch(contour(-39.,21.-i*1.436+u(-.44,.44),-1,0,34),'west')
    for i in range(54):patch(contour(-46+i*1.129+u(-.2,.2),-132,0,-1,29),'south')
    for i in range(88):patch(contour(17.,-25-i*1.239+u(-.29,.29),1,0,9),'east')
    for i in range(42):patch(contour(-45+i*1.39,20.,0,1,14),'north')
    # Narrow raised strip east of the path. Break the profile between the
    # palace approach and the boat channel, leaving alternating bays of light.
    for x,y in [(29.4,-32),(29.6,-38),(29.4,-42),(29.1,-49.6),
                (30.7,-58),(31.2,-61),(32.9,-65),(30.2,-69),(31.9,-79),
                (30.2,-82),(33.1,-85),(31.6,-93),(29.5,-105),(30.3,-108),
                (30.1,-119),(31.6,-124)]:
        if y<-54 and s.random()<.72:mark(x,y,'tree',u(.79,1.27))
        for kind,n in [('bush',6),('grass',5),('fern',3)]:
            for j in range(n):
                offset={'bush':0,'grass':-1.12,'fern':-.96}[kind]
                mark(x+offset+u(-1.9,1.9),y+u(-2.4,2.4),kind,u(.7,1.34))
    # Broken edge of low grasses gathered around root systems. Colonies
    # vary with slope and moisture. Every collar uses its own ground sample.
    for host in list(result.objects):
        x,y,z=host.location
        if z<.045 or z>2.65:continue
        east=x>26
        if not east and s.random()>.31:continue
        a=u(0,tau)
        x+=(-.28 if east else 0)+u(-.37,.37)
        y+=u(-.5,.43)
        for i in range(s.randint(17,32) if east else s.randint(6,13)):
            q=u(0,tau)
            r=s.random()**.78
            along=cos(q)*r*(1.39 if east else 1.08)
            cross=sin(q)*r*.774
            mark(x+along*cos(a)-cross*sin(a),y+along*sin(a)+cross*cos(a),
                 'tuft',u(.69,1.38)*(1.14-.27*r))
    # One common collection, linked into each daylight and lamp scene.
    for sc in bpy.data.scenes:
        if sc.objects.get(target.name)==target:sc.collection.children.link(result)
    result['依据']='林缘和水际群落推演，未据实测推定具体株位。'
    result['分布']=str(dict(stats))
    result['可见三角面上限']=triangles
    bpy.context.view_layer.update()
    print('UNDERSTORY',len(result.objects),dict(stats),triangles,len(extents),flush=True)
    return result

build=install

def _refine_bank_fans(old,index,name):
    # Preserve each collar, original plant direction and arch. Refine the old
    # three-segment silhouette to a twisted, tapering cubic blade.
    assert len(old.vertices)==636
    m=Mesh();s=Random(78258+index);u=s.uniform
    co=[v.co.copy() for v in old.vertices]
    pigments=old.color_attributes['Pigment'].data
    def centre(b):return (co[b]+co[b+1])*.5
    for j in range(12):
        offset=49*j+16*((j+3)//4)
        root=centre(offset)
        m.use('Sedge')
        for i in range(10):
            start=offset+7*(i%7)
            p,q,r=centre(start+2),centre(start+4),co[start+6]
            a=(co[start+1]-co[start]).normalized()
            a.z=0
            a.normalize()
            width=(co[start+3]-co[start+2]).length*u(.135,.251)
            c=tuple(pigments[start+6].color)[:3]
            c=mul(c,u(.78,1.13))
            if i>=7:
                delta=Z*u(-.145,.09)+a*u(-.19,.225)
                p+=delta*.39;q+=delta*.77;r+=delta
                width*=.77
            # Invert the cubic samples at 1/3 and 2/3.
            v1=(18*p-9*q-5*root+2*r)/6
            v2=(18*q-9*p-5*r+2*root)/6
            twist=u(-.91,1.14)
            for k in range(7):
                t=k/6;w=1-t
                pt=root*w**3+v1*(3*t*w*w)+v2*(3*t*t*w)+r*t**3
                col=mul(c,.271+.722*t)
                if k==6:
                    b=m.p(pt,col);m.face(b-2,b-1,b)
                else:
                    side=(a*cos(twist*t+.14)+Z*sin(twist*t+.14))*width*(.68+.45*sin(pi*t))*(1.-t**2.64)
                    b=m.p(pt-side,col);m.p(pt+side,mul(col,.765))
                    if k:m.face(b-2,b-1,b+1,b)
        if j%4==0:
            h=offset+49
            axis=[(co[k]+co[k+2])*.5 for k in range(h,h+16,4)]
            m.use('Culm')
            m.tube(axis,[.004,.007,.011,.001],(.31,.242,.067),5)
    return m.done(name)

def _refine_bank_sprays(old,index,name):
    # The former stems carry leaves in the same location. Split each angular
    # lamina into paired asymmetric lobes with a ridge and drooping leaf tip.
    assert len(old.vertices)==2880
    m=Mesh();s=Random(192003+index);u=s.uniform
    co=[v.co.copy() for v in old.vertices]
    pigments=old.color_attributes['Pigment'].data
    bark=(.097,.054,.025)
    for j in range(15):
        offset=j*192
        path=[(co[k]+co[k+2])*.5 for k in range(offset,offset+12,4)]
        m.use('Cortex')
        m.tube(path,[.024,.014,.004],bark,5)
        for h in range(5):
            branch=offset+12+h*36
            path=[(co[k]+co[k+1]+co[k+2])/3 for k in (branch,branch+3)]
            m.tube(path,[.0054,.0011],bark,3)
            m.use('Folium')
            for i in range(6):
                n=branch+6+5*i
                p,q,r,l,mid=co[n:n+5];v=r-p
                c=mul(tuple(pigments[n+1].color)[:3],u(.78,1.24))
                span=(q-l)*u(.27,.427)
                span=span+Z*(span.length*u(-.76,.69))
                N=span.cross(v).normalized()
                if N.z<0:N=-N
                lift=span.length*u(.13,.43)
                b=m.p(p,mul(c,.54))
                for k,(t,w) in enumerate(((.25,.63),(.53,1.),(.8,.618))):
                    ctr=p+v*t+Z*(lift*sin(t*pi))
                    colour=mul(c,.67+.487*t)
                    a=m.p(ctr-span*w,colour)
                    m.p(ctr+N*(span.length*.191*w),mul(colour,1.201))
                    m.p(ctr+span*(w*.92),mul(colour,.906))
                    if not k:
                        m.face(b,a,a+1);m.face(b,a+1,a+2)
                    else:
                        m.face(a-3,a,a+1,a-2);m.face(a-2,a+1,a+2,a-1)
                tip=m.p(r-Z*lift*.64,mul(c,1.12))
                m.face(a,tip,a+1);m.face(a+1,tip,a+2)
            m.use('Cortex')
    return m.done(name)

def refine_banks():
    """Limit geometry swaps to existing 31-series plants. Keep other gardens intact."""
    c=bpy.data.collections.get('31  万方安和  西岸林下')
    if not c:return
    changes=Counter()
    for ob in c.objects:
        if ob.type!='MESH':continue
        old=ob.data
        prefix,_,suffix=old.name.rpartition('.')
        if not suffix.isdigit():continue
        if prefix=='Bank.scrub.undergrowth':
            build=_refine_bank_fans;name='Bank.scrub.fan.'+suffix
        elif prefix=='Bank.scrub':
            build=_refine_bank_sprays;name='Bank.scrub.spray.'+suffix
        else:continue
        ob.data=bpy.data.meshes.get(name) or build(old,int(suffix),name)
        changes[name]+=1
    print('WESTBANK',dict(changes),flush=True)
    return changes
