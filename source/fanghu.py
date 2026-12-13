# SPDX-License-Identifier: GPL-3.0-or-later
"""福海东北  方壶胜境主体。图据与假设在 research/方壶胜境.md。
X 相对中轴，其余坐标为绝对值。室内楼梯开洞独立于地面碰撞场。
"""
from craft import *
from math import tau,ceil
from random import Random
import penglai as p
import zhengda as zd
from glob import glob
import os

COL='20  方壶胜境'
CX=1242.
G=1.72
U=6.60
R=Random(1738)
purple=material('方壶  紫琉璃','684365',.34,.11,12,.0006,.4,None,.36)
blue=material('方壶  霁蓝釉瓦','1B4667',.31,.11,15,.00054,.37,None,.39)
yellow=material('方壶  黄琉璃','CC8B27',.32,.09,16,.00053,.34,None,.39)
jade=material('方壶  鱼子绿釉','17674C',.34,.09,15,.0006,.39,None,.32)
marble=material('方壶  汉白玉石','DFD7C3',.47,0,3.51,.0029,.243)
dressed=material('方壶  磨细青白石','C9C6B7',.51,0,5,.0026,.275)
relic=material('方壶  鎏金包铜','CA8B34',.33,.76,23,.0004,.53)
och=material('方壶  朱红垣墙','A14732',.79,0,2.5,.004,.24)
auburn=material('方壶  红丝绢','A55D54',.71,0,41,.0006,.14)
gauze(auburn,.57)
WALK=[(1242,506.18,.60),(1242,508.86,G),(1242,517,G),(1242,534,G),
      (1242,546,G),(1242,547.64,2.42),(1242,556,2.42),(1242,563.74,2.42),(1242,565.40,G),(1242,566.44,G),(1242,568.09,2.42),(1242,570,2.42),
      (1242,573,2.94),(1242,591,2.94),(1242,593,2.42),(1242,598,2.42),
      (1242,600,3.14),(1242,608,3.14)]
STAIRS=[(1233.6,551.90,2.42)]+[(1233.6,552.60+.32*(j+.5),2.42+.19*(j+1)) for j in range(22)]+[(1233.6,560.51,U),(1242.,560.51,U),(1242.,551.,U)]
def part(m,name,x=0.,y=0.,z=0.,a=0.,b=0.):
    return place(m.finish(COL,name,b),CX+x,y,z,a)
def inst(o,x,y,z=0.,a=0.):
    return place(o,CX+x,y,z,a,True)
def grade():
    ground=bpy.context.scene.objects.get('三园  地形与河床')
    if not ground:return
    for v in ground.data.vertices:
        x,y,z=v.co;x-=CX
        if x< -84 or x>56 or not 485<y<630:continue
        def blend(f,h):
            nonlocal z
            t=min(1.,max(0.,f));z+=(h-z)*t*t*(3.-2.*t)
        blend(min((54-abs(x))/9,(y-524)/14,(627-y)/7),1.676)
        # 清除原低精度底图把亭台和廊桥标为陆地的色块。
        blend(min((53-abs(x))/6,(547-y)/7,(y-490)/6),-1.251)
        # 西桥南北有埠，弧券跨过东西向的水口，北埠东折抵西院门。
        blend(min((83-abs(x))/5,(-x-41)/5,(8-abs(y-560.76))/4),1.627)
        blend(min((12-abs(x+70))/5,(547-y)/6,(y-519)/7),1.229)
        blend(min((82.5-abs(x))/6,(-x-39)/6,(10.24-abs(y-546.58))/4.1),-1.312)
        # 压低驳岸外露浅坡，让湖水到石岸脚下。
        blend(min((45-abs(x))/3,(547-y)/3,(y-527)/6),-1.452)
        # 简化地形的跨岸三角面可能切入三孔石桥北券，坡脚退入月台内。
        blend(min((34-abs(x))/9,(555-y)/5,(y-515)/7),-1.638)
        v.co.z=z
    ground.data.update()

def steps(m,x,y,w,low,high,n,run=.345,a=0):
    """实体踏步互扣，顶端延伸到贴面内。"""
    with m.at(x,y,low,a):
        if low<G:m.box(dressed,0,run*n*.5,-1.14,w+.543,run*n,2.28)
        for i in range(n):
            h=(i+1)*(high-low)/n
            m.box(marble,0,(i+.5)*run,h*.5-.235,w,run+.012,h+.47)
            for s in (-1,1):
                m.box(dressed,s*(w/2+.12),(i+.5)*run,h*.5-.197,.263,run+.006,h+.486)
        for s in (-1,1):
            q=s*(w/2+.12)
            m.tube(marble,(q,.02,.191),(q,n*run,high-low+.157),.149,8)

