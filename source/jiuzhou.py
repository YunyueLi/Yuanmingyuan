# SPDX-License-Identifier: GPL-3.0-or-later
"""九洲清晏中路。米制，咸丰晚期；图据、异读和坐标范围见 research/九洲清晏.md。"""
from craft import *
from math import tau
from glob import glob
from random import Random
import os
import zhengda as zd

COL='16  九洲清晏'
X=276.
Y1,Y2,Y3=-331.44,-286.,-255.888
G=1.50
H=.704
FLOOR=G+H
R=Random(185905)
# 均为世界坐标，z 为脚底面。水路标记 z=0。
WEST=[(279,-430),(250,-428),(223,-427),(207,-418),(206,-361),(206,-339.52),(228,-341),(245,-346),(276,-346)]
FERRY=[(252,-428,G),(252,-423,G),(252,-419.9,.38),(252,-417,0),(276,-358,0),(276,-355.1,.38),(276,-352,G),(276,-346,G)]
BAYS=(-9.76,-5.92,-2.08,2.08,5.92,9.76)
WALK=[(x,y,G) for x,y in WEST[:5]]+[(206,-354.88,3.03),(206,-347.12,3.03),(206,-341,G)]+[(x,y,G) for x,y in WEST[5:]]
for yy,d in ((Y1,6.368),(Y2,7.104),(Y3,6.784)):
    WALK.extend([(X,yy-d-1.58,G),(X,yy-d+.12,FLOOR)])
    if yy==Y1:WALK.extend([(X,yy-1.85,FLOOR),(X-4,yy-.58,FLOOR),(X-4,yy+4.95,FLOOR),(X,yy+4.95,FLOOR)])
    if yy!=Y3:WALK.extend([(X,yy+d-.16,FLOOR),(X,yy+d+1.58,G)])
WALK.extend([(X,Y3-4.96,FLOOR),(X,Y3+.14,FLOOR),(X,Y3-4.96,FLOOR),(X,Y3-6.45,FLOOR),(X,Y3-8.94,G),
    (X-11.96,Y3-8.94,G),(X-11.96,Y3+8.05,G),(X-7.92,Y3+14.81,G),(X,-240,G),(X,-233,G)])
carmin=zd.cinnabar
jade=material('九洲  绿色斑竹','407258',.38,0,18,.00026,.61,timber,.22)
tan=material('九洲  箭竹黄','A18049',.43,0,15,.00031,.43,timber,.14)
sky=material('九洲  彩画石青','226471',.37,0,23,.00029,.46)
lazuli=material('九洲  靛青','123357',.39,0,17,.00025,.38)
lime=material('九洲  白垩灰墙','C4B699',.84,0,3.6,.0034,.32)
brick=material('九洲  清水磨砖','747577',.73,0,6,.00193,.24)
warm=material('九洲  黄花梨','77401F',.35,0,13,.0002,.47,(.09,1.,1.),.28)
velvet=material('九洲  缂丝铺陈','8B2721',.75,0,67,.0008,.24)
brocade=material('九洲  缎面杏黄','D9AC4D',.51,0,73,.00057,.27)
carpet=material('九洲  湖蓝毡毯','245062',.95,0,63,.00068,.34)
ribbon=material('九洲  绫边','709484',.66,0,46,.00049,.28)
pearl=material('九洲  乳白瓷','DFDCD0',.16,0,20,.000082,.145,None,.37)
cobalt=material('九洲  霁蓝','213F70',.2,.07,18,.00009,.42,None,.41)
ground=material('内庭  石子地','A19982',.78,0,1.4,.008,.3)
rail=material('南大桥  榉木栏','6E3023',.53,0,12,.002,.53,timber,.11)
oldwood=[material('南大桥  桥板 %d'%i,c,.6,0,14,.0017,.45,(.08,1.,1.)) for i,c in enumerate(('845F44','957158','86684C','88664A'))]
def obj(m,n,x=0,y=0,z=FLOOR,a=0,b=0):
    return place(m.finish(COL,n,b),X+x,y,z,a)
def copy(o,x,y,z=FLOOR,a=0):
    return place(o,X+x,y,z,a,True)
def sqdist(x,y,a,b):
    u,v=b[0]-a[0],b[1]-a[1]
    t=min(1,max(0,((x-a[0])*u+(y-a[1])*v)/(u*u+v*v)))
    return (x-a[0]-u*t)**2+(y-a[1]-v*t)**2

def grade():
    relief=bpy.context.scene.objects.get('三园  地形与河床')
    if not relief:return
    for v in relief.data.vertices:
        x,y,z=v.co
        if not 193<=x<=309 or not -436<=y<=-221:continue
        def blend(t,target):
            nonlocal z
            t=min(1,max(0,t))
            z+=(target-z)*t*t*(3-2*t)
        if y>=-359:
            blend(min((28-abs(x-X))/8,(y+358)/8,(-226-y)/8),G-.045)
        if y<=-333 and x<285:
            d=sqrt(min(sqdist(x,y,a,b) for a,b in zip(WEST,WEST[1:])))
            blend((10.-d)/3.,G-.049)
            # 南大桥桥床。二米格网只管水下切口，外露桥台另建。
            blend(min((12-abs(x-206))/6,(10-abs(y+350.99))/2.),-.96)
        for U,V,k in [(252,-423,1),(X,-352,-1),(X,-233,1)]:
            d=k*(y-V)
            if -14<=d<=5:
                blend(min((9-abs(x-U))/3,(14+d)/5,(5-d)/2),G-.055 if d<=-.9 else -.79)
        # 寿山余脉北侧；避开西北山口，保持殿后广场步行净空。
        if 257<x<309 and -426<y<-419:
            t=max(0,1-((x-281)/25)**2-((y+423)/3.11)**2)
            z+=t**1.2*(2.5+.51*sin(x*.42)+.26*cos(2*y))
        v.co.z=z
    relief.data.update()

