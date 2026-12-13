# SPDX-License-Identifier: GPL-3.0-or-later
"""从万方安和东南桥到杏花春馆。样式雷与园图的读法见 research/近邻.md。"""
from craft import *
import gate as g, jiuzhou as j, qichun as q
from math import tau,ceil
from flora import groves
import numpy as np

COL='30  杏花春馆  春雨轩与涧壑余清'
BOT='30  杏岛  石山与庭树'
R=random.Random(1755)
U=R.uniform
X=106.
G=1.12
H=1.76
M=1.44
AXES=(-8.56,-5.31,-1.86,1.86,5.31,8.56)
WEST=[(26.81,-18.9),(30,-19),(33,-26),(34,-34),(33,-44.5),(36,-44.5)]
EAST=[(50,-44.5),(54,-44.5),(61,-65),(63,-89),(83,-90),(88,-80),(92,-79.25),(106,-79.25)]
WALK=[(25.6,-18.9)]+WEST+EAST+[(106,-43.0)]
nan=material('春雨轩  楠木擦蜡','824724',.38,0,17,.00037,.53,timber,.19)
beam=material('春雨轩  刨光横纹','764326',.37,0,15,.00036,.51,(.079,1.,1.),.16)
honey=material('春雨轩  棂心浅榆','A56F3F',.43,0,20,.0004,.4,timber,.09)
por=material('杏岛  石灰粉墙','DAD3BD',.87,0,9,.0018,.31)
ebony=material('春雨轩  紫檀边','492F1E',.36,0,18,.0002,.41,timber,.21)
pale=material('春雨轩  香色绢','D7B981',.65,0,59,.00016,.27)
lake=material('春雨轩  松石绿绸','3D726B',.55,0,42,.00021,.24)
leaf=material('文杏  夏叶','50712F',.56,0,12,.00015,.7)
def end(m,title,x=0,y=0,z=0,angle=0,b=0):
    return place(m.finish(COL,'杏岛  '+title,b),x,y,z,angle)

def distance(x,y,path):
    d=np.full_like(x,np.inf,dtype=float)
    for (a,b),(c,e) in zip(path,path[1:]):
        i,k=c-a,e-b
        t=np.clip(((x-a)*i+(y-b)*k)/(i*i+k*k),0,1)
        d=np.minimum(d,np.hypot(x-a-t*i,y-b-t*k))
    return d

def relief():
    ob=bpy.data.objects.get('三园  地形与河床')
    if not ob:return
    from atlas.localmesh import refine
    me=ob.data
    refine(me,lambda x,y:(x>25)&(x<131)&(y>-98)&(y<-16),.96)
    p=np.empty((len(me.vertices),3),'f4');me.vertices.foreach_get('co',p.ravel())
    ix=(p[:,0]>26.7)&(p[:,0]<136)&(p[:,1]>-106)&(p[:,1]<-12)
    x,y,z=p[ix].T
    def setlevel(h,ratio):
        a=np.clip(ratio,0,1);z[:]+=a*a*(3-2*a)*(h-z)
    # Recover the west arm of the stream below the inked bridge symbol.
    setlevel(-.84,(6.5-abs(x-42.5-.09*(y+44.5)))/2.4*np.clip((38-abs(y+45))/7,0,1))
    setlevel(1.045,np.minimum((6.-distance(x,y,WEST))/3.9,(36.72-x)/1.15))
    # Banks under the lodgings and around the curved back courtyard.
    setlevel(1.067,np.minimum((7.-distance(x,y,EAST))/4.5,(x-49.28)/1.15))
    setlevel(1.064,np.minimum.reduce(((x-58)/7,(93-x)/5,(y+95)/5,(-y-34)/5)))
    setlevel(1.064,np.minimum.reduce(((x-81)/7,(130-x)/8,(y+82.44)/2.62,(-y-26)/8)))
    setlevel(-1.25,np.minimum.reduce(((x-91)/4,(128-x)/6,(-y-80.51)/2.71,(y+100)/4)))
    # Recess the bank directly behind the stone landing. The stones form its exposed edge.
    setlevel(-1.048,np.minimum.reduce(((x-93)/1.54,(121-x)/1.57,(-y-79.96)/.602,(y+87)/2)))
    p[ix,2]=z
    me.vertices.foreach_set('co',p.ravel());me.update()
    # Remove individual plants only in construction / excavation footprints.
    drop=[]
    for c in bpy.data.collections:
        if not c.name.startswith(('Grove','Flora','07  汀岸')):continue
        for a in list(c.objects):
            x,y=a.location[:2]
            if not 26.75<x<135 or not -103<y<-13:continue
            if (60<x<123 and -94<y<-34) or (36<x<49 and -76<y<-19) or min(distance(x,y,WEST),distance(x,y,EAST))<3.1:
                drop.append((c,a))
            elif a.parent is None:
                ok,q0,*_=ob.ray_cast((x,y,25),(0,0,-1))
                if ok and q0.z>.03 and a.location.z>.05:a.location.z=q0.z-.044
    for c,a in drop:c.objects.unlink(a)

