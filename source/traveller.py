# SPDX-License-Identifier: GPL-3.0-or-later
"""Fictional summer garden attendant, in metres. +Y forward, +Z up.
Run with plain Python to update web/traveller/figure.js. In Blender, import
traveller and call build() to mount the editable rig in its own scene.
"""
from math import sin,cos,tau,pi,sqrt,hypot,exp,atan2,acos,asin
from pathlib import Path
from functools import lru_cache
from itertools import chain
from base64 import b64encode
import json,struct
ROOT=Path(__file__).resolve().parents[1]
TITLE='行人步态'
# Bone head positions in bind space. Rest axes are shared between the two players.
BONES=[('腰',None,(0,0,.925)),('脊','腰',(0,0,1.044)),('胸','脊',(0,0,1.227)),
       ('颈','胸',(0,.004,1.443)),('首','颈',(0,.008,1.533)),
       ('上辫','首',(0,-.084,1.527)),('下辫','上辫',(0,-.144,1.272)),
       ('穗','腰',(-.139,-.071,1.024))]
for s,k in ((1,'右'),(-1,'左')):
    BONES += [(k+'臂','胸',(s*.198,0,1.394)),(k+'肘',k+'臂',(s*.247,-.021,1.102)),
              (k+'手',k+'肘',(s*.26,.018,.853)),
              (k+'髋','腰',(s*.092,0,.925)),(k+'膝',k+'髋',(s*.092,0,.497)),
              (k+'足',k+'膝',(s*.092,0,.083))]
BID={b[0]:i for i,b in enumerate(BONES)}
CLOTH,SKIN,METAL,HAIR=range(4)
def add(a,b):return tuple(v+w for v,w in zip(a,b))
def sub(a,b):return tuple(v-w for v,w in zip(a,b))
def mul(a,s):return tuple(v*s for v in a)
def dot(a,b):return sum(v*w for v,w in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):return mul(a,1/max(.000001,sqrt(dot(a,a))))
def mix(a,b,w):return add(mul(a,1-w),mul(b,w))
def sat(v):return min(1,max(0,v))
def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def gauss(u):return exp(-u*u)
@lru_cache(maxsize=None)
def tint(c):
    if isinstance(c,str):return tuple(bytes.fromhex(c))
    return c
def colour(c,w=1):
    return tuple(max(0,min(255,round(v*w))) for v in tint(c))
def blend(a,b,w):return a,b,sat(w)
def joint(b):
    if isinstance(b,str):return BID[b],0,0
    a,c,w=b
    return BID[a],BID[c],round(255*w)
class Part:
    def __init__(self,label,category=CLOTH):
        self.label=label; self.material=category
        self.xyz=[];self.indices=[];self.rgb=[];self.w=[]
    def v(self,p,c,b):
        self.xyz.append(p);self.rgb.append(colour(c));self.w.append(joint(b));return len(self.xyz)-1
    def rings(self,rows,cycle=True,caps=False,reverse=False):
        for a,b in zip(rows,rows[1:]):
            n=len(a)
            for j in range(n if cycle else n-1):
                k=(j+1)%n
                vs=(a[j],b[j],b[k],a[k])
                self.indices.append(vs[::-1] if reverse else vs)
        if caps:
            self.indices.append(tuple(rows[0][::-1] if reverse else rows[0]))
            self.indices.append(tuple(rows[-1] if reverse else rows[-1][::-1]))
    def tube(self,pts,rad,col,bone,n=7,closed=False):
        N=len(pts);rows=[];old=None
        for i,v in enumerate(pts):
            t=unit(sub(pts[(i+1)%N if closed else min(N-1,i+1)],pts[(i-1)%N if closed else max(i-1,0)]))
            if old is None:old=(1,0,0) if abs(t[0])<.82 else (0,1,0)
            u=unit(sub(old,mul(t,dot(old,t))));b=cross(u,t);old=u
            r=rad[i] if isinstance(rad,list) else rad
            st=bone[i] if isinstance(bone,list) else bone
            c=col[i] if isinstance(col,list) else col
            rows.append([self.v(add(v,mul(add(mul(u,cos(k*tau/n)),mul(b,sin(k*tau/n))),r)),c,st) for k in range(n)])
        if closed:rows.append(rows[0])
        self.rings(rows,caps=not closed)
    def oval(self,c,r,col,b,n=14,m=8):
        rows=[]
        for i in range(m+1):
            phi=pi*((i+.018)/(m+.036)-.5)
            rows.append([self.v((c[0]+r[0]*cos(phi)*sin(tau*j/n),c[1]+r[1]*cos(phi)*cos(tau*j/n),c[2]+r[2]*sin(phi)),col,b) for j in range(n)])
        self.rings(rows,caps=True)
    def lathe(self,prof,col,b,n=32,center=(0,0),caps=False):
        rows=[]
        for i,(z,w,h) in enumerate(prof):
            c=col[i] if isinstance(col,list) else col
            rows.append([self.v((center[0]+w*sin(j*tau/n),center[1]+h*cos(j*tau/n),z),c,b) for j in range(n)])
        self.rings(rows,caps=caps)