def rail(m,x,y,width,z,angle=0):
    n=max(1,round(width/1.625));pitch=width/n
    with m.at(x,y,z,angle):
        m.box(dressed,0,0,.094,width,.281,.18)
        for i in range(n):
            a=(i+.5-n/2)*pitch
            m.box(marble,a,0,.369,pitch-.06,.142,.418)
            m.box(marble,a,0,.802,pitch,.154,.138)
            m.box(dressed,a,0,.539,pitch,.19,.11)
            for s in (-1,1):
                m.box(marble,a+s*pitch*.22,0,.664,.079,.107,.208)
                m.box(dressed,a+s*pitch*.261,-.088,.352,pitch*.248,.037,.069)
        for x in repeat(-width/2,width/2,n):
            m.box(marble,x,0,.543,.199,.215,1.09)
            m.spin(marble,x,0,[(1.027,.159),(1.078,.157),(1.129,.093),(1.206,.136),(1.299,.053)],8)

def spout():
    # 螭首局部，朝南。角、鼻、颔下与两侧鳞节各自成形。
    m=Mesh()
    m.box(dressed,0,.042,-.03,.314,.559,.206)
    m.tube(marble,(0,-.09,-.01),(0,-.382,.017),.192,9,.139)
    m.tube(marble,(0,-.297,-.018),(0,-.546,.084),.128,10,.089)
    m.tube(dressed,(0,-.367,-.073),(0,-.556,-.041),.069,7,.031)
    for s in (-1,1):
        m.line(marble,[(s*.057,-.343,.066),(s*.173,-.304,.172),(s*.151,-.144,.217),(s*.218,-.079,.27)],.037,7)
        m.tube(marble,(s*.053,-.471,.084),(s*.049,-.54,.17),.054,7)
        m.tube(dressed,(s*.126,-.35,.021),(s*.159,-.389,.027),.041,8)
        for i in range(3):
            with m.at(.18*s,-.313+.092*i,.05):
                m.tube(marble,(0,0,.015),(.021*s,.046,-.102),.042,7,.008)
    return m

def arch(m,x,y,w,length,span,feet,crown,skin,level,n,light):
    """南北石桥每孔分别砌券。券石顺半径收分，起券以下由两侧基础承托。"""
    rise=crown-feet
    r=((span/2)**2+rise**2)/(2*rise)
    angle=math.atan2(span/2,r-rise)
    zc=crown-r
    rx=w/2-.04
    def prism(ma,wid,p,q,b,a):
        k=m.verts([(t,u,v) for t in (-wid/2,wid/2) for u,v in (p,q,b,a)])
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            m.face(ma,tuple(k+i for i in f))
    def point(a,l=0):return ((r+l)*sin(a),zc+(r+l)*cos(a))
    def band(a,b):
        lo,hi=sorted((a,b))
        u=level(lo)-.174;v=level(hi)-.174
        prism(dressed if light else limestone,w+.039,(lo,u),(hi,v),(hi,v+.089),(lo,u+.089))
    with m.at(x,y):
        for i in range(n):
            a=angle*(2*i/n-1);b=a+2*angle/n
            d=.0029/r
            prism(R.choice((dressed,marble)) if light else R.choice((dressed,limestone)),
                  w+.029,point(a+d),point(b-d),point(b-d,skin),point(a+d,skin))
            # 勾缝与券上墙芯。保留石券完整内弧，外圈略挑出。
            prism(mortar,w-.01,point(a,.017),point(b,.017),point(b,skin),point(a,skin))
            l,g=point(a,skin);h,f=point(b,skin)
            prism(stones[3] if not light else dressed,2*rx,(l,g),(h,f),(h,level(h)-.17),(l,level(l)-.17))
            band(l,h)
        # 外弧至桥台间的实心段，分别处理两端收口。
        end,z=point(angle,skin)
        for s in (-1,1):
            a,b=sorted((s*end,s*length/2));h=length/2-span/2
            m.box(wet,0,s*(span/2+h*.5),(feet-1.67)/2,2*rx,h+.003,feet+1.67)
            l,j=sorted((s*span/2,s*end));u,v=(feet,z) if s>0 else (z,feet)
            prism(stones[1],2*rx,(l,u),(j,v),(j,level(j)-.17),(l,level(l)-.17))
            edge=ceil((b-a)/.385)
            for i in range(edge):
                lo=a+(b-a)*i/edge;hi=lo+(b-a)/edge
                prism(dressed if light else stones[3],2*rx,(lo,feet),(hi,feet),
                      (hi,level(hi)-.17),(lo,level(lo)-.17))
                band(lo,hi)
            # 两道条石压脚，水面附近留阴湿色差。
            for j in range(3):
                m.box(wet if j<2 else stones[1],0,(a+b)*.5,feet-.133+j*.237,
                      w+.007,b-a-.005,.232)