def ribbon(m,points,width,h):
    ps=[Vector(p) for p in points]
    ns=[(b-a).normalized() for a,b in zip(ps,ps[1:])]
    side=[]
    for i in range(len(ps)):
        a,b=ns[max(0,i-1)],ns[min(i,len(ns)-1)]
        v=(a+b)/(1+a.dot(b));side.append(Vector((-v.y,v.x))*width*.5)
    for k,(a,b) in enumerate(zip(ps,ps[1:])):
        def pt(s,u,v=0):
            c=a.lerp(b,s)+side[k].lerp(side[k+1],s)*u
            return (*c,h+v)
        m.quad(mortar,pt(0,-1,-.007),pt(1,-1,-.007),pt(1,1,-.007),pt(0,1,-.007))
        n=round((b-a).length/.67)
        for s in (-1,1):
            m.quad(stones[4],pt(0,s,-.35),pt(1,s,-.35),pt(1,s),pt(0,s))
        for i in range(n):
            for jj,(u,v) in enumerate(((-1,-.786),(-.786,-.281),(-.281,.281),(.281,.786),(.786,1))):
                s,t=(i+.004)/n,(i+.996)/n
                m.quad(R.choice(stones if jj in (0,4) else g.paving),pt(s,u+.003),pt(t,u+.003),pt(t,v-.003),pt(s,v-.003))

def causeway():
    m=Mesh()
    ribbon(m,WEST,1.934,1.092);ribbon(m,EAST,2.16,G)
    q.paving(m,106,-78.09,4.266,1.689,G+.003,g.paving)
    end(m,'双溪间  条石路及杏花村南路')
    m=Mesh()
    for x in (-6.38,6.38):
        for i in range(6):
            for k in range(3):m.box(R.choice(stones),x,(k-1)*1.148,-.206-i*.443,1.304,1.142,.44)
        m.box(limestone,x,0,.044,1.32,3.47,.134)
    # Timber bents stand in the channel, spans are tied by paired stringers.
    for x in (-1.932,1.932):
        for y in (-1.13,0,1.13):
            m.spin(j.oldwood[3],x,y,[(-3,.149),(-.21,.131)],12)
            for k in (-1,1):
                m.tube(beam,(x,y,-1.017),(x+.841*k,y,-.183),.079,8)
        m.box(beam,x,0,-.297,.279,3.14,.194)
    for y in repeat(-1.28,1.28,5):m.box(j.warm,0,y,-.081,11.65,.161,.249)
    m.box(dark,0,0,.086,11.58,2.931,.072)
    for i in range(48):
        x=(i-23.5)*.241
        m.box(R.choice(j.oldwood),x,0,.072,.236,2.963,.14)
        for k in (-1,1):m.spin(bronze,x,1.18*k,[(.14,.019),(.148,.02)],6)
    for s in (-1,1):
        with m.at(0,s*1.348):
            for x in repeat(-6,6,8):
                m.box(nan,x,0,.553,.139,.947*.148,1.153)
                m.spin(nan,x,0,[(1.107,.087),(1.152,.108),(1.178,.065),(1.262,.091),(1.342,.018)],10)
            for z0 in (.29,.786,1.012):m.box(beam,0,0,z0,12,.114,.102)
            for i in range(40):m.box(nan,.30*(i-19.5),0,.536,.048,.052,.471)
    end(m,'杏四  三跨木梁桥',43,-44.5,1.062,b=.003)

def tablet(name,y,z,w,x=X,a=0,slab=False):
    m=Mesh();h=.806
    m.box(ebony,0,0,0,w,.118,h)
    m.box(ink,0,-.059,0,w-.107,.028,h-.093)
    for s in [-1,1]:
        m.box(ochre,0,-.077,s*(h/2-.047),w-.074,.019,.026)
        m.box(ochre,s*(w/2-.047),-.077,0,.025,.019,h-.074)
        m.box(beam,s*w*.32,0,.489,.06,.072,.32)
    if not slab:end(m,name+'  素额框',x,y,z,a,b=.007)
    fonts=[q.environ.get('YMY_FONT','')]+q.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+q.glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')+q.glob('/System/Library/Fonts/Supplemental/Songti.ttc')
    f=next((i for i in fonts if q.path.isfile(i)),None)
    if not f:raise ValueError('楷体缺失，请设置 YMY_FONT')
    cu=bpy.data.curves.new('额字','FONT');cu.font=bpy.data.fonts.load(f,check_existing=True)
    cu.body=name[::-1];cu.size=min(.52,(w-.34)/len(name));cu.align_x=cu.align_y='CENTER'
    cu.extrude=.009;cu.resolution_u=4;cu.space_character=1.091
    tmp=bpy.data.objects.new('额字坯',cu);group(COL).objects.link(tmp)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name=name+'  额字';me.materials.append(ebony if slab else gold)
    ob=bpy.data.objects.new(me.name,me);group(COL).objects.link(ob)
    ob.location=(x+.083*sin(a),y-.083*cos(a),z);ob.rotation_euler=(pi/2,0,a)
    if slab:ob.scale=(.84,.84,.753)
    bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cu)

