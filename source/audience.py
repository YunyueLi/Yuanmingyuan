# SPDX-License-Identifier: GPL-3.0-or-later
"""正衙  御前细作。作为独立的清宫陈设推演层叠加到 zhengda 后。"""
from craft import *
from math import tau
import zhengda as hall
from glob import glob
import os

COL='24  正衙  御前细作'
def mat(name,h,rough=.45,metal=0,grain=None,coat=0):
    return material('御前  '+name,h,rough,metal,38,.00014,.31,grain,coat)
felt=mat('猩猩毡','882429',.81)
velvet=mat('赭绒','64202A',.79)
satin=mat('明黄缎','ECAB35',.47,.09,(1.,3.,1.))
thread=mat('盘金绣','F3D47D',.4,.29)
azur=mat('湖色绣','317E80')
rose=mat('绛红线','C85641')
for c in (felt,velvet,satin,thread,azur,rose):
    bs(c).inputs['Sheen Weight'].default_value=.36 if c==satin else .235
pearl=mat('白玉','E5D7B8',.239,.079,None,.23)
skin=mat('青玉釉','86A98A',.27,.09,None,.27)
foil=mat('鎏金','D7A14B',.283,.765)
brass=mat('錾花铜','94612D',.357,.66)
lac=mat('紫檀竖纹','52261F',.31,.005,(1.,1.,.087),.19)
rim=mat('紫檀横纹','70342B',.304,.005,(.05,1.,1.),.217)
ebony=mat('乌木','241B1A',.36,.09)
en=mat('天蓝珐琅釉','279595',.255,.225,None,.245)
sea=mat('宝蓝珐琅釉','184865',.289,.278,None,.28)
wine=mat('红珊瑚','AE372A',.24,.16,None,.36)
agate=mat('碧玉釉','215D4D',.288,.205,None,.36)
def put(m,name,x=0,y=0,z=0,a=0,b=0):
    obj=m.finish(COL,name,b)
    return place(obj,hall.X+x,hall.Y+y,hall.FLOOR+z,a)
def twin(o,x,y,z,a=0):return place(o,hall.X+x,hall.Y+y,hall.FLOOR+z,a,True)

# 以连续截面扫出细丝和雕刻。相邻段共享一圈截面，弯折处没有散开的平端。
def sweep(m,c,path,r,n=6):
    pts=list(map(Vector,path))
    if len(pts)<2:return
    origin=len(m.v)
    for j,p in enumerate(pts):
        axis=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
        u=axis.orthogonal().normalized() if j==0 else (u-axis*u.dot(axis)).normalized()
        v=axis.cross(u).normalized()
        a=r(j/(len(pts)-1)) if callable(r) else r
        base=m.verts(p+a*(u*cos(t*tau/n)+v*sin(t*tau/n)) for t in range(n))
        if j:
            for k in range(n):
                h=(k+1)%n
                m.face(c,(base-n+k,base-n+h,base+h,base+k),True)
    m.face(c,tuple(reversed(range(origin,origin+n))))
    m.face(c,tuple(range(base,base+n)))
def bead(m,c,x,y,z,w,d,h,n=12,k=7):
    for j in range(k+1):
        a=pi*(j/k-.5)
        i=m.verts((x+w*cos(a)*cos(t),y+d*cos(a)*sin(t),z+h*sin(a)) for t in (tau*b/n for b in range(n)))
        if j:
            for b in range(n):
                e=(b+1)%n
                if j==1:m.face(c,(i-n+b,i+e,i+b),True)
                elif j==k:m.face(c,(i-n+b,i-n+e,i+b),True)
                else:m.face(c,(i-n+b,i-n+e,i+e,i+b),True)
def flower(m,fn,x,z,r,c1,c2,n=7,flat=False):
    # 以展瓣与隆起棱线组成小团花。可贴合弧柱、布面和牙板。
    for j in range(n):
        a=tau*j/n
        def p(u,v,d=0):return fn(x+r*(u*cos(a)-v*sin(a)),z+r*(u*sin(a)+v*cos(a)),r*d*(.13 if flat else 1))
        i=m.verts([p(u,v,d) for u,v,d in ((.057,0,.02),(.346,-.171,.08),(.77,-.256,.06),
                  (1.,-.087,.028),(.979,.156,.087),(.617,.249,.02),(.416,.184,.025),(.567,0,.234))])
        for b in range(7):m.face(c1 if b<4 else c2,(i+b,i+(b+1)%7,i+7),True)
    if flat:
        p=fn(x,z,.0013)
        bead(m,c2,*p,r*.186,r*.17,.0016,10,4)
        for j in range(n):
            a=tau*j/n
            sweep(m,c2,[fn(x+r*t*cos(a),z+r*t*sin(a),.0032) for t in (.18,.5,.82)],.00103,5)
    else:bead(m,c2,*fn(x,z,r*.172),r*.242,r*.242,r*.223,7,4)
