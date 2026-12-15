# SPDX-License-Identifier: GPL-3.0-or-later
"""乾隆二十八年大宫门镀金烧古铜狮。单位为米。离线塑形只依赖 NumPy。"""
import numpy as np
from math import pi,sin,cos
T=2*pi
GOLD,BURNISH,SHADE,MOUTH,PUPIL,STONE,BASE,HIGH=range(8)
PALETTE=['CE943E','E9B258','94622F','3A251C','463226','BAAF98','A69982','F3C673']
def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)

class Cast:
    def __init__(self):
        self.p=[];self.t=[];self.c=[];self.size=0
    def add(self,P,F,c):
        P=np.asarray(P).reshape(-1,3)
        self.p.append(P)
        self.t.append(np.asarray(F,dtype=int).reshape(-1,3)+self.size)
        self.c.append(np.broadcast_to(c,(len(P),)))
        self.size+=len(P)
    def skin(self,P,c,rev=False,end=False):
        P=np.array(P)
        r,n,_=P.shape
        grid=np.arange(n*r).reshape(r,n)
        q=grid[:-1]
        v=np.roll(q,-1,axis=1)
        tri=np.stack([q,v,v+n, q,v+n,q+n],-1).reshape(-1,3)
        if end:
            for row,a in [(grid[0][::-1],P[0]),(grid[-1],P[-1])]:
                tri=np.vstack([tri,np.stack([row,np.roll(row,-1),np.full(n,P.size//3)],-1)])
                P=np.vstack([P.reshape(-1,3),a.mean(0)])
        self.add(P,tri[:,::-1] if rev else tri,c)
    def oval(self,c,ctr,r,n=13,m=8,R=None):
        t=np.arange(n)*T/n
        u=np.linspace(-pi*.493,pi*.493,m+1)[:,None]
        p=np.stack([np.cos(u)*np.cos(t),np.cos(u)*np.sin(t),np.sin(u)+t*0],-1)*r
        self.skin((p if R is None else p@R.T)+ctr,c,end=True)
    def cord(self,c,points,r,n=7):
        p=np.array(points,float)
        z=unit(np.gradient(p,axis=0))
        seed=np.eye(3)[np.argmin(np.abs(z[0]))]
        a=[unit(np.cross(seed,z[0]))]
        for t in z[1:]:a.append(unit(a[-1]-t*np.dot(a[-1],t)))
        a=np.array(a);b=np.cross(z,a)
        t=np.arange(n)[:,None]*T/n
        radius=np.broadcast_to(r,(len(p),))[:,None,None]
        self.skin(p[:,None,:]+radius*(a[:,None,:]*np.cos(t)+b[:,None,:]*np.sin(t)),c,end=True)
    def flute(self,c,knots,r,n=8,m=17):
        p=np.array(knots)
        t=np.linspace(0.,1.,m)[:,None,None]
        while p.shape[-2]>1:
            p=p[...,:-1,:]*(1-t)+p[...,1:,:]*t
        self.cord(c,p[:,0],np.interp(t.ravel(),np.linspace(0,1,len(r)),r),n)
    def curl(self,O,N,R,hand=1):
        # Ammonite-shaped relief with a real helical ridge and central boss.
        N=unit(np.array(N,float));u=unit(np.cross([0.,0.,1.],N));v=np.cross(N,u)
        r=np.linspace(1,.05,10)[:,None]
        t=np.arange(16)*T/16
        phase=t*hand+9.6*r
        z=.01+.88*np.sqrt(1-r*r)+.086*np.cos(phase)*np.sin(pi*r)**.34
        P=np.array(O)+R*((r*np.cos(t))[...,None]*u+(r*np.sin(t))[...,None]*v+z[...,None]*N)
        self.skin(P,GOLD,end=True)
        w=np.linspace(0,1,22)
        r=.95-.87*w
        t=-hand*9.6*r
        p=np.array(O)+R*((r*np.cos(t))[:,None]*u+(r*np.sin(t))[:,None]*v+
                           (.01+.88*np.sqrt(1-r*r)+.075*np.sin(pi*r)**.34)[:,None]*N)
        self.cord(BURNISH,p,R*(.09-.046*w),5)
    def plinth(self):
        def ring(w,d,h):
            b=.054
            return np.array([(-w+b,-d,h),(w-b,-d,h),(w,-d+b,h),(w,d-b,h),
                             (w-b,d,h),(-w+b,d,h),(-w,d-b,h),(-w,-d+b,h)])
        for z,h,w,d,slot in [(0,.155,1.01,1.285,STONE),(.155,.067,.953,1.202,BASE),
                               (.222,.052,.91,1.137,STONE),(.274,.224,.845,1.076,BASE),
                               (.498,.054,.888,1.13,STONE),(.552,.069,.921,1.162,BASE),
                               (.621,.096,.985,1.215,STONE),(.717,.083,1.02,1.28,STONE)]:
            f=.012
            self.skin([ring(w-f,d-f,z-.80),ring(w-.003,d-.003,z-.797),
                       ring(w,d,z-.8+f),ring(w,d,z-.8+h-f),ring(w-.003,d-.003,z-.803+h),
                       ring(w-f,d-f,z-.80+h)],slot,end=True)
        for s in [-1,1]:
            for j in range(11):
                x=(j-5)*.144
                self.oval(STONE,(x,s*1.077,-.414),(.069,.017,.062),9,6)
                self.oval(BASE,(x,s*1.094,-.414),(.027,.009,.022),8,4)
            for j in range(13):
                self.oval(STONE,(s*.846,(j-6)*.151,-.414),(.016,.068,.06),9,6)

class Clay:
    # A smooth union of locally sampled quadric fields. Subtract the oral
    # cavity, nostrils, ear folds and eye sockets before making the net.
    def __init__(self,step):
        self.s=step
        self.lo=np.array([-1.02,-1.35,-.10])
        self.a=np.full(np.ceil((np.array([1.02,1.28,2.59])-self.lo)/step).astype(int),5.,'f')
    def form(self,q,r,k=.05,subtract=False,bend=(0.,0.)):
        q=np.asarray(q)
        r=np.asarray(r)
        reach=r+k*2+.035+np.array([abs(bend[0]),abs(bend[1]),0])*r[2]
        slices=tuple(slice(max(0,int((a-b-l)/self.s)),min(size,int((a+b-l)/self.s)+2))
                     for a,b,l,size in zip(q,reach,self.lo,self.a.shape))
        x,y,z=[(v.astype('f')*self.s+self.lo[i]-q[i]).astype('f') for i,v in enumerate(np.ogrid[slices])]
        x=x-bend[0]*z;y=y-bend[1]*z
        d=(np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)-1.)*r.min()
        v=self.a[slices]
        if subtract:
            v[:]=np.maximum(v,-d)+.25/k*np.maximum(k-abs(v+d),0.)**2
        else:
            v[:]=np.minimum(v,d)-.25/k*np.maximum(k-abs(v-d),0.)**2
    def surface(self,cast):
        # Sign-changing edges share a dual cell vertex. Quad winding follows
        # the sign of each transition. No marching-cubes table or add-on.
        a=self.a;ids=np.arange(a.size,dtype='i4').reshape(a.shape)
        val=a.ravel()
        strides=np.array(ids.strides)//4
        polys=[];hits=[]
        for i in range(3):
            changes=np.diff(a<0,axis=i)
            start=[slice(None)]*3;start[i]=slice(None,-1)
            v=ids[tuple(start)][changes]
            j,k,l=np.roll(strides,-i)
            points=np.column_stack(np.unravel_index(v,a.shape)).astype('f')
            points[:,i]+=val[v]/(val[v]-val[v+j])
            q=v[:,None]-np.array([0,k,k+l,l])
            flip=val[v]>0
            q[flip]=q[flip,::-1]
            hits.append(points);polys.append(q)
        keys,indices=np.unique(np.vstack(polys).ravel(),return_inverse=True)
        Q=indices.reshape(-1,4)
        vertices=np.vstack(hits).repeat(4,0)
        pt=np.stack([np.bincount(indices,x) for x in vertices.T],1)/np.bincount(indices)[:,None]
        for _ in range(2):
            mid=pt[Q].mean(1).repeat(4,0)
            pt=.63*pt+.37*np.stack([np.bincount(indices,x) for x in mid.T],1)/np.bincount(indices)[:,None]
        p=pt*self.s+self.lo
        p[:,2]=np.maximum(.0,p[:,2])
        F=Q[:,[0,1,2,0,2,3]].reshape(-1,3)
        color=np.full(len(p),GOLD)
        x,y,z=p.T
        color[(z>1.41)&(z<1.72)&(y<-.64)&(y>-.95)&(abs(x)<.303)]=SHADE
        cast.add(p,F,color)

def sculpt(m,sign,step):
    a=Clay(step);e=a.form
    e((0,.35,.71),(.543,.686,.73),.14)
    e((0,.02,1.05),(.55,.624,.69),.14,bend=(0,-.25))
    e((0,-.128,1.32),(.617,.518,.54),.13)
    e((0,-.168,1.71),(.574,.523,.621),.12)
    e((0,-.277,1.921),(.525,.581,.464),.12)
    e((0,-.55,1.799),(.407,.406,.385),.077)
    e((0,-.848,1.898),(.184,.187,.16),.061)
    e((0,-1.004,1.834),(.188,.119,.09),.035)
    e((0,-.775,1.492),(.31,.221,.105),.064)
    for s in (-1,1):
        lift=.382 if s==-sign else 0.
        e((s*.49,.453,.516),(.316,.509,.485),.087,bend=(s*.096,-.31))
        e((s*.502,.232,.132),(.278,.471,.15),.069)
        e((s*.486,-.193,1.154),(.227,.329,.449),.099,bend=(-s*.17,.32))
        e((s*.535,-.448+lift*.18,.687+lift*.37),(.176,.214,.528-lift*.29),.087,
          bend=(-s*.08,.37+lift*.82))
        e((s*.547,-.671,.231+lift),(.179,.204,.223),.08,bend=(0,.51))
        e((s*.537,-.772,.142+lift),(.255,.267,.157),.052)
        for j in range(4):
            u=j-1.5
            e((s*.537+.113*u,-.945+.045*u*u,.136+lift),(.075,.132,.095),.027,
              bend=(-.15*u,.21))
            e((s*.505+.108*u,-.135+.043*u*u,.113),(.078,.124,.097),.032)
        e((s*.355,-.609,1.737),(.159,.201,.233),.082)
        e((s*.242,-.759,1.977),(.239,.113,.138),.051)
        e((s*.174,-.907,1.758),(.216,.164,.115),.038,bend=(-s*.51,0))
        e((s*.411,-.633,1.598),(.087,.139,.14),.05)
        e((s*.459,-.427,2.139),(.158,.206,.195),.07,bend=(-s*.25,0))
        e((s*.483,-.606,2.095),(.091,.083,.134),.023,True)
        e((s*.222,-.867,1.963),(.136,.089,.087),.019,True)
        e((s*.098,-1.12,1.844),(.057,.058,.038),.018,True)
        for row,(z,rx,ry,count,angle) in enumerate([
            (1.45,.574,.491,6,1.97),(1.639,.617,.537,7,2.18),
            (1.827,.616,.548,7,2.12),(2.015,.592,.527,6,1.85),
            (2.187,.491,.443,5,1.71),(2.311,.326,.327,5,2.35)]):
            for j in range(count):
                th=s*angle*(j+.37+.27*(row%2))/count
                shift=.032*cos(th*1.7+row*.8)
                c=(rx*sin(th),-.196+ry*cos(th),z+shift)
                rad=.113 if row<5 else .094
                e(c,(rad*1.19,rad*1.13,rad*1.13),.036)
                N=unit(np.array([sin(th),cos(th),max(0,(z-2.)*2.5)]))
                m.curl(np.array(c)+.060*N,N,rad,1 if (j+row)%2 else -1)
    e((0,-.938,1.614),(.343,.306,.106),.019,True)
    e((0,-.01,.012),(.338,.777,.294),.066,True)
    a.surface(m)
    # Fit relief bands to the actual surface of the sloping forearm.
    mask=a.a<0
    found=mask.argmax(axis=1)
    I,K=np.indices(found.shape)
    f=a.a[I,found,K];g=a.a[I,found-1,K]
    front=a.lo[1]+(found+f/np.maximum(g-f,.00001))*step
    def at(x,z):
        u,w=(x-a.lo[0])/step,(z-a.lo[2])/step
        i,k=int(u),int(w)
        u-=i;w-=k
        if found[i:i+2,k:k+2].min()==0:return -.7
        return np.array([1-u,u])@front[i:i+2,k:k+2]@np.array([1-w,w])
    m.front=at

def decorate(m,sign):
    line=m.flute; oval=m.oval; tube=m.cord
    # Exposed lower lip, tongue, canine teeth and recessed upper palate.
    oval(MOUTH,(0,-.781,1.612),(.322,.11,.107),22,10)
    oval(SHADE,(0,-.88,1.553),(.168,.084,.035),20)
    line(BURNISH,[(-.3,-.816,1.573),(0,-1.132,1.427),(.3,-.816,1.573)],
         [.009,.034,.009],9,22)
    line(GOLD,[(-.282,-.937,1.721),(0,-1.108,1.695),(.282,-.937,1.721)],
          [.031,.04,.031],9,22)
    for j in range(-3,4):
        oval(BURNISH,(j*.041,-1.015+.003*j*j,1.684+.002*j*j),(.023,.029,.035),9,5)
    for s in [-1,1]:
        line(HIGH,[(s*.226,-1.009,1.74),(s*.22,-1.017,1.622),
              (s*.188,-1.003,1.566)],[.037,.031,.003],11,11)
        line(BURNISH,[(s*.264,-.92,1.515),(s*.267,-.963,1.566),(s*.249,-.962,1.611)],
              [.03,.02,.004],9,9)
        # Arching eyelids and upswept brows. The gold rim is continuous with the nose.
        oval(SHADE,(s*.222,-.832,1.966),(.121,.068,.091),17,10)
        oval(BURNISH,(s*.217,-.864,1.958),(.087,.063,.07),18,10)
        oval(PUPIL,(s*.217,-.915,1.954),(.039,.021,.042),14,9)
        oval(HIGH,(s*.197,-.932,1.969),(.009,.006,.009),9,5)
        oval(MOUTH,(s*.099,-1.088,1.841),(.047,.022,.03),12,6)
        line(BURNISH,[(s*.092,-1.098,1.805),(s*.235,-1.148,1.855),
                        (s*.134,-1.073,1.925),(s*.048,-1.072,1.877)],
             [.013,.023,.019,.008],7,16)
        for k in range(3):
            line(BURNISH if k<2 else GOLD,[(s*.061,-.936+.026*k,1.969+.044*k),
                (s*.178,-.937+.024*k,2.084+.05*k),(s*.35,-.861+.019*k,1.992+.037*k),
                (s*.447,-.706+.017*k,2.103+.027*k)],
                [.009,.044-k*.007,.029,.007],8,18)
        line(BURNISH,[(s*.113,-.903,1.946),(s*.211,-.928,1.852),
                  (s*.359,-.843,1.91),(s*.418,-.736,1.977)],[.006,.015,.023,.006],7,17)
        # Downturned folded ears against the fringe.
        line(BURNISH,[(s*.414,-.552,2.251),(s*.512,-.629,2.306),
            (s*.682,-.565,1.981),(s*.478,-.673,2.016),(s*.401,-.676,2.099)],
            [.016,.033,.041,.021,.009],8,19)
        line(SHADE,[(s*.474,-.586,2.217),(s*.435,-.603,2.122),
             (s*.53,-.598,2.046)],[.023,.036,.015],8,11)
        for k in range(3):
            line(BURNISH,[(s*.036,-1.027,1.737+.026*k),
                (s*.107,-1.093,1.743+.03*k),(s*.246,-1.071,1.656+.03*k),
                (s*.403,-.816,1.84+.027*k),(s*.475,-.718,1.783+.055*k)],
                [.008,.016,.018,.012,.004],7,21)
        for j in range(4):
            oval(SHADE,(s*(.136+.046*j),-1.074+.006*j*j-(.007 if j==3 else 0.),1.785+.009*sin(j)),(.011,.011,.011),7,5)
        line(GOLD,[(s*.165,-.96,1.498),(s*.354,-.821,1.408),(s*.526,-.771,1.507),
              (s*.302,-.761,1.733),(s*.403,-.707,1.782)],[.029,.063,.077,.046,.01],11,24)
        m.curl((s*.361,-.799,1.517),[s*.42,-1.,0.],.088,-s)
        for k in range(3):
            line(BURNISH,[(s*(.042+k*.036),-.923,1.467),
                  (s*(.04+k*.067),-.928,1.408),(s*(.017+k*.054),-.854,1.358)],
                  [.011,.026,.004],7,10)
        # Each paw has four long curved claws. The inner paw carries the ball or cub.
        lift=.382 if s==-sign else 0.
        for j in range(4):
            u=j-1.5
            x=s*.537+.113*u;y=-1.038+.045*u*u;z=.14+lift
            oval(BURNISH,(x,y+.029,z+.016),(.064,.065,.065),11,7)
            line(BURNISH,[(x,y+.014,z),(x+.022*u,y-.079,z-.025),
                  (x+.03*u,y-.069,z-(.161 if lift else .139))],[.048,.039,.004],9,12)
            x=s*.505+.108*u;y=-.212+.043*u*u
            line(BURNISH,[(x,y+.016,.123),(x+.02*u,y-.068,.082),
                 (x+.039*u,y-.041,.008)],[.036,.029,.004],8,9)
        # The greaves follow the sloping carpus. Crosswise ridges finish inside a raised rim.
        h0=.266+lift;h1=1.045+.22*lift
        def shin(u,t):
            z=h0+u*(h1-h0)
            x=s*(.545-.027*u+(.116+.013*sin(pi*u))*t)
            return [x,m.front(x,z)-.017,z+.012*(1-t*t)]
        grid=np.array([[shin(u,t) for t in np.linspace(-1,1,11)] for u in np.linspace(0,1,12)])
        # Back wall goes into the leg; no suspended embossing.
        back=grid[:,::-1].copy();back[:,:,1]+=.15
        m.skin(np.concatenate([grid,back],1),GOLD,rev=s<0,end=True)
        for j in range(8):
            tube(BURNISH,[shin(j/7,t) for t in np.linspace(-1,1,14)],.012,7)
        for j in (-1,1):
            tube(BURNISH,[shin(u,j) for u in np.linspace(.0,1.,14)],.017,7)
        for j in range(4):
            x=s*(.626+.018*sin(j)+(.045 if lift else 0.))
            m.curl([x,-.373+.075*j,.37+lift+.096*j],[s*.98,-.27,.15],.072,s)
        for j in range(5):
            th=-.59+.395*j
            m.curl((s*(.486+.262*cos(th)),.377+.452*sin(th),.714+.085*cos(th)),
                   (s*cos(th),sin(th),.39),.099,-s)
    # Crown border, central glabella above the nose.
    for j in range(-3,4):
        u=j/3
        cen=(.35*u,-.719+.116*u*u,2.196+.035*cos(2.4*u))
        oval(GOLD,cen,(.099,.127,.103),12,8)
        m.curl(np.array(cen)+np.array([0,-.075,0]),(.62*u,-1,.33),.094,-1 if j>0 else 1)
    for j in range(7):
        t=T*j/7
        cen=(.192*cos(t),-.255+.198*sin(t),2.352+.017*sin(t))
        m.curl(cen,(.37*cos(t),.37*sin(t),1.),.098,1 if j<4 else -1)
    m.curl((0,-.25,2.378),(.01,-.09,1.),.104,1)
    for k in range(3):
        line(BURNISH,[(-.09-.034*k,-.796,2.11+.032*k),(0,-.928,2.056+.041*k),
                       (.09+.034*k,-.796,2.11+.032*k)],[.005,.014,.005],7,11)
    # Belt, studded edging, chased pendants and a flared hollow bell.
    def belt(t,h=0):
        return (.644*sin(t),-.133-.518*cos(t),1.375-.101*cos(t)+h)
    u=np.linspace(-pi,pi,62)
    tube(SHADE,[belt(t) for t in u],.089,10)
    for h in [-.067,.067]:
        tube(BURNISH,[belt(t,h) for t in u],.031,9)
    for t in np.linspace(-pi,pi,27,endpoint=False):
        N=np.array([sin(t),-cos(t),0.])
        O=np.array(belt(t))+.08*N
        oval(BURNISH,O,(.038,.039,.036),10,6)
        if abs(t)>.28 and abs(t)<1.5:
            oval(HIGH,O+.026*N,(.019,.014,.022),9,5)
    for t in [-1.22,-.69,-.38,.38,.69,1.22]:
        x,y,z=belt(t,-.048)
        for i in [-1,0,1]:
            line(BURNISH if not i else GOLD,
                 [(x+.019*i,y-.06,z+.02),(x+.026*i,y-.14,z-.112),
                  (x+.041*i,y-.091,z-.182),(x+.007*i,y-.081,z-.293)],
                  [.013,.041,.032,.003],7,13)
    line(GOLD,[(0,-.608,1.295),(0,-.782,1.311),(0,-.78,1.168)],
         [.052,.045,.041],10,12)
    t=np.arange(32)*T/32
    bell=[(.918,.013),(.942,.083),(.98,.119),(1.033,.145),(1.084,.126),
          (1.151,.095),(1.191,.047),(1.278,.04)]
    m.skin([np.stack([r*np.cos(t),-.776+r*np.sin(t),z+0*t],1) for z,r in bell],GOLD,end=True)
    for z,r in [(.987,.124),(1.038,.145),(1.102,.119),(1.20,.048)]:
        t=np.linspace(0,T,26)
        tube(BURNISH,np.stack([r*np.cos(t),-.776+r*np.sin(t),z+0*t],1),.012,6)
    for t in np.arange(10)*T/10:
        oval(BURNISH,(.12*cos(t),-.776+.12*sin(t),1.105),(.021,.022,.02),8,5)
    # Seated hindquarters. S-shaped tail wraps across the back and branches into a tuft.
    line(GOLD,[(.343,.678,.347),(.36,1.268,.61),(-.48,1.283,.71),
            (-.318,1.13,1.094),(.123,.956,1.071)],[.082,.088,.092,.059],12,36)
    for k in range(-2,3):
        line(BURNISH if k%2 else GOLD,[(.115,.956,1.068),(.401,1.107,1.263+.069*k),
                    (.415,1.089,.86+.086*k),(.224,1.015,.94+.074*k)],[.048,.054,.007],8,15)

    x=-sign*.535
    if sign>0:
        center=np.array([x,-.793,.226])
        oval(SHADE,center,(.226,.226,.226),24,15)
        for j in range(34):
            z=1.-(j+.5)*2/34
            t=j*2.399963
            n=np.array([np.sqrt(1-z*z)*cos(t),np.sqrt(1-z*z)*sin(t),z])
            u=unit(np.cross(n,[0,0,1]));w=np.cross(n,u)
            O=center+n*.225
            tube(BURNISH,[O+.063*(u*cos(t)+w*sin(t))-.008*n for t in np.linspace(0,T,7)],.009,6)
            oval(GOLD,O,(.024,.025,.024),8,5)
    else:
        # Supine cub raises its head between the claws, with two curled front paws.
        oval(GOLD,(x,-.709,.2),(.215,.232,.218),19,12)
        oval(GOLD,(x-.085,-.918,.178),(.19,.16,.177),19,12)
        oval(BURNISH,(x-.085,-1.061,.131),(.102,.055,.051),12,7)
        for s in (-1,1):
            oval(GOLD,(x-.077+s*.149,-.981,.242),(.068,.061,.071),12,7)
            oval(SHADE,(x-.081+s*.072,-1.046,.212),(.039,.033,.032),11,7)
            oval(PUPIL,(x-.08+s*.064,-1.072,.215),(.018,.014,.02),9,6)
            oval(GOLD,(x-.09+s*.166,-.931,.089),(.067,.119,.066),10,7)
            m.curl((x-.08+s*.112,-1.014,.259),(s*.4,-1,.31),.054,s)
        oval(SHADE,(x-.085,-1.108,.161),(.036,.027,.018),10,6)
        line(BURNISH,[(x+.141,-.77,.136),(x+.386,-.738,.188),
             (x+.27,-.614,.36),(x+.17,-.737,.246)],[.038,.034,.013],7,17)

def pigment(p,t,kind):
    """Directional visibility baked per vertex, independent of the moving sun."""
    n=np.zeros_like(p)
    a,b,c=p[t].transpose(1,0,2)
    g=np.cross(b-a,c-a)
    for row in t.T:
        np.add.at(n,row,g)
    n=unit(n)
    shade=np.zeros(len(p));weight=np.zeros(len(p))
    for j in range(23):
        z=1.-(j+.5)*1.84/23
        azi=2.39996323*j
        w=np.array([cos(azi)*np.sqrt(1.-z*z),sin(azi)*np.sqrt(1.-z*z),z])
        u=unit(np.cross(w,[0.,0.,1.]))
        v=np.cross(w,u)
        i=np.floor((p@u+4.)*43).astype(int)
        k=np.floor((p@v+4.)*43).astype(int)
        ids=i*384+k
        depth=p@w
        buf=np.full(384*384,-8.)
        np.maximum.at(buf,ids,depth)
        dot=(n@w).clip(0,1)
        shade+=np.clip((buf[ids]-depth-.018)/.069,0.,1.)*dot
        weight+=dot
    occ=shade/np.maximum(.1,weight)
    p0=p[:,0];p1=p[:,1];p2=p[:,2]
    mix=.5*np.sin(15*p0+27*p1-21*p2)+.31*np.sin(68*p0+53*p1+87*p2)+.19*np.cos(167*p2-134*p1)
    palette=np.array([[int(h[k:k+2],16)/255 for k in (0,2,4)] for h in PALETTE])
    rgb=((palette[kind]+.055)/1.055)**2.4
    metal=(kind!=STONE)&(kind!=BASE)
    rgb*=np.where(metal,(1.-.79*occ)**1.72*(1.+.133*mix),1.-.45*occ)[:,None]
    rgb[metal,2]*=1.+occ[metal]*.23
    return n,rgb.clip(.001,1.)


def geometry(sign,step=.023):
    m=Cast()
    m.plinth()
    sculpt(m,sign,step)
    decorate(m,sign)
    # Keep the ball studs and the tips of the claws seated on the stone.
    for run in m.p:
        if run[:,2].max()>0:run[:,2]=np.maximum(0,run[:,2])
    pos=np.vstack(m.p)
    tris=np.vstack(m.t).astype('i4')
    slots=np.concatenate(m.c).astype('i4')
    # Keep the 0.8 m plinth separate from the documented 2.43 m bronze.
    metal=(slots!=STONE)&(slots!=BASE)
    dims=np.array([1.76,2.27,2.43])
    pos[metal]*=dims/np.ptp(pos[metal],axis=0)
    pos[:,2]+=.8
    assert np.allclose(np.ptp(pos[metal],axis=0),dims)
    # Tighten and clean the casting before export. All faces retain one finish.
    q=pos[tris]
    keep=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-10
    tris=tris[keep]
    normals,rgb=pigment(pos,tris,slots)
    assert np.isfinite(pos).all() and np.isfinite(rgb).all()
    assert np.min(tris)>=0 and np.max(tris)<len(pos)
    return pos,tris,slots,normals,rgb


def build(step=.023):
    """Replace only the two historical lion meshes. Leave object transforms intact."""
    import bpy
    from craft import group,material
    names=('鎏金铜','镀金铜亮纹','沉铜','铜腔','铜瞳','青石','灰石','鎏金铜尖')
    mats=[]
    for i,tag in enumerate(names):
        stone=i in (STONE,BASE)
        m=material('宫狮  '+tag,PALETTE[i],(.35,.27,.43,.62,.45,.76,.74,.24)[i],
                   .0 if stone else .87,6. if stone else 21.,.0017 if stone else .00043,.22)
        graph=m.node_tree
        attr=graph.nodes.get('宫狮烘色')
        if not attr:
            attr=graph.nodes.new('ShaderNodeAttribute')
            attr.name='宫狮烘色'
            attr.attribute_name='Pigment'
            attr.location=(65,510)
        graph.links.new(attr.outputs['Color'],graph.nodes.get('Principled BSDF').inputs['Base Color'])
        mats.append(m)
    results=[]
    for sign,name in [(-1,'烧古铜狮  西'),(1,'烧古铜狮  东')]:
        p,f,slot,n,rgb=geometry(sign,step)
        me=bpy.data.meshes.new(name+' 铸造')
        me.from_pydata(p.tolist(),[],f.tolist())
        for mat in mats:me.materials.append(mat)
        me.polygons.foreach_set('material_index',np.ascontiguousarray(slot[f[:,0]],dtype='i4'))
        me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
        color=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
        color.data.foreach_set('color',np.column_stack([rgb,np.ones(len(p))]).astype('f4').ravel())
        me.update()
        obj=bpy.data.objects.get(name)
        if obj is not None:
            old=obj.data
            obj.data=me
            if old.users==0:bpy.data.meshes.remove(old)
        else:
            obj=bpy.data.objects.new(name,me)
            group('12  大宫门').objects.link(obj)
            obj.location=(279.+sign*8.34,-571.47,1.5)
        me.name=name
        obj['形制依据']='乾隆二十八年大宫门镀金烧古铜狮。高 2.43 米，宽 1.76 米，长 2.27 米。姿态与细部参照乾清门同类实物推演。'
        results.append(obj)
        print('LION',obj.name,len(p),len(f),list(obj.location),flush=True)
    return results