def light(m,w,h,door):
    b=.901
    if not door:
        m.box(j.brick,0,0,.415,w,.212,.829)
        m.box(limestone,0,0,.837,w,.249,.092)
    else:
        m.box(beam,0,0,.45,w,.076,.841)
        for k in (-1,1):
            j.frame(m,0,.044*k,.477,w-.142,.59,honey,.022)
            m.tube(bronze,(w*.32,.046*k,.935),(w*.32,.097*k,.935),.039,10)
    for k in [-1,1]:m.box(nan,k*(w-.058)/2,0,h*.5,.058,.112,h)
    for z0 in (b,b+.227,h-.251,h):m.box(beam,0,0,z0,w,.097,.063)
    m.box(paper,0,.031,(h+b)*.5,w-.061,.006,h-b)
    ht=h-b-.478
    for i in (-1,0,1):
        m.box(honey,i*(w-.068)/4,0,b+.227+ht/2,.022,.045,ht)
    for i in range(6):
        m.box(honey,0,0,b+.227+ht*i/6,w-.067,.045,.021)
    for z0 in (b+.114,h-.125):
        for i in (-1,0,1):
            x=i*(w-.051)/3
            m.line(honey,[(x-.105,-.009,z0),(x,-.009,z0-.097),(x+.105,-.009,z0),(x,-.009,z0+.097),(x-.105,-.009,z0)],.013,4)

def sash(m,w,h,door):
    a=(w-.251)/4
    if door:
        m.box(ebony,0,0,.03,w,.186,.06)
        for s in (-1,1):
            for i in range(2):
                with m.at(s*(w/2-.235-i*.135),a*.48,.018,pi/2):light(m,a,h-.018,True)
    else:
        for i in range(4):
            with m.at((i-1.5)*a,0):light(m,a,h,False)
    m.box(beam,0,0,h+.092,w,.194,.182)

def lintel(m,w,z):
    m.box(beam,0,0,z-.11,w,.222,.289)
    m.box(ebony,0,0,z+.068,w,.255,.058)
    for k in (-1,1):
        x=k*w/2
        for i in range(3):
            m.box(beam,x-.17*k,0,z-.419+.069*i,.25+.197*i,.178,.075)
        m.tube(nan,(x-.112*k,0,z-.61),(x-.59*k,0,z-.187),.047,8)
        m.spin(honey,x-.383*k,0,[(z-.439,.021),(z-.397,.063),(z-.355,.046),(z-.311,.044)],8)

def gatebay(m,w,h,i):
    if i==2:
        for s in (-1,1):
            with m.at((w*.5-.228)*s,0,0,pi/2):
                a=w*.5-.188
                m.box(ebony,a/2,0,h*.5,a,.142,h-.045)
                for k in range(9):
                    m.box(nan,a*(k+.5)/9,-.071,h*.5,a/9-.005,.013,h-.061)
                for k in range(4):m.box(beam,a*.5,.09,h*(k+.469)/4,a-.003,.081,.098)
                x=a*.804
                m.tube(bronze,(x,-.074,1.217),(x,-.141,1.217),.104,14,.075)
                m.line(bronze,[(x+.075*cos(a0),-.165,1.132+.083*sin(a0)) for a0 in repeat(0,tau,17)],.013,7)
        m.box(ebony,0,0,.027,w,.137,.054)
    elif i in (1,3):
        m.box(j.brick,0,0,.416,w,.24,.832)
        m.box(limestone,0,0,.877,w,.287,.122)
        for k in range(17):
            m.box(nan,(w-.197)*(k-8)/16,0,1.746,.057,.076,1.688)
        for z0 in (1.087,2.381,2.528):m.box(beam,0,0,z0,w,.115,.062)
        for side in (-1,1):m.box(nan,(w-.287)/2*side,0,1.746,.112,.118,1.688)
    else:
        m.box(j.brick,0,0,.428,w,.329,.865)
        m.box(por,0,0,1.718,w,.29,1.742)
        m.box(limestone,0,0,.873,w,.359,.081)
        for s in (-1,1):j.frame(m,0,.15*s,1.747,w-.562,1.281,por,.052)
    m.box(beam,0,0,h+.069,w,.229,.192)

def building(main):
    y,z0,d,r,t,name=(-50,H,4.27,3.03,3.68,'春雨轩') if main else (-74.2,M,2.35,1.14,3.19,'涧壑余清')
    axes=AXES if main else (-8.15,-5.04,-1.82,1.82,5.04,8.15)
    w=axes[-1];k=3.03 if main else 2.625
    m=Mesh()
    q.plinth(m,w+.685,-d-.52,d+.52,z0-G,4 if main else 2,3.812,back=not main)
    if main:
        with m.at(y=4.79):q.plinth(m,5.91,0,3.18,z0-G,4,3.74,front=False)
    end(m,name+'  明台',X,y,G)
    m=Mesh()
    for s in (-1,1):
        with m.at(0,0,0,0 if s<0 else pi):
            for x in axes:
                if not(main and s>0 and abs(x)<5.4):g.post(m,x,-d,t,.14,nan)
                g.post(m,x,-r,t+.239,.146,nan)
                m.box(beam,x,-(d+r)/2,t-.052,.21,d-r+.39,.208)
            for i,(l,f) in enumerate(zip(axes,axes[1:])):
                mid=(l+f)/2
                if not(main and s>0 and abs(mid)<5.35):
                    with m.at(mid,-d):lintel(m,f-l,t)
                if not(main and s>0 and abs(mid)<5.35):
                    with m.at(mid,-r):
                        if main:sash(m,f-l,k,i==2)
                        elif i==2 and s>0:m.box(beam,0,0,k+.069,f-l,.229,.192)
                        else:gatebay(m,f-l,k,i)
                else:
                    with m.at(mid,-r):lintel(m,f-l,t)
            m.box(nan,0,-r,t-.18,w*2,.223,t-k-.308)
        with m.at(w*s,0,0,-s*pi/2):
            m.box(por,0,0,k*.5,2*r,.251,k)
            m.box(beam,0,0,k+.342,2*r,.284,.711)
            m.box(j.brick,0,0,.27,2*r,.32,.54)
    for x in axes:
        m.box(beam,x,0,t+.142,.286,d*2+.22,.342)
        m.box(beam,x,0,t+.641,.216,d*1.41,.286)
        for s in (-1,1):
            m.box(nan,x,s*.62*d,t+.419,.224,.232,.522)
            m.tube(beam,(x,s*.925*d,t+.151),(x,s*.551*d,t+.655),.075,8)
    m.box(beam,0,0,t+.326,2*w+.18,2*r+.32,.107)
    end(m,name+'  楠木梁架与折扇',X,y,z0)
    m=Mesh();g.roof(m,w+1.35,d+1.166,t+.253,2.17 if main else 1.418,w-d*.438)
    end(m,name+'  灰瓦卷棚',X,y,z0)
    tablet('春雨軒' if main else '澗壑餘清',y-d-.217,z0+t-.38,2.27 if main else 2.585)