def spiral(m,c,fn,x,z,r,flip=1,a=0):
    sweep(m,c,[fn(x+flip*r*(1-.844*t)*cos(1.33*tau*t+a),
                z+r*(1-.844*t)*sin(1.33*tau*t+a),.004) for t in repeat(0,1,18)],lambda t:r*(.149-.093*t))
def throne():
    # 中扇团龙。下部回身，左右各出趾爪，额上分双角，鬣毛与须另起金线。
    m=Mesh()
    def front(x,z,p=0):return (x,-p,z)
    def thread2(c,path,r,h=.021,n=6):sweep(m,c,[(x,-h,z) for x,z in path],r,n)
    body=[(-.034,.061),(-.062,.092),(-.126,.078),(-.132,.031),(-.103,.005),(-.034,-.022),
         (.062,-.031),(.125,-.064),(.101,-.118),(.021,-.127),(-.046,-.101),(-.084,-.074),(-.117,-.077),(-.134,-.106)]
    def soften(path):
        v=[path[0],*path,path[-1]]
        for i in range(1,len(v)-2):
            for t in (0,.25,.50,.75):
                yield tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
                          for a,b,c,d in zip(*v[i-1:i+3]))
        yield path[-1]
    pts=list(soften(body))
    thread2(brass,pts,lambda t:.027*(1-.936*t**2),.024,10)
    for j,(x,z) in enumerate(pts[1:-1]):
        v=Vector(pts[j+2])-Vector(pts[j]);v.normalize();u=Vector((-v.y,v.x))
        a=.025*(1-.936*((j+1)/len(pts))**2)
        sweep(m,foil,[(x+a*(u.x*sin(t)+v.x*.3*cos(t)),-.024-a*cos(t),z+a*(u.y*sin(t)+v.y*.3*cos(t)))
             for t in repeat(-1.46,1.46,6)],.00196,5)
    for s in (-1,1):
        def P(seq,rad=.004,c=foil,h=.047):
            thread2(c,list(soften([(s*x,z) for x,z in seq])),rad,h)
        for x,z,up in ((.075,-.02,1),(.042,-.12,-1)):
            if up>0:
                P([(x,z),(.107,.03),(.141,.035),(.126,.063)],.011)
                a,b=.126,.063
            else:
                P([(x,z),(.055,-.086),(.091,-.081),(.104,-.052)],.009)
                a,b=.104,-.052
            for j in range(5):
                t=(j-2)*.73
                P([(a,b),(a+.021*sin(t),b+.018*cos(t)),(a+.03*sin(t-.39),b+.026*cos(t-.39))],
                  lambda v:.0045-.0037*v)
        P([(.019,.083),(.029,.122),(.039,.128),(.047,.159)],lambda t:.008*(1-.755*t))
        P([(.033,.124),(.059,.127),(.068,.151)])
        P([(.039,.107),(.052,.137)])
        for j in range(6):
            r=.027+j*.009
            P([(.025,.085-.009*j),(.04,.098-.012*j),(.067,.087-.012*j),(.072+.21*r,.104-.015*j)],
              lambda t:.009-.0083*t,rim,.057)
        bead(m,foil,s*.014,-.055,.063,.026,.021,.034)
        bead(m,pearl,s*.017,-.073,.074,.0095,.006,.0067)
        bead(m,ebony,s*.017,-.078,.073,.0057,.0034,.0047)
        P([(.002,.068),(.007,.079),(.019,.083),(.027,.079),(.032,.075)],.003,brass,.078)
        P([(.009,.074),(.015,.069),(.021,.069),(.028,.074)],.002,foil,.078)
        P([(.004,.056),(.011,.06),(.017,.055),(.025,.059),(.034,.067)],.002,brass,.076)
        P([(.002,.084),(.005,.093),(.012,.098),(.019,.113)],lambda t:.005-.004*t,foil,.066)
        for k in range(3):
            P([(.006+.009*k,.017),(.012+.009*k,.005),(.017+.011*k,-.003),(.015+.013*k,-.017-.004*k)],
              lambda t:.0038-.0037*t,brass,.063)
        P([(.003,.079),(.01,.089),(.022,.088),(.036,.094),(.042,.103)],.005,brass,.077)
        bead(m,brass,s*.009,-.078,.045,.013,.011,.009)
        P([(.014,.042),(.038,.038),(.062,.061),(.081,.062),(.087,.049),(.077,.038),(.071,.045)],
          lambda t:.0035-.0029*t,thread,.081)
        P([(.016,.031),(.027,.011),(.044,-.001),(.047,-.019)],lambda t:.004-.003*t,foil,.064)
        P([(.016,.025),(.014,.014)],lambda t:.003-.0025*t,pearl,.069)
    bead(m,wine,0,-.063,.021,.02,.007,.009)
    bead(m,foil,0,-.063,.012,.023,.0085,.007)
    bead(m,pearl,0,-.055,-.026,.016,.016,.016)
    # 暗漆衬底托住高浮雕。保存后方原木圆纹，无须切削旧网格。
    hall.disk(m,lac,0,.006,.001,.184,42,.018)
    hall.disk(m,lac,0,.035,.001,.158,36,.078)
    for s in (-1,1):
        for x,z,r in ((.084,.119,.019),(.026,-.074,.021),(.144,-.006,.014)):
            spiral(m,brass,front,x*s,z,r,s)
        for i in range(6):
            P([(.04,.036-.01*i),(.06,.054-.012*i),(.081,.039-.009*i),(.091,.047-.01*i)],lambda t:.0026-.0023*t,foil,.043)
    thread2(foil,[(.181*cos(a),.181*sin(a)) for a in repeat(0,tau,50)],.003,.004)
    put(m,'明扇  金团龙与火珠',0,2.202,1.472)
    # 如意牙条、卷叶、托泥和踏凳。
    m=Mesh()
    for y,z,w in ((-.509,.539,1.902),(-.517,.068,1.906),(-.453,.379,1.67)):
        for r,c in ((.009,rim),(.0038,foil)):
            m.tube(c,(-w/2,y,z+.74*r),(w/2,y,z+.74*r),r,8)
    for s in (-1,1):
        with m.at(.855*s,-.463,.746):
            m.box(lac,0,.001,0,.142,.046,.289)
            for t in (-1,1):m.box(foil,0,-.024,t*.135,.163,.052,.018)
            flower(m,lambda x,z,d:(x,-.026-d,z),0,.014,.068,brass,foil)
        for x in (.219,.537):
            spiral(m,rim,lambda x,z,d:(x,-.381-d,z),s*x,.247,.081,s,.399)
            spiral(m,foil,lambda x,z,d:(x,-.391-d,z),s*x,.247,.081,s,.399)
        for z,c,r in ((.319,lac,.026),(.332,brass,.009),(.31,rim,.013)):
            sweep(m,c,[(s*x,-.381,z-.054*sin(x*8.38)**2-.078*(x/.754)**7) for x in repeat(0,.764,40)],r)
        for i in range(6):
            flower(m,lambda x,z,d:(x,-.464-d,z),(.062+.12*i)*s,.404,.032,foil,brass,5)
        for u in (-1,1):
            sweep(m,rim,[(s*x,.366*u-.072,.01+z) for x,z in ((.819,.057),(.726,.137),(.868,.335),(.819,.461))],.017)
    flower(m,lambda x,z,d:(x,-.39-d,z),0,.237,.103,rim,foil,9)
    for z,w,d,h,c in ((.019,1.226,.431,.03,lac),(.135,1.161,.375,.072,rim),(.169,1.209,.395,.024,foil),
                   (.193,1.254,.423,.042,lac),(.222,1.147,.352,.025,velvet)):
        m.box(c,0,-.799,z,w,d,h)
    for s in (-1,1):
        for t in (-1,1):
            sweep(m,lac,[(s*x,-.799+t*.134,z) for x,z in ((.541,.029),(.506,.07),(.531,.131))],.044,8)
        for j in range(6):flower(m,lambda x,z,d:(x,-.989-d,z),(.046+.086*j)*s,.133,.031,brass,foil,6)
    put(m,'紫檀  束腰、卷草牙子、托泥与足踏',0,1.894,.483)

