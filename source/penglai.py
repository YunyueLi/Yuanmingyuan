# SPDX-License-Identifier: GPL-3.0-or-later
"""福海蓬岛瑶台。参见 research/蓬岛瑶台.md，平面参考桥梁报告第 162–163 页。
模型内 X 为相对中轴进深线的偏距，Y、Z 保持工程坐标。"""
from craft import *
from random import Random
from math import tau, ceil
from atlas import terrain

CX=1009.
G=1.46
H=2.10
COL='15  蓬岛瑶台  '
SOUTH='镜中阁与南庑';NORTH='正殿与两偏';COURT='庭除与舟次';TOWER='临水楼台'
EAST='瀛海仙山';WEST='西北岛值房';BRIDGE='两折板桥';WOOD='石山与庭树'
u=Random(1744)
jade=material('蓬洲  绿琉璃釉','28685A',.32,0,8,.00063,.35,None,.32)
azur=material('蓬洲  霁蓝琉璃釉','25455C',.36,0,9,.00077,.48,None,.3)
amber=material('蓬洲  黄琉璃釉','CA862B',.31,0,8,.00067,.38,None,.33)
lime=material('蓬洲  蛎灰粉墙','D9CFB7',.76,0,4,.0042,.28)
brick=material('蓬洲  青砖山墙','797A74',.8,0,6,.007,.4)
pale=material('蓬洲  青灰石','AAA596',.62,0,4,.004,.39)
blue=material('蓬洲  石青彩画','1F4762',.38,0,24,.00028,.29)
vermilion=material('蓬洲  朱髹柱','9E3726',.38,0,16,.00041,.26,timber,.21)
cedar=material('蓬洲  柏木桥板','895E3F',.57,0,18,.0018,.61,(.1,1,1))
frost=material('蓬洲  亮槛假石','BFB19A',.58,0,6,.0038,.41)
canopy=material('蓬洲  桐油木','68402E',.43,0,12,.00086,.37,(.08,1,1))
chest=material('蓬洲  莲花红漆','7D2924',.39,0,21,.00036,.38,timber,.15)
fabr=material('蓬洲  菘蓝绢','516962',.78,0,26,.00053,.27)
def put(m,zone,name,x=0,y=0,z=0,a=0):
    return place(m.finish(COL+zone,name),CX+x,y,z,a)

def _strip(m,mat,rows,rev=False,smooth=True):
    prev=None
    for data in rows:
        line=list(data);base=m.verts(line)
        if prev is not None:
            for j in range(len(line)-1):
                ii=(prev+j,prev+j+1,base+j+1,base+j)
                m.face(mat,ii[::-1] if rev else ii,smooth)
        prev=base

def _slab(m,x,y,z,w,d,bot=0.,pave=flags,edge=True):
    m.box(mortar,x,y,(bot+z-.012)/2,w-.04,d-.04,z-bot-.012)
    n=round(w/.764);k=round(d/.764)
    for i in range(n):
        for j in range(k):
            a=x-w/2+i*w/n+.003;b=y-d/2+j*d/k+.003
            m.quad(u.choice(pave),(a,b,z),(a+w/n-.006,b,z),(a+w/n-.006,b+d/k-.006,z),(a,b+d/k-.006,z))
    if not edge:return
    for i in range(4):
        l,r=(w,d/2) if i%2==0 else (d,w/2)
        with m.at(x,y,0,i*pi*.5):
            n=ceil(l/1.56)
            for j in range(n):
                px=(j+.5-n/2)*l/n
                m.box(limestone,px,-r,z-.094,l/n-.004,.22,.185)
                layers=ceil((z-bot-.185)/.401)
                for k in range(layers):
                    h=(z-bot-.185)/layers
                    m.box(u.choice(stones) if z-(k+1)*h>.12 else wet,px,-r+.08,z-.185-(k+.5)*h,l/n-.005,.225,h-.005)

def _stairs(m,x,y,lo,hi,w,n,run=.36,angle=0.,cheek=True):
    with m.at(x,y,0,angle):
        # Inclined bedding under the stone joints, including both landings.
        m.quad(mortar,(-w/2,-.018,lo-.031),(w/2,-.018,lo-.031),
               (w/2,n*run+.018,hi-.031),(-w/2,n*run+.018,hi-.031))
        for i in range(n):
            h=(i+1)*(hi-lo)/n
            m.box(limestone if i%3 else frost,0,(i+.5)*run,lo+h/2-.062,w,run-.003,h+.124)
        if cheek:
            for side in [-1,1]:
                px=(w/2+.121)*side
                for i in range(n):
                    h=(i+1)*(hi-lo)/n
                    m.box(stones[2],px,(i+.5)*run,lo+h/2-.04,.241,run,h+.08)
                m.tube(pale,(px,0,lo+.111),(px,n*run,hi+.111),.154,8)

def _post(m,x,y,z,h,r=.145,col=vermilion):
    m.box(pale,x,y,z+.057,r*3.7,r*3.7,.119)
    m.spin(limestone,x,y,[(z+.11,r*1.77),(z+.144,r*1.78),(z+.194,r*1.43),(z+.231,r*1.35),(z+.249,r)],12)
    m.spin(col,x,y,[(z+.237,r),(z+.43*h,r*.985),(z+h,r*.879)],16)
    for level,rr,mat in ((.244,1.06,dark),(.276,1.048,ochre),(h-.69,.96,teal),(h-.63,.94,gold)):
        m.spin(mat,x,y,[(z+level,r*rr),(z+level+.037,r*rr)],12)

def _bracket(m,x,y,z,t=1):
    with m.at(x,y,z):
        for mat,high,w,d,h in ((ink,0,.26,.27,.132),(teal,.11,.46,.188,.092),(blue,.188,.18,.69,.125),(teal,.294,.83,.18,.112)):
            m.box(mat,0,0,t*high,t*w,t*d,t*h)
        for a in [-1,1]:
            m.box(ochre,.31*a*t,0,.39*t,.162*t,.182*t,.087*t)
            m.box(jade,0,.288*a*t,.286*t,.169*t,.16*t,.104*t)
            m.tube(teal,(0,0,.056*t),(0,.45*a*t,.389*t),.076*t,4)
            m.box(blue,0,.42*a*t,.42*t,.245*t,.185*t,.1*t)

def _paint(m,w,z):
    m.box(ink,0,0,z-.21,w,.24,.363)
    m.box(teal,0,0,z-.435,w,.188,.101)
    for sign in (-1,1):
        with m.at(a=0 if sign==1 else pi):
            m.box(blue,0,-.13,z-.214,w*.88,.035,.282)
            m.box(teal,0,-.152,z-.21,w*.546,.034,.183)
            for s in (-1,1):
                m.box(ochre,0,-.157,z-.21+s*.115,w*.714,.025,.016)
                for i in range(3):
                    x=(.287+i*.049)*w*s
                    m.quad(gold,(x-.085,-.159,z-.21),(x,-.16,z-.305),(x+.085,-.159,z-.21),(x,-.16,z-.112))
            m.tube(ochre,(0,-.163,z-.21),(0,-.179,z-.21),.083,8)
            m.tube(ink,(0,-.176,z-.21),(0,-.187,z-.21),.059,8)
            m.quad(gold,(-.043,-.188,z-.21),(0,-.188,z-.252),(.043,-.188,z-.21),(0,-.188,z-.166))

