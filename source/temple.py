# SPDX-License-Identifier: GPL-3.0-or-later
"""正觉寺。由山门向园北展开，单位米，详见 research/正觉寺.md。"""
from craft import *
import qichun as q
import gate as g
import penglai as p
import zhengda as zd
from math import tau, tan, exp, ceil
from random import Random
from glob import glob
from os import environ, path

COL='36  绮春园  正觉寺'
X,Y,A=1339.5,-931.,radians(3.2)
C0,S0=cos(A),sin(A)
G=1.42
D0=2.4/tan(pi/8)
POD=.96
WALK=[(0,-27),(0,76.3),(8.4,76.3),(8.4,95.2),(0,95.2),(0,108.1)]
REAR=[(0,108.1),(-3.58,109.1),(-3.58,114.77),(0,117.08),(0,132.36)]
RNG=Random(1773)
rust=material('伽蓝  红土墙','9D3F2F',.84,0,3,.0031,.38)
navy=material('伽蓝  花青','153353',.41,0,13,.00044,.45)
saffron=material('伽蓝  缎幡','D99B39',.516,0,31,.00042,.41)
gilt=material('伽蓝  赤金退光漆','D69743',.337,.806,17,.00047,.39,None,.174)
line=material('伽蓝  泥金勾线','F1BC69',.345,.782,21,.00017,.25)
azure=material('伽蓝  青狮鬃','1A5255',.56,0,18,.00046,.49)
blue=material('伽蓝  青狮彩漆','345973',.38,.08,13,.00046,.34,None,.14)
black=material('伽蓝  点睛','241519',.292,.17,18,.00024,.2)
verm=material('伽蓝  莲瓣朱砂','9A301E',.454,.2,14,.00022,.43)
amber=[material('伽蓝  正殿釉瓦 '+str(i),t,.32,.12,7,.00058,.26,None,.27)
       for i,t in enumerate(('B97726','BB802B','B97B24','C18532','B37A26'))]

def world(x,y,z=0.):
    return X+C0*x-S0*y,Y+S0*x+C0*y,z

def local(x,y):
    return C0*(x-X)+S0*(y-Y),C0*(y-Y)-S0*(x-X)

def put(m,title,x=0.,y=0.,h=0.,a=0.,b=0.):
    return place(m.finish(COL,'正觉  '+title,b),*world(x,y,G+h),A+a)

def link(o,x,y,h=0.,a=0.):
    return place(o,*world(x,y,G+h),A+a,True)

def grade():
    """Keep the stream north of the back gate. Inside the precinct there is little relief."""
    ground=bpy.data.objects.get('三园  地形与河床')
    if ground:
        import numpy as np
        from atlas.localmesh import refine
        refine(ground.data,lambda u,v:(abs(local(u,v)[0]-6)<59)&(abs(local(u,v)[1]-60)<108),4.7)
        mesh=ground.data
        arr=np.empty(len(mesh.vertices)*3,'f4')
        mesh.vertices.foreach_get('co',arr)
        u,v,h=arr.reshape(-1,3).T
        x,y=local(u,v)
        # Blend out before reaching the water. The earth under all paving remains continuous.
        west=np.where(y<4,51.,38.)
        t=np.maximum(0,np.minimum(1,np.minimum(np.minimum((x+west+8)/8,(56-x)/8),
                                                np.minimum((y+46)/8,(164-y)/8))))
        h+=(G-.049-h)*t*t*(3.-2*t)
        mesh.vertices.foreach_set('co',arr)
        mesh.update()
    woods=bpy.data.collections.get('14  绮春园  远中景林地')
    if woods:
        count=0
        for ob in list(woods.objects):
            x,y=local(*ob.location[:2])
            if -50<y<166 and -(63 if y<10 else 48)<x<59:
                count+=int(ob.data.get('stem_count',0))
                woods.objects.unlink(ob)
        c=bpy.data.collections.get('14  三园  林木')
        if c and 'stems' in c:c['stems']=max(0,c['stems']-count)

def flight(m,x,y,w,h,n,angle=0):
    with m.at(x,y,0,angle):
        for j in range(n):
            z=h*(n-j)/n
            depth=.39
            v=-(j+.5)*depth
            m.box(mortar,0,v,z*.5-.034,w-.024,depth+.018,z+.046)
            for i in range(3):
                m.box(g.paving[(j*2+i)%4],(i-1)*w/3,v,z-.084,w/3-.004,depth-.003,.168)
            for s in [-1,1]:
                m.box(limestone,s*(w/2+.136),v,.5*z-.019,.269,.388,z+.094)
        for s in (-1,1):
            m.tube(p.pale,(s*(w/2+.136),-n*.39,.133),(s*(w/2+.136),0,h+.112),.144,8)

def paving(m,x,y,w,d,h=0.,stone=None):
    q.paving(m,x,y,w,d,h,stone,.759)
    
def way():
    m=Mesh()
    m.box(g.grit,6,75,-.116,77,150,.16)
    m.box(g.grit,0,-17,-.117,94,34,.16)
    paving(m,0,-30.8,94,4.3,-.012,g.paving)
    for y0,y1,w in [(-28.65,-4.9,4.12),(4.9,27.99,3.71),(43.,58.17,4.)]:
        paving(m,0,(y0+y1)/2,w,y1-y0,0,g.paving)
    for y,w,d in [(-6.55,18,3.3),(6.55,18,3.3),(27.65,43.,3.24),
                  (44.1,44.2,3.8),(56.74,46.7,3.68),(94.83,48,3.),(149.,64.,2.13)]:
        paving(m,0,y,w,d,-.016,flags)
    for s in (-1,1):
        paving(m,s*18.63,71.3,2.3,133.6,-.009,flags)
        paving(m,s*27.,33.4,2.69,31,-.011,flags)
        for v in (108.,126.9):paving(m,16.56*s,v,14.65,2.42,-.017,flags)
        for v in (14.,35.5):paving(m,s*16.23,v,29.54,2.44,-.017,flags)
    put(m,'石路与夯土院地')
    # The raised link extends along both sides of the rear chapel.
    m=Mesh()
    for x,lo,hi,w in [(0,60.38,72.5,19.6),(0,72.5,88.5,32.),
                      (0,88.5,97.48,20.68),(0,97.48,129.74,15.2),(0,129.74,142.2,32.)]:
        p._slab(m,x,(lo+hi)/2,POD,w,hi-lo,-.057)
    flight(m,0,60.35,7.6,POD,6)
    for s in (-1,1):
        for x,y in ((9.81,64.1),(10.36,94.82),(7.61,111.98),(7.61,126.9)):
            flight(m,s*x,y,2.88,POD,6,s*pi/2)
        for l,r in [(4.27,9.84),(-9.84,-4.27)]:
            if s==-1:continue
            stone_rail(m,(l+r)/2,60.41,r-l)
        for y in (68.94,):
            stone_rail(m,s*9.75,y,6.95,pi/2)
        stone_rail(m,s*12.91,72.6,6.07)
        stone_rail(m,s*15.92,80.54,15.96,pi/2)
        stone_rail(m,s*13.13,88.38,5.77)
        stone_rail(m,s*10.28,90.63,4.37,pi/2)
        flight(m,11*s,142.21,3.12,POD,6,pi)
    put(m,'白石台基  大殿至最上楼')

def stone_rail(m,x,y,w,a=0):
    with m.at(x,y,0,a):
        n=round(w/1.828);pitch=w/n
        for i in range(n+1):
            u=(i-n*.5)*pitch
            m.box(limestone,u,0,POD+.48,.211,.211,.96)
            m.spin(limestone,u,0,[(1.83,.174),(1.89,.144),(1.962,.089),(2.046,.139),(2.124,.07),(2.16,.011)],9)
            if i==n:continue
            m.box(p.pale,u+pitch/2,0,1.219,pitch-.188,.115,.406)
            for z in (1.065,1.441,1.788):
                m.box(limestone,u+pitch/2,0,z,pitch-.18,.16,.092)
            for j in range(3):
                m.spin(limestone,u+pitch*(j+.5)/3,0,[(1.45,.078),(1.53,.053),(1.62,.068),(1.77,.045)],8)