def bridge():
    m=Mesh()
    # 迎薰亭北石桥，中券放宽，三孔皆为实洞。桥上铺面连续。
    p._slab(m,0,534.65,G,6.04,18.82,G-.115,(marble,dressed),False)
    for y,l,span,high in ((528.24,6,4.38,.974),(534.65,6.82,5.34,1.215),(541.06,6,4.38,.974)):
        arch(m,0,y,6.04,l,span,-.19,high,.266,lambda t:G,21,True)
    part(m,'迎薰亭  三券白石桥')
    # 双柱、石夹杆与琉璃檐。南北桥口各一座。
    m=Mesh()
    for s in (-1,1):
        x=2.208*s
        for z,r,h,mat in ((.104,.416,.206,dressed),(.264,.365,.112,marble),(.588,.31,.535,dressed),
              (.879,.345,.104,marble),(.993,.316,.107,marble),(2.652,.209,3.255,jade)):
            m.box(mat,x,0,z,2*r,2*r,h)
        for t in (-1,1):
            m.box(blue,x,.218*t,2.51,.284,.049,2.653)
            for j in range(6):
                zd.bead(m,x,.257*t,1.328+.326*j,.107,ochre)
            m.tube(marble,(x,.614*t,.144),(x,.271*t,.823),.165,7)
        for z in (1.125,2.937,3.23,4.258):m.box(yellow,x,0,z,.471,.469,.104)
        p._bracket(m,x,0,4.328)
    for h,d,w,mat in ((3.093,.157,.492,yellow),(3.205,.084,.387,blue),(3.728,.987,.399,jade),(4.265,.139,.457,yellow)):
        m.box(mat,0,0,h,4.839,w,d)
    p._vault(m,6.333,1.853,4.692,.793,yellow,jade,.687,flair=.326)
    for s in (-1,1):m.spin(blue,s*2.444,0,[(5.47,.093),(5.72,.16),(5.902,.044)],8)
    o=part(m,'桥坊  双柱琉璃',0,525.98,G)
    inst(o,0,543.32,G)
    for y,a,b in ((525.98,'芝田日永','閬苑春深'),(543.32,'鳳鳴珠樹','麟舞靈臺')):
        sign(a,0,y-.265,G+3.732,2.94)
        sign(b,0,y+.265,G+3.732,2.94,True)

def quays():
    m=Mesh()
    # 中台三面五道登舟石阶，花斑石铺地。
    p._slab(m,0,517,G,20.4,16.6,-1.94,[dressed,limestone,dressed,limestone])
    for x in (-6.,0.,6.):
        steps(m,x,505.94,3.12,.44,G,8)
    for s in (-1,1):
        for dx in (3.,8.85):rail(m,dx*s,509.2,2.07,G)
        steps(m,12.96*s,517.,3.67,.44,G,8,a=s*pi/2)
        for y in (512.095,521.883):rail(m,9.83*s,y,5.42,G,s*pi/2)
        rail(m,6.46*s,525.,6.275,G,pi)
        rail(m,2.74*s,534.75,19.75,G,s*pi/2)
    bridge()
    # 三出阙的阶梯形台基，每面转出三次。小台与月台之间仍有桥洞。
    obj=part(m,'迎薰亭  三面登舟与引道')
    m=Mesh()
    intervals=[(0,2.77,8.19),(2.77,4.83,7.17),(4.83,6.11,6.11),(6.11,7.17,4.83),(7.17,8.19,2.77)]
    for side in (-1,1):
        for lo,hi,w in intervals:
            d=hi-lo;y=(lo+hi)*side*.5
            m.box(stones[2],0,y,(G-1.94)/2,2*w,d+.009,G+1.923)
            n=round(2*w/.77);k=round(d/.77)
            for i in range(n):
                for j in range(k):m.box(R.choice((limestone,dressed)),(i+.5-n*.5)*2*w/n,y+(j+.5-k*.5)*d/k,G-.055,2*w/n-.003,d/k-.003,.11)
    f=spout();sp=None
    for j in range(4):
        with m.at(a=j*pi/2):
            boundary=[(-2.77,-8.19),(2.77,-8.19),(2.77,-7.17),(4.83,-7.17),(4.83,-6.11),(6.11,-6.11)]
            for i in range(1,len(boundary)):
                x0,y0=boundary[i-1];x1,y1=boundary[i]
                for s in (1,-1) if i>1 else (1,):
                    w=hypot(x1-x0,y1-y0);n=ceil(w/1.63)
                    a=atan2((y1-y0)*s,x1-x0)
                    with m.at(s*(x0+x1)*.5,(y0+y1)*.5,0,a):
                        if i!=1 or j!=2:rail(m,0,.074,w,G)
                        for k in range(n):
                            x=(k+.5-n/2)*w/n
                            for b in range(8):m.box(R.choice(stones) if b<4 else wet,x,0,G-.52-b*.391,w/n-.008,.261,.39)
                        for z,h,d in [(G-.373,.165,.33),(G-.265,.087,.425),(G-.141,.203,.53)]:
                            if j==2 and i==1 and z>G-.18:continue
                            m.box(marble,0,0,z,w+.03,d,h)
                        if i in (1,3,5) and not (j==2 and i==1):
                            for u in [-1,1] if i==1 else [0]:
                                with m.at(w*.293*u,0,G-.279):
                                    x,y,z,c,b=m.frame
                                    for side in (-1,1):
                                        if sp is None:sp=part(f,'汉白玉螭首',side*38+x,535+y,z,atan2(b,c))
                                        else:inst(sp,side*38+x,535+y,z,atan2(b,c))
    o=part(m,'三出阙  东西二亭台座',-38.,535.)
    inst(o,38.,535.)
    m=Mesh()
    for s in (-1,1):
        x=s*38.
        m.box(dressed,x,543.77,G-.196,5.58,2.55,.391)
        for i in (-1,1):rail(m,x+2.61*i,543.77,2.31,G,s*pi/2)
    # 双侧石岸与层层升起的殿基。
    p._slab(m,0,555.6,G,88.,23.2,-1.71,[dressed,dressed,marble])
    p._slab(m,0,556.,2.42,25.22,15.58,1.52)
    steps(m,0,546.61,6.76,G,2.42,4,.406)
    steps(m,0,565.40,7.04,G,2.42,4,.406,pi)
    p._slab(m,0,593.35,2.42,82.,50.6,.39,[flags[1],flags[3]])
    steps(m,0,566.448,8.12,G,2.42,4,.406)
    for y,z in [(582,2.94),(609,3.14)]:
        p._slab(m,0,y,z,25.05,17.6,2.307)
        steps(m,0,y-10.40,5.,2.42,z,4,.406)
        if y==582:steps(m,0,y+10.40,5.,2.42,z,4,.406,pi)
    for s in (-1,1):
        rail(m,s*19.22,544.26,31.48,G)
        rail(m,s*42.08,544.26,3.34,G)
        for y,z in ((556,2.42),(582,2.94),(609,3.14)):
            rail(m,s*7.82,y-(7.58 if y==556 else 8.57),8.72,z)
            rail(m,s*7.82,y+(7.58 if y==556 else 8.57),8.72,z,pi)
    part(m,'福海北岸  月台与三进台基')