def rear():
    m=Mesh()
    for sign in (-1,1):
        with m.at(sign*5.31,5.34,0,-sign*pi/2):
            g.post(m,0,0,3.16,.127,nan)
            for a in (-1,1):
                with m.at(a*1.152,0):sash(m,2.303,2.68,False)
    for x in AXES[1:-1]:
        g.post(m,x,7.491,3.127,.134,nan)
        m.box(beam,x,5.936,3.198,.227,3.91,.242)
    for i,(a,b) in enumerate(zip(AXES[1:-2],AXES[2:-1])):
        with m.at((a+b)/2,7.491,0,pi):sash(m,b-a,2.68,i==1);lintel(m,b-a,3.136)
    m.box(beam,0,5.53,3.309,10.681,4.249,.132)
    m.box(beam,0,3.26,3.539,10.681,.619,.654)
    for side in (-1,1):m.box(beam,side*5.31,5.342,3.103,.214,4.474,.494)
    with m.at(y=6.118):g.roof(m,6.245,2.624,3.35,1.167,4.951)
    end(m,'后厦  三楹',X,-50,H)

def leakwall(m,a,b,window=False,h=2.481):
    d=hypot(b[0]-a[0],b[1]-a[1])
    with m.at((a[0]+b[0])/2,(a[1]+b[1])/2,0,atan2(b[1]-a[1],b[0]-a[0])):
        m.box(j.brick,0,0,.121,d,.536,.398)
        m.box(limestone,0,0,.36,d,.522,.098)
        m.box(por,0,0,.68,d,.446,.556)
        if window:
            n=max(1,round(d/4.333))
            for i in range(n):
                w=d/n
                with m.at(w*(i+.5-n/2)):
                    for s in (-1,1):
                        m.box(por,s*(w+1.358)/4,0,1.542,(w-1.358)/2,.446,1.174)
                        j.frame(m,0,s*.228,1.548,1.447,1.276,j.brick,.102)
                        m.box(j.brick,s*.646,0,1.542,.069,.45,1.178)
                        m.box(j.brick,0,0,s*.546+1.542,1.277,.455,.084)
                    for a0 in (-1,1):
                        for k in range(-3,4):
                            u=max(-.613,k*.271-.506);v=min(.613,k*.271+.506)
                            m.tube(limestone,(u,0,1.542+a0*(u-k*.271)),(v,0,1.542+a0*(v-k*.271)),.029,5)
        else:m.box(por,0,0,1.542,d,.446,1.174)
        m.box(por,0,0,(h+2.125)/2,d,.446,h-2.125)
        m.box(j.brick,0,0,h+.005,d,.52,.119)
        m.box(ridge,0,0,h+.106,d,.71,.094)
        n=round(d/.248)
        for i in range(n):
            x=(i+.5-n/2)*d/n
            for s in (-1,1):m.tube(tile[i%5],(x,0,h+.216),(x,s*.392,h+.146),.055,7)
        m.box(tile[1],0,0,h+.237,d,.133,.111)

def yard():
    m=Mesh()
    q.paving(m,106,-63.121,3.16,16.491,0,stones,.644)
    for s in (-1,1):
        x=106+s*12.382
        leakwall(m,(x,-71.13),(x,-54.76),s>0)
        leakwall(m,(x,-71.13),(106+s*8.12,-71.13))
        leakwall(m,(x,-54.76),(106+s*8.52,-54.76))
        q.paving(m,106+s*6.648,-69.296,10.14,1.57,0,g.paving)
        q.paving(m,106+s*6.648,-57.924,10.14,1.57,0,g.paving)
        q.paving(m,106+s*10.931,-63.61,1.574,9.809,0,g.paving)
        path=[(106+s*9.14,-46.297),(106+s*9.35,-42.55),(106+s*8.25,-38.871),(106+s*5.802,-35.922),(106+s*2.467,-34.146),(106,-33.75)]
        for a,b in zip(path,path[1:]):leakwall(m,a,b)
    # A thin strip of eaves under the west wall. Open bays look into the court.
    for i in range(4):
        y=-55.22-2.231*i
        g.post(m,95.81,y,2.398,.095,nan)
        m.box(beam,94.766,y,2.443,2.434,.153,.156)
    m.box(beam,95.81,-58.56,2.366,.162,7.097,.218)
    with m.at(94.659,-58.56,0,pi/2):g.roof(m,4.279,1.603,2.538,.764,3.414,False)
    q.paving(m,106,-39.612,2.288,5.111,-.008,g.paving)
    end(m,'院落  廊、漏窗与北弧墙',0,0,G)
    m=Mesh()
    m.box(mortar,106,-80.108,-.396,24.01,.75,.791)
    for x in range(94,120):
        for i in range(5):
            m.box(R.choice(stones),x+.5,-80.489,-.133-i*.379,.996,.519,.375)
        m.box(limestone,x+.5,-80.476,.016,.997,.615,.132)
    end(m,'前池  驳石',0,0,G-.073)
    m=Mesh()
    q.paving(m,108.937,-79.214,5.74,2.012,.001,g.paving)
    for x in [98,99.99,112.481,114.471]:
        m.box(limestone,x,-80.461,.083,.227,.224,.176)
        m.spin(stones[3],x,-80.461,[(.082,.093),(.302,.09),(.344,.132),(.401,.132),(.47,.073)],9)
    for x in [99.,113.481]:
        m.box(beam,x,-80.461,.267,2.,.156,.274)
    end(m,'临池  坐槛',0,0,G)