# Profile rows are z, x radius, y radius, centre x, centre y.
def sample(rows,z):
    if z<=rows[0][0]:return rows[0][1:]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if z<=b[0]:
            low=rows[max(i-1,0)];hi=rows[min(len(rows)-1,i+2)]
            step=b[0]-a[0];u=(z-a[0])/step
            q=mul(sub(b[1:],low[1:]),step/(b[0]-low[0]))
            r=mul(sub(hi[1:],a[1:]),step/(hi[0]-a[0]))
            return add(mix(a[1:],b[1:],u*u*(3-2*u)),add(mul(q,u*(1-u)**2),mul(r,-u*u*(1-u))))
    return rows[-1][1:]
def radial(profile,z,t,offset=0):
    w,d,x,y=sample(profile,z)
    return x+(w+offset)*sin(t),y+(d+offset)*cos(t),z
def along(lo,hi,count):return [lo+(hi-lo)*i/count for i in range(count+1)]
def arc(n):return [i*tau/n for i in range(n)]
def loop(m,pts,r,c,b,n=6):m.tube(pts,r,c,b,n,True)
def ridge(m,p,z,r,c,b,w=0,n=32):loop(m,[radial(p,z,t,w) for t in arc(n)],r,c,b)
def silk(z,t,kind):
    if kind==0:
        # Tension under the sash, drag folds below it, rounded shoulder.
        f=.006*(sin(10*t+1.2*sin(6*z+2*t))+.51*cos(15*t-5*z)+.42*sin(21*t+11*z))
        f*=.37+.7*(1-smooth(.83,1.17,z))+.7*gauss((z-1.062)/.07)
        f+=.006*sin(64*z+4*sin(2*t)-1.4*cos(t))*gauss((z-1.102)/.094)
        f+=.0065*cos(53*z+6.9*cos(2*t+.69))*gauss((z-1.32)/.088)*abs(sin(t))
        return f*(1-.8*smooth(1.366,1.463,z))*(1-.71*gauss((z-1.013)/.04))
    if kind==1:
        return .0048*(cos(6*t+z*4)+.47*sin(11*t+5*z))+.0065*sin(z*81+2*cos(t)+1.5*sin(2*t+z*7))*gauss((z-.436)/.138)+.003*sin(z*48+4*sin(t))*gauss((z-.691)/.25)
    return .0033*cos(6*t+3*z)+.0024*sin(9*t-5*z)+.005*sin(z*99+2.85*sin(t+11*z))*gauss((z-1.113)/.097)+.0032*cos(69*z+4*sin(2*t+1.7))*gauss((z-.942)/.059)
NAVY='27445a';INK='172833';BAND='1d3340';VELVET='103037';PANTS='52646d'
EDGE='627c83';LACE='918364';IVORY='c3bda3';DARK='141d23';SHOE='202328';BRASS='ad8144';BRIGHT='d0a460'
SK='ae7860';SHEEN='c68c6c';BRAID='211d1a';CROWN='996341'
TORSO=[(.688,.228,.167,0,-.003),(.761,.23,.159,0,-.006),(.862,.208,.163,0,-.006),(.931,.182,.138,0,-.008),(.988,.156,.107,0,0),(1.021,.153,.106,0,0),(1.069,.163,.123,0,0),(1.144,.169,.125,0,.002),(1.239,.192,.133,0,.003),(1.298,.209,.141,0,.005),(1.368,.207,.129,0,0),(1.399,.192,.118,0,-.003),(1.432,.132,.093,0,-.004),(1.459,.083,.078,0,-.001)]
def bodyweight(z,t):
    if z<.945:return blend('腰',('右' if sin(t)>0 else '左')+'髋',smooth(.950,.795,z)*(.972+.028*abs(sin(t))))
    if z<1.16:return blend('腰','脊',smooth(.983,1.138,z))
    return blend('脊','胸',smooth(1.16,1.33,z))
def drape(z,t,w=0):
    return radial(TORSO,z,t,w+silk(z,t,0))
