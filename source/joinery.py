# SPDX-License-Identifier: GPL-3.0-or-later
"""内外檐装修。檐廊栏口、隔扇和戏台方向分别由地盘图决定。"""
from craft import *
from glob import glob
from mathutils import Matrix
join='04  内外檐装修'
def border(m,matt,x,y,z,w,h,r,d):
    for s in [-1,1]:
        m.box(matt,x+s*(w-r)/2,y,z,r,d,h)
        m.box(matt,x,y,z+s*(h-r)/2,w-2*r,d,r)
def motif(m,x,y,z,r,mat=ochre,n=8):
    pts=[(x+r*cos(t),y,z+r*sin(t)) for t in repeat(0,2*pi,n)]
    m.line(mat,pts,.008,5)
    for a in range(0,n,2):
        t=a*2*pi/n
        m.tube(mat,(x,y,z),(x+.8*r*cos(t),y,z+.8*r*sin(t)),.012,6,.005)
    m.tube(gold,(x,y-.01,z),(x,y+.01,z),.022,12)
def fret(m,w,h,center,mat):
    # 直棂间疏密相间的步步锦
    nx=4;ny=max(2,round(h/.221));dx=w/nx;dz=h/ny;z0=center-.5*h
    for k in range(1,nx):
        m.box(mat,-w/2+k*dx,0,center,.017,.037,h)
    for j in range(1,ny):
        z=z0+j*dz
        m.box(mat,0,0,z,w,.038,.017)
        for k in range(nx):
            x=-w/2+(k+.5)*dx
            if (j+k)%2==0:
                m.box(mat,x,0,z,dx*.55,.04,.013)
                for s in [-1,1]:
                    m.box(mat,x+s*dx*.245,0,z,.012,.031,dz*.454)
                    m.box(mat,x,0,z+s*dz*.222,dx*.55,.031,.012)
def leaf(m,w,style,lo=.098,hi=2.76):
    a=1.035;b=hi-.066
    if style in ('wall','glass'):lo=.809
    center=(a+b)/2;dw=w-.114
    border(m,red2,0,0,(hi+lo)/2,w,hi-lo,.062,.098)
    for z in [a-.024,.839]:
        m.box(red2,0,0,z,dw,.099,.068)
    if lo<.6:
        m.box(red,0,0,.474,w-.1,.047,.701)
        border(m,red2,0,0,.479,w-.112,.651,.038,.084)
        border(m,ochre,0,0,.479,w-.176,.578,.007,.067)
        for s in [-1,1]:
            for u in [-1,1]:
                m.box(red2,s*(w/2-.152),0,.479+.226*u,.086,.069,.043)
        for side in [-.04,.04]:motif(m,0,side,.48,.109,red2)
    m.box(ink,0,0,.923,dw,.049,.126)
    for j in [-.17,0,.17]:motif(m,j,-.031,.92,.047)
    if style=='glass':
        m.box(glaze,0,.007,center,dw,.006,b-a)
        m.box(red2,0,0,center,dw,.045,.026)
    else:
        if style not in ('open','shade'):m.box(paper,0,.018,center,dw,.0025,b-a)
        fret(m,dw,b-a,center,red2)
    for s in [-1,1]:
        for y in [-.039,.039]:
            m.box(red2,s*(dw/2-.01),y,center,.018,.024,b-a)
        for z in [.26,1.07,2.49]:
            if z>lo:
                m.tube(bronze,(s*(w/2-.025),-.054,z),(s*(w/2-.025),-.041,z),.015,10)
def bay(style):
    m=Mesh()
    if style in ('stage','view'):
        m.box(ink,0,0,2.989,4.28,.167,.247)
        for s in [-1,1]:
            for j,w in enumerate([.68,.58,.39,.19]):
                m.box(red2,s*(2.15-w/2),0,2.833-.057*j,w,.168,.065)
    else:
        m.box(dark,0,0,.042,4.24,.179,.084)
        for s in [-1,1]:
            m.box(red,s*2.059,0,1.58,.112,.163,3.16)
            m.box(ochre,s*2.016,0,1.58,.013,.168,3.16)
        m.box(red2,0,0,2.8,4.15,.162,.099)
        m.box(red2,0,0,3.084,4.15,.151,.068)
        m.box(paper,0,.029,2.947,4.104,.008,.21)
        for k in range(-15,16):
            m.box(red2,k*.129,0,2.944,.023,.086,.234)
        if style in ('wall','glass'):
            m.box(stones[2],0,0,.356,4.135,.18,.716)
            m.box(limestone,0,0,.094,4.16,.242,.182)
            m.box(red2,0,0,.746,4.158,.237,.124)
            for k in range(-3,4):
                m.box(mortar,k*.566,0,.426,.012,.19,.51)
            for z in [.346,.512]:m.box(mortar,0,0,z,4.16,.19,.009)
        for i in range(6):
            x=(i-2.5)*.666
            if style=='open' and i in (2,3):continue
            if style=='wide' and i in (1,2,3,4):continue
            swing=(style in ('open','wide') and i==(0 if style=='wide' else 1) or style in ('open','wide') and i==(5 if style=='wide' else 4))
            s=1 if x<0 else -1
            with m.at(x-.333*s if swing else x,0,0,s*radians(83) if swing else 0):
                with m.at(.333*s if swing else 0):
                    leaf(m,.660,'open' if style=='wide' else style)
                    if swing or (style=='door' and i in (2,3)):
                        m.tube(bronze,(s*.276,-.046,1.142),(s*.276,-.086,1.142),.028,16)
                        m.line(bronze,[(s*.276+.039*cos(a),-.086,1.103+.039*sin(a)) for a in repeat(0,2*pi,18)],.006)
    return m.finish(join,'隔扇  '+style)