def service():
    m=Mesh()
    for a,b in [((67,-83.361),(67,-65.674)),((67,-65.674),(84.4,-65.674)),
                ((84.4,-65.674),(84.4,-72.21)),((84.4,-74.37),(84.4,-85.91)),
                ((84.4,-85.91),(82.53,-85.91)),((67,-83.361),(68.17,-83.361))]:
        leakwall(m,a,b,False,2.288)
    with m.at(84.4,-73.29,0,pi/2):
        m.box(por,0,0,2.581,2.99,.529,.754)
        for x in (-1.162,1.162):
            m.box(j.brick,x,0,1.175,.265,.566,2.36)
            m.box(nan,x*.846,.479,1.109,.121,1.106,2.163)
        m.box(limestone,0,-.267,2.542,1.471,.12,.539)
        m.box(ebony,0,0,2.18,2.322,.63,.118)
        g.roof(m,1.792,.74,3.033,.36,1.459,False)
    end(m,'西南库院  东门与院墙',0,0,G)
    tablet('杏花村',-73.29,G+2.542,1.493,84.645,pi/2,True)
    m=Mesh()
    for s in (-1,1):
        for i in range(6):
            x=(i-2.5)*2.873
            g.post(m,x,-2.41*s,2.541,.118,nan)
        m.box(beam,0,s*2.41,2.491,14.696,.184,.269)
        m.box(j.brick,s*7.187,0,1.335,.287,4.867,2.701)
        with m.at(s*4.321,0):
            m.box(beam,0,0,2.68,.218,5.02,.189)
    m.box(j.brick,0,-2.392,1.333,14.286,.248,2.68)
    for i in range(-2,3):
        with m.at(2.873*i,2.41,0,pi):sash(m,2.873,2.215,i==0)
    m.box(beam,0,0,2.667,14.41,4.938,.145)
    q.plinth(m,7.529,-2.767,2.77,.256,2,2.381,front=False)
    g.roof(m,7.902,3.13,2.795,1.171,6.841,False)
    end(m,'杏花村  库院南排',75.41,-83.935,G)
    m=Mesh()
    for s in (-1,1):
        for k in range(4):
            with m.at(s*(2.164+k*1.122),-.84+.201*sin(k*4)):
                m.box(beam,0,0,.455,.783,.97,.892)
                for z0 in (.122,.791):m.box(ebony,0,0,z0,.811,.995,.079)
                for i in (-1,1):m.box(nan,i*.293,0,.496,.072,1.,.939)
    end(m,'库房  板凳与木箱',75.41,-83.935,G+.256)

def writing(m):
    m.box(paper,0,0,.005,.805,.427,.008)
    for sign in (-1,1):
        x=sign*.395
        m.tube(pale,(x,-.226,.027),(x,.226,.027),.024,13)
        for s in (-1,1):m.tube(ebony,(x,.225*s,.027),(x,.252*s,.027),.011,9)
    # Folded booklets with blue wrappers and exposed, stitched spines.
    for k in range(3):
        with m.at(-.678,.039,.046*k,.105*k):
            m.box(paper,0,0,.023,.228,.338,.039)
            for z0 in (.003,.044):m.box(j.lazuli,0,0,z0,.236,.342,.006)
            m.box(paper,-.069,.056,.049,.038,.161,.003)
            for y in repeat(-.127,.127,5):
                m.line(pale,[(.121,y,.004),(.121,y,.051),(.103,y,.051),(.103,y,.002)],.0022,5)
    m.spin(ebony,.742,.119,[(0,.071),(.021,.071),(.032,.064),(.152,.066),(.154,.055),(.023,.054)],18)
    for i in range(7):
        a=2.397*i
        x,y=.742+.094*cos(a),.119+.094*sin(a)
        z=U(.264,.355)
        m.tube(beam,(.742,.119,.041),(x,y,z),.008,7)
        m.tube(ebony,(x,y,z),(x,y,z+.024),.009,6,.002)
    m.box(dark,.57,-.104,.014,.167,.19,.028)
    m.spin(ink,.574,-.084,[(.025,.061),(.03,.062)],14)
    m.tube(honey,(.017,-.228,.019),(.29,-.252,.019),.01,9)
    m.tube(dark,(.017,-.228,.019),(-.021,-.225,.019),.012,9,.001)