def make_robe(m,a):
    rows=[];n=36
    for side in (-1,1):
        rows=[]
        for z in along(.688,1.459,74):
            row=[]
            for j in range(n+1):
                ang=j*pi/n
                t=side*(ang+.009*smooth(.944,.688,z)*cos(ang))
                limb=bodyweight(z,t);p=drape(z,t)
                u,v,_=p;w=z+(.0038*cos(4*t)+.0023*sin(7*t))*smooth(.775,.688,z)
                b=NAVY
                val=1+6*silk(z,t,0)-.21*gauss((z-1.026)/.041)-.28*gauss((z-1.368)/.103)*abs(sin(t))**7
                if j in (0,n) and z<.948:b=INK
                if z<.706:b=BAND
                row.append(m.v((u,v,w),colour(b,val),limb))
            rows.append(row)
        m.rings(rows,False,reverse=side<0)
        for z,b,r in [(.699,EDGE,.0016),(.711,INK,.0021)]:
            ts=[side*(u+.009*cos(u)) for u in along(0,pi,40)]
            m.tube([drape(z,t,.0026) for t in ts],r,b,[bodyweight(z,t) for t in ts])
        zs=along(.688,1.39,32)
        ts=[side*pi/2]*len(zs)
        m.tube([drape(z,t,.0025) for z,t in zip(zs,ts)],.0025,BAND,[bodyweight(z,t) for z,t in zip(zs,ts)])
    link=lambda z,t:bodyweight(z,t)
    # Bound right overlap and woven cords.
    def trim(z):return 1.226-.98*smooth(1.335,1.448,z)
    zs=along(.700,1.449,72)
    zs=along(.944,1.45,34)
    m.tube([drape(z,pi,.003) for z in zs],.0016,BAND,[link(z,pi) for z in zs])
    zs=along(.7,1.455,82)
    for delta,r,c in [(0,.0072,INK),(-.043,.0021,EDGE),(.037,.0019,BAND)]:
        m.tube([drape(z,trim(z)+delta,.002) for z in zs],r,c,[link(z,trim(z)) for z in zs])
    for z in (1.42,1.35,1.246,1.144,.949,.844):
        t=trim(z);b=link(z,t)
        for side in (-1,1):
            ts=[t+side*(.013+.093*(1-cos(v))) for v in along(0,tau,17)]
            m.tube([drape(z+.0045*sin(v),q,.01) for q,v in zip(ts,along(0,tau,17))],.0026,EDGE,b)
        a.oval(drape(z,t,.016),(.006,.006,.006),BRASS,b,10,6)
    # Collar, lining and edge roll.
    m.lathe([(1.427,.098,.087),(1.46,.077,.078),(1.478,.073,.075),(1.48,.068,.067)],[INK,VELVET,EDGE,INK],'胸',48)
    m.lathe([(1.456,.071,.073),(1.481,.069,.068),(1.485,.063,.065),(1.477,.059,.059)],IVORY,'胸',36)
    for z,rr,c in [(1.473,.075,INK),(1.465,.0775,EDGE)]:
        loop(m,[(rr*sin(t),rr*cos(t),z) for t in arc(44)],.0019,c,'胸')
    # A dark woven belt with a narrow warm binding.
    m.lathe([(.972,.163,.123),(.985,.164,.122),(1.,.162,.118),(1.026,.165,.124),(1.04,.17,.129),(1.044,.159,.119)],['3e2c28','6e3e2a','774831','623d30','4e3329','3a2822'],'腰',54)
    for z,w,d,col,r in [(.979,.164,.123,'483022',.003),(.990,.164,.122,'936347',.0014),(1.028,.166,.125,'996c48',.0016),(1.036,.168,.127,'463024',.0027)]:
        loop(m,[(w*sin(t),d*cos(t),z+.002*sin(4*t+.5)) for t in arc(46)],r,col,'腰')
    for k in range(52):
        t=tau*k/52
        ps=[(.164*sin(t+.024*cos(q)),.122*cos(t+.024*cos(q)),1.009+.009*sin(q)) for q in arc(8)]
        loop(m,ps,.00095,'996141','腰',4)
    a.oval((0,.124,1.008),(.034,.008,.027),BRASS,'腰',24)
    a.oval((0,.131,1.008),(.026,.005,.021),'4f4230','腰',24)
    loop(a,[(.021*sin(t),.136,1.008+.015*cos(t)) for t in arc(30)],.0014,BRIGHT,'腰')
    a.oval((0,.138,1.008),(.009,.004,.009),'667a6b','腰')
