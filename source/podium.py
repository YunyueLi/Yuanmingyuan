# SPDX-License-Identifier: GPL-3.0-or-later
from craft import *
from contextlib import ExitStack
def foundation():
    base=Mesh();stone=Mesh();walk=Mesh()
    def floor(x0,y0,x1,y1):
        dx=x1-x0;dy=y1-y0
        base.box(mortar,(x0+x1)/2,(y0+y1)/2,.36,dx,dy,1.45)
        nx,ny=round(dx/.56),round(dy/.56);dx/=nx;dy/=ny
        for j in range(ny):
            for k in range(nx):
                walk.box(R.choice(flags),x0+(k+.5)*dx,y0+(j+.5)*dy,F-.036+R.uniform(-.0007,.0007),dx-.003,dy-.003,.072)
    floor(-T,-T,T,T)
    for q in range(4):
        with base.at(a=q*pi/2),stone.at(a=q*pi/2),walk.at(a=q*pi/2):
            floor(-T,-L+T,T,-T)
            floor(-T,-L-T,L+T,-L+T)
            for i,x,y,a,l in edges(T):
                with stone.at(x,y,0,a):
                    for j,(z,h) in enumerate([(-.16,.33),(.17,.34),(.51,.34),(.845,.33),(1.08,.14)]):
                        n=round(l/(1.22 if j<4 else 1.68))
                        cuts=[0]+[l*(k+.4*(j%2)+R.uniform(-.1,.1))/n for k in range(1,n)]+[l]
                        for start,end in zip(cuts,cuts[1:]):
                            m=limestone if j==4 else wet if j<1 else R.choice(stones)
                            stone.box(m,(start+end)/2,.025,z,end-start-.006,.23 if j==4 else .14+R.uniform(0,.018),h-.005)
                    stone.box(limestone,l/2,-.046,.98,l,.088,.055)
                    stone.box(stones[1],l/2,-.05,.245,l,.055,.052)
    base.finish('01  水工与石作','台明  内芯')
    stone.finish('01  水工与石作','条石  水线与压沿',.007)
    walk.finish('01  水工与石作','澄浆砖  逐方错色',.002)
    m=Mesh()
    for j in range(8):
        z=F-.15*j
        m.box(limestone,2*B,-L-T-.19-j*.35,z-.117,2.88,.38,.234)
        for s in [-1,1]:
            m.box(R.choice(stones),2*B+s*1.56,-L-T-.19-j*.35,z/2-.04,.27,.35,z+.39)
    m.finish('01  水工与石作','南明间  临水踏跺',.012)
def panel(m,l,bridge=False):
    col=red if bridge else green
    m.box(col,l/2,0,.185,l,.09,.093)
    m.box(col,l/2,0,.676,l,.087,.086)
    m.tube(red2 if bridge else teal,(0,0,.818),(l,0,.818),.057,16)
    n=max(1,round(l/.74));w=l/n
    for i in range(n):
        x=i*w
        m.box(col,x+w*.5,0,.748,.049,.06,.147)
        if i:m.box(col,x,0,.431,.052,.068,.5)
        a=x+.5*w
        m.box(col,a,0,.426,.068,.07,.415)
        for s in [-1,1]:
            b=a+s*w*.222
            m.box(col,b,0,.428,w*.32,.051,.045)
            for z,t in [(.315,1),(.55,-1)]:
                m.box(col,b+s*w*.095,0,z,.037,.04,.192)
                m.box(col,b,0,z+t*.009,w*.2,.04,.036)
        m.box(ochre,a,0,.428,.073,.077,.066)