def zither(m):
    # Thin arched soundboard, narrowed waist and shoulders, thirteen studs.
    pr=[(-.615,.075),(-.556,.076),(-.521,.056),(-.431,.057),(-.411,.079),(-.019,.093),
        (.077,.091),(.09,.083),(.18,.088),(.196,.102),(.542,.111),(.552,.098),(.613,.099)]
    for i,(x,w) in enumerate(pr):
        b=m.verts((x,u*w,.031+.028*(1-u*u)) for u in repeat(-1,1,10))
        a=m.verts([(x,w,.003),(x,-w,.003)])
        if i:
            for k in range(10):m.face(ebony,(p+k,b+k,b+k+1,p+k+1),True)
            m.face(ebony,(p+10,b+10,a,r));m.face(ebony,(p,r+1,a+1,b))
            m.face(ebony,(r,a,a+1,r+1))
        if i in (0,len(pr)-1):m.face(ebony,tuple(range(b,a+2)))
        p,r=b,a
    for x in (-.599,.55):m.box(dark,x,0,.058,.022,.149,.042)
    for i in range(7):
        m.tube(pale,(-.599,(i-3)*.009,.079),(.55,(i-3)*.016,.079),.0012,5)
    for u in (1/8,1/6,1/5,1/4,1/3,2/5,3/7,.5,4/7,3/5,2/3,3/4,4/5):
        m.spin(j.pearl,-.599+1.149*u,-.05,[(.035,.005),(.055,.005)],7)

def study():
    m=Mesh()
    # Partition the end rooms, leaving the two wide central passages open.
    for s in (-1,1):
        with m.at(s*5.31,0,0,pi/2):
            for k in (-1,1):
                with m.at(k*2.221,0):sash(m,1.624,2.901,False)
                g.post(m,k*1.431,0,3.972,.126,nan)
                j.curtain(m,1.02*k,0,2.782,.809,lake)
            m.box(beam,0,0,3.217,6.14,.232,.592)
        g.post(m,s*1.86,0,3.982,.146,nan)
        j.curtain(m,s*1.56,2.911,3.02,.698,pale)
    m.box(beam,0,0,3.839,17.27,.308,.302)
    for x in repeat(-8,8,9):
        m.box(nan,x,0,3.824,.135,5.944,.142)
    # One end wall receives a display shelf. The other is left clear for the couch.
    with m.at(-7.993,0,0,pi/2):
        for i in range(5):
            z0=.337+i*.494
            m.box(beam,0,0,z0,4.632,.636,.073)
            if i==4:continue
            for k in range(5):
                x=(k-2)*.892
                if (i+k)%3==0:j.vase(m,x,.032,z0+.039,U(.479,.635))
                else:
                    with m.at(x,.049,z0+.038):
                        for t in range(R.randint(2,6)):
                            m.box(paper,0,0,.024+t*.058,.416,.282,.046)
                            m.box(j.lazuli,0,0,.049+t*.058,.429,.287,.01)
                m.box(nan,x+.443*(1 if i%2 else -1),0,z0+.244,.051,.588,.473)
        for s in (-1,1):
            m.box(nan,s*2.29,0,1.207,.117,.626,2.414)
            m.box(ebony,s*.852,0,.177,.079,.583,.33)
    with m.at(-3.48,-1.231):
        j.table(m,2.551,1.031,.834)
        with m.at(0,0,.835):writing(m)
        j.vase(m,1.038,.104,.834,.684)
        with m.at(-.099,.993):j.table(m,.69,.556,.468)
    with m.at(3.43,.313):
        j.table(m,1.99,.722,.781)
        with m.at(0,0,.783):zither(m)
        with m.at(.103,.816):j.table(m,.748,.496,.473)
        j.vase(m,-.793,.166,.781,.69)
    with m.at(7.236,0,0,-pi/2):
        j.table(m,3.552,1.58,.441)
        m.box(lake,0,0,.493,3.451,1.545,.115)
        m.box(nan,0,.729,.788,3.465,.127,.561)
        for s in (-1,1):
            m.box(nan,s*1.702,0,.682,.153,1.541,.374)
            m.box(pale,s*.906,.097,.612,.842,.926,.116)
            m.tube(pale,(s*.906-.392,.447,.756),(s*.906+.392,.447,.756),.145,14)
        with m.at(z=.552):j.table(m,.946,.713,.316)
        with m.at(-.073,.012,.87):j.setting(m)
    with m.at(-3.359,5.946):
        j.table(m,1.91,.797,.809)
        with m.at(-.283,0,.81):j.setting(m)
        j.vase(m,.676,.064,.811,.893)
        for s in (-1,1):
            with m.at(.13*s,.842*s):j.table(m,.53,.461,.463)
    end(m,'春雨轩  花梨木案、榻与书格',106,-50,H,b=.0024)
    tablet('蕙氣清陰',-50.247,H+3.369,2.468)

def rocks(m,x,y,z,w,d,h,tone):
    n=13
    seed=U(-pi,pi);slant=U(-.24,.24)
    for j,(r,hh) in enumerate(((.622,-.29),(.963,.072),(1.,.307),(.796,.684),(.741,.844),(.409,.938),(.107,1))):
        def p(a):
            b=r*(1+.136*cos(4*a+seed)+.112*sin(5*a+1.4*hh))
            return x+w*(cos(a)*b+hh*slant),y+d*sin(a)*b,z+h*(hh+.087*sin(a+seed)+U(-.034,.033))
        i=m.verts(p(tau*k/n) for k in range(n))
        if j:
            for a in range(n):
                b=(a+1)%n
                m.face(tone,(last+a,last+b,i+b,i+a),R.random()<.8)
        last=i
    m.face(tone,tuple(range(i,i+n)))