def lintel():
    m=Mesh()
    # 林木与花心几何。青绿地仗、线脚、退晕，图案为推演。
    for y in [-.127,.127]:
        for x in [-1.73,1.73]:
            border(m,teal,x,y,3.426,.677,.181,.02,.021)
            for j in [-1,0,1]:motif(m,x+j*.194,y,3.426,.062,ochre,8)
        for s in [-1,1]:
            for g in [0,1]:
                p=[(s*(.36+j*.055),y,3.423+.054*sin(j*pi/5+g*pi)) for j in range(19)]
                m.line(ochre if g else teal,p,.011,5)
            for k in [1,2,3]:
                m.box(teal,s*(1.34+.027*k),0,3.418,.012,.26,.193)
        for x in [-.207,0,.207]:motif(m,x,y,3.427,.075,ochre if x==0 else teal)
    for s in [-1,1]:
        pts=[(s*(2.10-x),0,3.22-.347*(1-x/.591)**2) for x in repeat(0,.591,12)]
        m.line(green,pts,.05,10)
        for i in range(4):
            w=.535-i*.125
            m.box(teal,s*(2.12-w/2),0,3.173-i*.042,w,.114,.041)
    return m.finish('03  周廊','额枋  退晕彩饰')
def lantern():
    m=Mesh()
    m.spin(bronze,0,0,[(-.306,.013),(-.114,.009),(.03,.009)])
    m.spin(red2,0,0,[(-.321,.131),(-.295,.138),(-.265,.081),(-.244,.045)],16)
    pr=[(-.74+.427*k/16,.119+.086*sin(pi*k/16)**.71) for k in range(17)]
    m.spin(silk,0,0,pr,48)
    for a in repeat(0,2*pi,16):
        m.line(ochre,[(r*cos(a),r*sin(a),z) for z,r in pr],.003,5)
    for z in [-.74,-.319]:
        m.spin(bronze,0,0,[(z-.015,.134),(z,.139),(z+.013,.132)],32)
    m.spin(red2,0,0,[(-.819,.035),(-.774,.077),(-.749,.134)],16)
    for s in range(14):
        with m.at(a=s*2*pi/14):
            m.tube(red,(.016,0,-.809),(.031,0,-1.07+.006*sin(s)),.006,5,.009)
    return m.finish(join,'檐下  纱灯')
def calligraphy():
    import os
    ff=[os.getenv('YMY_FONT')] if os.getenv('YMY_FONT') else []
    if not ff:return
    font=bpy.data.fonts.load(ff[0])
    blue=material('三青  题字','69BECF',.35,.26,33,.00021,.2)
    moon=material('月白  楹联地','BFCCC4',.47,0,26,.00021,.17)
    def glyphs(body,x,y,z,size,m,vertical=False):
        cu=bpy.data.curves.new(body,'FONT');cu.font=font;cu.body='\n'.join(body) if vertical else body;cu.align_x='CENTER';cu.align_y='CENTER'
        cu.space_line=1.055;cu.size=size;cu.extrude=.004;cu.bevel_depth=.0016;cu.bevel_resolution=2;cu.resolution_u=8
        ob=bpy.data.objects.new(body,cu);group(join).objects.link(ob);ob.location=(x,y,z);ob.rotation_euler=(pi/2,0,0)
        bpy.context.view_layer.update()
        data=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        data.materials.append(m)
        new=bpy.data.objects.new(body+'  刻字',data);group(join).objects.link(new);new.matrix_world=ob.matrix_world.copy()
        bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cu)
    m=Mesh();x0=2*B
    y=-L-K-.195
    m.box(red2,x0,y,F+3.042,2.58,.143,.778)
    m.box(ink,x0,y-.082,F+3.042,2.431,.04,.65)
    for i in [0,.069]:
        border(m,ochre if not i else gold,x0,y-.101,F+3.042,2.551-2*i,.75-2*i,.022,.021)
    for s in [-1,1]:
        for t in [-1,1]:motif(m,x0+s*1.128,y-.116,F+3.042+t*.212,.063)
    glyphs('和安方萬',x0,y-.114,F+3.042,.495,blue)
    for s,body in [(1,'皓月清風為契友'),(-1,'高山流水是知音')]:
        x=x0+s*W;y=-L-W-.183
        m.box(red2,x,y,F+1.863,.326,.041,1.68)
        m.box(moon,x,y-.023,F+1.863,.303,.009,1.644)
        border(m,ochre,x,y-.029,F+1.863,.306,1.648,.007,.007)
        glyphs(body,x,y-.032,F+1.863,.214,ink,True)
    m.finish(join,'匾联  月白地',.002)
