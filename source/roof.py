# SPDX-License-Identifier: GPL-3.0-or-later
"""按营造尺度举架。各坡在相同的距脊等高线上相交，坡材顺真实落水方向敷设。"""
from craft import *
G=2.72
def profile(d):
    d=abs(d)
    return P+.33 + (.5*(K-d)+.2*max(0,W-d)+.2*max(0,1.12-d)-.9*max(0,.34-d)**2/.68)
def uv(j,d):
    if j==0:return -d,L+max(d,G)
    if j==1:return d,L+max(d,G)
    if j==2:return -L-d,-d
    if j==3:return -L+d,-d
    return -d,d
def xyz(j,t,d,h=0):
    if j<2:x,y=t,-L+(-1 if j==0 else 1)*d
    elif j<4:x,y=(-1 if j==2 else 1)*d,t
    else:x,y=L+d,-L+t
    lift=0
    for cx,cy in [(-D,-L-D),(L+D,-L-D),(L+D,-L+D)]:
        lift+=.395*max(0,1-hypot(x-cx,y-cy)/3.4)**2.1
    return (x,y,profile(d)+h+lift)
def curve(m,j,d,h,r,mat):
    a,b=uv(j,d);nn=max(5,int((b-a)*2.6))
    m.line(mat,[xyz(j,t,d,h) for t in repeat(a,b,nn)],r,12)