def _screen(m,w,h,col=red2,sill=.71,cross=False,cloth=False):
    """同一窗心两面可见，留出敞扇与内侧门枢。"""
    top=h-.50
    if sill>0:
        m.box(brick,0,0,sill/2,w,.204,sill)
        m.box(dark,0,0,sill,w,.246,.083)
        m.box(lime,0,0,sill*.5,w-.06,.216,sill*.712)
    m.box(col,0,0,top,w,.132,.079)
    n=4 if w>=2.5 else 3
    for i in range(n):
        with m.at((i+.5-n*.5)*w/n):
            b=w/n;z0=sill+.039
            if sill==0:
                z0=.839
                m.box(col,0,0,.42,b-.016,.084,.827)
                m.box(chest,0,0,.409,b-.09,.091,.548)
                m.box(ochre,0,0,.681,b-.094,.102,.016)
                m.box(ochre,0,0,.14,b-.094,.102,.019)
                m.box(dark,0,0,.741,b-.062,.114,.059)
            r=top-z0
            if cloth:m.box(paper,0,.041,z0+r/2,b-.026,.008,r-.012)
            for s in (-1,1):
                m.box(col,s*(b/2-.022),0,z0+r/2,.042,.083,r)
            for q in (.008,.99):m.box(col,0,0,z0+r*q,b,.08,.046)
            if cross:
                m.box(col,0,0,z0+r*.5,.029,.056,r)
                for k in (1,2,3):m.box(col,0,0,z0+r*k/4,b,.058,.029)
            else:
                for sign in (-1,1):
                    m.box(col,b*.271*sign,0,z0+.5*r,.028,.046,r)
                    for t in (.298,.37):
                        m.box(col,0,0,z0+(.5+t*sign)*r,b,.052,.028)
                    for t in (-1,1):
                        m.box(col,b*.36*t,0,z0+(.5+.212*sign)*r,b*.18,.052,.027)
                m.box(col,0,0,z0+.5*r,b,.046,.024)
                m.box(col,0,0,z0+.5*r,.026,.053,r*.592)

def _doors(m,w,h):
    for s in (-1,1):
        with m.at(s*(w/2-.215),0,0,-s*pi/2):
            with m.at(-s*(w/2-.18)/2):
                b=w/2-.178
                m.box(chest,0,0,(h-.51)/2,b,.091,h-.53)
                for k in (-1,1):
                    m.box(vermilion,(b*.5-.064)*k,0,(h-.51)/2,.115,.129,h-.51)
                for z in (.16,h-.703,(h-.51)*.44):
                    m.box(vermilion,0,0,z,b,.135,.118)
                for z in (.29,1.021,h-.815):
                    for t in range(4):
                        x=(t-1.5)*b*.235
                        m.tube(bronze,(x,-.08,z),(x,.08,z),.029,8)
                for j in (-1,1):
                    m.tube(bronze,(0,.065*j,1.19),(0,.094*j,1.19),.127,12)
                    m.line(gold,[(.079*cos(i*tau/12),.126*j,1.112+.079*sin(i*tau/12)) for i in range(13)],.009,5)

def _line(m,x,y,w,z,h,n,a=0,style='sash',openings=(),col=red2,big=False,lit=False,doors=()):
    """Column grid with per-bay infill. y points into the room."""
    pitch=w/n
    with m.at(x,y,z,a):
        for j in range(n+1):
            p=(j-n*.5)*pitch
            _post(m,p,0,0,h,.184 if big else .137)
            _bracket(m,p,0,h)
        for i in range(n):
            with m.at((i+.5-n*.5)*pitch):
                _paint(m,pitch,h)
                if big:_bracket(m,0,0,h,.91)
                if i in openings or style=='void':
                    if i in doors:_doors(m,pitch,h)
                elif style=='wall':
                    m.box(lime,0,0,(h-.48)/2,pitch,.243,h-.475)
                    m.box(brick,0,0,.31,pitch,.255,.62)
                else:
                    _screen(m,pitch-.202,h,col,.0 if style=='leaf' else .689,cloth=lit)

def _rail(m,x,y,w,z,a=0,col=chest,h=.897,n=None):
    n=n or ceil(w/1.83);pitch=w/n
    with m.at(x,y,z,a):
        for j in range(n+1):
            t=pitch*(j-n/2)
            m.box(col,t,0,h/2,.112,.12,h)
            m.box(ochre,t,0,h-.065,.113,.125,.048)
            m.spin(col,t,0,[(h-.015,.09),(h+.047,.092),(h+.135,.049),(h+.15,.019)],8)
        for p in (.129,.47,.793):
            m.box(col,0,0,p*h,w,.077,.061)
        m.box(col,0,0,.949*h,w,.108,.085)
        m.box(ochre,0,0,.893*h,w,.082,.017)
        for j in range(n):
            with m.at((j+.5-n*.5)*pitch):
                for s in (-1,1):
                    m.box(col,s*pitch*.19,0,h*.473,.045,.064,.666*h)
                    m.box(col,s*pitch*.35,0,h*.465,.033,.052,.482*h)
                    m.box(col,s*pitch*.266,0,.687*h,.19*pitch,.055,.043)
                    m.box(col,s*pitch*.266,0,.247*h,.19*pitch,.055,.043)
                for s in (-1,1):
                    m.tube(col,(0,0,.154*h),(.181*s*pitch,0,.462*h),.034,4)
                    m.tube(col,(.181*s*pitch,0,.462*h),(0,0,.793*h),.034,4)