def carpets():
    # 原地平顶为 .4545，旧铺垫至 .4755。猩猩毡落到前面并随踏跺转折。
    m=Mesh()
    def rug(x,y,w,d,bot=.455):
        m.box(felt,x,y,(.486+bot)/2,w,d,.486-bot)
    rug(0,1.278,5.837,2.399)
    rug(0,2.803,2.264,.65)
    for k in (-1,1):
        rug(k*1.52,2.6,.775,.245)
        rug(k*2.274,2.527,.729,.098)
    # 顶边压绳和襞积，侧边用窄暗红贴边。
    for s in (-1,1):
        for i in range(2):
            x=s*(2.857-.038*i)
            m.box(velvet,x,1.278,.487,.019,2.391,.0024)
            x=s*(1.975-.047*i)
            m.box(velvet,x,.127+.031*i,.487,1.78,.014,.0024)
    outline=[(-.956,.011),(-.956,.152),(-.944,.166),(-.683,.166),(-.674,.181),(-.674,.305),
             (-.662,.316),(-.399,.316),(-.392,.33),(-.392,.447),(-.382,.471),(.078,.486)]
    for i,((a,b),(c,d)) in enumerate(zip(outline,outline[1:])):
        for x1,x2,ma in ((-1.069,-1.007,velvet),(-1.007,1.007,felt),(1.007,1.069,velvet)):
            m.quad(ma,(x1,a,b),(x2,a,b),(x2,c,d),(x1,c,d))
    for s in (-1,1):
        for x,r,c in [(1.066,.009,felt),(1.015,.004,rim),(.973,.005,velvet)]:
            sweep(m,c,[(s*x,y-.002,z+.003) for y,z in outline],r)
        for y,z in ((-.666,.17),(-.383,.317),(.070,.472)):
            m.tube(brass,(-1.069,y,z),(1.069,y,z),.009,8)
            bead(m,foil,s*1.067,y,z,.032,.026,.021,9,5)
    put(m,'地平  猩猩毡、包边与压杆',b=.0016)
    # 按坐垫的圆转和垂边构造连续缎面，用相同参数使绣纹贴合。
    m=Mesh()
    def silk(u,v,h=0):
        d=.657+.009*cos(2.046*u)*cos(2.7*v)-.006*(u/.758)**10
        q=max(0,min(1,(-v-.40)/.18))
        wave=sin(28*u+.55*cos(13*u))*.0046+sin(57*u)*.002
        return (u,min(.351,max(-.446,v)) +q*(wave-.007-h),
          d-.128*q*q+.46*wave*q-.003*q*sin(19*u)+(1-q)*h)
    def cloth(u,v,h):return silk(u,v,h+.0018)
    def patch(j0,j1,ma,rise=0,steps=4):
        for j,b in enumerate(repeat(j0,j1,steps)):
            i=m.verts(silk(u,b,rise) for u in repeat(-.761,.761,61))
            if j:
                for k in range(61):m.face(ma,(i-62+k,i-61+k,i+1+k,i+k),True)
    patch(-.58,-.4,satin,0,10);patch(-.4,.35,satin,0,14)
    patch(-.57,-.555,velvet,.001)
    for v in (-.57,-.554,-.44,-.345,.303):
        sweep(m,thread,[cloth(x,v,.001) for x in repeat(-.759,.759,77)],.0036)
    for i in range(17):
        u=(i-8)*.089
        flower(m,cloth,u,-.505,.036,rose,thread,5)
        for s in (-1,1):
            sweep(m,azur,[cloth(u+s*t*.043,-.503+.032*sin(t*pi),.002) for t in repeat(0,1,10)],.0027,5)
    for x in (-.562,-.285,0,.285,.562):
        for y in (-.172,.125):
            flower(m,cloth,x,y,.074,thread,rose,9,True)
            for k in range(10):
                a=k*tau/10
                flower(m,cloth,x+.098*cos(a),y+.098*sin(a),.021,thread,azur,5,True)
            for r,c in ((.128,thread),(.124,rose)):
                sweep(m,c,[cloth(x+r*cos(a),y+r*sin(a),0) for a in repeat(0,tau,38)],.0023,5)
    for s in (-1,1):
        x=.756*s
        for v in (-.573,-.475):
            sweep(m,thread,[silk(x,v,.002),silk(x+.007*s,v,.001)],.0035)
        sweep(m,thread,[cloth(x,v,.003) for v in repeat(-.58,.35,28)],.004)
        # 沿边收口，绣套两端包住原垫。
        for y in repeat(-.391,.307,15):
            a,b=silk(x,y),silk(x,y+.047)
            m.quad(satin,a,b,(x,y+.047,.611),(x,y,.611))
    put(m,'黄缎绣套  垂边与十团花',0,1.894,.472)