def sign(name,x,y,z,width=3.25,back=False):
    m=Mesh()
    m.box(dark,0,0,0,width,.161,.954)
    m.box(blue,0,-.084,0,width-.13,.058,.78)
    for s in (-1,1):
        m.box(gold,0,-.113,s*.395,width-.125,.036,.044)
        m.box(gold,s*(width/2-.052),-.113,0,.049,.036,.819)
        zd.bead(m,s*(width/2-.184),-.132,.008,.089)
    part(m,name+'  外額',x,y,z,pi if back else 0.)
    paths=[os.getenv('YMY_FONT','')]+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')
    font=next(f for f in paths if os.path.isfile(f))
    cu=bpy.data.curves.new('铜字','FONT');cu.font=bpy.data.fonts.load(font,check_existing=True)
    cu.body=name[::-1];cu.size=.587;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.015;cu.resolution_u=4;cu.space_character=1.08
    o=bpy.data.objects.new('匾字坯',cu);group(COL).objects.link(o)
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.append(relic)
    label=bpy.data.objects.new(name+'  銅鍍金字',me);group(COL).objects.link(label)
    label.location=(CX+x,y+(.132 if back else -.132),z);label.rotation_euler=(pi/2,0,pi if back else 0.)
    bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(cu)

def apron(m,w,d,z,depth,rise,col,edge):
    # 腰檐四坡留空，不让下层屋面穿过二层。转角瓦陇逐条收分。
    for j in range(4):
        with m.at(a=pi*.5*j):
            a=(w if j%2==0 else d)/2
            b=(d if j%2==0 else w)/2
            def pt(x,t,h=0.):
                q=max(0.,1.-(a-abs(x))/2.4)
                return (x*(1.-depth/a*t),-b+depth*t,z+rise*(.38*t+.62*t*t)+.564*q*q*(1-t)**2+h)
            for ma,offs in ((col,0),(dark,-.158)):
                p._strip(m,ma,[[pt(x,t,offs) for x in repeat(-a,a,20)] for t in repeat(0,1,5)],offs<0)
            p._strip(m,edge,[[pt(x,t,.014) for x in repeat(-a,a,20)] for t in (0,.204)])
            for i,x in enumerate(repeat(-a+.095,a-.095,round(2*a/.269))):
                n=round(2*a/.269)
                mat=edge if i<2 or i>n-2 else col
                p._strip(m,mat,[[pt(x+dx,t,h+.014) for dx,h in [(-.072,0.),(-.046,.067),(.046,.067),(.072,0.)]] for t in repeat(.199,1,4)])
                m.tube(edge,pt(x,-.043,.027),pt(x,.207,.041),.079,7)
                if i%2==0:m.tube(teal,pt(x,-.019,-.152),pt(x,.59,-.184),.071,7)
            for ma,r,h in [(red,.082,-.095),(teal,.059,-.208),(ochre,.033,-.275)]:
                m.line(ma,[pt(x,0,h) for x in repeat(-a,a,22)],r,7)
            m.line(edge,[pt(a,-.066,.273)]+[pt(a,t,.117) for t in repeat(0,1,9)],.131,9)
            x,y,c=pt(a,.079)
            m.spin(relic,x,y,[(c+.156,.11),(c+.26,.166),(c+.394,.059)],8)
            m.tube(bronze,(x,y,c-.051),(x,y,c-.465),.012,6)
            m.spin(bronze,x,y,[(c-.738,.125),(c-.654,.095),(c-.509,.077),(c-.457,.024)],10)