def bridges():
    for i,(x,y,a,l,w,n) in enumerate([(L+T,L,0,28.8-L-T,2.48,3),(-L,L+T,pi/2,26.7-L-T,1.96,1),(L+T,-18.9,0,25.6-L-T,1.9,1)]):
        m=Mesh()
        with m.at(x,y,F,a):
            for t in [-1,0,1]:
                m.tube(dark,(0,t*w*.43,-.2),(l,t*w*.43,-.35),.135,12)
            N=int(l/.236)
            for k in range(N):
                r=(k+.5)/N
                m.box(R.choice([wood,wood,red2]),l*r,0,-.074-.15*r,l/N-.006,w,.144)
            for t in range(n+1):
                u=t*l/n
                for s in [-1,1]:
                    m.spin(dark,u,s*(w/2-.09),[(-1.64,.122),(-.2-.15*t/n,.122)],14)
                m.box(red2,u,0,-.32-.15*t/n,.23,w,.2)
            for s in [-1,1]:
                for t in range(2*n+1):
                    u=t*l/(2*n)
                    with m.at(u,s*(w/2-.1),-.15*u/l):
                        m.box(red,0,0,.39,.135,.135,1.14)
                        m.spin(ochre,0,0,[(.94,.097),(.989,.086),(1.04,.055),(1.065,.014)],8,False)
                        if t!=2*n:panel(m,l/(2*n),True)
        m.finish('01  水工与石作',['东北  三孔板桥','西北  板桥','东南  板桥'][i],.0035)
def columns():
    post=Mesh();rail=Mesh();beam=Mesh()
    def column(x,y,g):
        m=green if g else red2
        r=.128 if g else .148
        post.box(stones[3],x,y,.032,.45,.45,.064)
        post.spin(limestone,x,y,[(.064,.21),(.089,.21),(.099,.194),(.122,.193),(.14,.177),(.166,.155),(.175,.151)],32)
        post.spin(m,x,y,[(.175,r),(.46,r),(3.68 if g else 4.32,r*.962)],32)
        post.spin(bronze,x,y,[(.175,r+.004),(.215,r+.004)],24)
        if g:
            post.spin(teal,x,y,[(3.09,.13),(3.32,.131)],24)
            for z in [3.085,3.145,3.32]:post.spin(ochre,x,y,[(z,.134),(z+.017,.134)],24)
    lo=B-1.28
    spans=[[1.28]+[B]*5+[1.28],[1.28,B,1.28],[1.28]+[B]*3+[lo],[lo,B,lo],[lo]+[B]*3+[1.28]]
    for q in range(4):
        with post.at(z=F,a=q*pi/2),rail.at(z=F,a=q*pi/2),beam.at(z=F,a=q*pi/2):
            for i,x,y,a,l in edges(W):
                with post.at(x,y,0,a),beam.at(x,y,0,a):
                    for j in range(round(l/B)):column(j*B,0,False)
                    beam.box(red2,l/2,0,3.218,l,.23,.245)
                    beam.box(ink,l/2,0,3.735,l,.26,.799)
                    beam.box(teal,l/2,0,4.24,l,.27,.25)
            for i,x,y,a,l in edges(K):
                with post.at(x,y,0,a),rail.at(x,y,0,a),beam.at(x,y,0,a):
                    v=0
                    for j,b in enumerate(spans[i]):
                        column(v,0,True)
                        with rail.at(v):
                            if (q,i,j) in [(0,0,3),(1,0,5),(2,0,5),(0,1,1)]:
                                t=2.88 if q==0 and i==0 else 2.48 if q==1 else 1.96
                                off=-.98 if i==1 else 0
                                for u,h in [(0,(b-t)/2+off),((b+t)/2+off,(b-t)/2-off)]:
                                    if h>.1:
                                        with rail.at(u):panel(rail,h)
                                for xx in ((b-t)/2+off,(b+t)/2+off):
                                    rail.box(green,xx,0,.44,.117,.117,.88)
                                    rail.spin(ochre,xx,0,[(.88,.083),(.921,.071),(.982,.01)],10)
                            else:panel(rail,b)
                        v+=b
                    assert abs(v-l)<.00001
                    beam.box(ink,l/2,0,3.415,l,.234,.323)
                    beam.box(green,l/2,0,3.245,l,.253,.08)
                    beam.tube(green,(0,0,3.68),(l,0,3.68),.146,20)
                    for z in [3.325,3.524]:beam.box(ochre,l/2,0,z,l,.245,.015)
    post.finish('02  大木作','檐柱九十二  金柱六十八  柱顶石')
    rail.finish('03  周廊','曲尺栏杆  四处留口',.002)
    beam.finish('02  大木作','檐檩  檐枋与金枋',.004)
def build():
    foundation();bridges();columns()

