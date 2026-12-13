# SPDX-License-Identifier: GPL-3.0-or-later
"""东岸值房。图面与工程落位分开记录，见 research/东岸.md。全部单位为米。"""
from craft import *
from contextlib import ExitStack
from random import Random
from math import tau
import studio
C1='02  东岸值房  房屋'
C2='01  东岸值房  院墙及地面'
COBBLE=1.049
DECK=1.32
r=Random(186009)
lime=material('值房  白灰罩面','DAD2BB',.84,0,2.8,.0042,.32)
ash=material('值房  刷浆青砖','63645F',.71,0,5,.003,.41)
trim=material('值房  木本色','77432B',.44,0,16,.0005,.44,(.11,1,1),.14)
sill=material('值房  深褐油饰','54352A',.39,0,15,.00042,.4,(.1,1,1),.17)
gray=material('值房  灰缝','76766F',.84,0,5,.001,.27)
paving=[material('值房  墁地砖%d'%i,h,.62,0,4,.0029,.38) for i,h in enumerate(('7F786C','7A756E','8B857C','79736A','837F76'))]
brick=[material('值房  青砖%d'%i,h,.72,0,4.2,.003,.33) for i,h in enumerate(('777672','6C6E6A','777976','706E69','72726D'))]

def masonry(m,x,y,l,d,z,h):
    # Penetrating joint brickwork is reserved for low plinths and enclosure footings.
    m.box(gray,x,y,z+h/2,l-.02,d-.024,h-.012)
    n=max(1,round(l/.375));ny=max(1,round(h/.085))
    for row in range(ny):
        points=[0]+[(i+.48*(row%2))*l/n for i in range(1,n)]+[l]
        for a,b in zip(points,points[1:]):
            m.box(r.choice(brick),x-l/2+(a+b)/2,y,z+(row+.5)*h/ny,b-a-.006,d,h/ny-.005)
def panel(m,x,y,w,b,t,void=False):
    # A pair of separate wooden faces, an actual gap in each opening and a woven lining.
    h=t-b;z=(t+b)/2
    for s in [-1,1]:
        m.box(trim,x+s*(w/2-.032),y,z,.064,.085,h)
        m.box(trim,x,y,z+s*(h/2-.036),w-.094,.084,.072)
    if not void:m.box(paper,x,y+.025,z,w-.085,.004,h-.088)
    cols=max(3,round(w/.117));rows=max(4,round(h/.198))
    for j in range(1,cols):
        u=x-w*.5+w*j/cols
        m.box(sill,u,y,z,.018,.039,h-.11)
    for k in range(1,rows):
        v=b+k*h/rows
        m.box(sill,x,y-.009,v,w-.082,.028,.0165)
        if k in (1,rows-1):
            for j in range(1,cols):
                u=x-w*.5+w*j/cols
                m.box(trim,u,y-.024,v,.053,.014,.053)
def leaf(m,w):
    m.box(sill,0,0,.52,w,.077,.986)
    for s in [-1,1]:
        m.box(trim,s*(w/2-.039),0,1.13,.078,.127,2.24)
        for y in [-.051,.051]:
            m.box(trim,0,y,.54+s*.386,w-.12,.039,.059)
            m.box(wood,s*(w/2-.142),y,.54,.014,.016,.66)
    panel(m,0,0,w-.116,.996,2.24)
    m.tube(bronze,(.179,-.041,.894),(.179,-.077,.894),.037,16)
    m.line(bronze,[(.179+.046*cos(a),-.084,.851+.052*sin(a)) for a in repeat(0,tau,16)],.008,6)