def eaves(m,w,d,h,rise,style='歇山',rich=True):
    """w,d are half lengths. Tile files run perpendicular to the eave and end at the hips."""
    full=style=='庑殿'; hip=d if full else min(.57*d,1.83) if style=='歇山' else 0.
    pal=amber if full else tile;cap=amber[3] if full else ridge
    ridgeW=w-hip
    def elev(t,a):
        return h+rise*(.28*t+.72*t*t)+min(.77,rise*.259)*max(0,1-a/2.76)**2.36*(1-t)**2
    for k in range(4):
        side=k%2
        if not hip and side:continue
        with m.at(a=pi*k/2):
            w0=d if side else w
            depth=hip if side else d
            n=round(2*w0/(.237 if rich else .294))
            def loc(x,t,z0=0):
                half=w0-min(t*d,depth if side else hip)
                return x,-(w if side else d)+t*d,elev(t,max(0,half-abs(x)))+z0
            def surf(offset):
                for t in repeat(0,depth/d,12 if rich else 8):
                    hw=max(.002,w0-min(hip,t*d))
                    yield [loc(x,t,offset) for x in repeat(-hw,hw,26)]
            p._strip(m,pal[1],surf(-.003))
            p._strip(m,dark,surf(-.117),True)
            for j in range(n):
                x=w0*((2*j+1)/n-1)
                top=(w0-abs(x))/d
                if not side and abs(x)<ridgeW:top=1.
                top=min(depth/d,top)
                count=max(2,round((11 if rich else 6)*top))
                def row(t):
                    return [loc(x+u,t,b) for u,b in [(-.069,-.014),(-.042,.059),(.0,.08),(.042,.059),(.069,-.014)]]
                p._strip(m,pal[(j*7+k)%5],(row(t) for t in repeat(0,top,count)))
                X0,Y0,H0=loc(x,0)
                if rich:
                    m.tube(pal[j%5],(x,Y0+.15,H0),(x,Y0-.092,H0),.091,10)
                    m.tube(cap,(x,Y0-.091,H0),(x,Y0-.102,H0),.055,8)
                    m.tube(red2,loc(x,min(top,.214),-.225),loc(x,0,-.218),.055,7)
                    m.quad(pal[j%5],(x+.035,Y0-.092,H0),(x+.118,Y0-.092,H0-.134),(x+.203,Y0-.092,H0),(x+.119,Y0-.092,H0+.023))
            for mat,rad,off in ((cap,.083,-.053),(red2,.066,-.155),(teal,.042,-.251)):
                m.line(mat,[loc(t,0,off) for t in repeat(-w0,w0,26)],rad,7)
            if not side:
                for s in (-1,1):
                    path=[loc(s*(w-min(t*d,hip)),t,.119) for t in repeat(0,1,20)]
                    m.line(cap,path,.143 if rich else .104,10)
                    if rich and hip:
                        for j in range(1,5):
                            a,b,c=path[j]
                            m.spin(pal[(j+2)%5],a,b,[(c,.115),(c+.172,.096),(c+.236,.126),(c+.353,.043)],8)
                    if not full:
                        # True gable infill between the half hip and the straight ridge.
                        strips=[]
                        for t in repeat(hip/d,1,14):
                            a,b,c=loc(s*ridgeW,t)
                            strips.append([(a,b,h-.41),(a,b,c-.085)])
                        p._strip(m,p.brick,strips,s==1,False)
            else:
                if not full:m.box(ink,0,-ridgeW,h+.061,2*(d-hip),.299,.328)
    m.box(cap,0,0,h+rise+.112,2*ridgeW+.163,.324,.269)
    m.tube(cap,(-ridgeW-.07,0,h+rise+.263),(ridgeW+.07,0,h+rise+.263),.122,10)
    for s in (-1,1):
        with m.at(s*ridgeW,0,h+rise+.28,0 if s==1 else pi):
            m.line(cap,[(-.312,0,-.028),(.044,0,.07),(.112,0,.44),(.315,0,.658)],.147,9)
            for j in range(4):
                m.box(pal[0],.027*j,0,.082*j,.436-.033*j,.37,.074)
            m.tube(cap,(.086,-.207,.341),(.086,.207,.341),.13,10)

def title_board(text,y,h,w,stone=False):
    m=Mesh()
    if stone:
        m.box(p.pale,0,0,0,w,.123,.452)
        m.box(limestone,0,-.065,0,w-.052,.012,.402)
        for k in (-1,1):
            m.box(stones[2],.589*k,-.073,0,.011,.009,.316)
            m.box(stones[2],0,-.073,.155*k,1.187,.009,.011)
        m.box(rust,0,-.075,.129,.046,.007,.044)
    else:g.plaque(m,0,0,0,w,1.013)
    put(m,text+'  额边',0,y,h)
    fonts=[environ.get('YMY_FONT','')]+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')+glob('/System/Library/Fonts/Supplemental/Songti.ttc')
    fn=next((s for s in fonts if path.isfile(s)),None)
    if not fn:return
    cu=bpy.data.curves.new('题额','FONT')
    cu.font=bpy.data.fonts.load(fn,check_existing=True)
    cu.body='\n'.join(text) if stone else text[::-1];cu.size=.087 if stone else .62;cu.align_x=cu.align_y='CENTER'
    cu.resolution_u=5;cu.extrude=.002 if stone else .009;cu.space_character=1.094
    o=bpy.data.objects.new('额样',cu);group(COL).objects.link(o)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(cu)
    me.name='正觉  '+text;me.materials.append(g.reed if stone else gold)
    ob=bpy.data.objects.new(me.name,me);group(COL).objects.link(ob)
    ob.location=world(-.146 if stone else 0,y-(.074 if stone else .159),G+h)
    if stone:ob['缺文']='四体合璧，汉字按左起第二列暂排。满、蒙、藏文待核。'
    ob.rotation_euler=(pi/2,0,A)


def stone_arc(m,mid,half,spring,w,depth,head):
    """Solid arch ring, radial joints, a curved soffit, solid spandrels up to the wall plate."""
    outer=half+.318
    for s in [-1,1]:
        for i in range(5):
            m.box(limestone,mid+s*(half+.159),0,(i+.5)*spring/5,.316,2*depth+.16,spring/5-.005)
        m.box(rust,mid+s*(outer+w)*.5,0,head/2,w-outer,2*depth,head)
        m.box(p.brick,mid+s*(outer+w)*.5,0,.209,w-outer,2*depth+.045,.418)
        m.box(p.pale,mid+s*(half+.16),0,spring-.048,.412,2*depth+.212,.095)
    def wedge(xz,d,mat):
        o=m.verts((mid+x,t*d,z) for t in [-1,1] for x,z in xz)
        m.face(mat,(o,o+1,o+2,o+3))
        m.face(mat,(o+7,o+6,o+5,o+4))
        for j in range(4):
            i=(j+1)%4
            m.face(mat,(o+j,o+4+j,o+i+4,o+i))
    def point(r,t):return r*cos(t),spring+r*sin(t)
    for i in range(19):
        a=i*pi/19;b=a+pi/19
        wedge([point(half,a+.001),point(outer,a+.001),point(outer,b-.001),point(half,b-.001)],depth+.087,
              (limestone,p.pale,p.frost)[i%3])
        wedge([point(outer,b),point(outer,a),(outer*cos(a),head),(outer*cos(b),head)],depth,rust)

def doorway():
    m=Mesh()
    q.plinth(m,7.252,-4.97,4.97,.48,3,9.601)
    with m.at(z=.48):
        for j in range(-1,2):
            x=j*4.03
            r=1.165 if j else 1.247
            stone_arc(m,x,r,2.016,2.015,2.53,4.79)
            for s in (-1,1):
                with m.at(x+s*(r-.096),-.144,.033,-s*1.548+pi*(1 if s==1 else 0) if j==0 else (pi if s==1 else 0)):
                    q.leaf(m,r-.107,1.991)
                # Curved upper panels close the two unused doors.
            if j:
                for i in range(-8,9):
                    dx=i*.135;h=sqrt(max(.01,r*r-dx*dx))
                    m.box(q.wax,x+dx,-.144,2.01+h*.5,.139,.126,h)
            for side in (1,-1):
                g.painted(m,x,2.657*side,4.543,4.032)
                g.bracket(m,x,2.721*side,4.88,.894)
        for side in (-1,1):
            for k in range(4):g.bracket(m,(k-1.5)*4.033,2.64*side,4.89)
            m.box(teal,0,2.95*side,5.395,12.934,.34,.239)
        m.box(ink,0,0,5.12,12.32,5.29,.73)
        eaves(m,7.78,4.06,5.52,2.931)
    put(m,'山门  三券、门钉及石券背拱')
    title_board('正覺寺',-2.552,4.391,1.32,True)
    m=Mesh()
    for s in (-1,1):
        # Wall panels, round-ended red enclosure and two smaller gates.
        g.wall(m,s*10.45,0,8.81,0,3.73)
        g.wall(m,s*25.61,0,13.81,0,3.27)
        g.wall(m,s*32.5,75.,150.,pi/2,3.281)
        g.wall(m,s*16.972,150.,30.987,0,3.258)
        g.wall(m,s*13.515,35.5,6.23,0,3.16)
        g.wall(m,s*26.696,35.5,11.713,0,3.16)
        g.wall(m,s*18.442,76.17,6.94,0,3.39)
        g.wall(m,s*29.319,76.17,6.64,0,3.39)
        for x,y in [(16.72,0),(18.7,35.5),(23.94,76.17)]:
            with m.at(s*x,y):
                for k in [-1,1]:
                    g.post(m,k*1.263,0,2.855,.154,g.cinnabar)
                    m.box(rust,k*1.658,0,1.39,1.237,.696,2.877)
                p._doors(m,2.324,3.162)
                g.painted(m,0,0,2.917,3.84,False)
                g.roof(m,3.183,1.53,3.245,.938,2.4,False)
        for l in (-1,1):
            with m.at(s*10.397,l*.318,1.997):
                m.box(p.pale,0,0,0,7.6,.093,2.495)
                m.box(rust,0,0,0,7.33,.117,2.246)
                for r in (-1,1):
                    for t in (-1,1):
                        m.box(limestone,t*3.35,0,r*.994,.494,.171,.068)
                        m.box(limestone,t*3.57,0,r*.811,.089,.167,.431)
        with m.at(32.5*s,-.061,0,(-.536 if s>0 else pi+.536)):
            g.wall(m,8.5,0,17,0,3.292)
    g.wall(m,45.44,70.91,158.89,pi/2,2.973)
    g.wall(m,38.95,150,13.,0,2.966)
    with m.at(0,150,0,pi):
        for t in [-1,1]:g.post(m,1.47*t,0,3.134,.157,red)
        g.painted(m,0,0,2.988,3.96,False)
        g.roof(m,3.014,1.84,3.302,1.,2.04,False)
        p._doors(m,2.946,3.257)
    put(m,'扇墙  东西掖门与北院门')

