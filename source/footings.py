# SPDX-License-Identifier: GPL-3.0-or-later
"""万字房水下工程。尺寸约束和设计假设见 research/万方安和.md。"""
from craft import Mesh,material,pi
from random import Random
OUT=44.45/2
HUB=9.10/2
START=OUT-27.10
INNER=2*17.92-OUT
BOTTOM=-1.96
CAP=-.365
OPENING=(-9.67,-8.25)
def build():
    # Separate the dressed outer skin from the rubble bedding and the driven piles.
    rng=Random(1886)
    masonry=[material('沉水花岗石  %d'%i,h,.71,0,5,.009,.47)
             for i,h in enumerate(('514e39','454733','554F3F','5D5647','51523F'))]
    fill=material('碎石灰土  基心','544F41',.9,0,4,.015,.6)
    cypress=material('水下柏木','4F3725',.65,0,11,.003,.43,(1,1,.08))
    wall=Mesh();pins=Mesh();core=Mesh()
    def block(mesh,mat,x0,x1,y0,y1,z0,z1):
        mesh.box(mat,(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0)
    def courses(x0,x1,y0,y1,z0,z1,layer,along_x):
        a,b=(x0,x1) if along_x else (y0,y1)
        size=1.52
        n=max(1,round((b-a)/size))
        joints=[a]+[a+(b-a)*(j+(.24 if layer%2 else -.19)+rng.uniform(-.086,.086))/n for j in range(1,n)]+[b]
        for l,r in zip(joints,joints[1:]):
            coords=(l+.003,r-.003,y0,y1) if along_x else (x0,x1,l+.003,r-.003)
            block(wall,rng.choice(masonry),*coords,z0+.002,z1-.002)
    def rect(xa,xb,ya,yb,h1,h2,k):
        d=min(.425,(yb-ya)*.32)
        for y in (ya,yb-d):
            courses(xa,xb,y,y+d,h1,h2,k,True)
        for x in (xa,xb-d):
            courses(x,x+d,ya+d,yb-d,h1,h2,k,False)
        block(core,fill,xa+d,xb-d,ya+d,yb-d,h1,h2)
    def pile(x,y):
        r=rng.uniform(.062,.082)
        pins.spin(cypress,x,y,[(BOTTOM-1.4,.009),(BOTTOM-1.17,r*.94),(BOTTOM-.09,r),(BOTTOM,r*.96)],10)
    def grid(x0,x1,y0,y1):
        nx=round((x1-x0)/.92);ny=round((y1-y0)/.92)
        for j in range(ny):
            for i in range(nx):
                pile(x0+(i+.5)*(x1-x0)/nx+rng.uniform(-.044,.044),
                     y0+(j+.5)*(y1-y0)/ny+rng.uniform(-.044,.044))
    levels=[BOTTOM,-1.655,-1.35,-1.025,-.70,CAP]
    grid(-HUB,HUB,-HUB,HUB)
    for k,(a,b) in enumerate(zip(levels,levels[1:])):
        rect(-HUB,HUB,-HUB,HUB,a,b,k)
    for q in range(4):
        with wall.at(a=q*pi/2),core.at(a=q*pi/2),pins.at(a=q*pi/2):
            grid(START,OUT,-OUT,-INNER)
            grid(-HUB,HUB,-INNER,-HUB)
            for k,(a,b) in enumerate(zip(levels,levels[1:])):
                rect(START,OUT,-OUT,-INNER,a,b,k)
                if k in [1,2,3]:
                    rect(-HUB,HUB,-INNER,OPENING[0],a,b,k)
                    rect(-HUB,HUB,OPENING[1],-HUB,a,b,k)
                else:
                    # Slabs actually span the head and foot of each cross-flow duct.
                    u,v=OPENING[0]-.31,OPENING[1]+.31
                    rect(-HUB,HUB,-INNER,u,a,b,k)
                    rect(-HUB,HUB,v,-HUB,a,b,k)
                    for j in range(11):
                        w=2*HUB/11
                        block(wall,rng.choice(masonry),-HUB+j*w+.002,-HUB+(j+1)*w-.002,u,v,a,b)
    col='01  水工与石作'
    o=wall.finish(col,'水下  墙基与四面水涵',.004)
    o['依据']='邱文忠 2024 页 116–118。基址 44.45m，中宇 9.10m，连宇 27.10m'
    o['推演']='洞口位置、宽度、砌法、基底高程及柏木钉布置无分孔实测依据'
    o['基底标高']=BOTTOM
    core.finish(col,'水下  基心')
    p=pins.finish(col,'水下  柏木钉')
    p['推演']='深约 1.40 米。直径与布点为本研究假设'
    return o