def paths():
    p=Mesh();rnd=Random(456)
    def paved(x0,y0,x1,y1,width,level=G):
        # 连续垫层托住砖缝，砖沿相互咬合。
        u=x1-x0;v=y1-y0;L=hypot(u,v);n=round(L/.64);k=round(width/.64)
        with p.at((x0+x1)/2-X,(y0+y1)/2,level,atan2(v,u)):
            p.box(mortar,0,0,-.844,L+.036,width,1.667)
            for i in range(n):
                for j in range(k):
                    x=(i+.5-n/2)*L/n;y=(j+.5-k/2)*width/k
                    a=L/n*.5-.002;b=width/k*.5-.002
                    p.quad(rnd.choice(stones if j in (0,k-1) else flags),(x-a,y-b,0),(x+a,y-b,0),(x+a,y+b,0),(x-a,y+b,0))
    for i,(a,b) in enumerate(zip(WEST,WEST[1:])):
        if i==4:continue
        paved(*a,*b,2.84,G-.003*i)
        if i in (0,1,2,4,5,6):p.box(stones[1],b[0]-X,b[1],G-.155-.003*i,2.91,2.91,.28)
    p.box(stones[0],206-X,-340.25,.368,4.49,2.188,2.213)
    paved(252,-428,252,-423,3.82)
    for a,b,w in [(-352,Y1-6.36,5.2),(Y1+6.35,Y2-7.,3.92),(Y2+7.,Y3-6.65,3.92),(Y3+12.61,-233,3.2)]:
        paved(X,a,X,b,w)
    for y,a in ((Y1+8.46,13.5),(Y2-9.48,15.2),(Y2+9.35,15.2),(Y3-8.84,13.63)):
        paved(X-a,y,X+a,y,2.75,1.49)
    for s in (-1,1):
        paved(X+s*11.96,Y3-8.55,X+s*11.96,Y3+8.05,1.95,1.495)
        paved(X+s*11.96,Y3+8.05,X+s*7.92,Y3+14.81,1.95,1.492)
        paved(X+s*7.92,Y3+14.81,X,-240,1.95,1.49)
    # 奉三无私殿前卵石镶边，石屑底上错缝嵌石，中心留出行路。
    for s in (-1,1):
        p.box(ground,2.27*s,-309.,1.455,.66,23.,.078)
        for j in range(190):
            for k in range(5):
                x=s*(2.023+.121*k+rnd.uniform(-.013,.013));y=-320.45+.12*j+.054*(k%2)
                i=p.verts([(x+.056*cos(t),y+.06*sin(t),1.494) for t in repeat(0,tau*5/6,5)]+[(x,y,1.513)])
                mat=limestone if (j+k)%5==0 or (j-k)%5==0 else rnd.choice((flags[2],stones[4],wet))
                for l in range(6):p.face(mat,(i+l,i+(l+1)%6,i+6),True)
    obj(p,'西岸  山口甬道与内廷石子甬路',z=0)
    for x,y,a,name in [(252,-423,0,'寿山口'),(X,-352,pi,'前湖'),(X,-233,0,'后湖')]:
        m=Mesh()
        m.box(stones[2],0,-1.25,.25,9.,2.53,2.476)
        for i in range(8):
            z=G-.16*i
            m.box(limestone,0,.202+.402*i,z-.873,5.26,.407,1.746)
            for s in (-1,1):
                m.box(stones[i%4],s*2.924,.202+.402*i,z-.812,.67,.406,1.832)
        for s in (-1,1):
            for i in range(4):
                m.box(stones[i],s*4.,.291,i*.54-.58,1.60,.642,.534)
            m.spin(limestone,s*3.87,-.29,[(1.49,.237),(1.58,.237),(1.64,.153),(1.86,.149),(1.92,.172),(1.99,.115)],10)
        obj(m,name+'  入水踏步与系舟石',x-X,y,0,a,.008)

def bridge():
    m=Mesh()
    # 两座石台承托平梁；桥中保持整孔过船。
    for s in (-1,1):
        with m.at(a=pi if s<0 else 0):
            for i in range(11):
                z=-1.305+i*.388
                a=3.49-.05*max(0,3-i)
                b=min(10.1,3.59+(2.99-z)*4.02)
                for j in range(4):
                    m.box(R.choice(stones),1.14*(j-1.5),(b+a)*.5,z-.191,1.138,b-a,.382)
            m.box(limestone,0,3.866,2.425,4.73,.948,.25)
            for j in range(18):
                z=3.03-(j+1)*.085
                m.box(stones[j%4],0,3.88+(j+.5)*.34,z-.507,4.55,.346,1.014)
            m.box(stones[3],0,9.995,1.292,4.56,.56,.399)
    for j in range(9):
        m.box(dark,(j-4)*.49,0,2.725,.36,7.78,.36)
    for j in range(28):
        m.box(R.choice(oldwood),0,(j-13.5)*.277,2.966,4.40,.274,.128)
    def h(y):return 3.03-max(0,abs(y)-3.88)/4.
    for x in (-2.077,2.077):
        nodes=[-10,-8.47,-6.94,-5.41,-3.88,-1.94,0,1.94,3.88,5.41,6.94,8.47,10]
        for y in nodes:
            z=h(y)
            m.box(rail,x,y,z+.41,.167,.17,1.13)
            m.spin(ochre,x,y,[(z+.898,.125),(z+.949,.127),(z+.99,.074),(z+1.054,.114),(z+1.144,.051),(z+1.18,.019)],8)
        for a,b in zip(nodes,nodes[1:]):
            for dz in (.124,.585,.783):m.tube(rail,(x,a,h(a)+dz),(x,b,h(b)+dz),.059,8)
            for i in range(7):
                y=a+(b-a)*(i+1)/8;z=h(y)
                m.box(red2,x,y,z+.359,.066,.047,.459)
                if i%2:m.box(ochre,x,y,z+.36,.085,.124,.123)
    obj(m,'南大桥  花岗岩台身、木梁与望柱',206-X,-351,0,b=.005)

def court(y,d,w,name):
    m=Mesh();p=Mesh()
    m.box(mortar,0,0,-.41,w*2-.16,d*2-.16,.765)
    m.box(stones[1],0,0,-.157,4.59,d*2+.046,.293)
    for s in (-1,1):
        for a,b,t in [(d,w,0),(w,d,pi/2)]:
            with m.at(a=t+(pi if s<0 else 0)):
                n=round(2*b/1.23)
                for j in range(n):
                    x=((2*j+1)/n-1)*b
                    for z,h,e,mat in [(-.649,.175,.3,stones[0]),(-.39,.367,.19,stones[2]),(-.14,.169,.271,limestone),(-.042,.085,.31,limestone)]:
                        m.box(mat,x,-a+.115,z,2*b/n-.004,e,h)
        if y==Y3 and s>0:continue
        for j in range(4):
            z=-.176*j
            m.box(limestone,0,(d+.18+.36*j)*s,z-.405,4.54,.363,.806)
            for u in (-1,1):
                m.box(stones[2],u*2.41,(d+.18+.36*j)*s,z-.374,.32,.368,.83)
    m.box(flags[2],0,0,-.039,2*w-.315,2*d-.315,.067)
    n,k=round(w/.32),round(d/.32);a=(w-.266)/n;b=(d-.266)/k
    for i in range(n):
        for j in range(k):
            x=(2*i+1-n)*a;v=(2*j+1-k)*b
            p.quad(R.choice(flags if abs(v)<d-2.44 else stones),(x-a+.002,v-b+.002,0),(x+a-.002,v-b+.002,0),
                   (x+a-.002,v+b-.002,0),(x-a+.002,v+b-.002,0))
    obj(m,name+'  台明与四级踏跺',y=y,b=.005)
    obj(p,name+'  分色细墁',y=y)