def make_limb(m,face,metal,side,label):
    arm=label+'臂';fore=label+'肘';hand=label+'手';upper=label+'髋';leg=label+'膝';foot=label+'足'
    def aw(z):
        if z>=1.249:return blend(arm,'胸',smooth(1.306,1.463,z)*.83)
        if z>=.975:return blend(fore,arm,smooth(1.048,1.172,z))
        return blend(hand,fore,smooth(.832,.901,z))
    def lw(z):
        if z>=.703:return blend(upper,'腰',smooth(.768,.935,z))
        if z>=.235:return blend(leg,upper,smooth(.439,.566,z))
        return blend(foot,leg,smooth(.079,.116,z))
    armprofile=[(.864,.054,.062,.251*side,.012),(.91,.055,.064,.253*side,.01),(.966,.057,.066,.254*side,.002),
                (1.08,.063,.071,.247*side,-.021),(1.141,.063,.074,.246*side,-.02),(1.208,.064,.077,.237*side,-.014),
                (1.283,.073,.084,.224*side,-.006),(1.365,.079,.087,.204*side,0),(1.405,.067,.068,.193*side,0),
                (1.426,.045,.049,.166*side,0),(1.436,.018,.017,.141*side,0)]
    pants=[(.312,.054,.059,.092*side,0),(.347,.061,.067,.092*side,-.003),(.361,.073,.081,.092*side,-.003),
           (.4,.082,.089,.092*side,0),(.492,.081,.085,.093*side,.004),(.567,.081,.09,.096*side,.002),(.65,.081,.095,.097*side,-.004),
           (.748,.081,.083,.092*side,-.002),(.785,.069,.073,.092*side,0),(.82,.051,.06,.089*side,0)]
    for kind,prof,fn,c,n,steps in [(2,armprofile,aw,NAVY,28,45),(1,pants,lw,PANTS,32,47)]:
        rows=[]
        for z in along(prof[0][0],prof[-1][0],steps+8):
            row=[]
            for t in arc(n):
                f=silk(z,t*side,kind)
                x,y,h=radial(prof,z,t,f)
                bias=(1.01+f*9)*(.86+.14*sat(.5+side*sin(t)))
                if kind==1:bias*=1-.37*smooth(.589,.771,z)
                else:bias*=1-.15*smooth(.919,.873,z)
                row.append(m.v((x,y,h),colour(c,bias),fn(z)))
            rows.append(row)
        m.rings(rows,caps=True)
        if kind==2:
            # Seam intersects the neckline on the inside, follows the arm outside.
            ts=arc(34);zs=[1.315+.017*cos(q*2.0)+.059*side*sin(q) for q in ts]
            loop(m,[radial(prof,z,q,silk(z,q*side,kind)+.0015) for z,q in zip(zs,ts)],.0016,BAND,[fn(z) for z in zs])
            zs=along(.894,1.326,30)
            m.tube([radial(prof,z,pi,silk(z,pi*side,kind)+.0015) for z in zs],.0012,INK,[fn(z) for z in zs],5)
    # The inside of a rolled-back pale cuff is visible around each wrist.
    at=(side*.255,.013)
    m.lathe([(.828,.044,.049),(.834,.051,.058),(.863,.054,.063),(.877,.054,.065)],IVORY,fore,32,at)
    m.lathe([(.854,.061,.067),(.865,.063,.07),(.888,.064,.071),(.918,.063,.074),(.923,.058,.067)],[INK,BAND,BAND,BAND,INK],fore,36,at)
    for z,c,r in [(.853,INK,.0026),(.859,EDGE,.0019),(.88,EDGE,.001),(.895,EDGE,.001),(.914,INK,.0027),(.921,EDGE,.0012)]:
        loop(m,[(at[0]+.063*sin(q),at[1]+(.07+.06*(z-.86))*cos(q),z) for q in arc(30)],r,c,fore,5)
    for j in range(16):
        ps=[(at[0]+.065*sin(q),at[1]+.073*cos(q),.887+.004*sin(q*32)) for q in along(tau*j/16,tau*(j+1)/16,10)]
        m.tube(ps,.0011,'6c776c',fore,4)
    # Palms, proximal knuckles, four separately tapered fingers, nails and thumb.
    wrist=.257*side
    face.lathe([(.737,.014,.031),(.747,.018,.04),(.772,.022,.044),(.799,.025,.039),(.829,.023,.031),(.872,.025,.031)],
               ['935a45',SK,SK,SHEEN,SK,'8f5d46'],hand,20,(wrist,.021),True)
    for j,(y,z,L) in enumerate([(.051,.755,.074),(.031,.751,.079),(.011,.749,.072),(-.008,.755,.061)]):
        points=[(side*(.262-.021*t*t),y+.008*t,z-L*t) for t in (0,.18,.4,.52,.75,.89,.963,1)]
        radius=(1.-.05*j)
        face.tube(points,[r*radius for r in (.0118,.0115,.0105,.0109,.0093,.0091,.0072,.0039)],[SK,SK,SHEEN,SK,SK,SHEEN,SK,SK],hand,9)
        face.oval((side*.25,y+.007,z-L*.89),(.005,.0056,.006),'c38d76',hand,8,4)
    face.tube([(side*x,y,z) for x,y,z in [(.252,.045,.808),(.24,.059,.788),(.231,.071,.769),(.229,.074,.755),(.23,.073,.747),(.229,.073,.741)]],[.02,.018,.014,.013,.011,.005],SK,hand,12)
    # Graduated cloth and binding at the top of the leg wrap.
    gaiter=[(.068,.053,.06,.092*side,-.002),(.101,.05,.055,.092*side,-.003),(.155,.044,.05,.092*side,-.004),(.201,.047,.055,.092*side,-.006),
            (.262,.058,.064,.092*side,-.011),(.33,.061,.068,.092*side,-.01),(.356,.064,.076,.092*side,-.005),(.366,.063,.074,.092*side,-.003)]
    rows=[]
    for z in along(.069,.365,30):
        rows.append([m.v(radial(gaiter,z,t,.0018*sin(211*z+2*sin(2*t)+4*t)),colour('252e34',1+.065*cos(210*z+4*t)),lw(z)) for t in arc(22)])
    m.rings(rows,caps=True)
    for z,c,r in [(.11,'161e25',.004),(.319,INK,.003),(.341,DARK,.006),(.352,INK,.006),(.358,'616667',.002)]:
        ridge(m,gaiter,z,r,c,lw(z),.003)
    for k in [-1,1]:
        ts=along(.12,.33,48)
        m.tube([radial(gaiter,z,pi+k*10*(z-.12),.0024) for z in ts],.00185,'494d4c',leg,5)
    # Cotton soles have individual raised welts and a slightly upturned toe.
    rows=[]
    for w,h,cy,z,c in [(.043,.109,.056,.005,'211a17'),(.047,.119,.057,.006,'312922'),(.048,.12,.058,.011,'7a6853'),(.049,.121,.058,.018,'b6a48a'),(.049,.121,.058,.023,'836e56'),(.048,.121,.058,.026,'b9aa90'),(.047,.121,.058,.032,'473e31'),(.046,.12,.058,.038,SHOE),(.045,.119,.057,.051,SHOE),(.043,.114,.053,.063,'303037'),(.043,.105,.046,.07,SHOE),(.043,.083,.027,.082,SHOE),(.043,.065,.008,.098,'2e3033'),(.045,.057,-.001,.115,SHOE)]:
        row=[]
        for t in arc(36):
            x=.092*side+w*sin(t)*(1+.147*cos(t))+.007*side*cos(t)
            y=cy+h*cos(t)
            row.append(m.v((x,y,z+.019*smooth(.099,.18,y)),c,foot))
        rows.append(row)
    m.rings(rows,caps=True)
    m.tube([(.092*side+side*.007*t,.006+.169*t,.097-.017*sin(t*pi)-.022*t) for t in along(0,1,14)],.0017,'434044',foot)
    loop(m,[(.092*side+.044*sin(t),-.003+.061*cos(t),.108+.004*cos(t)) for t in arc(24)],.003,'101b22',foot)