def windows(m,x,y,w,h,door):
    doorw=min(1.73,w*.525)
    m.box(sill,x,y,h-.102,w,.227,.205)
    m.box(trim,x,y,2.307,w,.138,.094)
    for side in [-1,1]:
        m.box(trim,x+side*(w/2-.055),y,h/2,.111,.19,h)
    if door:
        m.box(stones[1],x,y,.038,doorw+.02,.252,.076)
        for side in (-1,1):
            width=(w-doorw)/2
            center=x+side*(doorw/2+width/2)
            m.box(lime,center,y,.374,width,.16,.748)
            m.box(sill,center,y,.785,width,.19,.094)
            panel(m,center,y,width,.833,2.259)
            m.box(sill,x+side*doorw/2,y,1.14,.095,.202,2.28)
            with m.at(x+side*(doorw/2-.042),y+.084,.061,-side*radians(91)):
                with m.at(-side*(doorw/4-.025)):leaf(m,doorw/2-.032)
    else:
        masonry(m,x,y,w,.183,0,.678)
        m.box(sill,x,y,.717,w,.225,.094)
        for j in range(4):panel(m,x+w*((j+.5)/4-.5),y,w/4,.769,2.255)
    if h>2.6:
        for j in range(3):panel(m,x+w*((j+.5)/3-.5),y,w/3,2.354,h-.184)

def pitched(m,top,w,d,z,k,e=.51,verg=.184):
    # A grey tiled roof with discrete timber undercroft, battens, half-round cover tiles,
    # a gentle change in rise near the ridge and individual short collars at the laps.
    a=w/2+verg;b=d/2+e
    def h(t):return z+.117+k*(.411*(b-abs(t))+.216*max(0,.76*b-abs(t))+.168*max(0,.39*b-abs(t)))
    n=max(4,round(b/.345));nx=round(2*a/.215)
    for side in (-1,1):
        for j in range(n):
            v0=b*j/n;v1=b*(j+1)/n
            y0=side*v0;y1=side*v1
            p0=h(y0);p1=h(y1)
            for u,ma in ((0,r.choice(tile)),(-.075,sill)):
                X=side*a if u==0 else -side*a
                m.quad(ma,(-X,y0,p0+u),(X,y0,p0+u),(X,y1,p1+u),(-X,y1,p1+u))
            for i in range(nx+1):
                x=-a+i*2*a/nx
                top.tube(r.choice(tile),(x,y0,p0),(x,y1,p1),.054,9,.058)
                dy=(y1-y0)*.09
                top.tube(ridge,(x,y1-dy,p1+(p0-p1)*.09),(x,y1,p1),.061,10)
                if j==n-1:
                    top.tube(r.choice(tile),(x,y1,p1),(x,y1+.043*side,p1),.068,14)
                    top.tube(ash,(x,y1+.041*side,p1),(x,y1+.048*side,p1),.039,12)
        y=b*side
        m.box(trim,0,y,h(b)-.079,2*a,.107,.161)
        for i in range(-1,nx+1,2):
            x=-a+(i+1)*2*a/(nx+1)
            for j in range(3):
                u0=side*b*j/3;u1=side*b*(j+1)/3
                m.tube(trim,(x,u0,h(u0)-.126),(x,u1,h(u1)-.126),.061,9)
        for j in range(1,4):
            t=side*j*d/6
            m.tube(sill,(-w*.5-.082,t,h(t)-.264),(w*.5+.082,t,h(t)-.264),.104,14)
    m.tube(sill,(-a,0,h(0)-.274),(a,0,h(0)-.274),.119,14)
    m.box(ash,0,0,h(0)+.074,2*a+.05,.314,.165)
    m.tube(ridge,(-a-.04,0,h(0)+.193),(a+.04,0,h(0)+.193),.102,16)
    for s in (-1,1):
        m.box(ash,s*a,0,h(0)+.222,.145,.208,.342)
        for t in (-1,1):
            m.line(ash,[(s*a-.003,t*i*b/n,h(i*b/n)-.018) for i in range(n+1)],.092,10)
    return h