def miter(name,y,A,B,J,z):
    for mesh,n in zip(zd.roof(A,B,J,z,True),('歇山望板与瓦垄','檩条飞椽','排山博风与垂脊')):
        o=obj(mesh,name+'  '+n,y=y)
        if name=='九洲清晏':
            # 后金柱线 ±3.84m，北坡于中三间切去廊步，同抱厦共用金檩。
            # 北坡反转后，南坡本地 y<−3.84 的中间三间应裁切。
            import bmesh
            bm=bmesh.new();bm.from_mesh(o.data)
            for co,no in [((0,-3.84,0),(0,1,0)),((6.15,0,0),(1,0,0)),((-6.15,0,0),(1,0,0))]:
                bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-5,plane_co=co,plane_no=no)
            cut=[f for f in bm.faces if f.calc_center_median().y< -3.84001 and abs(f.calc_center_median().x)<6.15]
            bmesh.ops.delete(bm,geom=cut,context='FACES')
            me=bpy.data.meshes.new(name+'  北坡'+n)
            for mat in o.data.materials:me.materials.append(mat)
            bm.to_mesh(me);bm.free()
            north=bpy.data.objects.new(me.name,me);group(COL).objects.link(north)
            place(north,X,y,FLOOR,pi)
        else:copy(o,0,y,a=pi)

def gabled(name,y,A,start,crest,end,eave,peak,back=False):
    # 卷棚以两坡分别举折，抱厦正坡起于后金檩，后坡含廊、出檐。
    m=Mesh();q=Mesh()
    def Ht(d):
        t=abs(d-crest)/(end-crest)
        return peak-(peak-eave)*((t+.44*t*(1-t)) if t>.07 else (1+.44*.93)*(.035+t*t/.14))
    steps=sorted(set([start,end,crest]+[crest+(end-crest)*i/14 for i in range(-14,15) if start+.001<crest+(end-crest)*i/14<end-.001]))
    for j,(a,b) in enumerate(zip(steps,steps[1:])):
        for mat,r in [(tile[3],0),(dark,-.125)]:
            v=[(-A,a,Ht(a)+r),(A,a,Ht(a)+r),(A,b,Ht(b)+r),(-A,b,Ht(b)+r)]
            m.quad(mat,*(v if r==0 else v[::-1]))
        if j%3==1:q.tube(wood,(-A,a,Ht(a)-.314),(A,a,Ht(a)-.314),.134,9)
        for u in (-1,1):
            x=u*(A-.106)
            q.quad(brick,(x,a,Ht(a)),(x,b,Ht(b)),(x,b,eave-.471),(x,a,eave-.471))
    for j,x in enumerate(repeat(-A+.087,A-.087,round(2*A/.249))):
        mat=R.choice(tile)
        for k,a in enumerate(steps):
            i=m.verts((x+.079*cos(t),a,Ht(a)+.082*sin(t)+.006) for t in repeat(0,pi,4))
            if k:
                for f in range(i,i+4):m.face(mat,(f-5,f,f+1,f-4),True)
        for d,s in ([(end,1)] if back else [(start,-1),(end,1)]):
            q.tube(ridge,(x,d,Ht(d)),(x,d+.077*s,Ht(d)),.085,10)
            q.tube(jade,(x,d+.09*s,Ht(d)-.181),(x,d-s*1.42,Ht(d-s*1.42)-.19),.061,7)
            q.tube(ochre,(x,d+.099*s,Ht(d)-.181),(x,d+.12*s,Ht(d)-.181),.044,7)
    for s in (-1,1):
        x=(A-.071)*s
        for mat,z,r in [(ridge,.064,.119),(brick,.159,.064),(teal,-.137,.09),(ochre,-.235,.026)]:
            q.line(mat,[(x,d,Ht(d)+z) for d in steps],r,8)
        for a in (start,end):
            if back and a==start:continue
            q.tube(red2,(-A,a,Ht(a)-.1),(A,a,Ht(a)-.1),.112,8)
            if not back:
                z=Ht(a)
                q.box(brick,x,a-(.47 if a>0 else -.47),2.09,.411,1.24,4.18)
                for i in range(4):q.box(ridge,x,a,z-.48+i*.116,.49+.043*i,.45+.069*i,.119)
    obj(m,name+'  灰瓦弧脊',y=y)
    obj(q,name+'  山花与垂脊',y=y)

def tablet(name,y,z,width):
    m=Mesh()
    m.box(dark,0,0,0,width,.154,.924)
    m.box(lazuli,0,-.085,0,width-.143,.036,.781)
    for s in (-1,1):
        for i in (0,1):
            m.box(zd.au,0,-.119,s*(.389-.038*i),width-.098-.081*i,.037,.029-.011*i)
            m.box(zd.au,s*(width/2-.053-.043*i),-.119,0,.036-.018*i,.037,.788-.067*i)
        for t in (-1,1):zd.bead(m,s*(width/2-.199),-.113,t*.251,.079)
        m.box(red2,s*.937,0,.506,.067,.074,.38)
    obj(m,name+'  金边蓝地匾',0,y,FLOOR+z,b=.003)
    fonts=[os.getenv('YMY_FONT','')]+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')
    font=next(f for f in fonts if os.path.isfile(f))
    cu=bpy.data.curves.new('匾字','FONT');cu.font=bpy.data.fonts.load(font,check_existing=True)
    cu.body=name[::-1];cu.size=.571;cu.align_x='CENTER';cu.align_y='CENTER'
    cu.extrude=.012;cu.resolution_u=4;cu.space_character=1.09
    ob=bpy.data.objects.new('题字坯',cu);group(COL).objects.link(ob)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name=name+'  楷书';me.materials.append(zd.au)
    o=bpy.data.objects.new(me.name,me);group(COL).objects.link(o)
    o.location=(X,y-.113,FLOOR+z);o.rotation_euler.x=pi/2
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cu)