def stand(z):
    m=Mesh()
    for zz,w,h,c in [(0,.532,.051,lac),(.06,.484,.019,brass),(z-.20,.529,.043,rim),(z-.164,.507,.089,lac),
             (z-.076,.593,.032,rim),(z-.044,.601,.009,brass),(z-.035,.623,.035,lac)]:
        m.box(c,0,0,zz+h/2,w,w,h)
    for j in range(4):
        with m.at(a=j*pi/2):
            for x in (-.211,):
                m.box(lac,x,-.211,z*.455,.059,.059,z*.76)
                for d in (.081,z-.235):
                    m.box(brass,x,-.211,d,.066,.066,.025)
                    m.box(rim,x,-.211,d+.026,.072,.072,.019)
            for k in (-1,1):
                x=k*.151
                spiral(m,rim,lambda u,v,d:(u,-.217-d,v),x,z-.298,.063,k,.093)
                sweep(m,lac,[(k*t,-.216,z-.235-.093*(1-(t/.214)**2)+.053*cos(17*t)) for t in repeat(0,.214,12)],.012)
                m.box(rim,k*.181,-.222,z*.415,.018,.022,z*.64)
            flower(m,lambda u,v,d:(u,-.254-d,v),0,z-.122,.039,brass,foil,8)
            for h in (z-.189,z-.061):m.box(foil,0,-.262,h,.525,.014,.0063)
            m.box(rim,0,-.217,z*.245,.398,.041,.042)
            m.box(rim,0,-.213,z-.226,.441,.065,.082)
    return m

