# SPDX-License-Identifier: GPL-3.0-or-later
"""岸汀与林下。位置按现有场地推演，详见 research/岸汀.md。
在场地整平与各区建筑完成后调用 build()。坐标为米，水面为 Z=0。
"""
from math import sin,cos,tau,pi,hypot,atan2,radians
from random import Random
from collections import Counter
import bpy
from mathutils import Vector as V
from flora import Mesh,Z,polar,mul,mix
from atlas import terrain

LABEL='23  岸汀与林下'
TYPES={'reed':'芦与蒲','sedge':'水际莎草','grass':'矮草','flower':'红蓼','lotus':'点荷',
       'scrub':'杂灌','rock':'山石','fern':'石隙蕨','gravel':'细砾'}
BARK=(.097,.054,.025)
def _patch(kind,index):
    """Reusable local-coordinate clumps. All leaves are curved mesh strips."""
    name='Bank.'+kind+'.'+str(index)
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    m=Mesh();s=Random(5867+index*905+list(TYPES).index(kind)*137);u=s.uniform
    def blade(origin,az,w,h,run,fall,color,steps=4):
        d=polar(az);q=polar(az+pi/2)
        roll=u(-.85,.85)
        curl=u(-.31,.31)
        for j in range(steps+1):
            t=j/steps
            pos=origin+d*(run*(.31*t+.69*t*t))+Z*(h*t+fall*t*(1.-t))+q*run*curl*sin(t*pi)
            lateral=q*cos(t*roll)+Z*sin(t*roll)
            col=mul(color,.51+.73*t)
            if j==steps:
                a=m.p(pos,col);m.face(a-2,a-1,a)
            else:
                width=w*(.31+.72*sin(pi*t**.89)**.74)
                a=m.p(pos-lateral*width,col)
                m.p(pos+lateral*width,mul(col,.894))
                if j:m.face(a-2,a-1,a+1,a)
    def leaf(pos,d,run,rise,width,col):
        end=pos+d*run+Z*rise
        q=d.cross(Z)*width
        mid=pos.lerp(end,.52)+Z*width*.29
        a=m.p(pos,mul(col,.63));m.p(mid+q,col);m.p(end,mul(col,1.18));m.p(mid-q,mul(col,.81))
        if kind=='scrub':
            m.p(mid+Z*(width*.317),mul(col,.886))
            m.face(a,a+1,a+2,a+4);m.face(a,a+4,a+2,a+3)
        else:m.face(a,a+1,a+2,a+3)
    def stone(base,size,tone):
        # Four broken bedding courses, with an undercut and moss on top.
        phase=u(-pi,pi);n=9
        lift=u(-.16,.13);twist=u(-.32,.19)
        outline=[u(.795,1.19) for _ in range(n)]
        for j,(r,z) in enumerate(((.791,-1.),(.982,-.29),(1.02,.23),(.824,.724),(.387,.933))):
            start=len(m.v)
            for i in range(n):
                a=phase+tau*i/n+.067*j
                R=r*outline[i]*u(.917,1.113)
                p=V((cos(a)*R+z*twist,sin(a)*R,z+lift*cos(a)+u(-.157,.136)))
                col=mul(tone,(.429,.688,.947,1.08,1.11)[j]*u(.78,1.17))
                if j>1 and cos(3*a+phase)>.46:col=mix(col,(.057,.079,.025),u(.146,.62))
                m.p(base+V(tuple(v*w for v,w in zip(p,size))),col)
            if j==0:m.face(*reversed(range(start,start+n)))
            else:
                for i in range(n):
                    a=start+i;b=start+(i+1)%n;m.face(a-n,b-n,b,a)
        m.face(*range(start,start+n))
    if kind in ('rock','gravel'):
        m.use('Cortex')
        tone=s.choice([(.213,.194,.146),(.158,.15,.13),(.27,.245,.19)])
        for j in range(4 if kind=='rock' else 7):
            w=(.628 if not j else u(.134,.381)) if kind=='rock' else u(.038,.151)
            ang=j*2.4+u(-.25,.251)
            org=polar(ang)*(0 if not j else u(.326,.753))
            stone(org,(w,w*u(.584,.91),w*u(.47,1.46) if kind=='rock' else w*.46),mul(tone,u(.79,1.12)))
    elif kind in ('grass','sedge'):
        sedge=kind=='sedge';m.use('Sedge')
        tone=s.choice([(.116,.177,.027),(.175,.217,.044),(.096,.149,.036)])
        for j in range(9 if sedge else 26):
            a=2.39996*j;org=polar(a)*u(.098,.547 if sedge else 1.28)-Z*(.166 if sedge else .069)
            color=mul(tone,u(.53,1.23))
            if sedge:m.tube([org-Z*1.14,org],[.021,.049],mul(color,.391),4)
            for k in range(10 if sedge else 6):
                b=a+2.4*k+u(-.265,.31)
                tip=u(.316,.891) if sedge else u(.103,.281)
                blade(org+polar(b)*.044,b,.019 if sedge else .014,tip,u(.098,.569 if sedge else .273),tip*u(.463,1.841),mul(color,u(.75,1.29)),4 if sedge else 3)
    elif kind=='reed':
        # Rhizomes root below the water. Flowering stems carry a brown spadix.
        m.use('Culm')
        for j in range(14):
            a=j*2.4;h=u(.83,1.79);d=polar(a)
            p=d*u(.07,1.026)-Z*.34
            stem=p+d*u(.056,.217)+Z*(h+.34)
            m.tube([p,p.lerp(stem,.54)-d*.072,stem],[.016,.012,.006],(.167,.224,.04),5)
            m.use('Sedge')
            for k in range(6):
                pt=p.lerp(stem,.177+k*.123)-d*(.072*(1.-abs(k-3)/3))
                b=a+pi*k+u(-.51,.52)
                blade(pt,b,u(.022,.046),u(-.278,.231),u(.266,.531),u(.34,1.14),mul((.108,.185,.031),u(.71,1.25)))
            if j%3==1:
                m.use('Cortex')
                m.tube([stem-Z*.029,stem,stem+Z*.169,stem+Z*.192],[.012,.029,.028,.012],(.162,.054,.018),7)
                m.use('Culm')
            m.use('Culm')
    elif kind=='fern':
        m.use('Sedge')
        for j in range(10):
            a=j*2.4;d=polar(a);l=u(.167,.586);h=u(.146,.38);color=mul((.071,.133,.024),u(.61,1.113))
            def vein(t):return d*(l*t)+Z*(-.086+h*t+.878*t*(1-t)*l)
            m.tube([vein(i*.25) for i in range(5)],[.0049,.0042,.0034,.0029,.0011],color,3)
            for k in range(10):
                t=.236+k*.074
                for sign in (-1,1):
                    leaf(vein(t),polar(a+sign*1.027),l*.239*sin(t*pi),.024,.023*sin(t*pi),mul(color,.727+t*.615))
    elif kind=='scrub':
        for j in range(15):
            a=j*2.397+u(-.19,.23);d=polar(a)
            root=d*.209-Z*.208;tip=d*u(.39,1.14)+Z*u(.627,1.571)
            elbow=root.lerp(tip,.55)-d*.124
            m.use('Cortex');m.tube([root,elbow,tip],[.024,.014,.004],BARK,4)
            m.use('Salix')
            for k in range(5):
                b=a+(1 if k%2 else -1)*u(.38,1.72)
                p=elbow.lerp(tip,.24*k);end=p+polar(b)*u(.19,.54)+Z*u(.04,.31)
                m.tube([p,end],[.0054,.0011],BARK,3)
                tint=mix((.024,.054,.016),(.121,.20,.046),u(.174,.922))
                for i in range(6):
                    leaf(p.lerp(end,.18*i),polar(b+(-1)**i*.823),u(.132,.272),u(-.091,.155),u(.047,.087),tint)
    elif kind=='flower':
        # Slender, bent, pink inflorescences with alternate lanceolate foliage.
        for j in range(11):
            a=j*2.4;d=polar(a)
            root=d*u(.067,.257)-Z*.129;tip=root+d*u(.174,.335)+Z*u(.523,1.023)
            m.use('Culm');m.tube([root,tip],[.0057,.0029],(.112,.176,.034),4)
            m.use('Salix')
            for k in range(7):
                leaf(root.lerp(tip,k*.107+.131),polar(a+2.51*k),u(.083,.178),u(-.047,.066),.033,(.081,.158,.035))
            m.use('Petal')
            pink=mul((.692,.132,.149),u(.59,1.18))
            m.tube([tip,tip+d*.036+Z*.066,tip+d*.096+Z*.122,tip+d*.152+Z*.136],[.007,.024,.017,.0022],pink,6)
            for k in range(10):
                t=k*.1
                p=tip+d*(.089*t+.063*t*t)+Z*(.229*t-.093*t*t)
                leaf(p,polar(k*2.4),u(.012,.029),.014,.0095,mul(pink,u(.812,1.48)))
    elif kind=='lotus':
        for j in range(8):
            a=j*2.4;d=polar(a)
            r=u(.204,.362);loc=d*u(.181,1.116)
            h=u(.179,.663) if j%3 else .023
            top=loc+Z*h
            m.use('Culm');m.tube([loc*.746-Z*1.291,top],[.012,.0069],(.122,.221,.035),5)
            m.use('Folium');col=mul((.041,.128,.048),u(.67,1.23))
            inn=m.p(top,mul(col,.666));n=19
            for k in range(1,4):
                off=len(m.v)
                for q in range(n):
                    theta=tau*q/n;f=k/3
                    dz=(.071+.047*sin(a+theta*4)+.096*cos(a-theta))*(1 if h>.04 else .158)*f*f
                    m.p(top+polar(theta)*r*f*(1+.057*sin(theta*7+a))+Z*dz,mul(col,u(.83,1.13)+f*.22))
                for q in range(n):
                    aa=off+q;bb=off+(q+1)%n
                    if k==1:m.face(inn,aa,bb)
                    else:m.face(aa-n,bb-n,bb,aa)
        if index==1:
            top=Z*.756
            m.use('Culm');m.tube([V((.12,.18,-1.22)),top],[.012,.008],(.127,.187,.041),6)
            m.use('Floret');m.tube([top,top+Z*.061],[.009,.033],(.933,.486,.029),11)
            m.use('Petal')
            for j in range(20):
                f=j/20;a=j*2.3996;d=polar(a);q=d.cross(Z)
                for k in range(4):
                    t=k/3
                    p=top+d*((.149-.092*f)*t)+Z*(.028*t+(.031+.086*f)*t*t)
                    col=mix((.94,.59,.58),(.833,.078,.144),t*t)
                    w=(.007+.042*sin(t*pi))*(1-.37*f)
                    i=m.p(p-q*w+Z*w*.431,col);m.p(p,mul(col,.94));m.p(p+q*w+Z*w*.431,col)
                    if k:
                        for l in (i,i+1):m.face(l-3,l-2,l+1,l)
    me=m.done(name)
    if kind in ('rock','gravel'):
        mat=bpy.data.materials.get('岸汀  层理石')
        if not mat:
            mat=me.materials[0].copy();mat.name='岸汀  层理石'
            for node in mat.node_tree.nodes:
                if node.type=='VECT_MATH':node.inputs[1].default_value=(1.18,1.07,2.97)
                if node.type=='BUMP':node.inputs['Distance'].default_value=.012
        me.materials[0]=mat
    return me