def column(m,x,y,z,col,r=.192):
    m.box(limestone,x,y,.085,r*4,r*4,.17)
    m.spin(stones[3],x,y,[(.17,r*1.69),(.227,r*1.51),(.262,r*1.27),(.287,r*1.28)],12)
    m.tube(col,(x,y,.28),(x,y,z),r,14,r*.933)
    for h in (.295,z-.437):m.tube(tan,(x,y,h),(x,y,h+.021),r*1.015,12)

def lintel(m,w,z,greenery=False):
    # 正心、藻头和箍头。两侧共用彩画底枋。
    m.box(ink,0,0,z,w,.30,.354)
    base=jade if greenery else lazuli
    for h,mat in ((.186,ochre),(.232,sky),(-.177,green),(-.212,tan)):
        m.box(mat,0,0,z+h,w,.329,.038)
    for u in (-1,1):
        m.box(base,0,u*.156,z,w-.291,.024,.299)
        for s in (-1,1):
            for k in range(2):
                m.box(tan,s*(w/2-.279-.046*k),u*.177,z,.019,.021,.319)
            m.box(tan,0,u*.177,z+s*.126,w-.64,.017,.012)
            c=s*w*.244
            m.box(sky,c,u*.178,z,w*.19,.022,.176)
            zd.lozenge(m,tan,c,u*.201,z,w*.074,.091)
            zd.lozenge(m,green,c,u*.205,z,w*.058,.062)
        zd.bead(m,0,u*.188,z,.105,zd.au)

def window(greenery,wide=False):
    m=Mesh();colour=jade if greenery else red2
    m.box(brick,0,0,.35,3.77,.241,.703)
    m.box(limestone,0,0,.708,3.77,.284,.094)
    # 下窗三分，东次间另留整块六尺四寸见方玻璃。
    for z in (.79,2.061,2.76,3.303):
        if not wide or z!=2.061:m.box(colour,0,0,z,3.69,.127,.073)
    for x in (-1.685,-.561,.561,1.685):
        if wide and abs(x)<1:m.box(colour,x,0,3.04,.066,.12,.514)
        else:m.box(colour,x,0,2.038,.077,.143,2.57)
    for j in range(3):
        x=(j-1)*1.123
        for a,b,rows in [(.83,2.038,5),(2.096,2.725,3),(2.796,3.274,2)]:
            if wide and a<2.7:continue
            mat=paper if not greenery or a>2.07 else glaze
            m.box(mat,x,.024,(a+b)/2,1.084,.011,b-a)
            for i in range(1,6):m.box(colour,x+(i-3)*.179,0,(a+b)/2,.021,.039,b-a)
            for i in range(1,rows):m.box(colour,x,0,a+(b-a)*i/rows,1.06,.04,.019)
            for s in (-1,1):
                m.box(tan,x+.451*s,-.027,(a+b)/2,.016,.022,b-a-.123)
                m.box(tan,x,-.027,(a+b)/2+((b-a)/2-.066)*s,.916,.022,.017)
    if wide:
        m.box(glaze,0,.027,1.787,2.048,.016,2.048)
        for s in (-1,1):
            m.box(jade,s*1.07,0,1.78,.096,.131,2.07)
            m.box(paper,s*1.371,.037,1.78,.587,.011,1.94)
            for j in range(11):m.box(jade,s*1.371,0,.852+j*.184,.587,.06,.022)
    return m