def make_head(m,h):
    c='首'
    m.lathe([(1.436,.067,.068),(1.491,.056,.062),(1.531,.055,.059),(1.555,.061,.066)],['7c503b',SK,SK,SK],'颈',28,(0,.003))
    profile=[(1.494,.019,.025,0,.064),(1.499,.03,.047,0,.045),(1.509,.043,.064,0,.029),(1.526,.058,.076,0,.017),
             (1.551,.068,.091,0,.006),(1.581,.073,.097,0,.001),(1.618,.073,.097,0,0),(1.656,.074,.094,0,-.003),
             (1.691,.071,.079,0,-.009),(1.711,.052,.064,0,-.012),(1.729,.02,.025,0,-.01)]
    def sculpt(z,q):
        x,y,z=radial(profile,z,q)
        a=abs(x)
        y+=smooth(.022,.06,y)*(.009*gauss((a-.04)/.018)*gauss((z-1.565)/.022)-.006*gauss((a-.034)/.02)*gauss((z-1.598)/.012)
            +.005*gauss((a-.034)/.02)*gauss((z-1.612)/.01)+.016*gauss(x/.012)*gauss((z-1.582)/.03)
            +.014*gauss(x/.011)*gauss((z-1.561)/.009)+.006*gauss(x/.023)*gauss((z-1.533)/.013))
        return x,y,z
    def front(x,z,pad=0):
        x,y,z=sculpt(z,asin(x/sample(profile,z)[0]))
        return x,y+pad,z
    rows=[]
    for z in along(1.494,1.729,57):
        row=[]
        for t in arc(54):
            x,y,z=sculpt(z,t)
            value=1-.14*smooth(1.606,1.669,z)-.23*gauss((z-1.596)/.009)*gauss((abs(x)-.033)/.021)+.081*gauss((z-1.57)/.019)
            row.append(m.v((x,y,z),colour(SK,value),c))
        rows.append(row)
    m.rings(rows,caps=True)
    for s in (-1,1):
        m.oval((s*.071,-.005,1.569),(.012,.019,.031),SK,c)
        m.oval((s*.081,-.003,1.571),(.003,.013,.021),'864832',c)
        loop(m,[(s*.08,-.006+.015*cos(t),1.574+.024*sin(t)) for t in arc(22)],.0031,SHEEN,c)
        m.oval((s*.011,.103,1.557),(.008,.009,.007),SK,c)
        m.oval((s*.009,.111,1.553),(.004,.002,.002),'603929',c,9,4)
        ts=along(0,1,14)
        for z,r,y,of,col in [(1.592,.0023,0,.003,'96614e'),(1.593,.0019,.0005,.004,'c79e80'),(1.594,.0011,.002,.005,BRAID),(1.599,.001,.001,.004,'894d3b'),(1.608,.0036,.003,.005,BRAID)]:
            brow=z>1.605
            pts=[front(s*(.014+t*(.044 if brow else .033)),z+.002*t+y*sin(pi*t),of) for t in ts]
            (h if col==BRAID else m).tube(pts,[r*(.27+.73*sin(pi*t)**.57) for t in ts],col,c)
        h.oval(front(s*.031,1.595,.005),(.004,.002,.003),'39281e',c)
    for z,r,col in [(1.535,.0026,'955341'),(1.531,.0029,'ae6251'),(1.533,.0009,'522a22')]:
        ts=along(-1,1,17)
        m.tube([front(.022*t,z-.001*t*t+.0008*sin(8*t*t),.003 if r>.001 else .005) for t in ts],[r*(1.06-t*t) for t in ts],col,c)
    # Hair lies close to the nape below a close shaven forehead.
    rows=[]
    for u in along(0,1,12):
        row=[]
        for t in arc(42):
            z=1.537+.116*smooth(-1,.15,cos(t))
            z+=(1.724-z)*u
            row.append(h.v(radial(profile,z,t,.0022),colour(BRAID,1+.095*sin(22*t)),c))
        rows.append(row)
    h.rings(rows)
    # Three interlaced locks are driven by two independent joints below the head.
    for strand in range(3):
        tvals=along(0,1,102);pts=[];radii=[];cols=[];weights=[]
        for t in tvals:
            ang=t*15*pi+tau*strand/3
            rad=.012*(1-.42*t)
            pts.append((rad*sin(ang)+.008*sin(7*t),-.081-.070*smooth(0,.184,t)-.009*sin(t*pi)+.006*cos(2*ang),1.569-.489*t))
            radii.append(rad*.89);cols.append(colour(BRAID,1+.133*cos(2*ang)+.095*strand))
            weights.append(blend('首','上辫',smooth(.0,.18,t)) if t<.36 else blend('上辫','下辫',smooth(.462,.721,t)))
        h.tube(pts,radii,cols,weights,8)
    h.lathe([(1.073,.011,.009),(1.08,.014,.012),(1.091,.014,.011),(1.104,.016,.013)],['47261e','9e4526','81321d','af5637'],'下辫',20,(.005,-.152),True)
    for i in range(10):
        a=tau*i/10
        h.tube([(.005+.008*cos(a)*(1+t),-.152+.008*sin(a)*(1+t)-.013*t,1.077-t*(.068+.007*cos(a*7))) for t in along(0,1,7)],[.0038,.0038,.0038,.0035,.003,.0026,.0019,.0009],'30241e','下辫',5)