def round_window(m,w,y,h):
    # Wall is built as closed segments around the circular opening. Both faces are visible.
    radius=.473;zc=1.745
    for sign in (-1,1):
        m.box(lime,sign*(radius+w/2)/2,y,h/2,w/2-radius,.231,h)
    for j in range(48):
        x0=-radius*cos(j*pi/48);x1=-radius*cos((j+1)*pi/48)
        for s in (-1,1):
            a=zc+s*sqrt(max(0,radius**2-x0*x0))
            b=zc+s*sqrt(max(0,radius**2-x1*x1))
            u=0 if s<0 else h
            for t in [-1,1]:
                v=y+.1155*t
                pts=[(x0,v,a),(x1,v,b),(x1,v,u),(x0,v,u)]
                if t*s==1:pts.reverse()
                m.quad(lime,*pts)
            m.quad(ash,(x0,y-.115,a),(x0,y+.115,a),(x1,y+.115,b),(x1,y-.115,b))
    for side in (-1,1):
        for rad,thick,ma in [(radius,.052,ash),(radius+.073,.018,gray),(radius-.062,.021,sill)]:
            m.line(ma,[(rad*cos(a),y+side*.117,zc+rad*sin(a)) for a in repeat(0,tau,64)],thick,9)
    for k in range(-3,4):
        u=k*.105;t=sqrt(radius**2-u*u)
        m.box(trim,u,y,zc,.024,.077,2*t)
        m.box(trim,0,y,zc+u,2*t,.065,.024)
    m.line(trim,[(.221*cos(a),y-.037,zc+.221*sin(a)) for a in repeat(0,tau,32)],.013,7)
    masonry(m,0,y,w,.254,0,.503)

def room(name,x,y,w,d,rot,n=1,porch=0,north=False,south=False):
    wall=Mesh();beam=Mesh();tiles=Mesh();door=Mesh()
    hw=w/2;hd=d/2;h=3.03 if north else 2.79
    floor=DECK if north else 1.201
    with ExitStack() as stack:
        for m in (wall,beam,tiles,door):stack.enter_context(m.at(x,y,floor,rot))
        wall.box(ash,0,0,-.259,w+.38,d+.38,.435)
        nx=round(w/.47);ny=round(d/.47)
        for i in range(nx):
            for j in range(ny):
                wall.box(r.choice(flags),((i+.5)/nx-.5)*w,((j+.5)/ny-.5)*d,-.043,w/nx-.003,d/ny-.003,.086)
        for side in (-1,1):
            wall.box(stones[1],0,side*(hd+.117),-.07,w+.45,.242,.141)
            wall.box(stones[2],side*(hw+.115),0,-.07,.23,d,.141)
        hroof=pitched(beam,tiles,w,d,h,.89 if north else .79,.59 if north else .37)
        centers=[w*((i+.5)/n-.5) for i in range(n)]
        for j,u in enumerate(centers):
            windows(door,u,-hd+porch,w/n,h,j!=0 or not north)
            if south:
                round_window(wall,w,hd,h)
            else:
                masonry(wall,u,hd,w/n,.31,0,.611)
                wall.box(lime,u,hd,(h+.611)/2,w/n,.282,h-.61)
            if north and j>0:
                wall.box(r.choice(stones),u,-hd-.391,-.206,2.22,.415,.134)
        for i in range(n+1):
            u=-hw+i*w/n
            beam.box(sill,u,0,h-.222,.18,d+.216,.277)
            for v in ([-hd,hd,-hd+porch] if porch else [-hd,hd]):
                beam.spin(limestone,u,v,[(0,.164),(.102,.164),(.131,.136)],16)
                beam.spin(trim,u,v,[(.128,.104),(h,.096)],16)
                beam.spin(sill,u,v,[(h-.34,.108),(h-.261,.108)],16)
            # stacked transverse beams and vertical struts support the central purlin.
            for k in (1,2):
                span=d*(3-k)/3
                top=hroof(span/2)-.416
                beam.box(trim,u,0,top,.152,span+.269,.196)
                for s in [-1,1]:
                    bottom=h-.092 if k==1 else hroof(d/3)-.327
                    beam.box(trim,u,s*(span/2-.125),(bottom+top)/2,.147,.154,max(.11,top-bottom))
            beam.box(sill,u,0,(hroof(0)+hroof(d/6))/2-.35,.178,.158,hroof(0)-hroof(d/6))
        for s in (-1,1):
            with wall.at(s*hw,0,0,pi/2):
                start=-hd+porch
                for a,b in ([(start,-.82),(.82,hd)] if s==1 and north else [(start,hd)]):
                    masonry(wall,(a+b)/2,0,b-a,.291,0,.611)
                    wall.box(lime,(a+b)/2,0,(h+.611)/2,b-a,.257,h-.611)
                if north and s==1:
                    wall.box(sill,0,0,2.28,1.74,.292,.134)
                    wall.box(lime,0,0,(2.345+h)/2,1.65,.257,h-2.345)
                    for t in (-1,1):wall.box(trim,t*.817,0,1.165,.095,.276,2.33)
                for j in range(22):
                    left=(j/11-1)*hd;right=((j+1)/11-1)*hd
                    t0=hroof(left)-.046;t1=hroof(right)-.046
                    for sign in (-1,1):
                        v=sign*.137
                        pts=[(left,v,h-.036),(right,v,h-.036),(right,v,t1),(left,v,t0)]
                        if sign==1:pts.reverse()
                        wall.quad(lime,*pts)
        if north:
            # East projection has a low cross ridge, its own roof, side window and continuous floor.
            with wall.at(hw+.76,0,0,pi/2),beam.at(hw+.76,0,0,pi/2),tiles.at(hw+.76,0,0,pi/2):
                wall.box(ash,0,0,-.253,3.29,1.76,.484)
                wall.box(r.choice(flags),0,0,-.034,3.11,1.537,.068)
                windows(wall,0,-.74,3.04,2.69,False)
            with beam.at(hw+.76,0),tiles.at(hw+.76,0):
                curve=pitched(beam,tiles,1.56,3.14,2.84,.706,.301,.21)
            for s in [-1,1]:
                wall.box(lime,hw+.75,s*1.514,1.42,1.5,.206,2.84)
                beam.box(trim,hw+1.51,s*1.507,1.435,.152,.161,2.87)
            wall.box(lime,hw+1.51,0,2.789,.171,3.04,.209)
            for i in range(22):
                a=(i/11-1)*1.54;b=((i+1)/11-1)*1.54
                for v in [hw+1.404,hw+1.618]:
                    wall.quad(lime,(v,a,2.882),(v,b,2.882),(v,b,curve(b)-.047),(v,a,curve(a)-.047))
    wall.finish(C1,name+'  砖石与山墙',.0027)
    door.finish(C1,name+'  槛窗与活扇',.0018)
    beam.finish(C1,name+'  梁架檩椽')
    tiles.finish(C1,name+'  瓦垄')