def incense():
    # 高香几圆楼式香筒，筒壁为真实透空斜格。罩盖分檐、瓦陇与宝顶。
    m=Mesh()
    m.spin(brass,0,0,[(0,.196),(.032,.201),(.062,.157),(.084,.184),(.115,.165),(.135,.134)],32)
    m.spin(en,0,0,[(.122,.164),(.142,.159),(.225,.131),(.246,.138)],32)
    for z in (.099,.219,.245,.925,.96):
        m.spin(foil,0,0,[(z,.148),(z+.012,.163),(z+.023,.148)],26)
    for i in range(12):
        a=i*tau/12
        with m.at(a=a):
            m.tube(brass,(0,-.135,.224),(0,-.135,.958),.009,6)
            flower(m,lambda u,v,d:(u,-.15-d,v),0,.178,.032,foil,sea,5)
            for q in (.318,.532,.746):
                with m.at(a=pi/12):
                    for s in (-1,1):
                        sweep(m,en,[(s*.035*sin(t*pi),-.133,q-.065+t*.214) for t in repeat(0,1,7)],.0041,5)
    for d in (-1,1):
        for i in range(10):
            a=tau*i/10
            sweep(m,foil,[(.142*cos(a+3.77*t),.142*sin(a+3.77*t),.242+.701*(t if d>0 else 1-t))
                 for t in repeat(0,1,32)],.0035,5)
    for z in (.962,1.168):
        r=.224 if z<1 else .17
        m.spin(sea,0,0,[(z-.035,r*.556),(z,r),(z+.022,r),(z+.051,r*.78),
                   (z+.081,r*.602),(z+.158,r*.338),(z+.212,r*.397)],32)
        m.spin(foil,0,0,[(z-.014,r+.008),(z+.011,r+.008)],32)
        for i in range(24):
            with m.at(a=i*tau/24):
                sweep(m,foil,[(0,-r*k,z+h) for h,k in ((.018,1.03),(.042,.897),(.078,.641),(.164,.344))],.004,5)
                if i%3==0:
                    m.tube(brass,(0,-r,z),(0,-r,z-.054),.0027,5)
                    m.spin(foil,0,-r,[(z-.088,.012),(z-.066,.007),(z-.054,.004)],8)
    m.spin(foil,0,0,[(1.364,.081),(1.383,.084),(1.405,.043),(1.421,.051),(1.439,.042)],20)
    bead(m,pearl,0,0,1.466,.041,.041,.054)
    return m