def build():
    roof=Mesh();roll=Mesh();woodwork=Mesh();cap=Mesh()
    for j in range(5):
        start=G if j==4 else 0
        a,b=uv(j,D);a0,b0=uv(j,start)
        # Deck and soffit with explicit barge / valley mitres.
        n=round(max(b-a,b0-a0)/.245);rows=list(repeat(start,D,22))
        for d,e in zip(rows,rows[1:]):
            u,v=uv(j,d);s,t=uv(j,e)
            for z,m in [(-.12,dark),(-.005,tile[0])]:
                i=roof.verts(xyz(j,x,d,z) for x in repeat(u,v,n))
                k=roof.verts(xyz(j,x,e,z) for x in repeat(s,t,n))
                for b0a in range(n):
                    z1=i+b0a;z2=k+b0a
                    face=(z1,z1+1,z2+1,z2)
                    roof.face(m,face if ((j in (1,2))==(z>-.1)) else face[::-1])
        for d in [K,W,1.12,.17]:
            if d<start:continue
            curve(woodwork,j,d,-.325,.128,red2 if d<W else green)
        for hh,r,ma in [(-.09,.097,red2),(-.203,.055,teal),(-.238,.02,ochre)]:
            curve(woodwork,j,D-.046,hh,r,ma)
        for t in repeat(min(a,a0)+.06,max(b,b0)-.06,max(2,round((max(b,b0)-min(a,a0))/.205))):
            def lim(u):
                if j==0:return (max(0,-u,u-L if u>L+G else 0),D)
                if j==1:return (max(0,u-L if u>L+G else 0),min(u,D))
                if j==2:return (max(0,-u-L),min(D,-u))
                if j==3:return (0,min(u+L,-u,D))
                return (max(G,abs(u)),D)
            p,q=lim(t)
            if q-p<.025:continue
            xs=[p]+[z for z in (.34,1.12,W,K,4.01) if p<z<q]+[q]
            woodwork.line(red2 if t%1<.7 else wood,[xyz(j,t,d,-.182) for d in xs],.064,10)
            if q==D:
                woodwork.tube(green,xyz(j,t,K,-.18),xyz(j,t,D+.035,-.155),.061,8)
                woodwork.tube(ochre,xyz(j,t,D+.028,-.155),xyz(j,t,D+.051,-.155),.047,10)
                woodwork.tube(teal,xyz(j,t,D+.05,-.155),xyz(j,t,D+.06,-.155),.031,10)
            # Staggered convex cap tiles, complete semicircular cross section.
            for ii in range(int(p/.284),math.ceil(q/.284)):
                d=max(p,ii*.284);e=min(q,(ii+1)*.284+.015)
                if e-d<.009:continue
                m=R.choice(tile)
                for loc,rr,h in [(d,.060,.004),(e,.07,.014)]:
                    k=roll.verts(xyz(j,t+rr*cos(ang),loc,h+rr*sin(ang)) for ang in repeat(pi,0,6))
                for f in range(6):
                    a1=k+f
                    quad=(a1-7,a1-6,a1+1,a1)
                    roll.face(m,quad if j in (1,2) else quad[::-1],True)
                roll.face(tile[3],tuple(range(k,k+7)))
                x0=max(uv(j,d)[0],t+.034);x1=min(uv(j,d)[1],t+.174)
                if x1>x0:
                    roll.quad(R.choice(tile),xyz(j,x0,d),xyz(j,x1,d),xyz(j,x1,e,.017),xyz(j,x0,e,.017))
            if q==D:
                cap.tube(ridge,xyz(j,t,q-.04,.012),xyz(j,t,q+.039,.013),.081,16)
                cap.tube(tile[0],xyz(j,t,q+.037,.013),xyz(j,t,q+.046,.013),.059,16)
                cap.tube(ridge,xyz(j,t,q+.044,.013),xyz(j,t,q+.051,.013),.022,10)
                x,y,z=xyz(j,t+.103,q,.001)
                w=.071
                cap.quad(ridge,xyz(j,t+.035,q,.002),xyz(j,t+.17,q,.002),xyz(j,t+.136,q+.012,-.083),xyz(j,t+.08,q+.012,-.083))
    # Four valleys and hips, with convex ends kicking upward.
    for j,side,start,end,mat,r in [(0,0,0,D,ridge,.122),(0,1,G,D,ridge,.114),(1,1,G,D,ridge,.114),(1,0,0,D,tile[2],.076),(2,1,0,D,tile[2],.074)]:
        for zoff,rr in [(.046,r),(.16,r*.58)]:
            if mat!=ridge and zoff>.1:continue
            pts=[xyz(j,uv(j,d)[side],d,zoff+.15*max(0,(d-3.91)/.47)**2) for d in repeat(start,end,28)]
            cap.line(mat,pts,rr,12)
            if mat==ridge and zoff>.1:
                x,y,z=pts[-1];cap.spin(ridge,x,y,[(z-.09,.09),(z+.035,.103),(z+.12,.059),(z+.19,.022)],14)
    for j in [0,1]:
        for d,e in zip(list(repeat(0,G,18)),list(repeat(0,G,18))[1:]):
            x=L+G-.056
            cap.quad(red2,xyz(j,x,d,-.014),xyz(j,x,e,-.014),(x,xyz(j,x,e)[1],profile(G)-.24),(x,xyz(j,x,d)[1],profile(G)-.24))
        pts=[xyz(j,L+G+.028,d,-.048) for d in repeat(0,G,25)]
        cap.line(ridge,pts,.103,12)
        pts=[xyz(j,L+G+.008,d,-.215) for d in repeat(0,G,25)]
        cap.line(teal,pts,.073,12)
    for y in repeat(-G+.18,G-.18,22):
        cap.tube(wood,(L+G-.057,-L+y,profile(G)-.19),(L+G-.057,-L+y,profile(y)-.11),.036,8)
    for m,name in [(roof,'望板  分坡'),(roll,'筒瓦与板瓦  逐垄'),(cap,'排山与戗脊  勾头滴水'),(woodwork,'举架  椽檩与封檐')]:
        ob=m.finish('05  瓦作与屋架',name)
        for q in (1,2,3):place(ob,0,0,0,q*pi/2,True)
    for q in range(4):
        tr=Mesh()
        with tr.at(a=q*pi/2):
            # 转角的抹角梁与戗木沿对角线接入举架。
            for s in (-1,1):
                tr.tube(red2,(0,-L,P+2.22),(s*K,-L+s*K,P-.04),.149,12)
                tr.tube(green,(s*W,-L+s*W,P+.5),(s*D,-L+s*D,P+.012),.124,12)
            tr.box(red2,-W,-L,P+.465,.236,2*W+.27,.224)
            tr.box(red2,L+W,-L,P+.465,.236,2*W+.27,.224)
            for k in range(1,5):
                x=k*B-W
                for z,l,m in [(P+.54,2*W,red2),(P+1.31,2.4,wood),(P+2.11,.71,wood)]:
                    tr.box(m,x,-L,z,.236,l+.31,.266)
                for s in [-1,1]:
                    tr.box(red2,x,-L+s*1.12,P+.946,.2,.213,.596)
                    tr.box(red2,x,-L+s*.17,P+1.8,.174,.165,.81)
            for k in (1,2,3):
                tr.box(ink,0,-k*B+W,P+.53,2*W+.32,.236,.268)
            for k in range(1,5):
                for s in [-1,1]:
                    tr.box(green,k*B-W,-L+s*(W+.64),P-.12,.18,1.49,.217)
            for k in range(4):
                for s in [-1,1]:
                    tr.box(green,s*(W+.64),-k*B-W,P-.12,1.49,.18,.217)
        tr.finish('02  大木作','抬梁  '+str(q+1),.004)