def boundary():
    m=Mesh();ro=Mesh()
    def section(x,y,length,a=0):
        with m.at(x,y,0,a),ro.at(x,y,0,a):
            masonry(m,length/2,0,length,.437,.77,.655)
            m.box(gray,length/2,0,.58,length,.432,.401)
            m.box(lime,length/2,0,2.343,length,.374,1.85)
            m.box(ash,length/2,0,1.43,length,.469,.068)
            for z,t,w in [(3.252,.09,.435),(3.32,.063,.517),(3.378,.055,.614)]:
                m.box(ash,length/2,0,z,length,w,t)
            m.tube(ash,(0,0,3.538),(length,0,3.538),.078,14)
            for sign in [-1,1]:
                m.quad(ash,(0,0,3.54),(length,0,3.54),(length,sign*.313,3.407),(0,sign*.313,3.407))
                for i in range(round(length/.193)+1):
                    x=i*length/round(length/.193)
                    ro.tube(r.choice(tile),(x,0,3.54),(x,.349*sign,3.405),.052,10,.058)
    section(33,21.3,8.05,pi/2)
    section(33,29.35,12.5)
    section(45.5,27.7,1.65,pi/2)
    section(45.5,18.3,3.0,pi/2)
    section(35.6,15.5,.473)
    section(37.727,15.5,5.073)
    with m.at(36.9,15.5,COBBLE),ro.at(36.9,15.5,COBBLE):
        for side in (-1,1):
            x=.892*side
            m.box(ash,x,0,.214,.304,.52,.428)
            m.box(trim,x,0,1.316,.181,.295,2.08)
            m.box(sill,x,-.133,1.4,.108,.116,2.02)
            m.box(limestone,x,-.175,.459,.247,.386,.086)
            with m.at(.783*side,.122,.047,-side*1.555):
                for j in range(4):
                    m.box(trim,-side*(j+.5)*.185,0,1.037,.184,.092,2.07)
                for h in (.21,1.143,1.885):
                    m.box(dark,-side*.37,.057,h,.728,.042,.124)
                m.tube(bronze,(-side*.62,-.048,.998),(-side*.62,-.092,.998),.058,12)
                m.line(bronze,[(-side*.62+.074*cos(t),-.09,.921+.074*sin(t)) for t in repeat(0,tau,16)],.011,7)
        m.box(stones[1],0,0,.046,1.72,.356,.09)
        m.box(sill,0,0,2.245,2.02,.433,.235)
        m.box(trim,0,0,2.429,2.04,.45,.227)
        for j in range(4):
            x=(j-1.5)*.403
            m.tube(trim,(x,-.2,2.30),(x,-.303,2.30),.056,8)
        pitched(m,ro,2.037,.488,2.579,.866,.29,.092)
    m.finish(C2,'东岸  随墙门与灰墙',.0028);ro.finish(C2,'东岸  瓦压墙头')