def apricot(index):
    # A plate of a small fruit tree. Main forks, side shoots and folded leaves
    # carry their own varying geometry. There is no spring blossom in this scene.
    m=Mesh();bark=material('文杏  片状老皮','685341',.8,0,12,.004,.68,timber)
    shade=material('文杏  阴叶','33522E',.568,0,8,.00013,.54)
    sun=material('文杏  梢叶','778C37',.589,0,8,.00012,.45)
    base=Vector((0.,0.,-.23))
    fork=Vector((U(-.195,.195),U(-.162,.162),U(1.,1.452)))
    m.tube(bark,base,fork,.137,9,.105)
    up=Vector((0,0,1))
    for k in range(6):
        a=k*2.39998+U(-.174,.174)
        dist=U(.925,1.816) if k else .53
        ext=Vector((cos(a),sin(a),0.))
        turn=fork+ext*dist*.504+up*U(.514,1.171)
        outer=turn+ext*dist*.593+up*U(.52,1.21)
        m.tube(bark,fork,turn,.081,7,.047);m.tube(bark,turn,outer,.051,7,.024)
        for j0 in range(8):
            b=a+(-1)**j0*U(.546,1.71)
            root=turn.lerp(outer,j0/7)
            tip=root+Vector((cos(b),sin(b),U(.131,1.01)))*U(.572,.944)
            m.tube(bark,root,tip,.024,6,.007)
            for l in range(7):
                ang=b+U(-1.91,1.91);start=tip.lerp(root,l/10)
                vec=Vector((cos(ang),sin(ang),U(-.61,1.232)))*U(.272,.537)
                m.tube(bark,start,start+vec,.0057,4,.002)
                for i in range(10):
                    c=ang+(-1)**i*U(.67,1.24)
                    center=start+vec*(i+.6)/10
                    ray=Vector((cos(c),sin(c),U(-.733,.88)))*U(.119,.197)
                    v=Vector((-sin(c),cos(c),U(-.739,.739)))*ray.length*.371
                    j1=m.verts([center,center+.25*ray+v*.908,center+.508*ray+v,center+ray,
                         center+.508*ray-v,center+.25*ray-v*.908,center+.413*ray+up*.018])
                    mat=R.choice((shade,leaf,leaf,sun))
                    m.face(mat,(j1,j1+1,j1+2,j1+3,j1+6),True)
                    m.face(mat,(j1,j1+6,j1+3,j1+4,j1+5),True)
    return m.finish(BOT,'文杏  夏枝 %d'%index)