def pavilion():
    m=Mesh()
    # 方亭向四面开敞，两侧留长凳，中央可由三道南阶与两侧码头对穿。
    for j in range(4):
        with m.at(a=j*pi/2):
            for x in (-3.024,-1.504,1.504):
                p._post(m,x,-3.024,0,3.841,.153)
                p._bracket(m,x,-3.024,3.841)
            for x,w in ((-2.264,1.52),(0,3.008),(2.264,1.52)):
                with m.at(x,-3.024):p._paint(m,w,3.841)
                if x:
                    m.box(red2,x,-3.024,.278,1.381,.288,.425)
                    m.box(ochre,x,-3.024,.497,1.413,.353,.036)
                    p._rail(m,x,-3.142,1.434,.468,h=.39,n=2)
    p._ceiling(m,0,0,3.968,6.054,6.054,4,4)
    p._point(m,0,0,4.267,4,6.295,3.647,yellow,jade)
    part(m,'迎薰亭  四角攒尖',0,517,G)
    sign('迎薰亭',0,513.744,G+3.213,2.434)
    m=Mesh()
    for j in range(4):
        with m.at(a=j*pi/2):
            p._line(m,0,-4.22,8.44,0,3.383,3,style='void')
            p._rail(m,-2.891,-4.22,2.449,0)
            p._rail(m,2.891,-4.22,2.449,0)
            for x in (-1.208,1.208):
                p._post(m,x,-1.208,0,5.373,.156)
            with m.at(0,-1.22):p._paint(m,2.44,5.238)
    apron(m,11.36,11.36,3.789,4.52,1.013,blue,yellow)
    p._point(m,0,0,5.487,4,3.986,2.372,blue,yellow)
    p._ceiling(m,0,0,5.247,2.42,2.42,2,2)
    o=part(m,'临水重檐亭  攒尖、坐栏',-38.,535,G)
    inst(o,38.,535,G)
    sign('凝祥亭',-38,530.51,G+2.887,2.29)
    sign('集瑞亭',38,530.51,G+2.887,2.29)
    # 两侧由亭北引过桥，进入外廊。
    m=Mesh()
    for j in range(2):
        p._line(m,(-1 if j==0 else 1)*1.261,0,6.35,0,3.023,3,pi/2,style='void')
    with m.at(a=pi/2):p._vault(m,7.671,3.568,3.34,1.296,jade,yellow,.67)
    o=part(m,'水次  三间引廊',-38.,541.983,G)
    inst(o,38.,541.983,G)

def stair(m):
    # 上层缺口净宽 2.076 米。实木楼梯设斜梁，半层以下加封梯板。
    for j in range(22):
        z=.19*(j+1)
        m.box(wood,-8.4,-3.24+.32*j,z-.061,1.97,.344,.122)
        m.box(red2,-8.4,-3.365+.32*j,z-.116,1.964,.059,.195)
        m.box(ochre,-8.4,-3.409+.32*j,z-.025,1.976,.021,.041)
    for s in (-1,1):
        x=-8.4+s*1.033
        m.tube(dark,(x,-3.40,.028),(x,3.69,4.12),.18,6)
        m.tube(red,(x,-3.465,.995),(x,3.74,5.094),.063,8)
        for j in range(12):
            h=.38*j;y=-3.29+.634*j
            m.box(red2,x,y,h+.481,.082,.082,1.01)
            m.spin(ochre,x,y,[(h+.914,.073),(h+.993,.053)],7)