def structure():
    windows={};leaves={}
    def opening(m,x,y,w,isgreen=False):
        color=jade if isgreen else red2
        m.box(color,x,y,.036,w,.194,.072)
        for s in (-1,1):
            m.box(color,x+s*(w/2-.294),y,1.679,.11,.138,3.291)
            # 双折开启，隔扇保留侧面厚度，背面留有铜环。
            for i in range(2):
                k=(round(w,3),isgreen)
                if k not in leaves:
                    mesh=zd.shutter((w-.68)/4,3.091,True)
                    if isgreen:
                        mesh.ms={jade if m==carmin else green if m==red2 else m:i for m,i in mesh.ms.items()}
                    leaves[k]=obj(mesh,'斑竹槅扇' if isgreen else '朱漆槅扇',x+s*(w/2-.42-.147*i),y+.436,FLOOR+.075,s*pi/2)
                else:copy(leaves[k],x+s*(w/2-.42-.147*i),y+.436,FLOOR+.075,s*pi/2)
    def pane(x,y,g=False,d=False):
        if (g,d) not in windows:windows[g,d]=obj(window(g,d),'支摘窗  '+('绿油斑竹' if g else '朱红纱屉'),x,y)
        else:copy(windows[g,d],x,y)
    for k,(name,y,d,h) in enumerate((('圆明园',Y1,3.52,3.84),('奉三无私',Y2,4.16,4.16),('九洲清晏',Y3,3.84,3.84))):
        m=Mesh();t=Mesh();c=Mesh()
        ban=(BAYS if k!=1 else (-13.60,)+BAYS+(13.60,))
        ext=ban
        w=ban[-1];D=d+1.92
        for s in (-1,1):
            backside=s>0
            g=k==2 and backside
            for x in ext:
                if not g or abs(x)>6:column(m,x,y+s*D,h,green if g else carmin)
                if abs(x)<=w:
                    column(m,x,y+s*d,h+.96,jade if g else carmin,.208)
            if k==1:
                for v in (-1.387,1.387):column(m,s*13.60,y+v,h,carmin)
            for i,(a,b) in enumerate(zip(ext,ext[1:])):
                x=(a+b)/2
                if not g or abs(x)>6:
                    with m.at(x,y+s*D):lintel(m,b-a,h-.192,g)
                if abs(x)>w:continue
                dy=D if backside and abs(x)>w-3. and k!=1 else d
                if g and abs(x)<6:dy=9.60
                v=y+s*dy
                if not g:
                    m.box(lime,x,v,3.94,b-a,.164,1.228)
                else:
                    m.box(jade,x,v,3.883,b-a,.154,1.103)
                with m.at(x,v):lintel(m,b-a,3.485,g)
                door=not g and (abs(x)<1 or (k!=2 and abs(x)<5))
                if door:opening(t,x,v,b-a,k==2)
                else:pane(x,v,k==2,k==2 and x==4. and not backside)
            # 山柱与封护。咸丰时中路三殿两山均有实体墙。
            thick=.408
            depth=D if k==0 else d
            top=h+.47 if k==0 else h+.74
            t.box(brick,s*w,y,top*.5,thick,depth*2,top)
            t.box(lime,s*(w-.203),y,top*.55,.034,d*2,top*.88)
            if k==2:
                for u in (-1,1):column(m,s*w,y+u*1.28,h+.96,jade,.20)
            if k!=1:
                t.box(brick,s*w,y+d+.96,2.07,.42,1.92,4.14)
                t.box(warm,s*5.92,y+d+.96,2.078,.119,1.92,4.156)
        for x in ban:
            m.box(ink,x,y,h+.361,.311,2*D,.357)
            m.box(wood,x,y,h+1.146,.321,2*d,.353)
            m.box(tan,x,y,h+.16,.336,2*D,.043)
            for v in (-1,1):
                m.tube(wood,(x,y+v*d,h+.94),(x,y+v*1.036,h+2.16),.121,8)
                m.box(wood,x,y+v*1.09,h+1.55,.21,.29,.577)
        # 天花井口、贴梁金线。上部为有厚度的梁栿和檩条。
        c.box(sky if k!=2 else jade,0,y,h+.53,2*w,2*d,.083)
        for x in repeat(-w,w,round(w*1.21)):
            c.box(dark,x,y,h+.404,.108,2*d,.169)
            c.box(tan,x,y,h+.314,.038,2*d,.016)
        for v in repeat(-d,d,round(d*1.43)):
            c.box(ink,0,y+v,h+.42,2*w,.087,.14)
            c.box(ochre,0,y+v,h+.339,2*w,.026,.024)
        if k==0:
            for side in (-1,1):
                for sign in (-1,1):t.box(red2,side*5.92,y+2.227*sign,2.117,.143,2.53,4.239)
            gabled(name,y,9.87,-6.72,0,6.72,3.96,7.69)
        elif k==1:
            miter(name,y,15.01,7.48,13.49,4.31)
            for s in (-1,1):
                for a,b in zip((-6.08,-4.16,0,4.16),(-4.16,0,4.16,6.08)):
                    with m.at(s*13.60,y+(a+b)/2,0,pi/2):lintel(m,b-a,h-.192)
        else:
            miter(name,y,11.07,7.04,9.981,3.884)
            gabled('后抱厦',y,6.15,3.84,6.72,12.8,3.884,7.577,True)
            for x in BAYS[1:-1]:
                column(m,x,y+11.52,h,green)
                column(m,x,y+9.60,h+.96,jade,.208)
                m.box(ink,x,y+7.68,h+.51,.264,7.68,.297)
            for a,b in zip(BAYS[1:4],BAYS[2:5]):
                with m.at((a+b)/2,y+11.52):lintel(m,b-a,h-.192,True)
            for s in (-1,1):
                t.box(jade,s*5.92,y+7.68,3.941,.19,3.84,1.23)
                seed=windows[True,False]
                copy(seed,5.92*s,y+7.68,a=pi/2*s)
            c.box(jade,0,y+6.72,h+.523,11.84,5.76,.112)
            for x in repeat(-5.92,5.92,8):c.box(tan,x,y+6.72,h+.391,.077,5.76,.128)
            for v in repeat(3.84,9.60,5):c.box(ink,0,y+v,h+.422,11.84,.086,.12)
        obj(m,name+'  柱网、彩枋与梁架')
        obj(c,name+'  天花')
        obj(t,name+'  山墙与槛框')
        tablet(name,y-D-.335,h-.679,2.62 if k==0 else 3.037)

def rooms():
    m=Mesh()
    m.box(stones[3],0,Y3+9.646,-.415,13.336,5.785,.802)
    for j in range(9):
        for i in range(21):
            m.box(R.choice(flags),(i-10)*.635,Y3+7.104+j*.64,-.053,.633,.638,.106)
    for i in range(4):
        m.box(limestone,0,Y3+12.71+.36*i,-.41-i*.176,4.43,.363,.820)
    obj(m,'后抱厦  台明云步')
    fabrics()
    walls()
    shrubs()



def build():
    R.seed(185905)
    grade();paths();bridge()
    court(Y1,6.368,10.688,'圆明园')
    court(Y2,7.104,14.624,'奉三无私')
    court(Y3,6.784,10.784,'九洲清晏')
    structure();rooms();lamps()
    return group(COL)

def frame(m,x,y,z,w,h,mat=gold,gap=.036):
    for s in (-1,1):
        m.box(mat,x+s*w/2,y,z,gap,.021,h)
        m.box(mat,x,y,z+s*h/2,w,.021,gap)

def carved(m,x,y,z,r):
    for k in range(10):
        t=k*tau/10
        def P(a,l):return (x+r*l*sin(a),y,z+r*l*cos(a))
        m.quad(zd.au,P(t,.89),P(t+.29,.57),P(t,.13),P(t-.29,.57))
        m.quad(warm,P(t,.71),P(t+.17,.57),P(t,.18),P(t-.17,.57))
        m.tube(tan,P(t,1.),P(t+tau/10,1.),.017,6)
    zd.disk(m,porcelain,x,y,z,r*.126,9)

def carpeted(m,x,y,w,d,c):
    m.box(c,x,y,.012,w,d,.021)
    for i,col in enumerate((tan,brocade,ribbon,tan)):
        off=.067+.058*i;t=.02 if i!=2 else .079
        for s in (-1,1):
            m.box(col,x+s*(w/2-off),y,.024+i*.001,t,d-2*off,.004)
            m.box(col,x,y+s*(d/2-off),.024+i*.001,w-2*off,t,.004)
    for j in range(round(w/.043)):
        for s in (-1,1):
            m.box(brocade,x-w/2+j*.043,y+s*(d/2+.047),.011,.02,.095,.009)