def _vault(m,w,d,z,rise,mat,trim,hip=0.,closed=True,flair=.34):
    """卷棚截面曲率连续换向。前后坡用正交瓦垄，歇山两梢另起排山。"""
    W=w/2;D=d/2
    def lift(t):
        return rise*(.271*t+.729*(t*t/.77 if t<.77 else 1-(1-t)**2/.23))
    hipped=hip>0
    stop=hip/D if hipped else 0
    def hw(t):return W-min(hip,t*D)
    def roof(x,t):
        edge=min(1,max(0,1-(hw(t)-abs(x))/min(2.63,W)))
        return z+lift(t)+flair*edge**2.4*(1-t)**1.56
    def vec(e,x,t):
        if e==0:return (x,-D*(1-t),roof(x,t))
        return (x,-W+t*D,roof(hw(t),t))
    for i in range(4):
        e=i%2
        if e and not hipped:continue
        with m.at(a=i*pi*.5):
            full=D if e else W
            def avail(x):
                if e:return max(.001,min(stop,(D-abs(x))/D))
                return 1. if abs(x)<=W-hip else max(.001,(W-abs(x))/D)
            n=max(6,round(full*2/.232))
            def outline(depth):
                k=max(6,int(full))
                for j in range(5 if e else 13):
                    t=j*stop/4 if e else j/12
                    span=D*(1-t) if e else hw(t)
                    yield [(px,py,pz+depth) for px,py,pz in (vec(e,X,t) for X in repeat(-span,span,2*k))]
            _strip(m,mat,outline(-.012))
            _strip(m,canopy,outline(-.135),True)
            for j in range(n):
                x=(2*(j+.5)/n-1)*full;top=avail(x)
                if top<.015:continue
                N=max(2,round(12*top))
                def profile(t):
                    for offset,bump in ((-.061,-.024),(-.045,.045),(0,.073),(.045,.045),(.061,-.024)):
                        X,Y,Z=vec(e,x+offset,t)
                        yield X,Y,Z+bump
                border=(j<3 or j>=n-3 or e==1 and n<7)
                tilemat=trim if border else (u.choice(tile) if mat in tile else mat)
                if not border and trim!=mat:
                    low=min(.47, .62/D)
                    _strip(m,trim,(profile(t) for t in repeat(0,min(low,top),3)))
                    if top>low:_strip(m,tilemat,(profile(t) for t in repeat(low,top,max(2,N-2))))
                else:_strip(m,tilemat,(profile(t) for t in repeat(0,top,N)))
                X,Y,Z=vec(e,x,0)
                m.tube(trim,(x,Y-.105,Z),(x,Y+.098,Z),.078,9)
                m.tube(ochre if trim in (amber,jade) else ridge,(x,Y-.114,Z),(x,Y-.107,Z),.046,7)
                if j<n-1:
                    xx=x+full/n
                    m.quad(trim,(xx-.054,Y-.071,Z-.012),(xx,Y-.085,Z-.122),(xx+.054,Y-.071,Z-.012),(xx,Y-.071,Z))
                if j%2==0:
                    def below(t):
                        X,Y,Z=vec(e,x,t)
                        return X,Y,Z-.207
                    m.tube(chest,below(0),below(min(.39,top)),.081,7)
                    m.tube(teal,(x,Y-.017,Z-.207),(x,Y+.08,Z-.207),.079,7)
            for below,rr,mc in ((.107,.085,red),(.202,.046,teal),(.267,.052,blue)):
                m.line(mc,[(x,y,h-below) for x,y,h in (vec(e,x,0) for x in repeat(-full,full,18))],rr,7)
            if e:continue
            for s in (-1,1):
                edge=[(s*hw(t),-D*(1-t),roof(hw(t),t)+.086) for t in repeat(0,1,16)]
                xx,yy,zz=edge[0]
                m.line(trim,[(xx+s*.082,yy-.245,zz+.147),(xx+s*.043,yy-.084,zz+.05)]+edge,.118,8)
                m.line(mat,[(x,y,h-.129) for x,y,h in edge],.111,8)
                m.spin(trim,xx,yy,[(zz,.118),(zz+.097,.139),(zz+.245,.056),(zz+.361,.009)],7)
                for j in range(1,4):
                    x,y,h=edge[j]
                    m.spin(trim,x,y,[(h+.066,.057),(h+.212,.081),(h+.291,.027)],7)
                if closed:
                    X=s*(W-hip-.097)
                    lines=[]
                    for t in repeat(stop,1.,11):
                        y=-D*(1-t)
                        lines.append([(X,y,z-.34),(X,y,roof(X,t)-.047)])
                    _strip(m,brick if hip else lime,lines,s==1,False)
                    m.line(teal,[(X+s*.025,y,h-.236) for x,y,h in edge if abs(x)<=W-hip+.01],.085,8)
                    if hip:
                        if s>0:
                            m.tube(red,(X,-D*(1-stop),z+.24),(X,0,z+rise-.18),.079,7)
                            m.tube(blue,(X,-D*(1-stop),z+.225),(X,0,z+.225),.096,7)
    for s in (-1,1):
        m.box(ink,0,s*(D-.741),z-.355,w-.621,.29,.33)
        m.box(teal,0,s*(D-.752),z-.579,w-.598,.315,.093)
    m.box(canopy,0,0,z+rise-.28,w-hip*2,.291,.327)

def _gable(zone,name,x,y,z,w,d,rise,mat,trim,hip=0.,a=0,flair=.34):
    m=Mesh()
    _vault(m,w,d,z,rise,mat,trim,hip,flair=flair)
    return put(m,zone,name,x,y,0,a)

def _ceiling(m,x,y,z,w,d,n,k,rich=True):
    """明间与次间各自收口，未遮住外廊的檐底。"""
    with m.at(x,y,z):
        for j in range(n+1):
            m.box(ink,(j/n-.5)*w,0,.023,.19,d+.16,.214)
        for j in range(k+1):
            m.box(blue if rich else dark,0,(j/k-.5)*d,.031,w,.197,.216)
        for i in range(n):
            for j in range(k):
                a=w/n;b=d/k
                with m.at((i+.5-n*.5)*a,(j+.5-k*.5)*b):
                    m.box(teal if rich else canopy,0,0,.14,a-.02,b-.02,.087)
                    if not rich:continue
                    for s in (-1,1):
                        m.box(ochre,s*(a/2-.166),0,.096,.031,b-.303,.044)
                        m.box(ochre,0,s*(b/2-.166),.096,a-.303,.031,.044)
                    m.spin(ink,0,0,[(.073,.167),(.102,.165)],8)
                    for p in range(8):
                        with m.at(a=pi*p*.25):
                            m.quad(ochre,(.02,0,.071),(.097,.026,.071),(.147,0,.071),(.097,-.026,.071))

def _lamp(m,x,y,z):
    m.tube(bronze,(x,y,z),(x,y,z-.259),.012,6)
    m.spin(amber,x,y,[(z-.43,.137),(z-.329,.218),(z-.271,.09),(z-.231,.04)],10)
    m.spin(silk,x,y,[(z-.814,.15),(z-.59,.235),(z-.397,.169)],10)
    for i in range(10):
        a=i*tau/10
        m.line(red2,[(x+r*cos(a),y+r*sin(a),z-h) for h,r in ((.81,.151),(.59,.236),(.396,.17))],.011,5)
    m.spin(ochre,x,y,[(z-.869,.091),(z-.808,.19),(z-.772,.167)],10)
    m.spin(red,x,y,[(z-1.131,.032),(z-1.10,.046),(z-.87,.009)],8)

def _sign(zone,text,x,y,z,width,a=0):
    """匾框与文字单列，供 inscription.build 后续逐字校正。"""
    import os
    from inscription import face
    paths=[os.getenv('YMY_FONT',''),'/System/Library/Fonts/STHeiti Medium.ttc',
           '/System/Library/Fonts/STHeiti Light.ttc','C:/Windows/Fonts/simsun.ttc',
           '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc']
    path=next((p for p in paths if os.path.isfile(p)),None) or face()
    if not path:raise RuntimeError('蓬岛瑶台额字需要中文字体，请将 YMY_FONT 设为本机繁体楷书字体文件路径。')
    m=Mesh()
    m.box(ochre,0,0,0,width,.087,width*.303)
    m.box(blue,0,-.057,0,width-.071,.057,width*.303-.065)
    for s in (-1,1):
        m.box(gold,0,-.088,s*(width*.153-.065),width-.102,.014,.009)
        m.box(gold,(width*.5-.065)*s,-.088,0,.009,.014,width*.303-.121)
    put(m,zone,text+'  额框',x,y,z,a)
    txt=bpy.data.curves.new('匾字轮廓','FONT')
    txt.body=text.translate(str.maketrans('镜阁岛瑶台随畅楼报','鏡閣島瑤臺隨暢樓報'))[::-1]
    txt.align_x='CENTER';txt.align_y='CENTER'
    txt.font=bpy.data.fonts.load(path,check_existing=True)
    txt.size=width/(max(4,len(text))+.86)
    txt.extrude=.007;txt.resolution_u=3
    o=bpy.data.objects.new('匾字',txt)
    g=group(COL+zone);g.objects.link(o)
    mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(txt)
    mesh.name='岛额  '+text;mesh.materials.append(gold)
    ob=bpy.data.objects.new(mesh.name,mesh);g.objects.link(ob)
    ob.location=(CX+x+.091*sin(a),y-.091*cos(a),z);ob.rotation_euler=(pi/2,0,a)