def fret(m,w,h,door=False,slit=.131,pane=False):
    """Oblique through lattice, each lath clipped to a rebate, with two open central leaves."""
    def diamond(x,y,z,width,ht):
        m.box(q.wax,x,y,z+ht+.034,width,.104,.072)
        m.box(q.wax,x,y,z-.03,width,.104,.068)
        for s in (-1,1):m.box(q.wax,x+s*(width/2+.028),y,z+ht/2,.056,.093,ht+.091)
        if pane:m.box(paper,x,y+.037,z+ht/2,width,.01,ht)
        for s in (-1,1):
            for j in range(1,round((width+ht)/slit)):
                off=j*slit
                x0=max(0.,off-ht);x1=min(width,off)
                if x1<=x0:continue
                a=(x+s*(x0-width/2),y+s*.01,z+off-x0)
                b=(x+s*(x1-width/2),y+s*.01,z+off-x1)
                m.tube(q.wax,a,b,.018,4)
    base=0 if door else .847
    if not door:
        m.box(p.brick,0,0,.421,w,.38,.842)
        m.box(stones[3],0,0,.121,w,.393,.242)
        m.box(red2,0,0,.873,w,.425,.113)
    for i in range(3):diamond((i-1)*w/3,0,h-.595,w/3-.108,.535)
    m.box(q.wax,0,0,h-.673,w,.164,.115)
    for i in range(4):
        step=w/4
        if door and i in [1,2]:
            s=-1 if i==1 else 1
            cm=m.at(s*step,.546*step,0,-s*pi/2)
        else:cm=m.at(step*(i-1.5))
        with cm:
            y=.014
            bot=1.056 if door else .997
            diamond(0,y,bot,step-.11,h-.81-bot)
            if door:
                m.box(q.wax,0,0,.499,step-.031,.092,.986)
                m.box(red2,0,-.047,.499,step-.187,.031,.768)
                for t in (-1,1):
                    m.box(ochre,t*(step/2-.091),-.066,.50,.018,.022,.747)
                    m.box(ochre,0,-.066,.50+t*.362,step-.158,.021,.019)
                g.rosette(m,0,-.079,.51,.214)
    if door:m.box(bronze,0,0,.025,w/2,.151,.05)

def side_halls():
    """Separate service-room, wing and north-turn arrangements, with a front landing."""
    for title,x,y,n,pitch,d,h,a in [
        ('五佛配殿',28.11,55.6,5,3.84,3.32,4.09,-pi/2),
        ('北院配殿',28.39,99.46,5,3.85,3.11,3.924,-pi/2),
        ('金刚配殿',28.39,120.99,5,3.85,3.11,3.924,-pi/2),
        ('转角房',28.39,135.88,3,3.15,3.11,3.5,-pi/2)]:
        m=Mesh()
        w=n*pitch*.5
        q.plinth(m,w+.394,-d-.533,d+.47,.466,3,3.66,False)
        with m.at(z=.466):
            for i in range(n+1):
                u=(i-n/2)*pitch
                p._post(m,u,-d,0,h,.17)
                p._bracket(m,u,-d,h,.975)
                m.box(ink,u,0,h,.243,d*2+.35,.284)
                if i==n:continue
                with m.at(u+pitch/2,-d):
                    p._paint(m,pitch,h)
                    if i==n//2:g.lattice(m,0,0,pitch-.24,h-.442,q.wax,True)
                    else:p._screen(m,pitch-.256,h,q.wax,.768,True,True)
            for s in (-1,1):
                m.box(rust,s*(w-.096),.0,h/2,w*.023,d*2,h)
                if s==1:m.box(rust,0,d,h/2,w*2,.373,h)
            m.box(ink,0,0,h+.276,w*2,d*2,.426)
            eaves(m,w+.29,d+1.06,h+.635,1.995,'硬山',False)
            # Altar furnishings, leaving the statue niches of uncertain iconography unfilled.
            m.box(red2,0,d-1.162,.336,2*w-1.16,1.423,.684)
            m.box(ochre,0,d-1.162,.587,2*w-1.13,1.448,.025)
            for i in range(-1,2):censer(m,i*3,d-1.473,.687,.82)
        ob=put(m,title,x,y,0,a)
        link(ob,-x,y,0,-a)
    # Eastern side court, open front and rear enclosures.
    m=Mesh()
    for y in (19.,63.,102.):
        with m.at(41.73,y,0,-pi/2):
            q.plinth(m,8.,-3.,3.,.304,2,2.722,False)
            with m.at(z=.304):
                p._line(m,0,-2.727,15.,0,3.086,5,openings=(2,),lit=True)
                m.box(p.brick,0,2.733,1.706,15.1,.298,3.43)
                for k in (-1,1):m.box(p.brick,7.46*k,0,1.739,.282,5.43,3.48)
                eaves(m,7.85,3.46,3.591,1.457,'硬山',False)
    put(m,'东路  廊舍')

def oct_roof(m,r,top,z,rise,ns=8,rich=True):
    """The outer edge is a regular polygon. Swept tile lines end at the arrises."""
    tanhalf=tan(pi/ns)
    for j in range(ns):
        with m.at(a=tau*j/ns):
            w=r*tanhalf
            def point(x,t,dz=0):
                rr=r-(r-top)*t
                lift=min(.691,rise*.381)*max(0.,1-(rr*tanhalf-abs(x))/min(w*.81,2.17))**2.45*(1-t)**1.91
                return x,-rr,z+rise*(.216*t+.784*t**1.84)+lift+dz
            for col,depth,back in [(tile[0],-.015,False),(red2,-.148,True)]:
                p._strip(m,col,([point(u*(r-(r-top)*t)*tanhalf,t,depth) for u in repeat(-1,1,12)]
                                for t in repeat(0,1,11)),back)
            n=round(2*w/(.23 if rich else .286))
            for i in range(n):
                u=w*((2*i+1)/n-1)
                t1=min(1.,(r-abs(u)/tanhalf)/(r-top))
                p._strip(m,tile[(i+j)%5],([point(u+a,t,h) for a,h in [(-.067,-.011),(-.046,.049),(0,.079),(.046,.049),(.067,-.011)]]
                        for t in repeat(0,t1,max(2,round(t1*10)))))
                m.tube(tile[i%5],point(u,0,.008),point(u,0,.008)[:1]+(-r-.123,point(u,0,.008)[2]),.094,12)
                m.tube(ridge,(u,-r-.123,point(u,0,.008)[2]),(u,-r-.135,point(u,0,.008)[2]),.061,9)
                m.tube(red2,point(u,0,-.222),point(u,min(.35,t1),-.222),.054,8)
                if rich:
                    z0=point(u,0,-.222)[2]
                    m.tube(p.frost,(u,-r-.013,z0),(u,-r+.028,z0),.044,9)
            for mat,off,rad in [(red,-.153,.083),(teal,-.236,.049),(ochre,-.117,.018)]:
                m.line(mat,[point(x,0,off) for x in repeat(-w,w,19)],rad,7)
            ridge_pts=[point((r-(r-top)*t)*tanhalf,t,.087) for t in repeat(0,1,15)]
            m.line(ridge,ridge_pts,.113,9)
            for i in (1,3,5):
                u,v,h=ridge_pts[i]
                m.spin(tile[1],u,v,[(h,.087),(h+.168,.106),(h+.255,.066),(h+.312,.026)],8)
    if top<.34:
        m.spin(ridge,0,0,[(z+rise-.22,.376),(z+rise+.18,.312),(z+rise+.23,.461),
                             (z+rise+.45,.34),(z+rise+.74,.365),(z+rise+1.01,.242),(z+rise+1.278,.048)],18)
        m.spin(g.patina,0,0,[(z+rise+.51,.347),(z+rise+.55,.361)],20)