def curtain(m,x,y,h,w,c):
    def pt(t,q,z=0):
        b=.419+.58*abs(q-.286)**.64
        return (x+w*(t-.5)*b,y+.117*sin(t*32.6+.22*q)*b+.088*cos(5*q),h*q+.058+.061*sin(t*6)*max(0,1-q*5)+z)
    for i in range(38):
        a=i/38;b=(i+1)/38
        for j in range(12):
            f=j/12;g=(j+1)/12
            m.quad(tan if i in (1,36) else c,pt(a,f),pt(b,f),pt(b,g),pt(a,g))
    m.box(tan,x,y-.074,.286*h+.058,w*.546,.097,.115)
    m.line(zd.au,[(x,y-.13,.286*h+.058),(x+.119,y-.224,.24*h),(x+.088,y-.227,.206*h)],.012,6)
    m.tube(brocade,(x+.088,y-.227,.206*h),(x+.089,y-.228,.17*h),.024,8,.049)

def table(m,w,d,h):
    m.box(warm,0,0,h-.041,w,d,.082)
    m.box(tan,0,0,h-.079,w+.014,d+.015,.018)
    m.box(red2,0,0,h-.145,w-.136,d-.123,.135)
    for s in (-1,1):
        for k in (-1,1):
            x=s*(w/2-.108);y=k*(d/2-.113)
            m.box(warm,x,y,(h-.13)/2,.087,.087,h-.13)
            m.box(tan,x,y,.059,.093,.095,.018)
            m.box(dark,x,y,.034,.123,.119,.067)
            m.tube(warm,(x,y,h-.32),(x-s*.17,y,h-.167),.027,6)
        m.box(warm,0,s*(d/2-.113),.244,w-.205,.06,.062)
        m.box(warm,s*(w/2-.108),0,.21,.059,d-.226,.054)

def setting(m):
    m.spin(pearl,0,0,[(0,.057),(.021,.057),(.028,.083),(.048,.137),(.051,.138),(.05,.122),(.029,.078),(.033,.067)],16)
    for i in range(3):
        x=-.053+i*.046
        m.spin(brocade,x,.026*(i%2),[(.042,.017),(.063,.028),(.081,.027),(.092,.015)],8)
    m.spin(porcelain,.278,.026,[(0,.031),(.01,.033),(.058,.063),(.078,.066),(.079,.055),(.021,.017)],12)
    m.spin(dark,.278,.026,[(.062,.053),(.063,.053)],12)
    for s in (-1,1):m.tube(warm,(-.11,-.173+s*.009,.005),(.145,-.165+s*.008,.005),.005,6,.003)

def vase(m,x,y,z,size=1):
    with m.at(x,y,z):
        shape=[(0,.094),(.028,.094),(.037,.081),(.222,.158),(.289,.154),(.336,.111),(.362,.066),(.475,.067),(.548,.096),(.561,.107),(.563,.091),(.51,.055)]
        m.spin(cobalt,0,0,[(h*size,r*size) for h,r in shape],20)
        for h,r in ((.015,.095),(.348,.088),(.469,.07),(.551,.107)):
            m.spin(zd.au,0,0,[(h*size,r*size),((h+.01)*size,r*size)],20)
        for i in range(14):
            t=i*tau/14
            def P(a,r,h):return (size*r*sin(a),size*r*cos(a),size*h)
            m.quad(porcelain,P(t,.161,.221),P(t-.131,.16,.246),P(t,.159,.288),P(t+.131,.16,.246))

def throne():
    m=Mesh();carpeted(m,0,.923,4.45,3.488,velvet)
    for h,w,d,c in ((.081,3.638,2.109,red2),(.164,3.5,2.,warm),(.214,3.66,2.12,tan),(.248,3.676,2.1,dark)):
        m.box(c,0,1.543,h,w,d,.072)
    for k in (-2,-1,0,1,2):
        with m.at(k*.629,2.371-.132*max(0,abs(k)-1),.29,-.373*int(k/2)):
            h=2.476-.131*abs(k)
            m.box(dark,0,0,h/2,.651,.098,h)
            m.box(warm,0,-.062,h/2,.551,.042,h-.109)
            for i in (0,1):frame(m,0,-.097,h/2,.513-.053*i,h-.22-.052*i,tan if i else zd.au,.017)
            for j in range(3):
                z=h*(.23+.27*j)
                if not (k+j)%2:carved(m,0,-.133,z,.183)
                else:zd.cloud(m,0,-.129,z,.26,zd.au)
                for s in (-1,1):zd.lozenge(m,tan,s*.123,-.115,z-.224,.063,.086)
            m.box(tan,0,0,h,.659,.121,.081)
            m.spin(zd.au,0,0,[(h,.115),(h+.067,.073),(h+.122,.096),(h+.209,.019)],10)
    with m.at(0,1.627,.287):
        table(m,1.77,.868,.562)
        m.box(brocade,0,0,.624,1.65,.788,.124)
        for s in (-1,1):
            m.box(warm,s*.797,0,.799,.116,.83,.425)
            m.box(tan,s*.797,0,1.03,.129,.894,.062)
            m.tube(brocade,(s*.637,-.337,.759),(s*.637,.321,.759),.099,14)
        m.box(warm,0,.377,.995,1.705,.093,.954)
        m.box(brocade,0,.315,1.064,1.266,.084,.619)
        frame(m,0,.262,1.057,1.169,.541,velvet)
        carved(m,0,.234,1.059,.234)
    for s in (-1,1):
        with m.at(1.421*s,1.506,.285):
            table(m,.558,.596,.856);vase(m,0,0,.863,.935)
    obj(m,'门殿  地平、五扇花心屏与座榻',y=Y1,b=.004)