def stage():
    m=Mesh()
    with m.at(-3*B,L,F):
        # 主台口透空，两侧设隔墙；中央后檐板壁。
        m.box(red2,0,1.93,1.65,B,.085,3.02)
        for j in range(9):
            m.box(red,(j-4)*.482,1.866,1.6,.442,.059,2.65)
            border(m,red2,(j-4)*.482,1.82,1.64,.398,2.46,.024,.046)
        for s in [-1,1]:
            m.box(ink,s*2.15,.08,3.01,.16,4.25,.172)
            m.box(red2,s*2.15,1.6,1.62,.105,1.19,3.05)
            m.box(red2,s*2.15,-1.22,1.62,.105,1.99,3.05)
        m.box(wood,0,0,.104,B,4.475,.203)
    with m.at(-2*B,L,F):
        for i in [-1,1]:
            m.box(red2,i*1.912,.91,1.67,.092,.11,2.98)
            m.box(red2,i*1.33,.91,2.753,1.36,.128,.63)
        # 圆光窗板墙，中间留透空，边间可穿行。
        r=.612
        for i in range(72):
            a=pi*2*i/72;b=pi*2*(i+1)/72
            def pt(t,out=False):
                rr=.83/max(abs(cos(t)),abs(sin(t))) if out else r
                return rr*cos(t),.91,1.603+rr*sin(t)
            m.quad(red,pt(a),pt(a,True),pt(b,True),pt(b))
            m.tube(ochre,pt(a),pt(b),.038,8)
        for z,h in [(.475,.616),(2.77,.695)]:m.box(red,0,.91,z,1.66,.069,h)
        for s in [-1,1]:
            m.box(red2,s*.833,.91,1.621,.079,.113,2.874)
    m.finish(join,'高山流水  隔水戏台',.002)
def ceiling():
    # 一方为一个可改的天花单元
    m=Mesh()
    m.box(ink,0,0,3.496,B,B,.105)
    for i in range(5):
        for j in range(5):
            x=(i-2)*.896;y=(j-2)*.896
            m.box(teal,x,y,3.425,.824,.824,.039)
            m.box(ink,x,y,3.398,.766,.766,.034)
            for s in [-1,1]:
                m.box(ochre,x+.337*s,y,3.375,.014,.684,.015)
                m.box(ochre,x,y+.337*s,3.375,.684,.014,.015)
            for rr,ma in [(.228,teal),(.175,ochre),(.154,ink),(.045,ochre)]:
                m.spin(ma,x,y,[(3.362+rr*.06,rr),(3.4,rr)],16)
            for k in range(8):
                with m.at(x,y,3.359,k*pi/4):m.tube(ochre,(.034,0,0),(.117,0,.007),.018,6,.006)
    return m.finish(join,'井口天花  团花')
def build():
    pattern={};lan=lantern();li=lintel();ceil=ceiling();n=0;nl=0;nc=0
    for q in range(4):
        for i,x,y,a,l in edges(W):
            for j in range(round(l/B)):
                u=(j+.5)*B
                X,Y=rot(x+u*cos(a),y+u*sin(a),q);angle=a+q*pi/2
                st='wall'
                if (j+q+i)%4==1:st='shade'
                if (q,i,j) in {(0,0,2),(1,0,4),(0,1,0),(2,0,4),(0,2,2),(3,0,2)}:st='wide'
                elif (i==0 and j in (1,3)) or (i==3 and j==1) or (i==4 and j==1) or (i==2 and j==1):st='open'
                if q==2 and i==2 and j in [0,2]:st="door"
                if q==2 and i==2 and j==1:st='stage'
                if q==2 and i==4 and j==2:st='view'
                if q==2 and i==3 and j==1:st='glass'
                copy=st in pattern
                if not copy:pattern[st]=bay(st)
                place(pattern[st],X,Y,F,angle,copy)
                if (i==0 or (i==2 and j<3) or (i==3 and j==1) or (i==4 and j>0)):
                    place(li,X+1.28*sin(angle),Y-1.28*cos(angle),F,angle,n>0);n+=1
                if (i==0 and j in (1,3)) or (i==2 and j==2) or (i==4 and j==2):
                    place(lan,X+.975*sin(angle),Y-.975*cos(angle),F+3.53,angle,nl>0);nl+=1
        for x,y in [(j*B,-L) for j in range(5)]+[(0,-B*j) for j in [1,2,3]]:
            place(ceil,*rot(x,y,q),F,0,nc>0);nc+=1
    place(ceil,0,0,F,0,True)
    calligraphy();stage()