def towers():
    m=Mesh()
    q.plinth(m,4.167,-4.167,4.167,.456,3,2.8,False)
    with m.at(z=.456):
        for side in range(4):
            with m.at(a=pi*side/2):
                for i in range(-1,2):
                    with m.at(i*2.321,-3.481):
                        p._post(m,-1.16,0,0,3.846,.161)
                        p._paint(m,2.321,3.846)
                        if i or side:
                            m.box(rust,0,0,1.655,2.321,.257,3.312)
                            m.box(p.brick,0,0,.34,2.312,.31,.694)
                        else:p._doors(m,2.317,3.68)
                        with m.at(-i*.571,y=.857,z=4.434):
                            p._post(m,-.873,0,0,3.46,.13)
                            p._paint(m,1.751,3.46)
                            p._bracket(m,-.873,0,3.48,.86)
                        with m.at(-i*.571,y=.857,z=4.431):
                            m.box(red,0,0,.368,1.754,.168,.744)
                            m.box(ochre,0,0,.574,1.761,.176,.034)
        m.box(red2,0,0,4.125,7.,7.,.616)
        m.box(ink,0,0,7.988,5.54,5.54,.325)
        for s in [-1,1]:m.box(red2,0,s*.103,7.774,5.16,.167,.239)
        oct_roof(m,4.597,2.52,4.074,.821,4,False)
        oct_roof(m,3.567,.097,8.453,2.781,4,False)
    ob=put(m,'钟鼓楼  重檐攒尖',23.58,15.4,0,-pi/2)
    link(ob,-23.58,15.4,0,pi/2)
    m=Mesh()
    m.spin(bronze,0,0,[(5.162,1.009),(5.23,1.064),(5.326,.914),(6.639,.711),(6.976,.596),(7.183,.063)],28)
    for h,r in [(5.429,.933),(6.32,.784),(6.43,.774)]:
        m.spin(g.patina,0,0,[(h,r),(h+.049,r)],24)
    m.tube(bronze,(0,0,7.07),(0,0,8.19),.101,10)
    put(m,'东钟楼  悬钟',23.58,15.4)
    m=Mesh()
    m.tube(red,(-.672,0,6.313),(.672,0,6.313),1.109,28)
    for s in (-1,1):
        m.tube(p.lime,(.661*s,0,6.313),(.724*s,0,6.313),.95,24)
        m.box(wood,.531*s,0,5.163,.137,2.73,.141)
        for j in (-1,1):m.box(wood,.531*s,.634*j,5.638,.128,.169,1.268)
    put(m,'西鼓楼  羯鼓与木架',-23.58,15.4)


def porch():
    m=Mesh()
    q.plinth(m,10.448,-6.,6.,.64,4,5.3)
    with m.at(z=.64):
        q.beamset(m,[-9.55,-5.73,-1.91,1.91,5.73,9.55],4.907,4.953)
        for side in [-1,1]:
            with m.at(a=0 if side<0 else pi):
                for i in range(-2,3):
                    with m.at(3.82*i,-4.84):
                        if i==0:fret(m,3.536,4.312,True,.174)
                        else:g.lattice(m,0,0,3.536,4.32,q.wax,False)
                m.box(rust,9.496,0,2.654,.435,9.83,5.32)
                m.box(p.brick,9.496,0,.421,.47,9.83,.851)
                for k in [-1,1]:
                    p._post(m,5.73,k*1.63,0,5.3,.192)
                    m.box(navy,5.73,k*1.63,4.973,7.7,.272,.312)
        p._ceiling(m,0,0,5.052,19.47,10.19,10,5)
        m.box(ink,0,0,5.436,19.33,10.11,.475)
        eaves(m,11.23,6.462,5.78,3.321)
    put(m,'天王殿  五间二进深歇山',0,35.5)
    # The screen and lamps stand beside the central door, leaving a transverse corridor.
    m=Mesh()
    for s in (-1,1):
        for v in (-1,1):
            with m.at(7.392*s,2.12*v,0,-pi/2*s):
                m.box(red2,0,0,.376,3.82,1.87,.752)
                m.box(ochre,0,0,.702,3.88,1.931,.037)
                m.box(navy,0,.77,2.462,3.114,.11,3.862)
                for j in (-1,1):
                    m.box(ochre,1.486*j,.682,2.46,.046,.057,3.719)
                    brocade(m,1.31*j,.566,3.978,2.97,.494)
                censer(m,0,-.388,.785,1.677)
                for j in (-1,1):p._lamp(m,1.09*j,-.713,4.886)
    put(m,'天王殿  供台及垂幡',0,35.5,.64)

def brocade(m,x,y,z,length,width):
    def position(u,v,off=0):
        return (x+u*width*.5,y+.059*sin(9.77*u+v*.52)+v*v*.018+off,z-v*length+.037*v*v*cos(u*8.54))
    for j in range(22):
        a=j/11-1;b=a+1/11
        for i in range(7):
            m.quad(saffron if j not in (1,20) and i!=6 else verm,
                   position(a,(i+1)/7),position(b,(i+1)/7),position(b,i/7),position(a,i/7))
    for j in (-1,1):
        m.line(gold,[position(j*.73,i/8,-.004) for i in range(9)],.014,5)
        u,v,t=position(j*.66,1)
        m.spin(gilt,u,v,[(t-.216,.065),(t-.185,.056),(t-.129,.037),(t,.004)],10)
    for i in range(6):
        u,v,t=position(0,(i+.5)/7,-.063)
        g.rosette(m,u,v,t,.218*width)

def great_hall():
    m=Mesh()
    pitch=4.2
    axes=[pitch*(i-3.5) for i in range(8)]
    q.beamset(m,axes,6.618,7.317)
    for col in range(7):
        x=(col-3)*pitch
        with m.at(x,-6.566):
            fret(m,pitch-.286,5.671,col in (1,3,5),.217,True)
            p._paint(m,pitch,6.541)
            m.box(q.wax,0,0,5.891,pitch-.207,.205,.487)
            m.box(navy,0,-.118,5.891,pitch-.344,.038,.299)
            for j in range(-2,3):g.rosette(m,j*.651,-.165,5.891,.113)
        if abs(col-3)<2:continue
        with m.at(x,6.566,0,pi):
            if col in (1,5):
                fret(m,pitch-.286,5.937,True,.203)
                m.box(verm,0,0,6.336,pitch,.212,.799)
            else:m.box(rust,0,0,3.34,pitch,.437,6.712)
    for s in (-1,1):
        m.box(rust,s*14.677,0,3.716,.476,13.16,7.432)
        m.box(p.brick,s*14.677,0,.436,.506,13.16,.899)
        m.box(ochre,s*14.918,0,.914,.046,13.16,.073)
        for i in (-1,1):
            for x in (2.1,6.3,10.5):
                p._post(m,s*x,i*2.683,0,7.58,.217)
            m.box(ink,0,i*2.683,7.23,29.4,.38,.419)
        for v in (-3.986,-1.329,1.329,3.986):
            p._post(m,s*14.676,v,0,7.391,.214)
        m.box(p.brick,s*6.236,9.591,.447,.399,6.047,.911)
        m.box(rust,s*6.236,9.591,3.066,.374,6.047,6.132)
        # Outer carved brackets, with a passage either side of the rear shrine.
        for i in (-1,0,1):
            with m.at(4.2*i,12.615,0,pi):
                if s>0:
                    p._post(m,-2.1,0,0,5.494,.174)
                    fret(m,pitch-.28,4.908,i==0,.194,True)
                    g.painted(m,0,0,5.246,pitch)
                    g.bracket(m,0,0,5.627,.778)
    p._ceiling(m,0,0,7.441,29.63,13.397,14,6)
    p._ceiling(m,0,9.588,5.611,12.469,6.115,6,3)
    m.box(navy,0,9.588,5.931,12.452,6.092,.482)
    m.box(ink,0,0,7.91,29.5,13.302,.725)
    put(m,'正觉殿  七间、五进深与三间后抱厦',0,80.5,POD)
    m=Mesh()
    eaves(m,16.707,8.432,8.313,5.096,'庑殿')
    # A lower attached roof terminates at the rear wall without protruding through the main face.
    with m.at(0,9.08):eaves(m,7.363,4.73,6.342,2.62,'歇山',False)
    put(m,'大殿  四坡庑殿顶与抱厦',0,80.5,POD)
    m=Mesh()
    for j in range(-1,2):
        with m.at(j*pitch,.764):
            altar(m,3.995,2.872,.784)
            icon(m,0,0,.784,1.05,False,j)
        for k in (-1,1):
            brocade(m,j*pitch+k*1.759,-1.133,6.914,4.226,.418)
    for s in (-1,1):
        for x in (2.1,6.3,10.5):
            p._lamp(m,s*x,-4.539,6.13)
        for i in range(2):
            with m.at(s*12.615,(i-.5)*5.156):
                m.box(q.auburn,0,0,1.781,1.325,4.972,3.562)
                for j in range(7):
                    m.box(q.wax,0,0,.508*j+.042,1.402,4.999,.075)
                    for k in range(7):
                        m.box((saffron,verm,paper,ink)[(k+j)%4],-.024*s,(k-3)*.682,.508*j+.253,1.306,.603,.285)
                        m.box(gilt,-.688*s,(k-3)*.682,.508*j+.253,.016,.213,.132)
    with m.at(0,2.138,0,pi):
        altar(m,4.205,1.907,.714)
        offerings(m,0,-1.414,3.81)
    offerings(m,0,-2.002,6.411)
    put(m,'三世佛  宝座、缎幡与经橱',0,80.5,POD)

def back_hall():
    m=Mesh()
    for k in range(2):
        with m.at(z=4.315*k):
            for side in (-1,1):
                with m.at(0,side*4.861,0,0 if side<0 else pi):
                    for i in range(8):
                        x=(i-3.5)*4.201
                        p._post(m,x,0,0,3.852,.186)
                        p._bracket(m,x,0,3.84,.878)
                        if i==7:continue
                        with m.at(x+2.101):
                            p._paint(m,4.201,3.852)
                            if not k and i in (1,3,5):g.lattice(m,0,0,3.964,3.391,q.wax,True)
                            else:p._screen(m,3.962,3.894,q.wax,.701,False,True)
                    if k==1 and side<0:p._rail(m,0,-.746,29.563,.033,col=q.wax)
                m.box(rust,14.709*side,0,2.137,.451,9.79,4.274)
            m.box(navy,0,0,4.08,29.541,9.81,.467)
        if not k:m.box(red2,0,-.397,4.19,30.124,10.579,.219)
    eaves(m,15.13,6.067,8.962,3.576,'硬山')
    for i in range(-2,3):
        with m.at(4.07*i,1.116):
            altar(m,3.801,1.923,.491)
            icon(m,0,0,.491,.562,False,i,True)
    put(m,'最上楼  七间硬山及下层五方佛',0,136.,POD)