def make_hat(m):
    # Rolled split bamboo rim, crown and spiral lashings, no official finial.
    c='首'
    def hat(r,t):
        z=1.794-.151*r**1.12+.007*r*cos(2*t+.4)-.011*r*cos(t)
        return .191*r*sin(t),.196*r*cos(t),z
    rows=[]
    for r in along(.005,1,23):
        row=[]
        for i,t in enumerate(arc(96)):
            x,y,z=hat(r,t)
            value=.99+.046*cos(123*r+pi*i)+.034*cos(31*t)+.044*cos(16*t)*sin(69*r)
            row.append(m.v((x,y,z),colour('b2834e',value),c))
        rows.append(row)
    m.rings(rows,reverse=True)
    for r,radius,col in [(1.,.005,'402820'),(.988,.002,'895c30'),(.954,.0023,'d4a468'),(.298,.006,'43251e'),(.328,.002,'7c3727')]:
        loop(m,[hat(r,t) for t in arc(68)],radius,col,c)
    for k in range(28):
        t=k*tau/28
        m.tube([hat(r,t+.108*(1-r)) for r in along(.28,.987,10)],.0014,'895829',c,5)
    for r in (.393,.558,.729,.903):
        loop(m,[hat(r,t) for t in arc(72)],.0012,'dfb674',c,4)
    m.oval((0,0,1.786),(.021,.022,.01),'5a3023',c,24)
    m.lathe([(1.638,.084,.104),(1.66,.085,.105),(1.699,.079,.101)],'463022',c,28)
    for s in (-1,1):
        m.tube([(s*.087,.024,1.696),(s*.073,.031,1.585),(s*.06,.038,1.539),(s*.038,.049,1.498),(0,.053,1.483)],.0022,'47331f',c)
def make_bag(m,a):
    b='穗'
    m.tube([(-.116,-.076,1.038),(-.137,-.074,1.014),(-.154,-.102,.971),(-.155,-.121,.942)],.008,'5f3827',b)
    loop(a,[(-.154+.015*sin(t),-.102-.009*sin(t),.972+.016*cos(t)) for t in arc(20)],.0026,BRIGHT,b)
    m.lathe([(.788,.015,.015),(.8,.046,.028),(.83,.058,.038),(.896,.051,.04),(.921,.037,.025),(.937,.024,.024),(.952,.036,.032)],
           ['4f3524','71472c','a3703c','946232','81512b','563525','a96c39'],b,28,(-.148,-.151),True)
    for z,col in [(.932,'643427'),(.939,BRASS),(.947,'7a4225')]:
        loop(m,[(-.148+.032*sin(t),-.151+.029*cos(t),z) for t in arc(27)],.003,col,b)
    for i in range(3):
        p=.033-i*.008
        loop(m,[(-.148+p*sin(t),-.19,.856+p*cos(t)) for t in arc(24)],.00155,'d6ac68' if i!=1 else '5a3520',b)
    for t in arc(9):
        m.tube([(-.15+.007*cos(t),-.161+.007*sin(t),.797),(-.149+.008*cos(t),-.168+.008*sin(t),.765),(-.147+.014*cos(t),-.173+.014*sin(t),.721+.004*cos(t))],[.003,.003,.0019],colour('884329',.97+.17*sin(t*2)),b,5)
    a.oval((-.15,-.164,.78),(.012,.012,.015),BRASS,b)
def character():
    robe=Part('靛蓝右襟短褂与系带');metal=Part('铜扣与挂环',METAL);hands=Part('掌指',SKIN)
    face=Part('面部与耳廓',SKIN);hair=Part('发辫与缠绳',HAIR);hat=Part('竹笠');bag=Part('腰间荷包')
    limbs=[Part('右袖裤靴'),Part('左袖裤靴')]
    make_robe(robe,metal)
    for obj,s,k in zip(limbs,[1,-1],['右','左']):make_limb(obj,hands,metal,s,k)
    make_head(face,hair);make_hat(hat);make_bag(bag,metal)
    return [robe,*limbs,hat,bag,face,hands,metal,hair]