def luduan():
    # 一角、狮口、兔耳、四爪、羽翼与鳞腹。昂首向内，背部合盖处留鎏金口沿。
    m=Mesh()
    m.spin(lac,0,0,[(0,.224),(.018,.219),(.032,.209),(.039,.235),(.048,.233)],32)
    m.spin(foil,0,0,[(.032,.231),(.036,.238),(.041,.233)],32)
    bead(m,agate,0,.015,.254,.145,.198,.149,24,12)
    bead(m,skin,0,-.086,.346,.151,.117,.148,24,12)
    bead(m,agate,0,-.106,.381,.142,.112,.124,22,11)
    # 颅顶单角分段收尖，角根压鎏金分棱。
    sweep(m,pearl,[(0,-.106,.468),(0,-.061,.525),(0,.031,.566),(0,.072,.608),(0,.081,.641)],
          lambda t:.048*(1-.963*t),12)
    for j in range(4):
        bead(m,foil,0,-.095+.014*j,.493+.012*j,.047-.004*j,.039-.004*j,.021-.003*j,12,5)
    bead(m,ebony,0,-.211,.321,.071,.051,.052)
    bead(m,skin,0,-.204,.292,.086,.063,.024)
    bead(m,wine,0,-.229,.302,.047,.041,.014)
    bead(m,skin,0,-.213,.378,.077,.061,.037)
    for s in (-1,1):
        def line(c,path,r):sweep(m,c,[(s*x,y,z) for x,y,z in path],r,7)
        # 眼、翘鼻、双犬齿。
        x=s*.066
        bead(m,foil,x,-.197,.421,.038,.02,.032)
        bead(m,pearl,x,-.205,.417,.03,.019,.024)
        bead(m,ebony,x*.933,-.219,.417,.014,.009,.018)
        bead(m,pearl,x*.948,-.226,.427,.004,.004,.004,8,4)
        bead(m,brass,.031*s,-.259,.386,.028,.027,.018)
        bead(m,ebony,.031*s,-.281,.389,.014,.006,.008,10,5)
        m.tube(pearl,(s*.056,-.251,.36),(s*.05,-.258,.322),.009,10,.002)
        m.tube(pearl,(s*.032,-.253,.303),(s*.036,-.264,.33),.007,10,.001)
        line(foil,[(.007,-.222,.416),(.043,-.222,.445),(.083,-.204,.447),(.143,-.137,.482)],
             lambda t:.017-.014*t)
        line(foil,[(.022,-.244,.371),(.073,-.215,.381),(.109,-.184,.4),(.16,-.119,.375),(.17,-.084,.408)],
             lambda t:.007-.006*t)
        line(agate,[(.087,-.075,.449),(.134,-.044,.486),(.163,.024,.505),(.153,.049,.529)],lambda t:.037-.034*t)
        line(foil,[(.112,-.095,.448),(.154,-.042,.48),(.164,.019,.513)],lambda t:.009-.008*t)
        for j in range(3):
            line(skin,[(.087,-.201,.376-.016*j),(.123,-.142,.352-.021*j),(.172,-.093,.384-.027*j),
                (.161,-.047,.436-.031*j)],lambda t:.014-.012*t)
        for d in (-1,1):
            y=.012+d*.11
            line(agate,[(.092,y,.216),(.116,y-.028*d,.155),(.104,y,.096),(.108,y-.021,.068)],lambda t:.054-.016*t)
            bead(m,skin,.103*s,y-.024,.081,.052,.061,.032)
            for i in range(3):bead(m,foil,s*(.081+i*.023),y-.073,.071,.012,.027,.014,9,5)
            for j in range(3):
                line(skin,[(.119,y,.201),(.15,y+.047,.221+.02*j),(.162,y+.079,.28+.03*j)],
                  lambda t:.021-.019*t)
                line(foil,[(.143,y,.197),(.168,y+.047,.222+.02*j),(.163,y+.079,.28+.03*j)],
                  lambda t:.0046-.003*t)
    for j in range(5):
        h=.2+.034*j
        for k in range(11):
            a=(k-5+.5*(j%2))*.351
            def scales(t):
                angle=a+.171*cos(t)
                z=h-.022*sin(t)
                r1=sqrt(1-((z-.254)/.149)**2)
                return ((.145*r1+.002)*sin(angle),.015+(.198*r1+.002)*cos(angle),z)
            sweep(m,foil if j%2==0 else skin,[scales(t) for t in repeat(0,pi,7)],.00248,5)
    for i in range(3):
        sweep(m,skin,[(.064*sin(t*6+i*.56),.168+.106*sin(2.71*t),.296+.159*t+i*.023) for t in repeat(0,1,16)],lambda t:.023-.021*t)
    sweep(m,foil,[(.137*cos(t),-.084+.117*sin(t),.356+.027*sin(t)) for t in repeat(0,tau,34)],.008)
    return m

def sides():
    for x,y,h,name,asset in ((1.464,.959,.667,'青玉甪端',luduan),(2.282,1.69,1.036,'铜胎珐琅圆楼香筒',incense)):
        o=put(stand(h),'紫檀'+('高' if h>1 else '')+'香几  四足束腰',-x,y,.485,b=.0026)
        twin(o,x,y,.485)
        angle=.618 if h<1 else 0
        o=put(asset(),name,-x,y,h+.485,angle)
        twin(o,x,y,h+.485,-angle)
    # 红漆栏杆外侧浮雕卷花与内侧相对。留出前端全宽供观察足踏。
    m=Mesh()
    for j in range(6):
        with m.at(0,.506+.611*j,.633,pi/2):
            for s in (-1,1):
                for u in (-1,1):
                    flower(m,lambda x,z,d:(x,u*(.037+d),z),.152*s,.032,.052,rim,foil)
                    for t in (-1,1):
                        sweep(m,brass,[(.152*s+v*.106*t,u*.041,.037+.068*sin(v*pi)) for v in repeat(0,1,9)],.0048,5)
    o=put(m,'地平红栏  团花',-2.996)
    twin(o,2.996,0,0)