def pavilion():
    """Measured 4.8 m side, no inner supports. The trusses open onto the crown of the image."""
    m=Mesh()
    for i in range(8):
        with m.at(a=i*pi/4):
            with m.at(y=-D0):
                g.post(m,-2.401,0,4.821,.204,g.cinnabar)
                fret(m,4.471,4.194,i in (0,4),.137)
                g.painted(m,0,0,4.52,4.817)
                for u in (-2.4,0.):g.bracket(m,u,0,4.879,1.044)
                m.box(navy,0,-.231,5.491,5.257,.36,.228)
            with m.at(y=-4.785):
                m.box(ink,0,0,6.474,4.004,.29,2.236)
                for v in (5.768,6.695,7.436):
                    p._paint(m,3.954,v)
                for j in range(-6,7):
                    m.box(q.wax,j*.287,-.156,6.839,.048,.044,.54)
                    m.box(ochre,j*.287,-.188,6.811,.112,.031,.071)
                for u in (-1.981,0.):
                    g.bracket(m,u,0,7.667,1.057)
                    m.spin(red,u,0,[(5.31,.171),(7.69,.162)],12)
                m.box(teal,0,-.282,8.186,4.318,.24,.16)
            # Upper ring and rising ribs in the soffit are visible from all eight walls.
            for s in (-1,1):
                m.tube(navy,(2.4*s,-D0,4.923),(1.965*s,-4.745,6.173),.167,8)
                m.tube(red2,(1.96*s,-4.72,8.512),(.21*s,-.516,10.973),.139,10)
            m.box(ink,0,-D0,5.189,4.9,.281,.866)
            m.box(navy,0,-4.778,8.183,4.155,.305,1.13)
            m.box(ochre,0,-4.591,8.133,3.819,.038,.035)
    put(m,'殊像阁  无内柱八面窗棂及彩枋',0,112,POD)
    m=Mesh()
    oct_roof(m,7.336,4.696,5.622,1.436)
    oct_roof(m,6.343,.153,8.426,3.443)
    put(m,'殊像阁  重檐八角攒尖',0,112,POD)
    m=Mesh()
    m.spin(navy,0,0,[(10.961,1.391),(11.011,1.4)],8)
    m.spin(gold,0,0,[(10.736,.016),(10.803,.341),(10.959,.43)],18)
    for i in range(16):
        with m.at(a=tau*i/16):
            m.quad(ochre,(0,.31,10.942),(.136,.769,10.942),(0,1.206,10.942),(-.136,.769,10.942))
    put(m,'殊像阁  八角天花',0,112,POD)
    m=Mesh()
    altar(m,4.8,4.31,.548)
    lion(m)
    put(m,'殊像阁  须弥座及青狮',0,112.86,POD)
    m=Mesh();icon(m,0,1.196,2.956,1.322,True,0)
    put(m,'殊像阁  骑狮文殊、宝冠与火焰背光',0,112,POD)
    # Warm diffuse return from the upper window registers. Restrict to a short range.
    for k in (-1,1):
        lamp=bpy.data.lights.new('正觉  亭窗漫射','AREA')
        lamp.shape='DISK';lamp.size=3.026;lamp.energy=62 if k<0 else 24
        lamp.color=(1.,.867,.734);lamp.use_custom_distance=True;lamp.cutoff_distance=8.46
        ob=bpy.data.objects.new(lamp.name,lamp);group(COL).objects.link(ob)
        ob.location=world(2.34*k,108.268,G+POD+6.173)
        ob.rotation_euler=(Vector(world(0,112.818,7.412))-ob.location).to_track_quat('-Z','Y').to_euler()
    m=Mesh();offerings(m,0,-2.398,3.881,.84)
    put(m,'殊像阁  香几与五供',0,112,POD)


def altar(m,w,d,h):
    for a,b,inset,mat in [(.0,.19,.05,limestone),(.19,.29,.133,p.pale),(.29,.72,.259,stones[3]),
                          (.72,.82,.133,p.pale),(.82,1.,0.,limestone)]:
        m.box(mat,0,0,h*.5*(a+b),w-inset,d-inset,h*(b-a))
    for i in range(-3,4):
        g.rosette(m,i*w/8,-d/2+.121,.507*h,.126*h)

def censer(m,x,y,z,s=1.):
    with m.at(x,y,z):
        m.spin(bronze,0,0,[(s*u,s*v) for u,v in ((.088,.135),(.131,.226),(.245,.233),(.293,.186),
            (.362,.153),(.389,.195),(.407,.192),(.413,.16),(.384,.155),(.33,.127))],20)
        for a in [0,tau/3,2*tau/3]:
            m.tube(g.patina,(.171*s*sin(a),-.171*s*cos(a),0),(.144*s*sin(a),-.144*s*cos(a),.16*s),.042*s,9)
        for side in (-1,1):
            m.line(g.patina,[(side*s*x,0,s*y) for x,y in [(.211,.198),(.322,.287),(.286,.484),(.168,.382)]],.026*s,7)
        for z0,r in [(.18,.232),(.241,.235),(.361,.168)]:
            m.spin(gilt,0,0,[(z0*s,r*s),((z0+.012)*s,r*s)],20)

def offerings(m,x,y,w,s=1.):
    with m.at(x,y,0):
        m.box(q.auburn,0,0,.868*s,w,.832*s,.127*s)
        m.box(ochre,0,0,.916*s,w+.012,.841*s,.026)
        m.box(red2,0,0,.753*s,w-.24,.697*s,.147*s)
        for side in (-1,1):
            for t in (-1,1):
                m.spin(red2,(w*.5-.19)*side,.281*t*s,[(0,.077),(.088,.076),(.14,.051),(.768*s,.067)],8)
            for j in range(5):g.rosette(m,side*w*(.048+.084*j),-.354*s,.75*s,.048*s)
            m.spin(gilt,w*.219*side,0,[(s*a,s*b) for a,b in [( .923,.143),(1.03,.101),(1.16,.052),(1.19,.141),(1.21,.145),(1.25,.045),(1.52,.033),(1.56,.112),(1.578,.099)]],16)
            m.spin(verm,w*.219*side,0,[(1.575*s,.04*s),(1.821*s,.037*s)],10)
            m.spin(bronze,w*.397*side,0,[(a*s,b*s) for a,b in [(.921,.133),(1.07,.129),(1.23,.194),(1.358,.149),(1.491,.083),(1.66,.087),(1.804,.219),(1.821,.189),(1.679,.073)]],19)
        censer(m,0,0,.928*s,s*1.267)

def shape(m,mat,profile,n=26):
    """z, half-width, depth radius, northward offset. Offset rows allow a bent axis."""
    for i,(z,a,b,v) in enumerate(profile):
        o=m.verts((a*cos(tau*j/n),v+b*sin(tau*j/n),z) for j in range(n))
        if not i:m.face(mat,tuple(reversed(range(o,o+n))))
        else:
            for j in range(n):
                k=(j+1)%n
                m.face(mat,(o+j-n,o+k-n,o+k,o+j),True)
    m.face(mat,tuple(range(o,o+n)))

def lotus(m,z,r,count,col):
    m.spin(col,0,0,[(z,r*.812),(z+r*.077,r*.99),(z+r*.216,r*.851),
                    (z+r*.373,r*.99),(z+r*.423,r*.881)],count)
    for i in range(count):
        with m.at(a=i*tau/count):
            for t in (-1,1):
                rows=[]
                for j in range(6):
                    v=.012+.977*j/5;d=r*.187*sin(pi*v)**.72
                    rows.append([(d*u,-r*(.86+v*.215+.103*sin(pi*v)*(1-u*u)),z+r*(.214+t*(.201*v-.013))) for u in (-1,-.53,0,.53,1)])
                p._strip(m,line if t>0 else gilt,rows,t<0)

def nimbus(m,rich):
    # Cut-work aureole with separate flame tips. No texture plane.
    radius=1.966 if rich else 1.694
    with m.at(0,.513,3.079):
        def ring(a,r,y):
            return radius*r*sin(a)*(1-.191*cos(a)),y,2.406*r*cos(a)
        n=80 if rich else 44
        for r1,r2,col,y in [(0,.679,gilt,0),(.679,.748,verm,-.028),(.748,.841,gilt,-.012),(.841,.953,ochre,-.034)]:
            for j in range(n):
                a,b=j*tau/n,(j+1)*tau/n
                m.quad(col,ring(b,r1,y),ring(b,r2,y),ring(a,r2,y),ring(a,r1,y))
        for r in (.678,.723,.843,.947):
            m.line(line,[ring(i*tau/n,r,-.047) for i in range(n+1)],.025,6)
        for j in range(n):
            a=j*tau/n
            def tip(t,r,depth):return ring(a+t*tau/n,r,depth)
            point=1.046+.041*sin(2.39*j)
            x,y,z=tip(.183,1.013,-.136)
            pts=[tip(-.5,.914,-.057),tip(.0,1.027,-.073),tip(-.22,point+.021,-.076),tip(.52,1.019,-.071),tip(.54,.91,-.06)]
            o=m.verts(pts+[(x,y,z)])
            for k in range(5):m.face(gilt if k%2 else line,(o+5,o+k,o+(k+1)%5),True)
            if rich and j%2==0:g.rosette(m,*ring(a,.792,-.052),.094)
        for i in range(12):
            a=i*tau/12
            g.rosette(m,*ring(a,.631,-.058),.151)
        if rich:
            for r,c in ((1.184,verm),(1.126,gilt),(.97,line)):
                m.tube(c,(0,-.068+(r-1)*.28,.769),(0,-.149+(r-1)*.28,.769),r,59)