def export_web(in_memory=False):
    parts=character()
    vertices=bytearray();indices=[];groups=[];n=0
    for material in range(4):
        start=len(indices)
        for part in parts:
            if part.material!=material:continue
            for p,rgb,w in zip(part.xyz,part.rgb,part.w):
                vertices+=struct.pack('<hhh6B',*[round(q*10000) for q in p],*rgb,*w)
            for poly in part.indices:
                for a,b in zip(poly[1:-1],poly[2:]):indices.extend((n+poly[0],n+a,n+b))
            n+=len(part.xyz)
        groups.append(len(indices)-start)
    packed=struct.pack('<'+str(len(indices))+('H' if n<=65535 else 'I'),*indices)
    encoder=lambda binary:b64encode(binary).decode('ascii')
    packed_text='// Generated by source/traveller.py\n'+''.join('export const '+k+'='+json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n' for k,v in
        [('joints',BONES),('sizes',groups),('points',encoder(vertices)),('triangles',encoder(packed))])
    if in_memory:return packed_text
    out=ROOT/'web'/'traveller'/'figure.js'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(packed_text,encoding='utf8')
    print(n,'vertices,',len(indices)//3,'triangles,',out.stat().st_size,'bytes.')



def sample_walk(phase):
    """Cyclic in-place gait. Same proportions as the runtime at 1.5 m/s."""
    wave=sin(tau*phase);swing=cos(tau*phase)
    hip_z=.854+.026*cos(tau*(2*phase-.5))
    rot={'腰':(0,-.018*wave,0),'脊':(-.027,0,.059*wave),'胸':(.018,0,.064*wave),
         '颈':(.018,0,-.069*wave),'首':(-.004,.012*wave,-.045*wave),
         '上辫':(-.122,-.079*swing,0),'下辫':(.103,-.102*wave,0),
         '穗':(-.108,.087+.039*swing,.04*wave)}
    strides=[]
    for s,k in ((1,'右'),(-1,'左')):
        t=(phase+(.5 if s<0 else 0))%1
        length=.749;duty=.58;reach=duty*length
        u=sat((t-duty)/(1-duty))
        y=reach-2*length*t if t<=duty else reach*(2*smooth(0,1,u)-1)-2*length*(1-duty)*u*(1-u)*(1-2*u)
        pitch=.126*cos(tau*t)-.36*sin(pi*u)**2*(1.2-1.54*u)-.11*smooth(duty-.14,duty,t)*(1-u)
        rise=.098*sin(pi*u)**2+max(.05*pitch,-.117*pitch,0)
        hip_z=min(hip_z,.083+rise+sqrt(.8417**2-y*y))
        strides.append((s,k,y,rise,pitch))
    for s,k,y,rise,pitch in strides:
        v=hip_z-.083-rise
        flex=acos(max(-.97,min(1,(v*v+y*y-.428**2-.414**2)/(2*.428*.414))))
        angle=atan2(y,v)+atan2(.414*sin(flex),.428+.414*cos(flex))
        if k=='左':rot['穗']=(min(angle-.22,-.108+.05*wave),.087+.039*swing,.04*wave)
        rot[k+'髋']=(angle,.022*wave,0)
        rot[k+'膝']=(-flex,0,0)
        rot[k+'足']=(flex-angle+pitch,0,-.055*s)
        arm=s*(swing-.32*wave)
        rot[k+'臂']=(-.067-.31*arm,-s*.098,0)
        rot[k+'肘']=(.224-.093*arm,.018*s,.031*s)
        rot[k+'手']=(-.036-.063*arm,.03*s,.076*s)
    return (wave*.018,0,hip_z-.925),rot

def build():
    """Create one self-contained scene. Preserve the caller's active scene."""
    import bpy
    from mathutils import Vector,Euler
    data=bpy.data
    prior=data.scenes.get(TITLE)
    if prior and prior.get('traveller_source')=='source/traveller.py':return prior
    window=bpy.context.window
    old=window.scene
    scene=data.scenes.new(TITLE)
    scene['traveller_source']='source/traveller.py'
    scene['说明']='角色供行游尺度参考，面貌、服饰及配色含创作推演。向前为正 Y。第 1 至 24 帧为循环步态。'
    scene.use_fake_user=True
    try:
        window.scene=scene
        scene.unit_settings.system='METRIC'
        scene.render.engine='CYCLES'
        scene.cycles.samples=32
        scene.cycles.use_denoising=True
        scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
        scene.render.fps=24;scene.frame_start=1;scene.frame_end=24
        wardrobe=data.collections.new('行人衣冠');setpiece=data.collections.new('试衣灯光与机位')
        for coll in (wardrobe,setpiece):scene.collection.children.link(coll)
        def new_object(name,obj,coll=wardrobe):
            o=data.objects.new(name,obj);coll.objects.link(o);return o
        arm=data.armatures.new('值役骨架')
        rig=new_object('行人步态控制',arm);rig.show_in_front=False
        rig.select_set(True);scene.view_layers[0].objects.active=rig
        bpy.ops.object.mode_set(mode='EDIT')
        tail={'腰':'脊','脊':'胸','胸':'颈','颈':'首','上辫':'下辫'}
        for prefix in ('右','左'):
            for a,b in [('臂','肘'),('肘','手'),('髋','膝'),('膝','足')]:tail[prefix+a]=prefix+b
        for name,parent,pt in BONES:
            e=arm.edit_bones.new(name);e.head=pt
            if name in tail:e.tail=BONES[BID[tail[name]]][2]
            elif name=='首':e.tail=(0,0,1.731)
            elif name=='下辫':e.tail=(.005,-.151,1.068)
            elif name=='穗':e.tail=(-.15,-.15,.733)
            elif name.endswith('足'):e.tail=add(pt,(0,.154,-.051))
            else:e.tail=add(pt,(0,.017,-.144))
            if parent:e.parent=arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        mats=[]
        for label,rough,metal,freq,height in [('行人靛染棉麻',.84,0,1120,.00024),('行人肤色',.66,0,830,.00006),
                                             ('行人黄铜',.42,.68,280,.00008),('行人发辫',.55,0,1220,.00013)]:
            mat=data.materials.new(label);mat.use_nodes=True
            tree=mat.node_tree;nodes=tree.nodes;links=tree.links;shader=nodes.get('Principled BSDF')
            def node(name,x,y):
                a=nodes.new(name);a.location=(x,y);return a
            col=node('ShaderNodeVertexColor',-550,330);col.layer_name='染色'
            links.new(col.outputs['Color'],shader.inputs['Base Color'])
            shader.inputs['Roughness'].default_value=rough;shader.inputs['Metallic'].default_value=metal
            if label=='行人靛染棉麻':shader.inputs['Sheen Weight'].default_value=.09
            if label=='行人肤色':
                shader.inputs['Subsurface Weight'].default_value=.09
                shader.inputs['Subsurface Scale'].default_value=.0023
            uv=node('ShaderNodeTexCoord',-835,-92)
            noise=node('ShaderNodeTexNoise',-615,-92)
            noise.inputs['Scale'].default_value=freq;noise.inputs['Detail'].default_value=2
            links.new(uv.outputs['Object'],noise.inputs['Vector'])
            bump=node('ShaderNodeBump',-316,-105)
            bump.inputs['Distance'].default_value=height;bump.inputs['Strength'].default_value=.29
            links.new(noise.outputs['Fac'],bump.inputs['Height'])
            links.new(bump.outputs['Normal'],shader.inputs['Normal'])
            mats.append(mat)
        def mesh_object(label,verts,faces,coll):
            mesh=data.meshes.new(label)
            mesh.from_pydata(verts,[],faces)
            mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
            mesh.update()
            return new_object(label,mesh,coll)
        for part in character():
            obj=mesh_object(part.label,part.xyz,part.indices,wardrobe)
            mesh=obj.data;mesh.materials.append(mats[part.material])
            col=mesh.color_attributes.new(name='染色',type='BYTE_COLOR',domain='POINT')
            col.data.foreach_set('color_srgb',[q/255 for rgb in part.rgb for q in (*rgb,255)])
            obj.parent=rig
            weighted={}
            for i,(a,b,w) in enumerate(part.w):
                if w!=255:weighted.setdefault((a,255-w),[]).append(i)
                if w:weighted.setdefault((b,w),[]).append(i)
            for (index,w),vertices in weighted.items():
                key=BONES[index][0]
                vg=obj.vertex_groups.get(key) or obj.vertex_groups.new(name=key)
                vg.add(vertices,w/255,'REPLACE')
            mod=obj.modifiers.new(name='衣料随骨架',type='ARMATURE');mod.object=rig
        for frame in range(1,26):
            delta,pose=sample_walk((frame-1)/24)
            for name,angles in pose.items():
                bone=rig.pose.bones[name];bone.rotation_mode='QUATERNION'
                world=arm.bones[name].matrix_local.to_quaternion()
                if name=='腰':
                    bone.location=world.inverted()@Vector(delta)
                    bone.keyframe_insert(data_path='location',frame=frame,group=name)
                # Three XYZ intrinsic Euler order corresponds to Blender ZYX.
                bone.rotation_quaternion=world.inverted()@Euler(angles,'ZYX').to_quaternion()@world
                bone.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
        rig.animation_data.action.name='交替步与衣摆'
        scene.frame_set(3)
        world=data.worlds.new('行人试衣天光')
        scene.world=world;world.use_nodes=True
        sky=world.node_tree.nodes.get('Background')
        sky.inputs['Color'].default_value=(.51,.64,.83,1);sky.inputs['Strength'].default_value=.59
        for label,loc,size,power,col in [('西窗侧光',(-2.4,-2.2,3.5),2.3,167,(1,.8,.63)),('东窗轮廓光',(1.5,1.8,2.4),1.6,163,(.82,.93,1)),('顶光',(.5,-.2,4.8),1.8,94,(1,.92,.8))]:
            lamp=data.lights.new(label,'AREA');lamp.energy=power;lamp.color=col;lamp.shape='DISK';lamp.size=size
            o=new_object(label,lamp,setpiece);o.location=loc
            o.rotation_euler=(Vector((0,0,.98))-o.location).to_track_quat('-Z','Y').to_euler()
        ground=mesh_object('试衣场地',[(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[(0,1,2,3)],setpiece)
        stone=data.materials.new('试衣场地灰');stone.diffuse_color=(.118,.118,.104,1);ground.data.materials.append(stone)
        for label,loc,pivot,lens in [('衣冠正面',(1.46,4.2,1.4),(0,0,.912),42),('行人背面',(1.24,-4.2,1.49),(0,0,.903),42),
                                     ('腰带与荷包',(-.392,-1.231,1.22),(-.105,-.09,.96),57)]:
            cam=data.cameras.new(label);cam.lens=lens
            o=new_object(label,cam,setpiece)
            o.location=loc;o.rotation_euler=(Vector(pivot)-o.location).to_track_quat('-Z','Y').to_euler()
            if label=='行人背面':scene.camera=o
        return scene
    finally:
        if bpy.context.mode=='EDIT_ARMATURE':bpy.ops.object.mode_set(mode='OBJECT')
        window.scene=old

if __name__=='__main__':
    import sys
    if 'bpy' in sys.modules:build()
    else:export_web()