def tower(label,y,floor,roof,trim,rear=False):
    low=Mesh();high=Mesh();tiles=Mesh();m=Mesh()
    # 主殿下层 5 间，外环回廊独立于内檐。二楼地面与跨院天桥同线。
    h=4.18
    for s in (-1,1):
        a=0 if s<0 else pi
        p._line(low,0,5.873*s,21.,0,3.496,5,a,style='void',big=True)
        openings=(0,2) if y==556 and s<0 else (2,)
        p._line(low,0,4.27*s,21.,0,3.94,5,a,'leaf',openings,red2,doors=openings)
        for x in (-8.4,8.4):p._lamp(low,x,s*5.197,3.856)
        p._line(low,s*10.50,0,8.54,0,3.94,3,s*pi/2,'sash',(1,),red2)
        p._line(high,0,4.02*s,19.36,0,3.784,5,a,'sash',(1,2,3,4) if y==556 and s>0 else (1,2,3),green,True)
        p._line(high,9.68*s,0,8.04,0,3.784,3,s*pi/2,'sash',(1,),green)
        p._rail(high,s*10.41,0,11.24,0,s*pi/2,h=.939,n=6)
        if (s<0 and y==556) or (s>0 and rear):
            p._rail(high,0,s*5.596,20.64,0,n=11)
        else:
            # 后檐双桥相接，栏板在桥口断开。
            for u in (-1,1):
                p._rail(high,u*8.695,s*5.596,3.25,0,n=2)
            p._rail(high,0,s*5.596,8.8,0,n=5)
    if y==556:
        stair(low)
        # 缝位与梯口边缘齐平。下层仰看可见承梁和板底。
        for x,v,w,d in ((1.573,0,17.87,11.40),(-9.973,0,1.07,11.40),(-8.4,-4.605,2.076,2.19),(-8.4,4.675,2.076,2.05)):
            m.box(wood,x,v,-.121,w,d,.242)
            for j in range(max(1,round(w/.52))):
                m.box(dark,x+(j+.5-round(w/.52)/2)*w/round(w/.52),v,-.266,.094,d,.098)
        # 西山室内门柱不能落在楼梯上。楼梯延伸至北廊，西端改为明廊。
        p._rail(high,-7.284,.114,7.11,0,pi/2,n=4)
        p._rail(high,-8.4,-3.557,2.11,0,n=2)
        p._rail(high,-9.567,0,2.56,0,pi/2,n=2)
    else:
        m.box(wood,0,0,-.11,21.024,11.4,.22)
        p._ceiling(low,0,0,h-.365,21.,8.544,7,4,False)
    p._ceiling(high,0,0,3.882,19.37,8.05,6,3)
    apron(tiles,24.96,14.956,3.72,1.99,.47,roof,trim)
    p._vault(tiles,22.15,12.06,8.339,3.613,roof,trim,2.417,flair=.67)
    for s in (-1,1):
        if s<0:tiles.tube(yellow,(-8.62,0,12.02),(8.62,0,12.02),.15,10)
        tiles.spin(trim,s*8.517,0,[(12.,.169),(12.266,.244),(12.661,.147),(12.826,.048)],9)
    part(low,label+'  下层檐廊与围护',0,y,floor)
    part(high,label+'  上层环廊',0,y,floor+h)
    part(m,label+'  楼板',0,y,floor+h)
    part(tiles,label+'  腰檐与琉璃歇山',0,y,floor)
    if y==556:
        sign('宜春殿',0,y-6.156,floor+2.982,2.56)
        sign('方壺勝境',0,y-4.342,floor+7.339,3.42)
    else:sign(label,0,y-6.156,floor+2.982,2.89)

def build():
    R.seed(1738)
    grade();quays();pavilion()
    tower('宜春殿',556.,2.42,yellow,jade)
    tower('噦鸞殿',582.,2.94,purple,yellow)
    tower('瓊華樓',609.,3.14,yellow,blue,True)
    wings();shrines();banks();west_masonry()
    return group(COL)


def link(m,x,y0,y1,z0,z1,w=2.274):
    """由檐廊出挑的天桥，地平微升。"""
    with m.at(x,y0,z0):
        l=y1-y0
        for s in (-1,1):
            x=(w/2-.098)*s
            for z,col,r in ((-.162,dark,.147),(.13,p.chest,.045),(.46,p.chest,.053),(.82,red,.061)):
                m.tube(col,(x,0,z),(x,l,z+z1-z0),r,7)
            for i in range(21):
                t=i/20
                m.box(red2,x,l*t,(z1-z0)*t+.409,.069,.081,.863)
                if i%4==0:m.spin(ochre,x,l*t,[((z1-z0)*t+.83,.071),((z1-z0)*t+.983,.039)],7)
            for j in range(1,3):
                yy=l*j/3
                p._post(m,x,yy,-4.18,4.089+(z1-z0)*j/3,.128)
        n=round(l/.273)
        for j in range(n):m.box(wood,0,l*(j+.5)/n,(z1-z0)*(j+.5)/n-.064,w,l/n+.001,.128)

def wingroof():
    m=Mesh()
    # 配楼下层设三间，上层沿外栏回绕。纵向楼另以九十度转向。
    for u in (-1,1):
        for a,w,d,n in [(0 if u<0 else pi,10.56,3.368,3),(u*pi/2,6.736,5.28,2)]:
            with m.at(a=a):
                p._line(m,0,-d,w,0,3.619,n,style='sash',openings=(1,),col=red2)
                p._line(m,0,-d+.739,w-1.46,3.909,3.32,n,style='sash',openings=(1,),col=jade)
        p._rail(m,0,u*3.51,10.74,3.909,n=6)
        p._rail(m,u*5.37,0,7.02,3.909,u*pi/2,n=4)
    m.box(wood,0,0,3.792,10.79,7.15,.231)
    m.box(p.canopy,0,0,7.35,9.323,5.644,.212)
    apron(m,13.73,9.987,3.642,1.63,.355,jade,yellow)
    p._vault(m,11.43,7.754,7.609,2.544,blue,yellow,1.612,flair=.541)
    return m