skin=material('伽蓝  金面罩退光漆','CF9149',.444,.681,13,.00018,.127,None,.092)
lip=material('伽蓝  赭红唇彩','8F4127',.374,.389,16,.00018,.163)
deep=material('伽蓝  褶底沉金','925B21',.413,.68,19,.00031,.231)
mane=material('伽蓝  头青细鬃','37726C',.441,.17,31,.00047,.295)
ivory=material('伽蓝  牙白','D0BB94',.437,.07,24,.00031,.145)
def stroke(m,mat,pts,radii,n=7):
    pts=[Vector(p) for p in pts]
    for i,v in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        r=t.orthogonal().normalized() if not i else (r-t*r.dot(t)).normalized()
        u=t.cross(r)
        k=m.verts(v+radii[i]*(r*cos(tau*j/n)+u*sin(tau*j/n)) for j in range(n))
        if i:
            for j in range(n):
                b=(j+1)%n
                m.face(mat,(k-n+j,k-n+b,k+b,k+j),True)
        else:m.face(mat,tuple(reversed(range(k,k+n))))
    m.face(mat,tuple(range(k,k+n)))

def visage(m,hat,rich):
    z0=3.758;start=len(m.v)
    def front(u,v):
        x=abs(u)
        def ga(cx,cy,rx,ry):return exp(-((x-cx)/rx)**2-((v-cy)/ry)**2)
        r=max(.001,1.-abs(u/.554)**2.22-abs(v/.669)**2.15)**.467
        nose=.172*ga(0,.012,.078,.25)+.136*ga(0,-.117,.081,.082)+.083*ga(.086,-.122,.043,.051)
        cheek=.063*ga(.276,-.096,.15,.13)+.023*ga(.253,-.25,.14,.129)
        brow=.068*ga(.194,.163,.21,.091)-.037*ga(.202,.037,.172,.052)
        jaw=.101*ga(0,-.437,.206,.121)
        mouth=.085*ga(.016,-.259,.187,.079)+.022*ga(.06,-.195,.036,.029)
        return -.143-.485*r-nose-cheek-brow-jaw-mouth
    n,k=(116,89) if hat else (54,37) if rich else (34,23)
    for i in range(k+1):
        v=(i/k-.5)*1.336
        width=max(.004,1.-abs(v/.669)**2.15)**(1/2.22)
        row=[]
        for j in range(n):
            a=j*tau/n;u=.554*width*cos(a)
            y=front(u,v) if sin(a)<0 else -.143+.559*width*sin(a)
            row.append((u,y,z0+v))
        o=m.verts(row)
        if i:
            for j in range(n):
                b=(j+1)%n
                m.face(skin,(o+j-n,o+b-n,o+b,o+j),True)
    g.oval(m,black,0,-.012,4.069,.571,.526,.516,32,19)
    for s in (-1,1):
        with m.at(.547*s,-.113,z0):
            shape(m,skin,[(-.39,.031,.041,-.056),(-.332,.081,.082,-.034),(-.241,.055,.051,-.026),
                        (-.118,.076,.077,-.003),(.086,.119,.087,.018),(.162,.072,.062,.035),(.179,.027,.019,.023)],16)
            g.oval(m,deep,s*.026,-.061,-.019,.043,.037,.111,14,10)
            stroke(m,gilt,[(s*u,-.081,z) for u,z in [(-.008,-.196),(.057,-.105),(.093,.033),(.064,.121),(.013,.131),(-.024,.046)]],
                   [.009,.029,.023,.034,.021,.01])
            if hat:
                stroke(m,line,[(.089*cos(a),-.091,-.441+.163*sin(a)) for a in repeat(0,tau,25)],[.017]*26)
                g.oval(m,azure,0,-.091,-.603,.047,.058,.062)
        def eye(t,f):
            a=.065+.319*t
            z=.004+.055*t-.033*sin(pi*t)+f*(sin(pi*t)**.774)*.062
            return a*s,front(a,z)-.018,z0+z
        ts=list(repeat(.006,.994,22 if rich else 10))
        p._strip(m,deep,([eye(t,0),eye(t,.74)] for t in ts),s==1)
        g.oval(m,black,*eye(.463,.291),.035,.015,.036,13,8)
        for f,col,r in ((-.2,gilt,.017),(.12,black,.013),(.828,black,.011),(1.17,gilt,.024)):
            stroke(m,col,[eye(t,f) for t in ts],[r*(.13+.87*sin(pi*t)**.5) for t in ts])
        path=[]
        for t in ts:
            x=s*(.071+.369*t);z=.147+.045*t+.074*sin(pi*t)
            path.append((x,front(x,z)-.013,z0+z))
        stroke(m,black,path,[.003+.023*sin(pi*t**.688)**.55 for t in ts])
        g.oval(m,deep,s*.077,front(s*.077,-.146)-.011,z0-.146,.029,.013,.014,13,8)
        g.oval(m,skin,s*.093,front(s*.093,-.124)+.022,z0-.124,.051,.035,.034,14,9)
    def smile(t,h):
        v=-.251+.032*t*t+.006*cos(2.3*pi*t)
        r=(.043-.022*exp(-(t/.169)**2)) if h>0 else .045
        v+=r*h*(1-t*t)
        return (.177*t,front(.177*t,v)-.012-.026*(1-abs(h))*(1.-t*t),z0+v)
    ts=list(repeat(-1,1,22))
    p._strip(m,lip,([smile(t,h) for h in (-1,-.47,0,.48,1)] for t in ts),True)
    stroke(m,black,[smile(t,0) for t in ts],[.001+.008*(1.-t*t) for t in ts])
    g.oval(m,line,0,front(0,.198)-.012,z0+.198,.027,.023,.027)
    if not hat:
        for i in range(6):
            t=i/5
            for j in range(19):
                a=(j+.5*(i%2))*tau/19
                g.oval(m,navy,(.506-.257*t*t)*cos(a),-.085+(.51-.237*t*t)*sin(a),4.117+.371*t,
                       .079,.079,.078,6,4)
        g.oval(m,navy,0,-.103,4.54,.245,.201,.149,12,7)
    else:
        m.spin(line,0,-.104,[(4.072,.611),(4.179,.638),(4.226,.604)],32)
        for i in range(25):
            a=(i-12)*.129
            g.oval(m,gilt,.632*sin(a),-.113-.632*cos(a),4.126,.038,.039,.036,8,5)
        for i in range(-2,3):
            with m.at(0,-.084,4.12,.583*i):
                top=.896-.087*abs(i)
                profile=[(0,.179),(.081,.215),(.345,.251),(.509,.151),(.622,.092),(top,.006)]
                shape(m,gilt,[(z,r,.091,-.6-z*.132) for z,r in profile],12)
                for s in (-1,1):
                    m.line(line,[(s*x,-.661-z*.13,z) for z,x in profile],.021,6)
                g.rosette(m,0,-.775,.308,.177)
                g.oval(m,azure,0,-.803,.316,.061,.043,.074)
                g.oval(m,verm,0,-.769,.572,.039,.048,.061)

    a=radians(19.6 if hat else 9.)
    for ix in range(start,len(m.v)):
        u,v,t=m.v[ix]
        v+=.155;t-=3.152
        m.v[ix]=(u,v*cos(a)-t*sin(a)-.155,3.152+v*sin(a)+t*cos(a))

def fingers(m,x,y,z,up):
    with m.at(x,y,z):
        def finger(pts,scale):
            stroke(m,skin,pts,[a*scale for a in (.049,.043,.046,.039,.036,.028,.004)],10)
        if up:
            shape(m,skin,[(-.046,.082,.084,.018),(.043,.108,.089,.018),(.171,.181,.095,0),(.303,.181,.096,-.008),(.353,.143,.082,0)])
            for i in range(4):
                a=(i-1.48)*.086
                dz=(.217,.312,.342,.284)[i];bend=(.028,.059,.163,.214)[i]
                finger([(a*(1+t*.18),-.029+bend*t*t,.288+dz*t-.051*t*t) for t in (0,.189,.39,.64,.827,.946,1.)],.839 if i==0 else .949)
            finger([(.112,-.012,.117),(.159,-.042,.15),(.224,-.093,.193),(.248,-.116,.269),(.227,-.093,.319),(.213,-.061,.337),(.201,-.046,.352)],1.094)
        else:
            g.oval(m,skin,-.139,0,.006,.241,.175,.09,18,13)
            for i in range(4):
                u=(i-1.5)*.082
                finger([(-.226-t*(.281-.026*abs(i-2)),u+.051*t,.069*t*t-.029+.006*i) for t in (0,.176,.39,.649,.829,.94,1.)],.879)
            finger([(-.08,-.095,.033),(-.124,-.142,.088),(-.175,-.172,.106),(-.215,-.163,.128),(-.249,-.147,.14),(-.278,-.127,.148),(-.291,-.109,.141)],1.10)