def _fang(x,y):
    # Keep the east/west gates and the path from Fangyi bridge clear.
    if abs(y-560.76)<3.68 or (1167.55<x<1176.45 and y<564):return False
    if 1196<x<1288 and y<569:return False
    if 1198<x<1286 and y<620:return False
    if y<541 and 1185<x<1299:return False
    return (1151<x<1316 and 548<y<629) or (1152<x<1182 and 516<y<538)

def _peng(x,y):
    x-=1009.
    if -21.46<x<21.46 and 129.95<y<179.24:return False
    if -3.61<x<3.61 and y<132:return False
    if 16<x<39 and 137.85<y<143.4:return False
    if 33<x<50 and 142<y<150.43:return False
    if 48<x<58.31 and 145.13<y<156.88:return False
    if -58.31<x<-37.32 and 183.49<y<204.49:return False
    if -42<x<-19 and 170.73<y<187:return False
    return ((-64<x<-31 and 178<y<209) or (38<x<68 and 136<y<166) or
            (-23.8<x<25.8 and 126.5<y<181.78))

def _gate(x,y):
    d=abs(x-279)
    return ((48.56<d<80 and -559<y<-532) or
            (85.6<d<96.9 and -629<y<-565) or
            (25.93<d<46.18 and -758<y<-651) or
            (51.8<d<71.25 and -502<y<-448))