def fabrics():
    throne()
    m=Mesh()
    # 奉三无私设宴，左右分列，中部保持穿行。戏台西侧以帷幕、前台栏槛分层。
    for s in (-1,1):
        carpeted(m,s*4.264,0,2.87,6.83,carpet)
        for j in range(3):
            with m.at(4.*s,(j-1)*2.179,.027,-s*pi/2):
                table(m,1.974,.949,.773)
                m.box(brocade,0,0,.778,1.988,.934,.023)
                for side in (-1,1):
                    for k in range(32):
                        x=(k-15.5)*.0612
                        y=side*(.467+.013*(k%2))
                        m.box(brocade,x,y,.523,.063,.042,.536)
                    m.box(tan,0,side*.485,.336,1.96,.045,.036)
                with m.at(0,0,.792):
                    for a in range(5):
                        for b in range(3):
                            with m.at((a-2)*.344,(b-1)*.268):
                                m.spin(porcelain,0,0,[(0,.054),(.014,.054),(.022,.078),(.061,.115),(.067,.115),(.065,.108),(.032,.068)],12)
                                c=(brocade,ochre,lime,red,green)[(a+2*b+j)%5]
                                for u in (-1,0,1):
                                    m.spin(c,u*.044,u*.013,[(.036,.022),(.065,.032),(.082,.022)],7)
                    for k in range(5):
                        m.spin(velvet,(k-2)*.337,-.404,[(0,.05),(.066,.03),(.115,.079),(.144,.081)],10)
                    for a in (-1,1):
                        for side in (-1,1):m.tube(dark,(a*.872+side*.011,.18,.007),(a*.872+side*.011,.442,.007),.005,6)
                for u in (-1,1):
                    m.box(warm,u*.412,.859,.229,.568,.47,.437)
                    m.box(brocade,u*.412,.859,.477,.581,.493,.071)
    obj(m,'奉三无私  节宴席案与杯盏',y=Y2)
    t=Mesh()
    with t.at(-11.573,Y2,0,pi/2):
        t.box(red2,0,0,.433,7.741,3.703,.863)
        for j in range(21):t.box(warm,0,-1.77+.177*j,.887,7.786,.174,.065)
        for i in range(10):
            x=(i-4.5)*.759
            frame(t,x,-1.872,.446,.661,.59,ochre,.037)
            carved(t,x,-1.899,.449,.224)
        t.box(carpet,0,1.756,2.559,7.831,.069,3.269)
        for i in range(5):carved(t,(i-2)*1.388,1.71,2.64,.547)
        for s in (-1,1):
            with t.at(2.77*s,-1.67,.909):curtain(t,0,0,3.386,1.923,velvet)
        t.box(velvet,0,-1.68,4.194,7.799,.136,.631)
        for j in range(28):
            x=(j-13.5)*.27
            zd.lozenge(t,brocade,x,-1.765,3.972,.118,.17)
    obj(t,'奉三无私  殿内戏台与帷幕')
    # 寝殿明间分隔，中央轴向通至后抱厦。软帘以褶皱几何表现开合。
    m=Mesh()
    for x in (-5.92,-2.08,2.08,5.92):
        with m.at(x,0,0,pi/2):
            for j in (-1,1):
                for i in range(2):
                    u=j*(1.548+1.147*i)
                    m.box(jade,u,0,2.105,1.163,.099,4.21)
                    for s in (-1,1):
                        m.box(paper,u,s*.063,2.192,.927,.031,2.293)
                        frame(m,u,s*.084,2.192,.944,2.321,tan,.025)
                        for k in range(1,5):
                            m.box(jade,u+.185*(k-2.5),s*.092,2.192,.023,.031,2.284)
                        for k in range(10):m.box(jade,u,s*.092,1.22+.216*k,.952,.034,.022)
                        frame(m,u,s*.084,.562,.894,.698,tan,.023)
                m.box(warm,j*.948,0,2.124,.103,.164,4.252)
                curtain(m,j*.827,0,3.095,.583,ribbon if x>0 else velvet)
            m.box(warm,0,0,3.705,2.102,.119,1.069)
            for j in (-1,1):
                frame(m,0,j*.089,3.631,1.775,.634,ochre,.027)
                for i in (-1,0,1):carved(m,i*.482,j*.125,3.668,.186)
    for s in (-1,1):
        m.box(jade,s*3.987,3.84,2.099,3.783,.139,4.195)
        for k in (-1,1):
            for j in (-1,1):
                x=s*3.987+j*.861
                m.box(paper,x,3.84+k*.087,2.193,1.507,.022,2.496)
                frame(m,x,3.84+k*.106,2.193,1.466,2.439,tan)
                for i in range(1,8):m.box(warm,x+.18*(i-4),3.84+k*.12,2.193,.022,.043,2.376)
                for i in range(13):m.box(warm,x,3.84+k*.12,1.089+.183*i,1.416,.041,.023)
    carpeted(m,0,-.289,3.38,5.961,carpet)
    obj(m,'寝宫  明间碧纱分隔与后罩',y=Y3)
    m=Mesh()
    with m.at(8.04,.905,0,-pi/2):
        carpeted(m,0,-.276,4.22,2.721,velvet)
        table(m,3.44,1.874,.552)
        m.box(brocade,0,0,.633,3.225,1.699,.167)
        for s in (-1,1):
            m.tube(ribbon,(1.184*s,-.452,.852),(1.184*s,.536,.852),.138,15)
            for side in (-1,1):m.spin(warm,s*1.586,side*.851,[(.412,.068),(2.901,.061)],9)
            with m.at(s*1.112,-.76,.701):curtain(m,0,0,2.17,.925,brocade)
        m.box(ribbon,0,.81,1.702,3.36,.054,2.152)
        for j in range(7):carved(m,(j-3)*.428,.733,1.842,.185)
        for h,w in ((2.802,.148),(2.898,.073),(2.963,.036)):m.box(warm,0,0,h,3.519,2.081,w)
        m.box(velvet,0,-.994,2.688,3.492,.044,.266)
        frame(m,0,-1.021,2.678,3.386,.196,tan,.024)
        m.spin(dark,-.189,-.275,[(.708,.134),(.768,.141),(.871,.104),(.899,.067)],18)
        m.spin(zd.au,-.189,-.275,[(.896,.026),(.922,.022)],9)
    for x,y in [(-7.87,2.202),(4.003,2.704),(-4.11,2.62),(3.746,8.213),(-3.63,8.217)]:
        with m.at(x,y):
            table(m,2.31,.852,.899)
            vase(m,-.765,0,.905)
            with m.at(.34,0,.904):setting(m)
            for j in range(4):m.box(paper if j%2 else lazuli,.721,.028,.932+.042*j,.257,.361,.04)
            m.spin(warm,-.279,.061,[(.908,.063),(1.083,.065)],12)
            for j in range(5):
                m.tube(dark,(-.278,.056,.932),(-.306+j*.014,.031+.014*j,1.225+.038*(j%2)),.008,6)
    with m.at(0,7.673,0):
        carpeted(m,0,-.322,3.59,2.496,velvet)
        table(m,2.881,1.16,.425)
        m.box(brocade,0,0,.479,2.822,1.109,.108)
        for s in (-1,1):
            m.tube(carpet,(1.185*s,-.411,.645),(1.185*s,.41,.645),.13,12)
        with m.at(0,0,.54):
            table(m,.931,.617,.304)
            with m.at(-.132,.034,.31):setting(m)
    obj(m,'寝宫  帐榻、便帽、书案与抱厦坐床',y=Y3,b=.0027)