def icon(m,x,y,z,scale,hat,j,small=False):
    """Individual numerical sculpture, assembled as a linked set in the rear hall."""
    a=Mesh()
    if not small:nimbus(a,hat)
    lotus(a,0,1.407,24 if hat else 16,gilt)
    shape(a,gilt,[(.491,1.111,.623,-.12),(.881,1.13,.717,-.11),(1.31,.864,.574,-.046),
        (1.562,.724,.513,0),(1.94,.688,.478,.042),(2.264,.847,.556,.032),(2.597,1.011,.483,.018),
        (2.785,.91,.409,.016),(2.944,.382,.332,-.036),(3.296,.289,.292,-.123)],32)
    g.oval(a,gilt,-.259,-.454,.895,1.121,.667,.451,24,14)
    if hat:
        g.oval(a,gilt,.821,-.589,.947,.554,.739,.437,25,12)
        shape(a,gilt,[(-.974,.104,.172,-1.412),(-.846,.226,.211,-1.447),(-.648,.325,.279,-1.45),
              (.388,.332,.346,-1.147),(.911,.387,.338,-.967)],18)
        # Shift the pendant leg to the figure's left, leaving the lion's head clear.
        for ix in range(len(a.v)-90,len(a.v)):
            u,v,w=a.v[ix];a.v[ix]=(u+1.129,v,w)
        g.oval(a,gilt,1.111,-1.627,-.92,.245,.414,.131,18,11)
        with a.at(1.119,-1.605):lotus(a,-1.246,.527,14,bronze)
        a.tube(bronze,(1.119,-1.605,-1.205),(.588,-.691,.043),.067,7)
    else:g.oval(a,gilt,.411,-.351,.923,1.029,.612,.496,24,13)
    for i in range(5):
        a.line(line,[(-1.31+t*2.294,-.638-.514*sin(pi*t),.748+.305*t+.045*i+.032*sin(t*7+i*.48)) for t in repeat(0,1,14)],.024,6)
    for s in (-1,1):
        arm=hat and s==-1 or (not hat and j>0 and s<0)
        shoulder=(.887*s,-.029,2.607);elbow=(1.143*s,-.467,1.709)
        wrist=((.756 if arm else .297)*s,-.871,2.298 if arm else 1.471)
        a.tube(gilt,shoulder,elbow,.285,18,.262)
        g.oval(a,gilt,*shoulder,.286,.372,.244,18,11)
        g.oval(a,gilt,*elbow,.287,.337,.259,18,11)
        a.tube(gilt,elbow,wrist,.264,16,.123)
        for k in range(3):
            t=.43+.063*k
            a.tube(line,Vector(elbow).lerp(Vector(wrist),t),Vector(elbow).lerp(Vector(wrist),t+.031),.227-.014*k,13)
        fingers(a,*wrist,arm)
        for k in range(3):
            a.line(line,[(s*(.226+t*.851),-.341-.153*sin(pi*t),2.939-.364*t-.043*k-.154*sin(t*pi)) for t in repeat(0,1,13)],.024,7)
        for k in range(2):
            for i in range(15):
                t=i/14
                g.oval(a,line if i%4 else azure,s*(.066+.609*t),-.59+.281*t*t,2.217+.58*t*t-.159*k,.033,.038,.042,7,5)
    if hat:
        ts=list(repeat(0,1,27))
        for j in range(11):
            u=(j-5)*.064
            pts=[(1.129+u+.053*sin(7*t+.652*j),-1.453+.503*t-.303*sqrt(max(.002,1-(u/.352)**2))-.085*sin(pi*t),
                  -.761+1.637*t+.186*u*sin(t*8)) for t in ts]
            stroke(a,line if j%4==0 else deep if j%2 else gilt,pts,[.007+.027*sin(pi*t)**.53 for t in ts])
        for s in (-1,1):
            # Shoulder split, turned sleeve border and slashed bias folds.
            for k in range(4):
                verts=[(s*(.31+.748*t),-.266-.20*sin(pi*t)-.072*t,2.946-.426*t+.024*sin(t*9.)-.075*k) for t in ts]
                stroke(a,deep if k%2 else line,verts,[.012+.03*sin(pi*t)**.6 for t in ts])
            for j in range(7):
                pts=[(s*(.072+.786*t),-.51-.071*sin(pi*t)+.136*t*t,
                       1.356+.083*j+.42*t**1.43-.046*sin(t*5+j*.4)) for t in ts]
                stroke(a,gilt if j%2 else deep,pts,[.008+.032*sin(pi*t)**.61 for t in ts])
            for j in range(7):
                pth=[(s*(.758+.552*t+.02*j),-.281-.209*sin(pi*t)-.044*j,2.761-.087*j-.171*t+.057*sin(5.11*t)) for t in ts]
                stroke(a,line if j in (1,6) else deep if j%2 else gilt,pth,[.013+.042*sin(pi*t)**.721 for t in ts])
            for j in range(3):
                # Cuffs turned toward the observer.
                u=.695 if s<0 else .826
                pts=[(s*(u+.207*t),-.782-.171*sin(t*pi),2.334-.19*t-.055*j if s<0 else 1.394+.271*t-.071*j) for t in ts]
                stroke(a,line if j!=1 else deep,pts,[.007+.023*sin(pi*t)**.624 for t in ts])
            for i in range(16):
                u=i/15
                g.oval(a,line if i%3 else deep,s*(.067+.679*u),-.583+.243*u*u,2.068+.431*u*u,.027,.036,.041,9,6)
        g.oval(a,azure,0,-.601,2.028,.067,.066,.103,13,9)
        stroke(a,line,[(.107*cos(t),-.608,2.041+.143*sin(t)) for t in repeat(0,tau,23)],[.023]*24)
        for i in range(7):
            pts=[(-1.185+2.107*t,-.944-.167*sin(pi*t),.703+.059*i+.197*t+.088*sin(t*5+i*.19)) for t in ts]
            stroke(a,line if i in (0,6) else deep if i%2 else gilt,pts,[.006+.041*sin(pi*t)**.83 for t in ts])
        for j in range(5):
            g.oval(a,skin,.935+.083*j,-1.967+.028*j,-.921,.053,.136,.072,13,8)
    visage(a,hat,not small)
    with m.at(x,y,z):
        i=m.verts((u*scale,v*scale,w*scale) for u,v,w in a.v)
        mats=list(a.ms)
        for f,c,s in zip(a.f,a.mi,a.sm):m.face(mats[c],tuple(i+t for t in f),s)