def _point(m,x,y,z,n,r,h,mat,trim):
    """正多边形角梁，翼角略高于各面中心。"""
    D=r*cos(pi/n);W=r*sin(pi/n)
    with m.at(x,y,z):
        for i in range(n):
            with m.at(a=tau*i/n):
                def p(q,t,off=0):
                    return (q*W*(1-t),-D*(1-t),h*(.29*t+.71*t*t)+.53*abs(q)**3*(1-t)**1.55+off)
                def data(off):
                    return [[p(q,t,off) for q in repeat(-1,1,12)] for t in repeat(0,.99,12)]
                _strip(m,mat,data(-.008))
                _strip(m,red2,data(-.145),True)
                _strip(m,trim,[[p(q,t,.002) for q in repeat(-1,1,12)] for t in (0,.086,.154)])
                for k,mc in ((-.221,teal),(-.134,red),(-.058,trim)):
                    m.line(mc,[p(q,0,k) for q in repeat(-1,1,14)],.067,7)
                N=round(2*W/.205)
                for j in range(N):
                    q=(j+.5)*2/N-1
                    def ribs(t):
                        return [p(q+dx/W,t,dh) for dx,dh in ((-.054,-.011),(0,.07),(.054,-.011))]
                    _strip(m,mat,(ribs(t) for t in repeat(.15,.96,9)))
                    _strip(m,trim,(ribs(t) for t in repeat(0,.15,2)))
                    m.tube(trim,p(q,-.015),p(q,.034),.068,8)
                    if j%2==1:m.tube(ink,p(q,0,-.2),p(q,.55,-.224),.075,7)
                m.line(trim,[p(1,-.079,.349),p(1,-.03,.158)]+[p(1,t,.081) for t in repeat(0,.986,16)],.126,9)
                m.line(ochre,[p(1,t,.193) for t in repeat(0,.97,16)],.026,6)
                m.line(red,[p(1,t,-.115) for t in repeat(0,.99,12)],.121,8)
                X,Y,Z=p(1,-.079,.255)
                m.spin(trim,X,Y,[(Z,.114),(Z+.113,.128),(Z+.235,.026)],8)
                m.tube(bronze,(X,Y,Z-.055),(X,Y,Z-.71),.013,6)
                m.spin(bronze,X,Y,[(Z-.884,.091),(Z-.766,.068),(Z-.726,.041),(Z-.691,.023)],10)
                m.spin(gold,X,Y,[(Z-.948,.018),(Z-.888,.025)],8)
        m.spin(trim,0,0,[(h-.13,.31),(h+.16,.255),(h+.242,.347),(h+.377,.208)],14)
        m.spin(gold,0,0,[(h+.355,.147),(h+.433,.217),(h+.605,.128),(h+.721,.031)],16)

def _forecourt():
    m=Mesh()
    _slab(m,0,154.75,G,40.8,47.5,-.49)
    for s in (-1,1):
        for i in range(12):
            m.box(stones[i%5],s*(2.32+i*1.515),130.817,.334,1.505,.617,1.28)
    # Top landing ends at y=131. Sixteen-centimetre risers descend into the lake.
    _stairs(m,0,126.61,-.30,G,3.67,11,.393)
    for s in (-1,1):
        for i in (0,4,8,11):
            x=2.057*s;y=126.65+.39*i;z=.16*i
            m.box(pale,x,y,z+.244,.303,.327,.768)
            m.spin(limestone,x,y,[(z+.614,.213),(z+.685,.209),(z+.774,.138),(z+.845,.057)],9)
        m.tube(frost,(2.057*s,126.55,.445),(2.057*s,131.,2.229),.097,9)
    # Spaced threshold stones, with the centre reserved for passage.
    for j in range(15):
        m.box(limestone,0,138.73+.961*j,G+.013,2.39,.949,.049)
    for s in (-1,1):
        _slab(m,s*6.24,144.2,G+.119,4.62,2.61,G-.155,(pale,limestone))
        for x in (-1.17,0,1.17):
            px=s*6.24+x
            m.spin(porcelain,px,144.2,[(G+.126,.211),(G+.198,.236),(G+.529,.306),(G+.615,.329),(G+.631,.307)],13)
            m.spin(dark,px,144.2,[(G+.632,.296),(G+.651,.299)],12)
            for k in range(19):
                a=tau*k*.382;d=u.uniform(.21,.532);h=u.uniform(.185,.478)
                with m.at(px,144.2,G+.65,a):
                    _strip(m,jade if k%3 else green,[[(d*t,-.084*sin(pi*t),h*(1.44*t-.61*t*t)),(d*t,0,h*(1.53*t-.58*t*t)),(d*t,.084*sin(pi*t),h*(1.44*t-.61*t*t))] for t in (.008,.31,.677,.986)])
                    if k%4==0:
                        m.tube(green,(0,0,0),(d*.46,0,h+.23),.009,5)
                        for q in range(5):
                            with m.at(d*.46,0,h+.23,tau*q/5):
                                m.quad(chest,(0,0,0),(.055,-.042,.037),(.089,0,.083),(.054,.044,.037))
    put(m,COURT,'中台  湖石条基、前庭方砖及南水阶')
    m=Mesh()
    for s in (-1,1):
        x=12*s
        _line(m,x,132.3,14.4,G,3.09,4,style='sash',col=green)
        _line(m,x,137.1,14.4,G,3.09,4,pi,'leaf',(1,),red2)
        _line(m,s*19.2,134.7,4.8,G,3.09,2,s*pi/2,'wall')
        _ceiling(m,x,134.7,G+3.16,14.4,4.8,8,3,False)
        _gable(SOUTH,'两庑  绿琉璃剪边',x,134.7,5.04,14.37,6.25,1.407,jade,amber,flair=.1)
        for j in range(4):
            px=x+(j-1.5)*3.6
            m.box(ink,px,134.7,4.557,.197,5.72,.27)
            if j%2:_lamp(m,px,131.936,4.449)
    _line(m,0,132.3,9.6,G,3.41,3,style='leaf',openings=(1,),col=green,big=True)
    _line(m,0,137.1,9.6,G,3.41,3,pi,'sash',(1,),blue,True,False,(1,))
    _ceiling(m,0,134.7,G+3.461,9.6,4.8,6,3)
    for s in (-1,1):
        m.box(blue,4.788*s,134.7,4.89,.27,5.67,.5)
        _lamp(m,1.923*s,131.989,4.711)
        m.box(teal,1.642*s,134.7,4.858,.269,5.92,.304)
        m.box(ink,4.82*s,134.7,5.023,.269,6.16,.286)
    put(m,SOUTH,'南门三楹  青槛窗、绿隔扇及南庑')
    _gable(SOUTH,'镜中阁  绿地黄剪边',0,134.7,5.361,9.737,6.93,1.676,jade,amber,flair=.156)
    _sign(SOUTH,'镜中阁',0,131.854,4.63,2.17)
    m=Mesh()
    # The small red cross-lattice belvedere is set over the single middle bay.
    for j in range(4):
        with m.at(0,134.7,0,j*pi*.5):
            with m.at(0,-1.53):
                m.box(ink,0,0,6.542,3.085,.192,1.18)
                m.box(teal,0,0,7.069,3.208,.225,.153)
                m.box(ochre,0,0,7.16,3.213,.237,.049)
                with m.at(0,0,7.102):
                    _screen(m,2.875,1.884,vermilion,.021,True,True)
                _post(m,1.53,0,6.97,2.024,.102)
                _paint(m,3.07,8.979)
                for x in (-1.49,-.51,.51,1.49):
                    _bracket(m,x,0,8.987,.732)
    _ceiling(m,0,134.7,9.213,3.21,3.21,2,2)
    put(m,SOUTH,'镜中阁  当心间红十字窗及四攒斗栱')
    _gable(SOUTH,'镜中阁  歇山小顶',0,134.7,9.376,4.832,4.263,1.518,tile[1],jade,1.045,flair=.453)