# The old plan does not fix the mounting method. This independent wooden
# screen frame lands beyond the dais, leaving the documented roof grid intact.
POST=3.706
DEPTH=2.687
BACK=DEPTH-.273
HEIGHT=3.587
def grounds():
    """Carved support for the reliefs. Keep the existing relief coordinates."""
    m=Mesh()
    # Solid waist, ogee apron, stool rail and dowels under the raised gold.
    with m.at(0,1.894,.483):
        m.box(lac,0,-.429,.393,1.706,.064,.108)
        m.box(rim,0,-.436,.427,1.727,.067,.016)
        m.box(lac,0,-.967,.133,1.173,.045,.064)
        for j in range(40):
            x=(j-19.5)*.038
            z=.151+.028*(1-cos(11*x))-.024*cos(20*x)
            m.box(lac,x,-.344,(z+.397)*.5,.0381,.081,.397-z)
        for sign in (-1,1):
            for x in (.219,.537):
                hall.disk(m,rim,sign*x,-.369,.247,.092,40,.045)
            for j in range(6):
                hall.disk(m,rim,sign*(.062+.12*j),-.463,.404,.034,16,.01)
                hall.disk(m,rim,sign*(.046+.086*j),-.986,.133,.031,16,.012)
        hall.disk(m,rim,0,-.372,.237,.107,36,.044)
        for sign in (-1,1):
            m.box(lac,.854*sign,-.444,.635,.125,.059,.191)
    # Three small raised panels behind the seat-back relief and its crest.
    with m.at(0,1.894,.472):
        for i in (-1,0,1):
            z=1.438-.159*abs(i)
            hall.disk(m,lac,.59*i,.371,.927+.073*(1-abs(i)),.233,48,.045)
            for side in (-1,1):
                hall.disk(m,rim,.59*i+.2*side,.371,z-.107,.056,32,.044)
            hall.disk(m,rim,.59*i,.394,z+.053,.079,32,.08)
    # Shape the retaining mouldings to all five leaves, both faces.
    for i in range(-2,3):
        h=3.374-.137*abs(i)
        x=1.041*i+(.044*(1 if i>0 else -1) if i else 0)
        y=3.523-.174*i*i
        with m.at(x,y,.456,-.274*i):
            for side in (-1,1):
                m.box(lac,0,side*.084,h-.081,.982,.04,.167)
                m.box(lac,0,side*.084,.276,.957,.039,.136)
                for z in (h-.09,.275):
                    for u in (-.282,0,.282):
                        r=.109 if u else .149
                        for a in (-1,1):
                            hall.disk(m,rim,u+a*.043,side*.076,z,.078 if u else .093,32,.059)
                        hall.disk(m,lac,u,side*.078,z,.87*r,36,.06)
    put(m,'御座  五屏如意背衬与束腰牙板',b=.0014)
    # The floor is about 4 mm below the vessels in the early table mesh.
    m=Mesh()
    for x in (-.67,0,.67):
        r=.149 if x else .105
        m.spin(lac,x,-.07 if not x else 0,[(.883,r),(.888,r),(.894,r*.974)],40)
    for side in (-1,1):
        for y in (-3.34,.67,4.431):
            put(m,'周壁案  瓶托',side*15.46,y,0,-side*pi/2)
        for x in (9.65,13.99):put(m,'周壁案  瓶托',x*side,7.23)
    # Seat and cushion of the great timber tablet. Tenons enter the transom.
    m=Mesh()
    for x in (-1.537,1.537):
        m.box(lac,x,DEPTH,5.532,.175,.196,.225)
        m.box(brass,x,DEPTH-.106,5.555,.161,.017,.059)
    put(m,'御座  内额抱头承榫',b=.002)