def yard():
    m=Mesh()
    def pavers(x1,y1,x2,y2,nx,ny,z,choices=paving):
        w=(x2-x1)/nx;d=(y2-y1)/ny
        m.box(gray,(x2+x1)/2,(y2+y1)/2,z-.065,x2-x1,y2-y1,.104)
        for i in range(nx):
            for j in range(ny):
                m.box(r.choice(choices),x1+w*(i+.5),y1+d*(j+.5),z-.055+r.uniform(-.001,.001),w-.006,d-.005,.11)
    pavers(35.534,15.507,42.81,21.06,17,13,COBBLE)
    pavers(42.81,18.524,45.47,21.06,7,6,COBBLE)
    pavers(30.27,12.94,31.89,17.152,3,8,1.039,stones)
    pavers(31.89,12.94,36.10,14.55,8,3,1.039,stones)
    pavers(36.1,12.94,37.7,15.51,3,5,1.039,stones)
    # Terminates in the same colour and thickness as the original bridge paving.
    pavers(28.80,17.067,31.89,18.768,6,3,1.035,stones)
    m.finish(C2,'东岸  折路与院内墁砖',.004)
    # Unglazed storage jar with a raised lip and visible interior.
    clay=material('值房  黑釉缸','312923',.271,.021,19,.0006,.51,None,.23)
    water=material('值房  缸中积水','182827',.063,0,18,.0001,.05,None,.68)
    m=Mesh()
    with m.at(42.14,16.292,COBBLE):
        m.spin(ash,0,0,[(0,.369),(.069,.36)],48)
        m.spin(clay,0,0,[(.07,.228),(.118,.269),(.21,.277),(.48,.403),(.678,.431),(.833,.406),(.886,.383),(.912,.411),(.944,.404),(.951,.372),(.894,.36),(.67,.403),(.48,.366),(.215,.238),(.138,.202)],64)
        m.spin(water,0,0,[(.704,.391),(.715,.396)],64)
    m.finish(C2,'东岸  檐下水缸')
def planting():
    # Reuse true culm and sedge geometry. Pots stand outside the measured crossing strips.
    from atlas.terrain import height
    rng=Random(205)
    garden=group('07  东岸值房  庭树与墙根')
    def plant(kind,name,x,y,z,scale):
        mesh=bpy.data.meshes.get(kind)
        if not mesh:return
        ob=bpy.data.objects.new(name,mesh)
        garden.objects.link(ob);ob.location=(x,y,z)
        ob.scale=scale;ob.rotation_euler.z=rng.uniform(-pi,pi)
    umber=material('值房  盆钵','70412E',.59,0,25,.001,.41)
    compost=material('值房  盆土','28221B',.96,0,56,.0025,.6)
    m=Mesh()
    for i,(x,y,scale) in enumerate(((38.97,20.61,.426),(44.94,18.94,.381),(38.68,16.10,.496))):
        with m.at(x,y,COBBLE):
            m.spin(ash,0,0,[(0,.25),(.075,.246),(.083,.182)],36)
            m.spin(umber,0,0,[(.08,.18),(.126,.164),(.143,.178),(.375,.26),(.386,.284),(.426,.28),(.433,.253),(.39,.242),(.16,.154)],52)
            m.spin(compost,0,0,[(.353,.216),(.386,.236)],52)
        plant('Phyllostachys.'+str(i),'庭中  盆竹',x,y,COBBLE+.354,(scale*.77,scale*.77,scale))
    m.finish(C2,'东岸  盆座与粗陶',.0018)
    for i in range(470):
        x=rng.uniform(31.7,48.44);y=rng.uniform(8.95,15.11)
        if (x<36.22 and y>12.64 and y<14.72) or (35.88<x<37.88 and y>12.58):continue
        z=height(x,y)
        if z<.04:continue
        if z>.59 and y<14.51 and rng.random()<.71:continue
        k=rng.uniform(.155,.426) if z>.53 else rng.uniform(.52,1.07)
        plant('Sedge.'+str(rng.randrange(13)),'东岸  路边草',x,y,z-.025,(k,k,k*rng.uniform(.48,1.16)))
    for i in range(6):
        x=32.31+rng.uniform(-.28,.12);y=rng.uniform(19.5,21.1)
        sc=rng.uniform(.45,.79)
        plant('Phyllostachys.'+str(i%3),'东岸  西墙竹',x,y,height(x,y)-.08,(sc*.72,sc*.72,sc))