def _rooms():
    m=Mesh()
    _slab(m,0,166.25,H,23.2,22.89,G-.05,(flags[1],flags[3],flags[0]))
    for x in (-5.83,0,5.83):
        _stairs(m,x,153.37,G,H,3.9 if not x else 2.77,4,.362)
    for s in (-1,1):
        _stairs(m,13.06*s,174.33,G,H,2.677,4,.365,pi/2*s)
    # Seven bays and a projecting five-bay portico. The inner middle bay is left open.
    _line(m,0,161.35,22.4,H,4.5,7,style='leaf',openings=(1,3,5),col=red2,big=True,lit=True)
    _line(m,0,176.84,22.4,H,4.5,7,pi,'sash',(),green,True)
    _line(m,0,155.87,16.,H,3.82,5,style='void',big=True)
    for s in (-1,1):
        _line(m,s*11.2,169.095,15.49,H,4.5,4,pi*.5*s,'sash',(3 if s==1 else 0,),green,True,True)
        _line(m,8*s,158.61,5.48,H,3.82,2,pi*.5*s,'void')
        _rail(m,5.23*s,154.94,2.84,H,0,chest,.81)
        _rail(m,9.59*s,154.94,3.52,H,0,chest,.81)
        _rail(m,11.436*s,163.176,16.25,H,pi*.5,chest,.81)
        for y in (157.5,159.7):
            m.box(ink,s*8.,y,6.039,.225,.182,.44)
    _ceiling(m,0,169.1,H+4.445,22.4,15.49,14,9)
    _ceiling(m,0,158.61,H+3.92,16.,5.48,10,4)
    for i in range(8):
        x=(i-3.5)*3.2
        _post(m,x,169.1,H,4.5,.171)
        _bracket(m,x,169.1,H+4.497)
        m.box(ink,x,169.1,6.413,.28,16.296,.322)
        if 0<i<7:
            m.box(teal,x,158.47,5.899,.271,6.008,.27)
    for x in (-6.4,-3.2,3.2,6.4):_lamp(m,x,155.84,5.605)
    for x in (-4.8,4.8,-9.6,9.6):
        for y in (163.33,173.2):_lamp(m,x,y,6.32)
    for i in range(7):
        with m.at((i-3)*3.2,169.1,H+4.50):_paint(m,3.2,0)
    put(m,NORTH,'蓬岛瑶台  七楹、五间抱厦及三出踏跺')
    _sign(NORTH,'蓬岛瑶台',0,155.212,5.379,2.601)
    _gable(NORTH,'前殿  卷棚霁蓝黄剪边',0,164.768,7.038,23.17,8.648,2.51,azur,amber,flair=.14)
    _gable(NORTH,'后殿  卷棚蓝瓦',0,173.433,7.038,23.168,8.645,2.47,azur,azur,flair=.14)
    _gable(NORTH,'抱厦  卷棚歇山绿剪边',0,157.902,6.394,18.42,6.28,1.822,tile[1],jade,1.285)
    m=Mesh()
    # Side passages are independent of the rooms. West passage leads to the NW ferry bridge.
    for s in (-1,1):
        _line(m,s*16.17,176.84,6.982,G,3.30,2,pi,'sash',col=green)
        _line(m,s*19.66,173.38,6.931,G,3.30,3,s*pi/2,'void')
        _line(m,s*16.17,169.92,6.98,G,3.30,2,0,'wall')
        _ceiling(m,s*16.17,173.38,4.86,6.98,6.92,4,4,False)
        _gable(NORTH,'后廊  卷棚布瓦',s*16.17,173.38,5.27,7.49,8.47,1.615,tile[3],jade,flair=.11)
        if s==1:_rail(m,20.182,173.381,7.74,G,pi*.5)
    _line(m,16.22,159.42,6.46,G,3.27,2,style='leaf',openings=(0,))
    for a in (-1,1):
        _line(m,16.22+3.23*a,164.67,10.5,G,3.27,3,pi*.5*a,'sash',(1,),red2,lit=a==1)
    _ceiling(m,16.22,164.67,4.824,6.46,10.51,4,6,False)
    put(m,NORTH,'随安室及西北穿廊')
    _gable(NORTH,'随安室  东偏布瓦',16.222,164.68,5.246,11.01,7.89,1.981,tile[2],jade,0,pi*.5,.141)
    _sign(NORTH,'随安室',14.59,159.229,4.401,1.636)
    _square_lookout()
    _fittings()

def _fittings():
    m=Mesh()
    # The short screen stands clear of the central cross passage.
    _slab(m,0,172.68,H+.16,6.45,3.48,H-.102,(flags[0],flags[1]),False)
    for k in range(-2,3):
        a=-.32 if k>=2 else .32 if k<=-2 else 0.
        with m.at(1.001*k,173.891-.161*int(k!=0)-.26*int(abs(k)>1),H+.161,a):
            h=2.845-abs(k)*.168
            m.box(dark,0,0,h/2,.985,.099,h)
            m.box(ochre,0,0,h*.532,.873,.115,h*.812)
            m.box(fabr,0,0,h*.532,.816,.128,h*.783)
            for sign in (-1,1):
                m.box(wood,sign*.475,0,.108,.084,.526,.205)
                m.box(ochre,sign*.48,0,h+.05,.085,.092,.191)
                for j in range(8):
                    x=.17*sin(1.97*j+.65*k)
                    with m.at(x,.072*sign,.61+j*.202):
                        m.line(ochre,[(.044*t,0,.076*sin(t*.94+j)) for t in range(-4,5)],.009,5)
    # Low timber daybed, tea stand, ceramics and two rows of folding tables.
    def table(x,y,z,w,d,h,soft=False):
        m.box(canopy,x,y,z+h-.065,w,d,.132)
        m.box(dark,x,y,z+h-.158,w-.165,d-.143,.105)
        if soft:m.box(fabr,x,y,z+h+.056,w-.114,d-.126,.108)
        for a in (-1,1):
            for b in (-1,1):
                px=x+a*(w/2-.096);py=y+b*(d/2-.094)
                m.box(canopy,px,py,z+h/2,.106,.096,h)
                m.box(bronze,px,py,z+.049,.114,.108,.092)
                m.tube(wood,(px,py,z+h-.395),(px-.211*a,py,z+h-.18),.042,4)
    table(0,172.757,H+.165,2.71,1.21,.52,True)
    m.box(red2,0,173.265,H+1.079,2.66,.121,.818)
    for s in (-1,1):m.box(chest,s*1.282,172.806,H+.986,.117,1.044,.483)
    table(0,171.42,H+.16,1.855,.571,.527)
    for x in (-.65,.23,.388):
        m.spin(porcelain,x,171.412,[(H+.69,.045),(H+.72,.052),(H+.793,.073),(H+.808,.077)],14)
        m.spin(dark,x,171.412,[(H+.809,.067),(H+.818,.069)],14)
    for s in (-1,1):
        for j in range(3):
            x=s*(5.018+j*2.139)
            table(x,172.657,H,1.56,.629,.772)
            table(x,171.691,H,.658,.458,.432,True)
            m.spin(porcelain,x,172.706,[(H+.776,.093),(H+.961,.135),(H+1.085,.106),(H+1.142,.057),(H+1.283,.063)],16)
    put(m,NORTH,'北次间  床榻、折屏与宴几')