def lion(m):
    """The arched neck turns slightly to present the snout beyond the saddle."""
    g.oval(m,blue,0,.091,1.936,1.164,1.834,.975,30,18)
    for s in (-1,1):
        for j in (-1,1):
            x=s*.704;y=1.285*j
            g.oval(m,blue,x,y,1.768,.414,.559,.732,18,10)
            m.tube(blue,(x,y,.776),(x,y,1.896),.233,14,.366)
            for i in range(4):
                g.oval(m,azure,x+.129*(i-1.5),y-.09,.705,.13,.414,.135)
                g.oval(m,p.frost,x+.137*(i-1.5),y-.473,.672,.057,.087,.078)
    with m.at(-.292,-1.342,2.334,.386):
        g.oval(m,azure,0,0,.118,.946,.847,.821,30,17)
        g.oval(m,blue,0,-.242,.132,.792,.754,.647,28,18)
        # The limbs and breast lie almost vertically below the open, upturned muzzle.
        g.oval(m,black,0,-.811,-.112,.539,.512,.237,24,13)
        g.oval(m,blue,0,-.831,.167,.533,.637,.236,24,13)
        g.oval(m,azure,0,-.842,-.316,.483,.507,.142,24,12)
        g.oval(m,lip,0,-1.215,-.195,.254,.162,.046,18,8)
        g.oval(m,blue,0,-.845,.373,.229,.39,.204,18,10)
        for s in (-1,1):
            g.oval(m,azure,s*.521,-.663,.129,.262,.207,.281,18,10)
            g.oval(m,blue,s*.304,-1.113,.119,.314,.297,.208,19,11)
            g.oval(m,azure,s*.723,-.154,.68,.154,.161,.226,19,12)
            g.oval(m,verm,s*.728,-.258,.698,.103,.081,.149,15,10)
            g.oval(m,black,s*.086,-1.393,.308,.164,.12,.117,18,9)
            g.oval(m,mane,s*.122,-1.486,.318,.059,.025,.043,14,9)
            g.oval(m,black,s*.125,-1.503,.321,.041,.022,.025,12,7)
            # Narrowed almond orbits and overlapping eyebrow curls.
            def eye(t,a):return s*(.218+.334*t),-.881+.211*t-.037*sin(pi*t),.391+.118*t+.075*a*sin(pi*t)
            ts=list(repeat(0,1,17))
            p._strip(m,ivory,([eye(t,-.52),eye(t,.69)] for t in ts),s>0)
            g.oval(m,ivory,s*.369,-.841,.451,.118,.039,.038,16,9)
            g.oval(m,black,s*.369,-.871,.438,.043,.024,.039,14,9)
            for col,a,r in [(black,.762,.024),(azure,-.72,.029),(mane,1.46,.074)]:
                stroke(m,col,[eye(t,a) for t in ts],[.011+r*sin(pi*t)**.516 for t in ts])
            for i in range(8):
                stroke(m,mane,[(s*(.513+.326*t),-.733+.427*t-.073*sin(pi*t),
                                 .437-.088*i+.156*t+.053*sin(6*t+i*.14)) for t in ts],
                                  [.004+.068*sin(pi*t)**.723 for t in ts])
            stroke(m,ivory,[(.36*s,-1.311,.059),(.381*s,-1.346,-.053),(.337*s,-1.309,-.178)],[.061,.039,.004],11)
            stroke(m,ivory,[(.252*s,-1.267,-.226),(.268*s,-1.289,-.169),(.236*s,-1.27,-.109)],[.043,.029,.003],9)
            for k in range(6):
                x=.133+.064*k
                for j in range(2):
                    g.oval(m,azure,s*x,-1.45+.439*x*x,.176-j*.063-.032*sin(k),.015,.018,.016,6,5)
        for z0 in (.042,-.23):
            stroke(m,lip,[(.562*sin(t),-(1.016+(.416 if z0>0 else .319)*cos(t)),
                       z0+.046*cos(t*2)-.082*sin(t)**2) for t in repeat(-1.51,1.51,24)],[.049]*25)
        for i in range(3):
            for j in range(29):
                a=(j+.32*i)*tau/29
                rr=.758+.057*i
                stroke(m,mane if (i+j)%4 else azure,[(rr*cos(a)+(.143-.103*t)*cos(9*t+a),
                        -.539+.239*i-.134*t,.11+rr*sin(a)+(.143-.103*t)*sin(9*t+a)) for t in repeat(0,1,14)],
                        [.064-.044*t for t in repeat(0,1,14)])
        for i in range(13):
            x=(i-6)*.062
            stroke(m,mane if i%3 else azure,[(x*(1-t*.403),-1.261+.212*t+.091*sin(t*6+i*.37),
                              -.351-(.58+.191*cos(6*x))*t) for t in repeat(0,1,9)],
                             [.068*(1-t)**.694+.002 for t in repeat(0,1,9)])
        m.line(verm,[(.896*cos(t),.052+.432*sin(t),-.374+.488*sin(t)) for t in repeat(0,tau,26)],.042,8)
        for s in (-1,1):g.oval(m,gilt,.526*s,-.297,-.754,.11,.123,.13)


TURN=[world(0,-30.8)[:2],world(47,-30.8)[:2],q.world(-42,-57,0.)[:2],q.world(0,-57,0.)[:2]]

def avenue():
    a,b=TURN[1:3]
    x,y=a;dx,dy=b[0]-x,b[1]-y
    angle=atan2(dy,dx)
    dist=hypot(dx,dy)
    m=Mesh()
    # Connect the two already levelled plazas with a shallow crown. Keep the two
    # different coursing angles and heights at the junctions.
    def endpoint(u,t,h):
        return (u*dist,t,G-.025+.072*u+h)
    n=round(dist/1.22)
    for i in range(n):
        u,v=(i-.23)/n if not i else i/n,(i+1.25)/n if i==n-1 else (i+1)/n
        for j in range(4):
            l=-2.15+j*1.075;r=l+1.075
            m.quad(g.paving[(i*3+j)%4],endpoint(u,l,0),endpoint(v-.000023,l,0),
                   endpoint(v-.000023,r-.004,0),endpoint(u,r-.004,0))
        m.quad(mortar,endpoint(u,-2.151,-.008),endpoint(v,-2.151,-.008),
               endpoint(v,2.151,-.008),endpoint(u,2.151,-.008))
        for s in (-1,1):
            m.quad(stones[(s+i)%5],endpoint(u,2.148*s,-.004),endpoint(v,2.148*s,-.004),
                   endpoint(v,2.357*s,-.012),endpoint(u,2.357*s,-.012))
            m.quad(g.grit,endpoint(u,2.357*s,-.012),endpoint(v,2.357*s,-.012),
                   endpoint(v,4.466*s,-.815),endpoint(u,4.466*s,-.815))
    place(m.finish(COL,'正觉  东接宫门横石路'),x,y,0,angle)
    ground=bpy.data.objects.get('三园  地形与河床')
    if ground:
        for vert in ground.data.vertices:
            a,b,h=vert.co
            if not 1376<a<1568 or not -970<b< -928:continue
            u=((a-x)*dx+(b-y)*dy)/(dist*dist)
            t=((b-y)*dx-(a-x)*dy)/dist
            k=min(1,(10.-abs(t))/4.,(1.012-u)*52.,(u+.02)*58.)
            if k>0:vert.co.z=h+min(0.,G-.068+.067*u-h)*k
        ground.data.update()

def trees():
    from foreground import bank_mesh
    from flora import groves
    c=group(COL)
    def add(kind,x,y,w,h):
        v=RNG.randrange(2)
        me=bank_mesh(kind,v) if kind!='灌' else groves._tree('shrub',v,1)
        ob=bpy.data.objects.new('正觉  庭柏' if kind=='柏' else '正觉  '+kind,me)
        c.objects.link(ob)
        ob.location=world(x,y,G-.083)
        ob.rotation_euler.z=RNG.uniform(0,tau)
        ob.scale=(w,w*RNG.uniform(.871,1.103),h)
    m=Mesh()
    for s in (-1,1):
        for x,y in [(16,-8.3),(24,-9.73),(12.9,11.2),(12.65,21.),(15.,49.7),(15.7,60.8),
                    (19.7,84.1),(15.,99.63),(14.69,115.),(15.11,121.37),(20.42,136.8),
                    (36,10.1),(36,48.1),(36,85.17),(36,126.)]:
            if x>32 and s>0:continue
            x=x*s+RNG.uniform(-.49,.59);y+=RNG.uniform(-1.207,1.21)
            add('柏' if y>0 else '槐',x,y,RNG.uniform(.765,1.042),RNG.uniform(1.08,1.415))
            for j in range(5):
                a=2.4*j;r=RNG.uniform(.97,1.59)
                add('灌',x+r*cos(a),y+r*sin(a),RNG.uniform(.331,.655),RNG.uniform(.284,.662))
        for x,y in [(23.58,7.36)]:
            m.spin(stones[4],s*x,y,[(0,.551),(.137,.47),(.341,.472),(.719,.337)],8)
            m.spin(red,s*x,y,[(.599,.129),(12.59,.083)],12)
            m.spin(gilt,s*x,y,[(12.482,.093),(12.644,.147),(12.821,.084),(13.097,.013)],12)
    put(m,'楼前旗杆与石夹座')
    # Avoid unclassified plant stands impinging on the outside boundary of the new block.
    for name in ['22  近景  宫门、鉴碧、长春园与福海','26  寿山  石山与庭树']:
        other=bpy.data.collections.get(name)
        if other:
            for ob in list(other.objects):
                x,y=local(*ob.location[:2])
                if -41<y<159 and -40<x<49:other.objects.unlink(ob)

VIEWS=[
    ('正觉寺',(-7.81,-32.06,3.07),(0,.123,4.886),29,.32),
    ('正觉殿',(-.88,43.48,3.14),(0,80.5,8.159),26,.42),
    ('文殊亭',(10.962,94.862,3.411),(.62,112.,8.57),23,.58),
    ('殊像阁',(-.137,106.564,6.395),(.021,112.58,7.118),10.1,2.36),
    ('庭柏',(46.83,-42.8,93.8),(0,57.,4.),24,.32),
    ('寺额',(-.413,-6.773,5.991),(0,-2.54,5.957),66,.24),
    ('骑狮文殊',(1.697,108.297,9.106),(-.033,112.634,9.381),14.258,2.24)
]

def cameras():
    col=group('09  三园取景')
    for label,eye,target,lens,ev in VIEWS:
        if col.objects.get('巡景  '+label):continue
        data=bpy.data.cameras.new(label)
        data.lens=lens;data.clip_start=.016;data.clip_end=7800
        ob=bpy.data.objects.new('巡景  '+label,data)
        ob.location=world(*eye)
        ob.rotation_euler=(Vector(world(*target))-Vector(ob.location)).to_track_quat('-Z','Y').to_euler()
        ob['exposure']=ev
        ob['朝向目标']=list(world(*target))
        col.objects.link(ob)

def build():
    c=group(COL)
    if c.get('中路建成'):return c
    RNG.seed(1773)
    grade();way();doorway();towers();porch();side_halls()
    great_hall();pavilion();back_hall();avenue();trees();cameras()
    for scene in bpy.data.scenes:
        if not scene.objects.get('三园  地形与河床'):continue
        for col in (c,group('09  三园取景')):
            if col.name not in scene.collection.children:scene.collection.children.link(col)
    c['中路建成']=True
    c['依据']='《圆明园研究》第60期图3-1、表3-1及图4-4，管理处文殊像复原研究报告与旧照。详见 research/正觉寺.md。'
    bpy.context.view_layer.update()
    return c