def garden():
    c=group(BOT);m=Mesh()
    terrain=bpy.data.objects.get('三园  地形与河床')
    graph=bpy.context.evaluated_depsgraph_get()
    if terrain:terrain=terrain.evaluated_get(graph)
    def height(x,y):
        if terrain:
            ok,p,*_=terrain.ray_cast((x,y,35.),(0.,0.,-1.),depsgraph=graph)
            if ok:return p.z
        return G-.056
    def tree(kind,x,y,s):
        me=groves._tree(kind,R.randrange(3),1)
        ob=bpy.data.objects.new('杏岛  '+{'pine':'油松','locust':'庭槐','shrub':'低灌'}[kind],me)
        c.objects.link(ob);place(ob,x,y,height(x,y)-.05,U(0,tau))
        ob.scale=(s,s,s*U(.91,1.107))
    forms=[apricot(i) for i in range(2)]
    for i,(x,y,s) in enumerate([(101.028,-62.18,1.21),(112.87,-64.072,1.38),
            (99.132,-66.43,.706),(114.12,-59.773,.82),(86.743,-58.619,1.179),
            (88.14,-66.23,1.24),(89.118,-74.17,1.321),(79.143,-71.487,1.43),
            (67.14,-57.133,1.264),(73.44,-60.15,.85),(92.139,-46.421,1.33),
            (99.839,-39.452,.822),(110.732,-38.551,1.471),(121.1,-74.444,1.336)]):
        ob=place(forms[i%2],x,y,height(x,y)-.018,U(0,tau),i>=2)
        ob.scale=(s,s,s*U(.864,1.101))
        for j0 in range(4):
            a0=j0*2.3999;rad=U(.723,1.385)
            tx=x+rad*cos(a0);ty=y+rad*sin(a0)
            tree('shrub',tx,ty,U(.316,.671))
            rocks(m,tx,ty,height(tx,ty)-.04,U(.29,.593),U(.341,.611),U(.389,.887),R.choice(stones))
    for x,y,s in [(111.24,-60.998,1.472),(99.129,-64.116,.893),(102.61,-38.789,1.974),
                  (113.81,-40.992,1.008),(111.33,-36.948,1.855),(94.382,-64.712,.891),
                  (122.481,-78.175,2.29),(94.582,-77.728,1.135)]:
        for i in range(8):
            a=i*2.39996;rad=U(.361,1.108)
            rocks(m,x+rad*cos(a),y+rad*sin(a),height(x,y)-.027,U(.293,.776),U(.246,.811),
                  s*U(.522,1.37),R.choice(stones))
    for i in range(75):
        a=i*2.39996
        x,y=106+U(6,21)*cos(a),-22.4+U(4,10)*sin(a)
        base=height(x,y)-.773
        rocks(m,x,y,base,U(.963,2.743),U(.722,2.145),min(U(2.741,5.094),max(.642,10.872-base)),R.choice(stones))
        if i%4==0:tree('pine',x,y,U(.913,1.427))
    for x,y,k,s in [(121.478,-53.2,'pine',1.34),(122.6,-64.1,'locust',1.21),
        (91.09,-69.641,'pine',1.09),(91.468,-56.465,'pine',1.556),
        (75.216,-72.425,'locust',1.331),(63.892,-61.742,'pine',.859),
        (58.129,-50.132,'pine',1.536),(57.416,-67.461,'pine',.911),
        (69.528,-92.073,'pine',1.137),(86.781,-92.186,'locust',.819),
        (33.077,-49.342,'pine',1.149),(54.763,-39.531,'locust',1.086),
        (54.103,-54.761,'pine',1.41),(81.232,-46.31,'pine',1.349)]:
        tree(k,x,y,s)
    for i in range(108):
        x,y=U(49,57),U(-73,-25)
        if height(x,y)>.27 and distance(x,y,EAST)>1.944:
            tree('shrub',x,y,U(.32,.97))
            if i%3==0:rocks(m,x,y,height(x,y)-.114,U(.38,.964),U(.44,1.003),U(.44,1.27),R.choice(stones))
    for x,y,s in [(94.293,-81.331,1.16),(97.341,-81.035,.685),(114.613,-81.575,.611),
                  (119.43,-80.921,1.082),(96.318,-62.122,.66),(115.71,-68.241,.52),
                  (105.973,-35.372,2.012),(108.233,-35.691,1.823)]:
        for k in range(7):
            a=tau*k/7
            rocks(m,x+cos(a)*U(.33,1.274),y+sin(a)*U(.217,.544),-.27 if y<-80 else G-.141,
                  U(.298,.923),U(.333,.741),s*U(.914,1.574),R.choice(stones))
    for i in range(23):
        x,y=U(124.,134.22),U(-77.,-31.)
        if height(x,y)>.41:tree(R.choice(('locust','pine')),x,y,U(.671,1.341))
    for i in range(13):
        y=U(-66.611,-58.923)
        x=R.choice((99.12,113.34))+U(-1.196,1.192)
        tree('shrub',x,y,U(.424,.718))
    # Blades emerge from interstices in the bank and the front court.
    for i in range(420):
        if i<187:
            x=R.choice((U(93,100.5),U(112,121)))
            y=U(-81.761,-80.631);z0=-.125
        else:
            x=R.choice((U(97.166,103.614),U(108.381,115.922)))
            y=U(-68.051,-58.913);z0=G-.084
        for n in range(11):
            a=n*2.39997+U(-.313,.316)
            r=U(.054,.227)
            th=U(.137,.428)*(1.574 if i<187 else .65)
            tx=x+cos(a)*r*.436;ty=y+sin(a)*r*.436
            dx=-sin(a)*.016;dy=cos(a)*.016
            u,v=tx+cos(a)*r*.58,ty+sin(a)*r*.58
            j0=m.verts([(tx,ty,z0),(u+dx,v+dy,z0+th*.719),(u-dx,v-dy,z0+th*.719),
                   (tx+cos(a)*r,ty+sin(a)*r,z0+th)])
            col=R.choice((leaf,j.jade,leaf))
            m.face(col,(j0,j0+1,j0+2));m.face(col,(j0+1,j0+3,j0+2))
    m.finish(BOT,'杏岛  轩后石峰与庭石')

VIEWS=(
    ('春雨轩',(105.531,-70.11,2.792),(106,-50.81,4.31),24,.423),
    ('涧壑余清',(98.219,-97.345,1.612),(106,-74.2,4.017),31,.338),
    ('蕙气清阴',(101.721,-49.482,3.199),(102.847,-51.576,2.756),28,3.612),
    ('杏岛木桥',(31.899,-40.531,2.749),(43,-44.511,1.795),26,.364),
    ('后厦',(105.516,-51.474,3.02),(106.017,-44.76,3.207),23,3.45),
)
def cameras():
    col=group('09  三园取景')
    for label,eye,target,lens,ev in VIEWS:
        if col.objects.get('巡景  '+label):continue
        data=bpy.data.cameras.new(label)
        data.lens=lens;data.clip_start=.017;data.clip_end=7800
        ob=bpy.data.objects.new('巡景  '+label,data)
        ob.location=eye
        ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        ob['exposure']=ev
        ob['朝向目标']=list(target)
        col.objects.link(ob)

def build():
    c=group(COL)
    if c.get('成院'):return c
    R.seed(1755)
    relief();causeway()
    building(False);building(True);rear();yard();service();study()
    garden();cameras()
    for s in bpy.data.scenes:
        if not s.objects.get('三园  地形与河床'):continue
        for col in (c,group(BOT),group('09  三园取景')):
            if col.name not in s.collection.children:s.collection.children.link(col)
    c['成院']=True;c['依据']='清华同衡《圆明园历史桥梁形制研究》、园图与后期平面。详见 research/近邻.md。'
    bpy.context.view_layer.update()
    return c