def _square_lookout():
    # The square tower is separate from the long flat terrace in front.
    x=-16.124;y=164.376
    m=Mesh()
    _slab(m,x,y,G+.142,7.363,7.543,G-.075,(flags[0],flags[2]))
    for j in range(4):
        with m.at(x,y,0,j*pi/2):
            _line(m,0,-2.716,5.432,G+.14,3.10,2,style='sash' if j else 'leaf',openings=() if j else (0,),col=green)
            m.box(blue,0,-3.075,4.821,6.538,.207,.409)
            m.box(chest,0,-3.142,5.068,6.446,.277,.178)
            _rail(m,0,-3.098,6.196,5.148,h=.745)
            _post(m,2.315,-2.315,5.128,2.74,.119)
            m.box(red,0,-2.315,5.689,4.628,.15,1.114)
            with m.at(0,-2.315):
                _paint(m,4.634,7.88)
                for px in (-2.302,-.795,.795,2.302):_bracket(m,px,0,7.88)
                with m.at(0,0,6.178):_screen(m,4.578,1.683,green,.013,True)
    _ceiling(m,x,y,4.85,6.42,6.42,4,4)
    m.box(wood,x,y,5.076,6.42,6.42,.125)
    _ceiling(m,x,y,8.002,4.962,4.962,3,3)
    _point(m,x,y,8.35,4,4.33,2.85,jade,tile[1])
    # Interpreted copper weather vane, not a copy of the Wanfang finial.
    with m.at(x,y,11.701,-.27):
        m.tube(bronze,(0,0,0),(0,0,.78),.026,8)
        m.spin(ochre,0,0,[(.68,.07),(.77,.12),(.87,.062)],9)
        m.line(gold,[(0,0,.736),(.147,0,.882),(.196,0,1.068),(.304,0,1.107)],.049,6)
        m.tube(ochre,(.292,0,1.1),(.423,0,1.073),.061,6,.002)
        for sig in (-1,1):
            for i in range(7):
                p=(.064-.063*i,0,.816)
                q=(-.147-.068*i,sig*(.271+.054*i),1.36-.034*i)
                m.tube(ochre if i%2 else gold,p,q,.062,5,.012)
            for j in range(3):
                m.line(gold,[(-.086,0,.746),(-.368,j*sig*.063,.624),(-.812,j*sig*.069,.707+j*.037),(-1.05,j*sig*.087,.86+j*.049)],.024,6)
    put(m,NORTH,'日日平安报好音  二层方亭及铜风旗')
    _sign(NORTH,'日日平安报好音',x,161.4,4.336,3.028)

def _towers():
    for s in (-1,1):
        m=Mesh()
        east=s==1
        q=16.119*s
        low=G
        upper=5.085 if east else 4.411
        y=150.921
        size=10.698 if east else 13.384
        start=y-size*.5
        end=y+size*.5
        bays=3 if east else 4
        # Stairs along the court-side elevation fit between the windows and the garden.
        for j in (-1,1):
            _line(m,q+3.207*j,y,size,low,upper-low-.172,bays,j*pi*.5,'sash',
                  (1,) if j==-s else (),green,lit=j==s)
            _line(m,q,y+j*size*.5,6.413,low,upper-low-.172,2,0 if j<0 else pi,'wall')
        _ceiling(m,q,y,upper-.288,6.612,size,4,2*bays,False)
        _slab(m,q,y,upper,7.77,size+.805,upper-.319,(flags[0],flags[1]))
        # The outer stairs enter the side of the terrace, through a gap in the railing.
        run=.307;steps=round((upper-low)/.173)
        sy=146.998
        sx=s*11.096
        _stairs(m,sx,sy-steps*run,low,upper,1.72,steps,run)
        _slab(m,sx,sy+1.207,upper,2.416,2.414,low-.042,(flags[0],flags[1]))
        for j in (-1,1):
            xx=sx+j*.977
            if j==-s:_rail(m,xx,sy+1.208,2.424,upper,pi*.5)
            for delta,k in ((.114,.056),(.875,.052),(.953,.064)):
                m.tube(chest,(xx,sy-steps*run,low+delta),(xx,sy,upper+delta),k,7)
            for i in range(0,steps+1,3):
                m.box(chest,xx,sy-(steps-i)*run,low+(upper-low)*i/steps+.48,.084,.092,.917)
        _rail(m,sx,sy+2.422,2.345,upper)
        for j in (-1,1):_rail(m,q,y+j*(size/2+.31),7.62,upper)
        _rail(m,q+s*3.777,y,size+.641,upper,pi*.5)
        for y0,y1 in ((start-.33,sy),(sy+2.421,end+.33)):
            _rail(m,q-s*3.777,(y0+y1)*.5,y1-y0,upper,pi*.5)
        if east:
            for j in (-1,1):
                _line(m,q+2.378*j,y,size,upper,3.156,bays,j*pi*.5,'leaf' if j<0 else 'sash',
                      (0,1) if j<0 else (),vermilion,lit=j>0)
                _line(m,q,y+j*size*.5,4.755,upper,3.156,2,0 if j<0 else pi,'wall')
            _ceiling(m,q,y,upper+3.316,4.956,size,3,6)
            _gable(TOWER,'畅襟楼  临水卷棚歇山',q,y,upper+3.659,12.658,7.014,1.98,tile[0],jade,1.312,pi*.5)
            _sign(TOWER,'畅襟楼',q-2.63,y,upper+2.73,2.147,-pi*.5)
        else:
            _sign(TOWER,'神洲三岛',q+3.47,y,upper-.59,2.461,pi*.5)
        put(m,TOWER,'畅襟楼  临水书楼' if east else '神洲三岛  西侧平顶望台')
    m=Mesh()
    # Short runs of wall along the west low platform and east side passage.
    for s in (-1,1):
        for a,b in (((138.,143.99),(157.664,160.772),(168.08,172.204)) if s<0 else ((138.,139.302),(141.502,145.334),(156.671,159.423))):
            with m.at(19.797*s,(a+b)/2,G,pi/2):
                m.box(brick,0,0,.366,b-a,.387,.734)
                m.box(lime,0,0,1.398,b-a,.33,1.456)
                m.box(tile[3],0,0,2.135,b-a,.525,.134)
                m.box(ridge,0,0,2.236,b-a,.231,.079)
                for i in range(ceil((b-a)/.21)):
                    x=i*.21-(b-a)/2+.069
                    m.tube(tile[0],(x,-.29,2.199),(x,.29,2.199),.066,7)
    _rail(m,-19.819,175.94,3.014,G,pi*.5)
    _rail(m,0,178.32,39.666,G)
    put(m,TOWER,'东西两侧  白粉墙及北栏杆')