def build(seed=186023):
    sc=bpy.context.scene
    if sc.collection.children.get(LABEL):return sc.collection.children[LABEL]
    c=bpy.data.collections.new(LABEL);sc.collection.children.link(c)
    ground=sc.objects.get('三园  地形与河床')
    if ground:
        geo=ground.evaluated_get(bpy.context.evaluated_depsgraph_get())
        def H(x,y):
            ok,pt,_,_=geo.ray_cast((x,y,30.),(0,0,-1),distance=45.)
            return pt.z if ok else -5.
    else:H=terrain.height
    s=Random(seed);u=s.uniform;counts=Counter()
    def add(kind,x,y,z,scale=1.,vertical=1.,heading=None,variant=None,tilt=None):
        if variant is None:variant=s.randrange(3)
        me=_patch(kind,variant)
        o=bpy.data.objects.new(place+'  '+TYPES[kind],me);c.objects.link(o)
        o.location=(x,y,z)
        o.scale=(scale*u(.878,1.134),scale*u(.848,1.091),vertical)
        a=u(0,tau) if heading is None else heading
        o.rotation_euler.z=a
        if tilt is not None:
            x0,y0=tilt
            o.rotation_euler.x=-x0*sin(a)+y0*cos(a)
            o.rotation_euler.y=-x0*cos(a)-y0*sin(a)
        counts[kind]+=1
        return o
    def dry(kind,x,y,w,r,allowed):
        if not allowed(x,y):return
        z=H(x,y)
        if z<.087:return
        step=.44*w
        sx=(H(x+step,y)-H(x-step,y))/(2*step)
        sy=(H(x,y+step)-H(x,y-step))/(2*step)
        grade=hypot(sx,sy)
        if kind in ('grass','gravel','fern') and grade>.382:return
        if kind in ('flower','scrub') and grade>.331:return
        return add(kind,x,y,z-.031*r,w,r,tilt=(sx,sy) if kind in ('grass','gravel','fern') else None)
    def garden(bounds,allowed,capacity,fertile):
        x0,x1,y0,y1=bounds
        accepted=[];limit=capacity
        for it in range(12*limit):
            if len(accepted)>=limit:break
            x=u(x0,x1);y=u(y0,y1)
            if not allowed(x,y) or H(x,y)<.155:continue
            # Groupings around topographic breaks leave sunny openings between them.
            prob=.46+.24*sin(x*.51+y*.098)+.25*cos(y*.373-x*.126)+.135*sin(.913*x-.712*y)
            if s.random()>prob:continue
            if any(hypot(x-a,y-b)<2.21 for a,b in accepted):continue
            accepted.append((x,y))
            a=u(0,tau)
            if fertile and s.random()<.34:
                r=u(.643,1.731)
                dry('rock',x,y,r,r*u(.74,1.141),allowed)
                for j in range(3):
                    d=u(.42,1.24)*r
                    dry('fern',x+d*cos(a+j),y+d*sin(a+j),u(.64,1.17),u(.81,1.27),allowed)
            if s.random()<(.55 if fertile else .24):
                r=u(.727,1.667 if fertile else 1.152)
                dry('scrub',x,y,r,r*u(.771,1.18),allowed)
                if fertile and s.random()<.59:
                    dry('scrub',x+1.681*cos(a),y+1.681*sin(a),r*.771,r*.573,allowed)
            for j in range(s.randint(1,3)):
                t=a+j*1.471;r=u(.493,2.22);w=u(.82,1.41)
                dry('grass',x+r*cos(t),y+r*sin(t),w,u(.62,1.414),allowed)
            if s.random()<.358:
                dry('gravel',x+.71*cos(a),y+.71*sin(a),u(.34,1.081),u(.35,.874),allowed)
    def verge(bounds,allowed,limit,quiet):
        x0,x1,y0,y1=bounds;points=[]
        for it in range(160*limit):
            if len(points)>=limit:break
            x=u(x0,x1);y=u(y0,y1)
            if not allowed(x,y):continue
            z=H(x,y)
            if not -.112<z<.358:continue
            if any(hypot(x-a,y-b)<2.313 for a,b in points):continue
            points.append((x,y))
            dx=H(x+.63,y)-H(x-.63,y);dy=H(x,y+.63)-H(x,y-.63)
            a=atan2(dy,dx)
            for j in range(s.randint(3,5)):
                r=u(-.956,.954);d=u(-.168,.21)
                q=x-sin(a)*r+d*cos(a);b=y+cos(a)*r+d*sin(a)
                if not allowed(q,b):continue
                h=H(q,b)
                if h<-.165 or h>.571:continue
                if j==0 and not quiet and h<.14:
                    add('reed',q,b,h-.038,u(.633,.951),u(.572,1.088))
                elif j==1 and h>-.027:
                    add('flower',q,b,h-.041,u(.64,.991),u(.61,1.078))
                else:add('sedge',q,b,h-.081,u(.477,.897),u(.67,1.236))
            if not quiet and s.random()<.71:
                add('rock',x,y,z-.184,u(.719,1.495),u(.541,1.037))
    def basin(x,y,z):
        # Low groundcover over exposed earth leaves the trunk flare visible.
        a=u(0,tau)
        for j in range(4):
            b=a+j*1.571
            add('fern',x+.538*cos(b),y+.538*sin(b),z,.411,u(.378,.604))
    place='方壶'
    garden((1153,1199,563,627),_fang,113,True)
    garden((1285,1316,546,627),_fang,73,True)
    garden((1199,1285,620,628),_fang,26,True)
    garden((1155,1182,517,536),_fang,16,True)
    verge((1154,1196,546,618),_fang,25,False)
    verge((1192,1316,617,630),_fang,30,False)
    verge((1287,1316,544,588),_fang,12,True)
    for i in range(76):
        x=u(1175.3,1194.42);y=u(553.12,557.078)
        z=H(x,y)
        if z<-.083 or not _fang(x,y):continue
        if z<.864:
            add('sedge',x,y,z-.076,u(.63,.91),u(.72,1.11))
        else:
            dry('grass',x,y,u(.57,.84),u(.61,1.11),_fang)
            if i%4==1:add('gravel',x,y,z-.058,.69,.89)
    for side in (-1,1):
        for x,y,z in ((15.,570.66,2.42),(31.,591,2.42),(13.63,597,2.42),
                      (34.,612.,2.42),(15.43,550.,1.72),(31.61,563.,1.72)):
            basin(1242+x*side,y,z+.431)
    place='蓬洲'
    garden((949,977,180,208),_peng,19,False)
    garden((1049,1076,137,166),_peng,27,False)
    garden((985,1034,129,181),_peng,38,False)
    for bounds,n in (((986,1034,127,131.01),13),((984,1037,131,182),28),
                     ((948,976,179,208),22),((1048,1078,136,166),21)):
        verge(bounds,_peng,n,True)
    for sign in (-1,1):basin(1009+sign*5.83,150.339,1.858)
    place='鉴碧'
    # Four radial landings and the paths use the same azimuth as jianbi.py.
    alpha=radians(7.15)
    def isle(kind,x,y,z,w,h,variant=None):
        return add(kind,1456+x*cos(alpha)-y*sin(alpha),-778+x*sin(alpha)+y*cos(alpha),z,w,h,variant=variant)
    for i in range(4):
        for j in range(42):
            a=i*pi/2+u(.225,1.347);r=u(10.077,16.983)
            x=r*cos(a);y=r*sin(a)
            if max(abs(x),abs(y))<9.931 or min(abs(x),abs(y))<3.723:continue
            if cos(x*.661+y*.317)+sin(y*.734-x*.223)<-.54:continue
            isle('grass',x,y,1.224,u(.445,1.02),u(.493,1.13))
            if j%4==0:isle('fern',x+.268,y-.211,1.208,u(.61,.953),u(.697,.941))
            if j%7==0:isle('rock',x,y,1.161,u(.526,.816),u(.381,.861))
        for j in range(14):
            a=i*pi/2+u(.376,1.216)
            for k in range(3):
                t=a+u(-.029,.031);r=u(16.52,18.413)
                x=r*cos(t);y=r*sin(t)
                z=1.228-max(0.,r-17.17)*.166
                isle('flower' if k==2 and j%4==0 else 'sedge',x,y,z-.096,u(.511,.985),u(.54,1.103))
        # The plants root among the island's outer stones. Axial channels stay open.
        for j in range(4):
            a=i*pi/2+.396+j*.249+u(-.068,.078)
            if (j+2*i)%5==1:continue
            for k in range(6):
                t=a+u(-.067,.067);r=u(20.967,21.472)
                isle('reed' if k%3==0 else 'sedge',r*cos(t),r*sin(t),-.123,u(.67,.92),u(.88,1.113))
            if j in (0,2):
                for k in range(5):
                    t=a+u(-.096,.083);r=u(21.742,22.517)
                    isle('lotus',r*cos(t),r*sin(t),0,u(.673,1.061),u(.74,1.075),1 if k==0 else 2*(k%2))
    place='宫门'
    for sign in (-1,1):
        def side(a,b,lo,hi,n):
            x0,x1=sorted((279+sign*a,279+sign*b))
            garden((x0,x1,lo,hi),_gate,n,False)
        side(49,74,-558,-533,18)
        side(86,95,-628,-566,12)
        side(26,39,-752,-653,21)
        side(52,68,-501,-449,13)
        # A few short emergent clumps against the outer walls of the crescent.
        # The centre line of the river, all three openings and the main court stay bare.
        for j in range(11):
            dx=u(12.83,29.47);x=279+sign*dx
            t=min(1.,(dx-10)/13.)
            y=-516.+5.7*t*t*(3.-2.*t)
            for bank in (-1,1):
                if s.random()<.52:continue
                add('sedge',x,y+bank*1.01,-.113,.391,u(.538,.884))
    place='鉴碧'
    for i,a in enumerate((-pi/2-.448,-pi/2+.438)):
        for j in range(4):
            b=a+.044*(j-1.5);r=21.78+.397*sin(i+j)
            isle('lotus',r*cos(b),r*sin(b),0,.819,1.039,1 if j==1 else 0)
    # Four submerged shelves carry the outer rhizomes, clear of each landing.
    bed=Mesh();bed.use('Cortex')
    for j in range(33):
        a=.218+j*(pi/2-.436)/32
        for k,(r,h) in enumerate(((18.76,-.38),(20.18,-.309),(21.75,-.36),(23.48,-.768),(24.47,-3.1))):
            p=polar(a)*r+Z*h
            i=bed.p(p,(.082,.074,.033))
            if j and k:bed.face(i-6,i-5,i,i-1)
    shelf=bed.done('Bank.rock.shoal')
    shelf.materials[0]=bpy.data.materials.get('岸汀  层理石') or shelf.materials[0]
    for j in range(4):
        ob=bpy.data.objects.new('鉴碧  水下根床',shelf);c.objects.link(ob)
        ob.location=(1456,-778,0);ob.rotation_euler.z=alpha+pi*j/2
    c['seed']=seed
    for k,n in counts.items():c[k]=n
    print('BANKS',len(c.objects),'instances',dict(counts),flush=True)
    return c