def wings():
    m=Mesh()
    for s in (-1,1):
        link(m,5.75*s,561.58,576.42,U,7.12)
        link(m,5.75*s,587.58,603.42,7.12,7.32)
    part(m,'前后金桥  双道过楼')
    m=Mesh();o=None
    # 同一套三开间配楼采用两种朝向，首进与后排设不同标高。
    for y,z,l,r in [(556,G,'翡翠樓','錦綺樓'),(582,2.42,'碧雲樓','紫霞樓'),(609,2.42,'萬福閣','千祥閣')]:
        for s in [-1,1]:
            x=s*22.2
            a=-s*pi/2 if y==556 else 0.
            if o is None:o=part(wingroof(),'配楼  三间转角与重檐',x,y,z,a)
            else:inst(o,x,y,z,a)
            if not a:sign(l if s<0 else r,x,y-3.57,z+3.042,2.651)
            else:
                with m.at(x,y,z,a):
                    m.box(blue,0,-3.58,3.042,2.414,.131,.66)
                    for dx in (-.79,0,.79):zd.bead(m,dx,-3.661,3.049,.172)
    # 五间纵向穿堂及两侧卷棚廊。
    for s in (-1,1):
        with m.at(s*22.20,595.5,2.42,pi/2):
            for side in (-1,1):
                p._line(m,0,1.53*side,20.201,0,3.41,5,style='void')
                p._line(m,0,1.39*side,20.201,3.9,2.918,5,style='sash',col=teal)
            m.box(dark,0,0,3.77,20.254,3.536,.26)
            p._vault(m,20.67,4.94,7.122,1.337,jade,yellow,.728)
        # 水边折廊后檐为窗，前檐敞开。
        for x1,x2,n in ((12.6,18.83,3),(25.57,38.05,6)):
            with m.at(s*(x1+x2)/2,556.,G):
                p._line(m,0,-1.29,x2-x1,0,3.328,n,style='void')
                p._line(m,0,1.29,x2-x1,0,3.328,n,style='sash',openings=(n//2,))
                p._vault(m,x2-x1+.4,4.063,3.735,1.031,jade,yellow,.5)
        with m.at(s*38.,550.26,G,pi/2):
            p._line(m,0,-1.261,10.35,0,3.023,5,style='void')
            p._line(m,0,1.261,10.35,0,3.023,5,style='sash',openings=(1,))
            p._vault(m,10.44,3.568,3.34,1.296,jade,yellow,.67)
    part(m,'两翼  五间穿堂与曲折回廊')

def shrines():
    # 上层西侧陈设以金塔、供案和莲座龛示意。档案各版本宗数不完全相合。
    m=Mesh()
    def tower(x,y,z,h):
        with m.at(x,y,z):
            m.spin(relic,0,0,[(h*a,h*b) for a,b in [(0,.139),(.042,.139),(.07,.103),(.107,.122),(.133,.125),(.153,.102),(.221,.093),(.255,.128),(.29,.128),(.32,.106),(.406,.135),(.462,.123),(.526,.07),(.552,.092),(.594,.045),(.826,.022),(.862,.082),(.892,.077),(.919,.023),(.946,.047),(.975,.027),(1,.006)]],12)
            for k in range(13):
                a=.59+.019*k;r=.061-.00236*k
                m.spin(gold,0,0,[(a*h,r*h),((a+.009)*h,r*h)],9)
    for u in (-1,1):
        for level in (0,1):
            y=1.51 if level else .53
            x=6.904*u
            if level and u<0:x=-4.386
            z=level*4.18
            m.box(red2,x,y,z+.583,3.308,.83,.35)
            m.box(ochre,x,y,z+.781,3.382,.88,.047)
            for s in (-1,1):
                m.box(dark,x+1.418*s,y,z+.227,.132,.667,.451)
                tower(x+1.228*s,y,z+.808,.738)
            tower(x,y,z+.808,2.24)
            if level:
                for k in range(3):
                    m.box(p.chest,x,y+.473,z+1.215+.776*k,3.44,.192,.762)
                for k in range(5):
                    xx=x+(k-2)*.666
                    for j in range(3):
                        h=z+1.179+.754*j
                        m.box(blue,xx,y+.373,h,.564,.042,.614)
                        for side in (-1,1):
                            m.box(ochre,xx+.273*side,y+.321,h,.031,.038,.639)
                            m.box(ochre,xx,y+.317,h+side*.295,.551,.048,.029)
                        zd.bead(m,xx,y+.304,h,.202,relic)
    # 供桌与金塔为独立网格，三楼均可继续按各自档案替换。
    o=part(m,'宜春殿  铜塔与供案',0,556,2.42)
    for y,z in ((582,2.94),(609,3.14)):inst(o,0,y,z)

def banks():
    m=Mesh()
    # 后围墙、东西侧门。西口可经方一桥进入。
    def wall(x,y,l,z,a=0):
        with m.at(x,y,z,a):
            m.box(p.brick,0,0,.157,l,.584,1.02)
            m.box(och,0,0,1.729,l,.455,2.42)
            for z,w,d,mat in [(2.886,l,.563,p.brick),(2.974,l,.751,dressed),(3.066,l,.94,jade)]:
                m.box(mat,0,0,z,w,d,.096)
            m.tube(yellow,(-l/2,0,3.274),(l/2,0,3.274),.096,7)
            for x in repeat(-l/2,l/2,round(l/.245)):
                for u in (-1,1):m.tube(jade,(x,0,3.206),(x,u*.48,3.064),.07,6)
    wall(0,618.,82.,2.42)
    for s in (-1,1):
        wall(40.67*s,593.01,50.,2.42,pi/2)
        wall(43.36*s,551.36,14.23,G,pi/2)
        wall(43.36*s,565.124,4.124,G,pi/2)
        with m.at(43.36*s,560.767,G,pi/2):
            p._line(m,0,0,4.588,0,3.167,1,style='void')
            p._vault(m,5.824,2.091,3.512,.835,green,yellow,.42)
    # 方一桥西接三潭印月。两端抬高，单孔石券桥下透水。
    p._slab(m,-56.63,560.76,G,25.62,4.38,.412,(stones[3],dressed))
    p._slab(m,-70,558.42,G+.008,4.911,8.706,-1.14,(stones[3],dressed))
    p._slab(m,-70,536.08,G,5.682,6.022,-1.134,(stones[3],dressed))
    steps(m,-70,532.049,3.6,1.229,G,3)
    def h(t):return 1.714+.964*sin(pi*t/38)
    arch(m,-70,546.604,4.036,15.048,10.78,-.42,2.02,.338,lambda v:h(v/.396+19),35,False)
    for i in range(38):
        y=539.08+.396*i;z=h(i+.5)
        m.box(dressed,-70,y+.198,z-.08,4.036,.399,.16)
        for s in (-1,1):
            x=-70+1.873*s
            m.tube(marble,(x,y,h(i)+.836),(x,y+.396,h(i+1)+.836),.076,7)
            m.tube(marble,(x,y,h(i)+.417),(x,y+.396,h(i+1)+.417),.061,7)
            if i%3==0:
                m.box(marble,x,y,h(i)+.487,.186,.198,1.)
                m.spin(marble,x,y,[(h(i)+.951,.141),(h(i)+1.119,.06)],7)
    part(m,'方一石桥  水口与宫墙')
    # 油松对植，花台围护。每组树共用三维枝叶网格。
    from flora.groves import _tree
    for i,(x,y,z,f) in enumerate([(15.,570.66,2.42,.76),(31.,591,2.42,.99),(13.63,597,2.42,.813),(34.,612.,2.42,1.24),
            (15.43,550.,G,.69),(31.61,563.,G,.74)]):
        for s in (-1,1):
            m=Mesh();m.spin(marble,0,0,[(0,1.112),(.26,1.123),(.315,1.244),(.414,1.23)],8,False)
            m.spin(wet,0,0,[(.406,1.113),(.441,1.123)],8)
            part(m,'植松池',x*s,y,z)
            ob=bpy.data.objects.new('庭松',_tree('pine',i%2,1));group(COL).objects.link(ob)
            ob.location=(CX+s*x,y,z+.382);ob.rotation_euler.z=R.random()*tau;ob.scale=(f,f,f)

def west_masonry():
    """独立石面，从拱券外弧随拱背高度逐层截取，错缝收至栏下缘石。"""
    m=Mesh();rng=Random(294)
    r=(5.39**2+2.44**2)/4.88
    def soffit(y):
        return 2.02-r+sqrt(max(0.,(r+.338)**2-y*y))+.004
    def crown(y):
        return 1.714+.964*cos(pi*y/15.048)-.175
    for side in [-1,1]:
        for i in range(10):
            low=-.205+i*.293;high=low+.285
            y=-7.515
            while y<7.51:
                end=min(y+rng.uniform(.773,1.23),7.514)
                if end>7.217:end=7.514
                mat=rng.choice(stones[:4]) if i else wet
                front=side*rng.uniform(2.003,2.008)
                def pair(t):
                    return (max(low,soffit(t)),min(high,crown(t)))
                n=12
                last=None
                for k in range(n+1):
                    yy=y+(end-y-.008)*k/n
                    a,b=pair(yy)
                    finish=last is not None and b-a<.001
                    if b-a<.001:
                        if last is None:
                            if k==n:continue
                            u,v=pair(yy+(end-y-.008)/n)
                            if v-u<=0:continue
                        mid=max(low,min(high,(a+b)*.5));a,b=mid-.0005,mid+.0005
                    idx=m.verts([(x,yy,z) for x,z in [(side*1.97,a),(front,a),(front,b),(side*1.97,b)]])
                    if last is not None:
                        for j in range(4):
                            f=(last+j,last+(j+1)%4,idx+(j+1)%4,idx+j)
                            m.face(mat,f if side<0 else f[::-1])
                    else:
                        face=(idx,idx+1,idx+2,idx+3)
                        m.face(mat,face if side>0 else face[::-1])
                    last=idx
                    if finish:break
                if last is not None:
                    face=(last,last+1,last+2,last+3)
                    m.face(mat,face if side<0 else face[::-1])
                y=end
    return part(m,'方一石桥  券背条石',-70,546.604,b=.0012)