def _bridge(nodes,name):
    """Mitered timber deck. Paired guard rails share their vertices at each bend."""
    m=Mesh()
    def joint(i):
        v=[]
        for j in (i-1,i):
            if j<0 or j>=len(nodes)-1:continue
            x,y,z=nodes[j]
            v.append(Vector((nodes[j+1][0]-x,nodes[j+1][1]-y,0)).normalized())
        bis=(v[0]+v[-1]).normalized()
        return Vector((-bis.y,bis.x,0))/bis.dot(v[0])
    def p(i,t,s,z=0):
        return Vector(nodes[i]).lerp(Vector(nodes[i+1]),t)+joint(i).lerp(joint(i+1),t)*s+Vector((0,0,z))
    for i in range(len(nodes)-1):
        a=Vector(nodes[i]);b=Vector(nodes[i+1]);span=(b-a).length
        n=round(span/.219)
        # A thin, recessed under-deck keeps walking samples out of board joints.
        m.quad(dark,p(i,0,-1.,-.102),p(i,1,-1.,-.102),p(i,1,1.,-.102),p(i,0,1.,-.102))
        for j in range(n):
            t0=(j+.013)/n;t1=(j+.987)/n
            pts=[p(i,t,s,z) for z in (0,-.094) for t,s in ((t0,-1.035),(t1,-1.035),(t1,1.035),(t0,1.035))]
            idx=m.verts(pts)
            for face in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
                m.face(cedar,tuple(idx+t for t in face))
        for col in (-.802,.0,.802):
            m.tube(dark,p(i,0,col,-.188),p(i,1,col,-.188),.157,6)
        n=round(span/1.635)
        for k in range(n+int(i==len(nodes)-2)):
            t=k/n
            for s in (-1,1):
                x,y,z=p(i,t,s*.909)
                m.box(chest,x,y,z+.478,.124,.125,1.067)
                m.spin(amber,x,y,[(z+.983,.075),(z+1.054,.09),(z+1.119,.03)],8)
                if k%2==0 or k==n:
                    x,y,z=p(i,t,s*.739)
                    m.tube(dark,(x,y,-2.334),(x,y,z-.306),.142,9)
            if k%2==0 or k==n:
                m.tube(dark,p(i,t,-1.114,-.384),p(i,t,1.114,-.384),.124,7)
        for s in (-1,1):
            for h,r,mc in ((.153,.058,chest),(.441,.042,chest),(.779,.047,chest),(.891,.064,vermilion),(.862,.022,ochre)):
                m.tube(mc,p(i,0,s*.909,h),p(i,1,s*.909,h),r,6)
            for j in range(n):
                for t0,t1,h0,h1 in ((.31,.31,.125,.79),(.689,.689,.125,.79),(.31,.5,.44,.779),(.5,.689,.779,.44),(.31,.5,.44,.153),(.5,.689,.153,.44)):
                    m.tube(red,p(i,(j+t0)/n,s*.909,h0),p(i,(j+t1)/n,s*.909,h1),.028,5)
    put(m,BRIDGE,name)
WEST_NODES=[(-20.4,173.4,G),(-25.1,173.4,1.557),(-31.,179.2,1.679),(-35.,179.2,1.756),(-40.,184.6,1.90)]
EAST_NODES=[(20.4,140.4,G),(30.3,140.4,G),(34.9,145.3,G),(39.7,145.3,G),(42.4,148.,G)]

def _east_isle():
    _bridge(EAST_NODES,'蓬二  东南折板桥')
    m=Mesh()
    _slab(m,42.409,148.07,G,2.53,2.62,-.541,(stones[0],stones[2]))
    _stairs(m,43.716,148.,G,2.98,2.342,9,.38,-pi/2)
    _slab(m,50.1,148.,2.98,6.001,2.782,.017,(stones[4],limestone))
    _slab(m,53.17,149.79,2.991,3.284,6.12,.24,(stones[3],limestone),False)
    x=53.3;y=151.9;z=3.127
    m.spin(stones[1],x,y,[(1.59,3.728),(2.92,3.731),(2.979,3.822)],6,False)
    m.spin(limestone,x,y,[(2.97,3.904),(3.117,3.904)],6,False)
    m.spin(flags[1],x,y,[(3.114,3.541),(3.127,3.541)],6,False)
    put(m,EAST,'瀛海仙山  依山台阶与六角石台')
    m=Mesh()
    for i in range(6):
        with m.at(x,y,z,i*tau/6):
            p=2.489
            with m.at(0,-p*cos(pi/6)):
                _post(m,p/2,0,0,3.157,.131)
                _paint(m,p,3.177)
                for q in (0,p/2):_bracket(m,q,0,3.161)
                if i not in (0,3):
                    _rail(m,0,0,p-.105,0,col=teal,h=.911,n=2)
                    m.box(red2,0,.08,.422,p,.388,.099)
                m.tube(ink,(0,0,3.37),(0,p*cos(pi/6),3.851),.132,7)
                m.box(jade,0,-.247,3.339,p+.36,.25,.232)
    _point(m,x,y,z+3.679,6,3.898,2.725,tile[1],amber)
    put(m,EAST,'瀛海仙山  六角攒尖、环凳及檐铃')
    _sign(EAST,'瀛海仙山',x,y-2.406,z+2.574,1.99)

def _west_isle():
    _bridge(WEST_NODES,'蓬一  西北折板桥')
    m=Mesh();z=1.90
    _slab(m,-47.87,194.068,z,18.42,19.138,-.311,(flags[0],flags[3]))
    with m.at(-39.945,184.634,z,-.811):
        m.box(stones[0],0,0,-.946,3.39,2.66,1.884)
    for x,y,w,a in ((-49.911,184.791,14.111,0),(-38.86,195.875,15.22,pi/2),
                    (-47.86,203.321,18.27,0),(-56.833,194.101,18.936,pi/2)):
        with m.at(x,y,z,a):
            m.box(brick,0,0,.346,w,.426,.694)
            m.box(lime,0,0,1.366,w,.345,1.411)
            m.box(ridge,0,0,2.122,w,.536,.127)
            m.box(tile[2],0,0,2.201,w,.208,.09)
            for p in repeat(-w*.5,w*.5,round(w/.225)):
                m.tube(tile[0],(p,-.329,2.169),(p,.329,2.169),.057,7)
    put(m,WEST,'值房院  条石岸、院墙与门径')
    for i,(x,y,w,d,n,a) in enumerate(((-47.322,199.276,10.58,4.953,3,0),(-53.982,191.313,8.671,4.071,3,pi/2),(-41.33,192.228,6.499,3.94,2,-pi/2))):
        m=Mesh()
        with m.at(x,y,z,a):
            _slab(m,0,0,.172,w+.686,d+.838,-.177,(flags[2],flags[0]))
            _line(m,0,-d/2,w,.172,3.014,n,style='sash',openings=(1,),col=red2,lit=True)
            _line(m,0,d/2,w,.172,3.014,n,pi,'wall')
            for s in (-1,1):
                _line(m,s*w/2,0,d,.172,3.014,2,s*pi/2,'wall')
            _ceiling(m,0,0,3.242,w,d,n,2,False)
            _vault(m,w+.411,d+1.552,3.638,1.467 if not i else 1.292,tile[1],tile[2],flair=.132)
            m.box(canopy,-1.249,.741,.968,2.613,.712,.113)
            for s in (-1,1):
                for k in (-1,1):m.box(wood,-1.249+1.14*s,.741+.258*k,.553,.106,.094,.762)
            for j in range(4):
                m.spin(porcelain,-1.77,.734,[(1.028+j*.043,.062),(1.145+j*.043,.131)],14)
            for j in range(2):
                m.spin(stones[1],.831+.424*j,.718,[(.173,.136),(.419,.226),(.763,.257),(.836,.167)],14)
                m.spin(dark,.831+.424*j,.718,[(.834,.154),(.851,.157)],14)
        put(m,WEST,('三楹值房','西厢','东厢')[i])

