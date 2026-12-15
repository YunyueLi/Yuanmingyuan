# SPDX-License-Identifier: GPL-3.0-or-later
"""Mineral-pigment bands and gilt linework for the axis gates.
The forms are a typological interpretation, not a surviving paint survey.
Dimensions are in metres. The relief follows the local beam rather than a camera.
"""
from math import sin,cos,tau,hypot
from craft import material,red2
blue=material('旋子  石青','18436C',.55,0,14,.00057,.37)
green=material('旋子  石绿','317F72',.53,0,13,.00061,.32)
ink=material('旋子  群青','112C47',.57,0,11,.00047,.31)
pale=material('旋子  玉色','88BBAB',.61,0,22,.00026,.27)
white=material('旋子  白粉','DFD4B1',.67,0,12,.00035,.22)
gold=material('旋子  沥粉贴金','DBA757',.34,.64,18,.00036,.37)
yellow=material('旋子  明黄','C5964B',.55,.21,12,.00017,.26)
vermilion=material('旋子  朱砂','A74325',.49,0,14,.00028,.34)
def painted(m,x,y,z,w,big=True):
    h=.58 if big else .364
    # The pattern is built from connected tapered brush paths. A raised
    # centreline catches the low raking light across the gold leaf.
    with m.at(x,y,z):
        m.box(ink,0,0,0,w,.288,h)
        m.box(red2,0,.003,-h*.54,w,.24,.092)
        for s in (-1,1):
            for k,t,c,d in [(.449,.094,green,.014),(.401,.012,white,.017),(.367,.04,blue,.015),(.338,.018,gold,.019)]:
                m.box(c,0,-.147,s*h*k,w,d,t*h)
        if not big:return
        half=w*.5; field=half*.448
        m.box(blue,0,-.145,0,w-.05,.009,.375)
        def stroke(ps,c,width,y=.154,taper=False,relief=False):
            y=-y
            n=len(ps)
            buf=[]
            for i,(x,z) in enumerate(ps):
                p,q=ps[max(i-1,0)],ps[min(i+1,n-1)];u,v=q[0]-p[0],q[1]-p[1]
                a=.5*width/max(.0001,hypot(u,v))*(.08+.92*sin(i*tau*.5/(n-1))**.75 if taper else 1.)
                buf.extend([(x+a*v,y,z-a*u),(x,y-.0025,z),(x-a*v,y,z+a*u)] if relief else [(x+a*v,y,z-a*u),(x-a*v,y,z+a*u)])
            k=m.verts(buf);step=3 if relief else 2
            for j in range(n-1):
                for off in range(step-1):
                    i=k+step*j+off;m.face(c,(i,i+step,i+step+1,i+1))
        def flower(X,Z,R,sgn):
            m.tube(ink,(X,-.147,Z),(X,-.152,Z),R,48)
            for f,c,W in [(.95,gold,.011),(.841,pale,.006),(.29,gold,.009)]:
                stroke([(X+R*f*cos(i*tau/38),Z+R*f*sin(i*tau/38)) for i in range(39)],c,W,.161,False,c==gold)
            for k in range(6):
                a=tau*k/6
                for i,(c,width,offset) in enumerate([(green,.044,0),(pale,.015,.12),(white,.005,.208)]):
                    pp=[]
                    for j in range(16):
                        f=j/15;r=R*(.23+.616*f)
                        angle=a+sgn*(f*1.58+offset-.15*sin(tau*f))
                        pp.append((X+r*cos(angle),Z+r*sin(angle)))
                    stroke(pp,c,width,.154+i*.0018,True)
            m.tube(vermilion,(X,-.151,Z),(X,-.161,Z),R*.255,24)
            m.tube(gold,(X,-.161,Z),(X,-.165,Z),R*.14,16)
        for s in (-1,1):
            # Interlocking end bands. The scarf ends terminate inside the column.
            for k,t,c in [(.117,.174,green),(.215,.019,gold),(.244,.011,white),(.274,.033,ink),(.304,.012,gold)]:
                m.box(c,s*(half-k),-.153,0,t,.012,.52)
            width=half-.32-field
            n=max(2,round(width/.324));pitch=width/n
            for i in range(n):
                flower(s*(half-.32-pitch*(i+.5)),0,min(.173,pitch*.478),s*(-1)**i)
            for a in (-1,1):
                for i,(c,W) in enumerate([(green,.042),(gold,.013),(white,.006)]):
                    z0=.157-i*.015;b=field-i*.015
                    stroke([(s*b,0),(s*(b-.08),a*.056),(s*(b-.118),a*(z0-.027)),(s*(b-.202),a*z0),(0,a*z0)],c,W,.155+.002*i,False,i==1)
                # Sinuous cloud tendrils on the central field, paired with lighter leaves.
                for i in range(2):
                    X=.21+(field-.412)*i*.55
                    z0=(-.035 if i==0 else .035)*a
                    pp=[]
                    for j in range(29):
                        t=j/28;r=.093*(1.-.865*t);theta=7.38*t
                        pp.append((s*(X+r*sin(theta)),z0+a*r*cos(theta)))
                    stroke(pp,gold if i==0 else pale,.013,.164,True,True)
                stroke([(s*(.105+(field-.3)*j/32),a*(.068+.037*sin(tau*j/32))) for j in range(33)],yellow,.009,.165,True)
        flower(0,0,.106,1)