def mounts():
    m=Mesh()
    # Transom receives both dowels of the central inscription. The top is
    # let into the two north-south timbers below the painted ceiling.
    m.box(hall.teal,0,DEPTH,5.742,2*POST+.47,.401,.342)
    m.box(hall.agate,0,DEPTH,5.574,2*POST+.506,.425,.065)
    for sign in (-1,1):
        for h in (5.627,5.863):
            m.box(brass,0,DEPTH+sign*.203,h,2*POST+.417,.011,.015)
        for i in range(-5,6):
            with m.at(i*.593,DEPTH+.202*sign,5.744,pi if sign>0 else 0):
                flower(m,lambda x,z,d:(x,-.003-d,z),0,0,.067,hall.lake,brass)
    put(m,'御座  匾联架横枋',b=.0035)
    for side,what in ((-1,'西'),(1,'东')):
        x=side*POST
        m=Mesh()
        m.box(hall.limestone,0,0,.053,.724,.724,.107)
        m.spin(hall.limestone,0,0,[(.100,.358),(.125,.355),(.139,.321),(.155,.309),(.185,.331),(.201,.321),(.234,.279)],56)
        m.spin(hall.cinnabar,0,0,[(.224,.271),(5.595,.271)],64)
        for z in (.237,5.427):
            m.spin(lac,0,0,[(z,.276),(z+.016,.287),(z+.031,.28),(z+.115,.279),(z+.128,.287),(z+.143,.276)],48)
            for r in [.028,.104]:
                m.spin(brass,0,0,[(z+r,.28),(z+r+.011,.282)],48)
        # Housed boarding under the plaque and two mortised cheek blocks.
        for i,w in enumerate([1.137,.928,.757,.626]):
            m.box((hall.teal,hall.blue,hall.agate,hall.teal)[i],-side*(w-.57)*.5,0,5.506-i*.069,w,.332,.073)
            m.box(brass,-side*(w-.57)*.5,-.167,5.532-i*.069,w,.008,.009)
        put(m,'御座  '+what+'联立木与座础',x,DEPTH,b=.002)
        clips=Mesh()
        # Three shaped saddles touch the 271 mm post and the full back of
        # the 125 mm thick board. Each bears against its own bronze strap.
        for z in (-1.659,0.,1.659):
            clips.box(lac,0,.036,z,.432,.089,.154)
            for k in (-1,1):
                clips.box(brass,k*.192,.023,z,.033,.088,.123)
                for dz in (-.034,.034):
                    clips.tube(foil,(k*.192,.064,z+dz),(k*.192,.074,z+dz),.012,12,.009)
        # Gilded flanges surround the end grain and make the lower seat visible.
        for k in (-1,1):
            clips.box(rim,0,-.031,k*1.925,.506,.236,.041)
            clips.box(brass,0,-.151,k*1.925,.501,.011,.014)
            for j in (-1,1):
                clips.box(lac,j*.139,.021,k*1.869,.061,.12,.121)
        put(clips,'御座  '+what+'联承托与背榫',x,BACK,HEIGHT,b=.002)

def board(side):
    s=side
    m=Mesh()
    m.box(lac,0,0,0,.485,.125,3.823)
    m.box(ebony,0,-.066,0,.393,.035,3.675)
    for k in (-1,1):
        m.box(foil,k*.205,-.083,0,.013,.016,3.707)
        m.box(foil,0,-.083,k*1.847,.412,.016,.013)
        m.box(rim,k*.227,-.068,0,.027,.033,3.806)
        m.box(rim,0,-.068,k*1.879,.453,.033,.037)
        for j in range(2):
            for t in (-1,1):
                spiral(m,brass,lambda x,z,d:(x,-.09-d,z),t*(.123-.077*j),k*1.775,.0315,t)
    return put(m,'紫檀联板  铜字底',s*POST,BACK-.0625,HEIGHT,b=.002)

def letters():
    mounts()
    grounds()
    options=[os.getenv('YMY_FONT','')]+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')
    font=bpy.data.fonts.load(next(f for f in options if os.path.isfile(f)),check_existing=True)
    for s,txt in ((1,'心天之心而宵衣旰食'),(-1,'樂民之樂以和性怡情')):
        board(s)
        cu=bpy.data.curves.new('明间楹联','FONT')
        cu.font=font;cu.body='\n'.join(txt);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.292;cu.space_line=1.319
        cu.resolution_u=5;cu.extrude=.007;cu.bevel_depth=.001;cu.bevel_resolution=1
        obj=bpy.data.objects.new('联字坯',cu);group(COL).objects.link(obj)
        bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.materials.append(foil)
        # 以实际字形中心对齐联板，避免受字体基线与末行下行距影响。
        bottom=min(v.co.y for v in me.vertices);top=max(v.co.y for v in me.vertices)
        for v in me.vertices:v.co.y=(v.co.y-(bottom+top)/2)*3.337/(top-bottom)
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(cu)
        ob=bpy.data.objects.new(txt,me);group(COL).objects.link(ob)
        ob.location=(hall.X+s*POST,hall.Y+BACK-.0625-.089,hall.FLOOR+HEIGHT);ob.rotation_euler=(pi/2,0,0)

def build():
    carpets();throne();sides();letters()
    return group(COL)