def _grade():
    """Remove spurious annotation and bridge-shaped silt in two narrow reaches.
    The bundled DEM remains intact. Only the instantiated ground is adjusted.
    """
    ground=bpy.context.scene.objects.get('三园  地形与河床')
    if not ground:return
    for v in ground.data.vertices:
        x,y,z=v.co
        if not (943<x<1080 and 114<y<218):continue
        w=0.
        if 975<x<1012 and 181.2<y<208:
            w=min((x-975)/4.2,(y-181.2)/3.7,1.)
        elif 974<x<986.9 and 128<y<181.21:
            w=min((986.9-x)/3.5,(y-128)/3.5,1.)
        elif 1034<x<1049 and 146<y<175:
            w=min((x-1034)/3,(1049-x)/2.5,1.)
        if w>0:v.co.z=min(z,z+(-.889-z)*w)
    ground.data.update()

def _banks():
    import bmesh
    from mathutils import noise
    from flora import groves
    import flora
    group0=group(COL+WOOD)
    shapes=[]
    for i in range(12):
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1.)
        off=Vector((18.449*i,.838-i,1.782*i))
        for v in bm.verts:
            x,y,z=v.co
            v.co=Vector([math.copysign(abs(c)**.711,c) for c in (x,y,z)])
            v.co*=.967+.296*noise.fractal(v.co*1.742+off,.883,2.141,4)
            v.co.z+=.167*x
            v.co.x+=.154*z
        for f in bm.faces:
            f.smooth=True
            f.material_index=int(f.calc_center_median().z>.417 and noise.noise(f.calc_center_median()*2+off)>.21)
        mesh=bpy.data.meshes.new('蓬洲  湖石 %02d'%i)
        mesh.materials.append(stones[i%5]);mesh.materials.append(wet)
        bm.normal_update();bm.to_mesh(mesh);bm.free();shapes.append(mesh)
    def obj(me,name,x,y,z,scale,angle):
        o=bpy.data.objects.new(name,me);group0.objects.link(o)
        o.location=(x+CX,y,z);o.scale=scale;o.rotation_euler.z=angle
        return o
    def rock(x,y,z,l,w,h,a):
        o=obj(u.choice(shapes),'驳石',x,y,z,(l,w,h),a)
        o.rotation_euler.x=u.uniform(-.219,.158);o.rotation_euler.y=u.uniform(-.257,.184)
    def spotted(x,y):
        if abs(x)<2.73 and y<132:return True
        if x>17 and x<24 and abs(y-140.4)<1.51:return True
        if -26<x<-17 and abs(y-173.4)<1.567:return True
        if 34<x<47 and 142<y<149.52:return True
        if -45<x<-34 and 179.1<y<188:return True
        return False
    for k in range(2020):
        if k<1160:
            t=u.randrange(4)
            x=u.uniform(-22.5,22.5) if t<2 else (1 if t==2 else -1)*u.uniform(20.62,25.4)
            y=(u.uniform(127.8,130.929) if t==0 else u.uniform(178.51,183.02)) if t<2 else u.uniform(131,179)
            top=1.241
        elif k<1650:
            x=u.uniform(38.5,69);y=u.uniform(135,168);top=1.938
        else:
            x=u.uniform(-62,-32);y=u.uniform(180,209);top=1.591
            if -57.07<x<-38.65 and 184.5<y<203.63:continue
            if -34<x<-29:continue
        z=terrain.height(CX+x,y)
        if z<-.364 or z>.902 or spotted(x,y):continue
        if 24.9<x<39 or -34<x<-23.56 or (x>-34 and y>181.22):continue
        r=u.uniform(.251,1.252)
        rock(x,y,z-.095,r,r*u.uniform(.711,1.47),min(r*u.uniform(.563,1.371),top-z),u.uniform(-.5,.56))
    for x,y,z,s in [(58,158,1.91,3.38),(62,151,2.14,4.61),(48.19,156.7,1.54,3.57),
                    (60,145,1.43,2.963),(-54,205.3,1.47,2.24),(-20.17,141.,.79,1.84)]:
        for i in range(16):
            a=i*2.4;r=u.uniform(.08,2.61)
            h=s*u.uniform(.57,1.27)*(1-r*.211)
            rock(x+r*cos(a),y+r*sin(a),z+.129*u.random(),.796,1.068,h,u.uniform(-.46,.19))
    def plant(x,y,h,kind,j,z=None,lod=1):
        if z is None:z=terrain.height(x+CX,y)
        obj(groves._tree(kind,j,lod),kind,x,y,z,(h,h,h),u.uniform(0,tau))
    for j,(x,y,h,kind) in enumerate(((48,143.3,.93,'pine'),(59,156,.791,'pine'),(56,160,.922,'pine'),(61,151,1.055,'locust'),
        (-57.9,196,.86,'pine'),(-44.8,204.4,.93,'locust'),(-51,204.5,.92,'pine'),(-50,193,.67,'locust'),(-44.6,189,.43,'shrub'),
        (20.8,162,.731,'pine'),(-22.32,149,.711,'pine'),(-16,130,.471,'locust'),(14.55,130.42,.562,'locust'))):
        plant(x,y,h,kind,j%3,z=G+.46 if y==193 or y==189 else None)
    for j,x in enumerate((-5.83,5.83)):
        m=Mesh()
        with m.at(x,150.339,G):
            m.spin(pale,0,0,[(0,.921),(.254,.993),(.34,1.01)],8,False)
            m.spin(dark,0,0,[(.311,.881),(.353,.917)],8,False)
            m.spin(limestone,0,0,[(.288,1.046),(.315,1.055),(.391,1.048)],8,False)
            m.spin(wet,0,0,[(.387,.923),(.409,.912)],8,False)
        put(m,COURT,'庭松  八方石池')
        plant(x,150.339,.618+.063*j,'pine',j,G+.34,0)
    for k in range(82):
        x=u.uniform(42.,64.55);y=u.uniform(139.77,162.9)
        z=terrain.height(CX+x,y)
        if not .15<z<2.6 or (x<57.4 and 146.02<y<155.1):continue
        plant(x,y,u.uniform(.384,.889),'shrub',k%3,z-.066)
    before=set(bpy.context.scene.objects)
    flora.willow(CX+46.083,152.54,terrain.height(CX+46.083,152.54)-.13,seed=32,height=9.717,weeping=True)
    for ob in set(bpy.context.scene.objects)-before:
        for q in list(ob.users_collection):q.objects.unlink(ob)
        group0.objects.link(ob)

def build():
    u.seed(1744)
    _grade()
    _forecourt()
    _rooms()
    _towers()
    _west_isle()
    _east_isle()
    _banks()
    return group(COL+COURT)