def prepare_land():
    old=bpy.data.objects.get('桥头  铺地')
    if old:
        import bmesh
        bm=bmesh.new();bm.from_mesh(old.data)
        drop=[v for v in bm.verts if v.co.x>27 and v.co.y>10]
        bmesh.ops.delete(bm,geom=drop,context='VERTS')
        bm.to_mesh(old.data);bm.free();old.data.update()
    for obj in list(bpy.context.scene.objects):
        if obj.parent or obj.type!='MESH':continue
        x,y,z=obj.location
        if not(29.15<x<48.3 and 11.9<y<30.2):continue
        if obj.name.startswith('早园竹'):
            obj.location=(33.82+r.uniform(-.46,.49),r.uniform(23.21,27.06),.872)
            obj.scale*=.81
        elif obj.name.startswith('汀岸  '):
            obj.hide_render=True;obj.hide_viewport=True
        elif obj.name.startswith('垂柳'):
            obj.location=(31.15,24.12,.88)
            obj.scale*=.798
def build():
    if bpy.data.objects.get('东岸  随墙门与灰墙'):return
    prepare_land()
    room('北值房三间',40.55,24.5,9.9,6.4,0,3,.88,True)
    room('西值房二间',34.3,18.4,5.8,2.6,pi/2,2)
    room('南值房',44.15,16.9,2.7,2.8,pi,1,south=True)
    boundary();yard();planting()
    import watchroom
    watchroom.build()
    for title,eye,point,lens,ev in [
        ('39 东岸',(40.33,7.36,2.64),(40.14,16.93,3.17),23,.41),
        ('40 院中',(37.53,16.64,2.624),(40.51,23.13,3.16),19,.55),
        ('41 过门',(36.95,13.25,2.61),(37.07,19.27,2.66),27,.63),
        ('42 值房',(44.62,22.52,2.87),(43.20,24.68,2.15),29,1.39),
        ('43 出院',(39.46,20.99,2.87),(39.2,15.33,2.77),19,.92),
        ('44 窗外',(43.47,13.09,2.75),(44.15,15.53,2.97),32,.39),
        ('45 北抱厦',(51.46,19.17,3.38),(43.26,23.93,3.38),24,.7),
        ('46 入院',(32.33,12.15,2.67),(36.89,15.66,2.9),27,.38),
        ('47 隔岸',(27.33,6.11,8.91),(39.32,19.41,2.68),33,.49),
        ('48 午茶',(43.61,23.70,2.50),(43.09,24.15,2.154),63,.74)
    ]:
        v=studio.camera(title,eye,point,lens);v['exposure']=ev
        if title.startswith('48'):
            v.data.dof.use_dof=True;v.data.dof.aperture_fstop=9.5
            v.data.dof.focus_distance=(Vector(point)-Vector(eye)).length
            v.data.dof.aperture_blades=9
    for other in bpy.data.scenes:
        if other.name in ('水殿  剪辑','万方安和  上灯'):
            for col in bpy.context.scene.collection.children:
                if '东岸' in col.name and not other.collection.children.get(col.name):
                    other.collection.children.link(col)