def walls():
    # 样010-3灾后将抄手游廊改为院墙，墙心间净距约 8丈1尺2寸。
    m=Mesh()
    def wall(length):
        m.box(brick,0,0,1.177,length,.43,2.659)
        m.box(lime,0,0,1.529,length,.444,1.991)
        m.box(stones[2],0,0,.077,length,.491,.211)
        m.box(stones[4],0,0,.537,length,.468,.084)
        for i in range(3):
            m.box(brick,0,0,2.522+i*.063,length,.47+.108*i,.067)
        m.box(tile[3],0,0,2.672,length+.06,.859,.068)
        m.box(mortar,0,0,2.764,length,.322,.153)
        m.tube(ridge,(-length/2-.075,0,2.871),(length/2+.075,0,2.871),.119,8)
        n=round(length/.186)
        for s in (-1,1):
            for i in range(n):
                x=(i+.5-n/2)*length/n
                m.tube(tile[i%5],(x,0,2.873),(x,.437*s,2.693),.062,6)
                m.tube(ridge,(x,.401*s,2.711),(x,.473*s,2.68),.067,7)
    for a in (-1,1):
        for y0,y1 in [(Y1+4.975,Y2-7.09),(Y2+7.09,Y3-5.12)]:
            with m.at(13.212*a,(y0+y1)/2,0,pi/2):wall(y1-y0)
        with m.at(11.45*a,Y1+4.975,0):wall(3.765)
        # 保留向后湖的两处开口。门洞位置仍为通行推演。
        with m.at(11.96*a,Y3-5.12):
            for j in (-1,1):
                m.box(brick,j*1.068,0,1.336,.339,.706,2.684)
                m.box(carmin,j*.874,0,1.227,.113,.187,2.461)
            m.box(jade,0,0,2.527,2.672,.419,.261)
            m.box(ochre,0,0,2.418,2.681,.449,.033)
            m.box(tile[0],0,0,2.709,2.953,.952,.17)
            for x in repeat(-1.39,1.39,14):
                for j in (-1,1):m.tube(tile[1],(x,0,3.025),(x,j*.586,2.742),.071,7)
    obj(m,'中路  灰垣筒瓦与侧门',z=G)

def lamps():
    lamp=material('内廷  灯纱暖光','F1A550',.61,0,53,.00036,.32)
    bs(lamp).inputs['Emission Color'].default_value=(1.,.534,.183,1.)
    bs(lamp).inputs['Emission Strength'].default_value=1.39
    m=Mesh()
    m.tube(bronze,(0,0,.366),(0,0,1.445),.016,7)
    m.spin(lamp,0,0,[(-.284,.196),(-.202,.282),(.196,.282),(.297,.196)],8,False)
    for s in (-1,1):
        m.spin(warm,0,0,[(s*.255-.027,.247),(s*.255+.027,.247)],8,False)
        m.spin(ochre,0,0,[(s*.317-.047,.159),(s*.317+.047,.159)],8,False)
        for i in range(8):
            t=i*tau/8
            def p(r,h):return (cos(t)*r,sin(t)*r,h)
            m.tube(red2,p(.286,0),p(.286,.216*s),.017,6)
            if s<0:
                m.tube(tan,p(.228,-.272),p(.228,-.387),.008,6)
                m.tube(velvet,p(.228,-.387),p(.228,-.481),.016,6,.02)
    first=None
    for y,xs,z in [(Y1,(-4.,4.),2.966),(Y2,(-8.,-3.5,3.5,8.),3.26),(Y3,(-3.98,3.98),2.968),(Y3+5.42,(-3.81,3.81),2.977),(Y3-1.94,(-7.35,7.35),2.92)]:
        for x in xs:
            if not first:first=obj(m,'内廷  八方纱灯',x,y,FLOOR+z)
            else:copy(first,x,y,FLOOR+z)

def shrubs():
    from flora.groves import _tree
    import bmesh
    from mathutils import noise
    rng=Random(2617)
    relief=bpy.context.scene.objects.get('三园  地形与河床')
    if relief:
        bpy.context.view_layer.update()
        relief=relief.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def elev(x,y):
        if not relief:return G-.06
        h,p,_,_=relief.ray_cast((X+x,y,35),(0,0,-1),distance=42.)
        return p.z if h else G-.05
    def shrub(x,y,kind,f,j):
        o=bpy.data.objects.new('庭植  '+kind,_tree(kind,j,2 if kind=='shrub' else 1))
        group(COL).objects.link(o)
        o.location=(X+x,y,elev(x,y)-.08)
        o.rotation_euler.z=rng.random()*tau;o.scale=(f,rng.uniform(.85,1.07)*f,f)
    for i,(x,y) in enumerate([(-8.,-302),(7.1,-301.27),(-7.44,-315.12),(7.78,-314.27),(-7.23,-270.23),(8.12,-270.65),(-13.91,-341.05),(14.53,-341.7),(-15.2,-244.),(15.59,-244.73)]):
        shrub(x,y,'pine' if i in (3,4,6,7) else 'locust',(.84 if i<6 else 1.22)*rng.uniform(.82,1.14),i%2)
        for j in range(6):
            t=j*tau/6;r=rng.uniform(.85,1.42)
            shrub(x+r*cos(t),y+r*sin(t),'shrub',rng.uniform(.34,.664),j%2)
    rocks=[]
    for i in range(5):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
        for v in bm.verts:
            u=v.co.copy();u.x+=.21*u.z
            u*=.98+.34*noise.fractal(u*1.891+Vector((i*11.3,0,i*.713)),.861,2.11,5)
            u.x+=.168*sin(u.z*5.13+i)
            v.co=u
        for f in bm.faces:f.smooth=True
        me=bpy.data.meshes.new('寿山  石笋');me.materials.append(stones[(i+2)%5]);bm.normal_update();bm.to_mesh(me);bm.free();rocks.append(me)
    for i in range(108):
        x=rng.uniform(-16.688,25.64);y=-424.35+rng.uniform(-2.12,2.49)
        z=elev(x,y);scale=max(.51,1-abs(x-1.)/26)
        rock=bpy.data.objects.new('寿山  笋石',rng.choice(rocks));group(COL).objects.link(rock)
        rock.location=(X+x,y,z+.036);rock.rotation_euler.z=rng.random()*tau
        rock.scale=(rng.uniform(.73,2.19),rng.uniform(.68,1.51),scale*rng.uniform(.78,3.27))
