# SPDX-License-Identifier: GPL-3.0-or-later
"""大宫门夹道与转角朝房外院。两道砖门、墙顶与挡众木参见 research/园墙.md。"""
from craft import *
from math import ceil, floor
from functools import lru_cache

COL='29  大宫门  夹道与院垣'
X=279.
FENCE_END=-854.60
# Local east and west offsets from the meridian of 大宫门.
WINGS=((-1,98.75),(1,97.50))
R=random.Random(1203)
clay=material('院墙  砂灰缝','706D62',.91,0,12,.004,.52)
crown=material('垣顶  捶灰','676863',.86,0,7,.0026,.58)
putty=material('夹道  浅色灰皮','D3C8A9',.82,0,7,.0026,.39)
dado=material('门罩  砖细','4F504C',.80,0,17,.001,.31)
limb=material('夹道  旧木框','67352C',.59,0,9,.0006,.38,timber,.09)
rust=material('挡众木  彩油','963F2D',.52,0,12,.0007,.43,timber,.17)
iron=material('夹道  锻铁','3F3C35',.46,.62,24,.0006,.61)
hardpan=material('夹道  灰土道心','99856A',.87,0,4,.0045,.26)
strata=[material('院墙  虎皮石%02d'%i,c,.82,0,11,.005,.62) for i,c in enumerate(
    ['9C9082','AAA396','A29C90','898679','888274','AD9A80','B3A591','948777','7B776A','AAA08C'])]
ashlar=[material('夹道  砌砖%02d'%i,c,.79,0,6,.002,.58) for i,c in enumerate(['73726A','737269','6B6A63','635E56','817F76'])]
soil=None

@lru_cache(maxsize=8192)
def grade(x,y):
    # Retain the master mesh. The added work stands on its sampled surface.
    a=abs(x)
    if a<=82 and -646<=y<=-564 or a<45 and -562<=y<=-528:return 1.485
    if a<=59 and -525.62<=y<=-515.42:return 1.485
    p,*_=soil.ray_cast((X+x,y,18.),(0.,0.,-1.))
    if p is None:raise ValueError('未读到大宫门外地面')
    return float(p.z)

def finish(m,title,x=0,y=0,z=0,a=0):
    if not m.v:return
    return place(m.finish(COL,title),X+x,y,z,a)

def frame(p,q):
    x,y=p;u,v=q;angle=atan2(v-y,u-x)
    return (x,y,hypot(u-x,v-y),angle,cos(angle),sin(angle))

def rake(m,length,b,z,h,col):
    # Extruded section of a two-pitched cover. A solid underside remains visible.
    cross=[(-b,z-.035),(b,z-.035),(b,z+.014),(0,z+h),(-b,z+.014)]
    i=m.verts([(x,y,t) for x in (-length/2,length/2) for y,t in cross])
    m.face(col,tuple(i+k for k in reversed(range(5))))
    m.face(col,tuple(i+5+k for k in range(5)))
    for k in range(5):
        j=(k+1)%5
        m.face(col,(i+k,i+j,i+5+j,i+5+k))

def tiles(m,length,z,b=.46,rise=.215,detail=False):
    # Ends are clay cylinders with a raised collar. Alternating pan ends cast
    # their own scalloped shadow under each row of exposed eaves.
    rake(m,length,b,z,rise,tile[1])
    n=max(4,round(length/.252))
    for j in range(n):
        x=((j+.5)/n-.5)*length
        for k in [-1,1]:
            m.tube(tile[(j+1)%5],(x,0,z+rise+.034),(x,b*k,z+.032),.065,8)
            m.tube(tile[0],(x,b*k,z+.034),(x,(b+.049)*k,z+.027),.071,8,.078)
            if detail:
                m.tube(ridge,(x,(b+.046)*k,z+.027),(x,(b+.056)*k,z+.023),.052,8)
                m.tube(tile[0],(x,(b+.053)*k,z+.023),(x,(b+.065)*k,z+.023),.032,8)
            if j:
                a=x-length*.5/n
                ridge_end=[(a-.062,b*k,z-.009),(a+.062,b*k,z-.009),(a,(b+.016)*k,z-.094)]
                i=m.verts(ridge_end+[(u,v-.051*k,w) for u,v,w in ridge_end])
                m.face(tile[j%5],(i,i+1,i+2));m.face(tile[1],(i+5,i+4,i+3))
                for k0 in range(3):
                    l=(k0+1)%3;m.face(tile[2],(i+k0,i+3+k0,i+3+l,i+l))
    m.box(ridge,0,0,z+rise+.078,length+.04,.198,.122)
    m.tube(tile[2],(-length/2-.037,0,z+rise+.132),(length/2+.037,0,z+rise+.132),.082,9)

def dressed(m,L,h):
    # Look wall with a lime rendered panel, framed in brick beneath stepped cornices.
    m.box(putty,0,0,h*.5-.142,L,.54,h+.284)
    for i in range(3):
        N=max(2,round(L/(.84 if i else 1.23)))
        for j in range(N):
            m.box(R.choice(stones if not i else ashlar),L*((j+.5)/N-.5),0,.026+i*.143,L/N-.007,.623,.138)
    for dz,b,dh,mat in [(.423,.657,.096,dado),(.51,.628,.075,ashlar[3]),
                        (h-.256,.579,.056,dado),(h-.164,.612,.127,ashlar[1]),(h-.066,.734,.074,dado),
                        (h+.002,.781,.071,ashlar[3]),(h+.058,.862,.052,clay)]:
        m.box(mat,0,0,dz,L,b,dh)
    for k in [-1,1]:
        m.box(ashlar[2],k*(L*.5-.04),0,h*.5+.134,.075,.565,h-.805)
    tiles(m,L,h+.10)

def rock(m,corners,side):
    # A chamfered, uneven block: outer points carry the variable face offset,
    # the smaller inner ring shares the same mortar bed on both sides.
    rim=[]
    for j,(u,v) in enumerate(corners):
        for a in (j-1,(j+1)%4):
            x,y=corners[a];mix=R.uniform(.101,.321)
            rim.append((u+(x-u)*mix,v+(y-v)*mix))
    cx=sum(a for a,b in rim)/8
    cy=sum(b for a,b in rim)/8
    depth=R.uniform(.315,.356)
    stone=R.choice(strata)
    i=m.verts([(x,.283*side,z) for x,z in rim]+
        [(cx+(x-cx)*.92,side*(depth+R.uniform(-.008,.014)),cy+(z-cy)*.87) for x,z in rim]+
        [(cx,side*(depth+.016),cy)])
    for k in range(8):
        a=i+k;b=i+(k+1)%8
        f=(a,b,b+8,a+8);t=(a+8,b+8,i+16)
        m.face(stone,f if side<0 else f[::-1])
        m.face(stone,t if side<0 else t[::-1])

def tiger(m,L,h):
    m.box(clay,0,0,h*.5-.248,L,.592,h+.49)
    n=6
    for side in (-1,1):
        # Shared undulating bed joints retain the coursing as lengths change.
        for j in range(-1,n):
            start=-L/2;total=max(2,round(L/.78)+(j%2))
            def base(x,row):return row*h/n+(.032*sin(x*2.47+row*4.822) if row not in (0,n) else 0.)
            for i in range(total):
                end=L*((i+1)/total-.5)+(R.uniform(-.117,.117) if i<total-1 else 0)
                a,b=start+.007,end-.007
                rock(m,[(a,base(a,j)+.007),(b,base(b,j)+.007),
                    (b,base(b,j+1)-.008),(a,base(a,j+1)-.008)],side)
                start=end
    n=max(2,round(L/.434))
    for i in range(n):
        m.box(R.choice(ashlar),L*((i+.5)/n-.5),0,h+.045,L/n-.006,.755,.087)
    rake(m,L,.391,h+.125,.168,crown)
    m.tube(crown,(-L/2,0,h+.289),(L/2,0,h+.289),.044,7)

def wall(label,p,q,fine=False):
    x,y,d,a,u,v=frame(p,q)
    n=max(1,ceil(d/(4.44 if fine else 3.31)))
    m=Mesh()
    for k in range(n):
        l=d*(k+.5)/n
        # The plinth absorbs small differences. The coping steps with the grade.
        zs=[grade(x+(l+t)*u,y+(l+t)*v) for t in (-d*.495/n,0,d*.495/n)]
        base=round((max(zs)+min(zs))*.5/.086)*.086
        with m.at(l,0,base):
            if fine:dressed(m,d/n+.003,2.493)
            else:tiger(m,d/n+.003,2.486)
    return finish(m,label,x,y,0,a)

def ring(m,x,y,z):
    m.tube(iron,(x,y+.016,z),(x,y-.021,z),.097,12)
    m.tube(bronze,(x,y-.013,z),(x,y-.049,z),.035,8)
    m.line(iron,[(x+.069*sin(a),y-.051,z-.062+.069*cos(a)) for a in repeat(0,2*pi,12)],.012,6)

def portal(label,x,y,a=0,throat=False):
    # Open leaves folded against the inner reveals. A short lintel roof spans
    # the two masonry jambs independently from the lower adjoining enclosure.
    m=Mesh();half=1.675 if throat else 1.946
    clear=.911 if throat else 1.018
    base=max(grade(x+t*cos(a),y+t*sin(a)) for t in [-1.4,0,1.4])
    for k in (-1,1):
        w=half-clear;cx=(half+clear)*k/2
        m.box(clay,cx,0,1.137,w-.021,.695,2.963)
        m.box(stones[1],cx,0,-.026,w+.047,.862,.683)
        for j in range(20):
            n=2 if j%2 else 3
            for p in range(n):
                m.box(R.choice(ashlar),cx+w*((p+.5)/n-.5),0,.361+j*.114,w/n-.006,.733,.11)
        m.box(limestone,cx,0,.285,w+.081,.911,.135)
        m.box(dado,cx,0,2.57,w+.066,.842,.105)
        m.box(limb,k*clear,-.194,1.222,.135,.253,2.427)
        m.box(red2,k*(clear-.095),.341,1.104,.091,.982,2.178)
        for j in range(5):
            m.box(limb,k*(clear-.148),.34, .138+j*.468,.046,.972,.089)
            for p in range(4):
                m.tube(iron,(k*(clear-.17),.005+p*.221,.142+j*.468),(k*(clear-.191),.005+p*.221,.142+j*.468),.019,8)
        with m.at(k*(clear-.149),.731,1.08,-k*pi/2):ring(m,0,0,0)
        m.box(stones[0],k*(clear+.176),-.431,.042,.253,.296,.173)
        m.spin(limestone,k*(clear+.176),-.457,[(.103,.128),(.132,.124),(.24,.104),(.33,.031)],8)
    m.box(dado,0,0,2.516,2*half,.783,.466)
    m.box(ink,0,-.366,2.312,clear*2+.411,.193,.19)
    m.box(ridge,0,-.407,2.506,clear*2+.169,.043,.166)
    m.box(limb,0,-.117,2.261,clear*2+.093,.28,.148)
    m.box(stones[1],0,-.02,.007,clear*2,.83,.143)
    for j in [-1,1]:
        m.box(limestone,0,j*.60,-.056,clear*2+.034,.417,.182)
        for t in (-.65,-.22,.22,.65):
            m.tube(limb,(t,j*.31,2.312),(t,j*.536,2.312),.052,8)
            m.tube(ochre,(t,j*.532,2.312),(t,j*.548,2.312),.037,8)
    for j,(w,h) in enumerate([(.845,.119),(.991,.069),(1.106,.051),(1.23,.081)]):
        m.box(ashlar[j],0,0,2.742+j*.072,2*half+.054*j,w,h)
    for t in repeat(-half+.16,half-.16,10):
        m.box(limb,t,0,2.979,.068,1.446,.102)
    tiles(m,half*2+.235,3.051,.795,.339,True)
    return finish(m,label,x,y,base,a)

def court_path(label,k,w):
    # Stone margins to an unpaved service lane. Slab elevations follow the real
    # earth by 2–3 cm and bridge the meeting of the clay yard and grass.
    m=Mesh()
    def walk(p,q,width):
        x,y,d,a,u,v=frame(p,q)
        n=ceil(d/.945)
        for i in range(n):
            h=d/n;cx,cy=x+u*h*(i+.5),y+v*h*(i+.5)
            rec=[grade(cx+u*t,cy+v*t) for t in (-.49*h,.49*h)]
            top=max(rec)+.037
            with m.at(cx,cy,top,a):
                m.box(hardpan,0,0,-.107,h+.001,width,.199)
                for sign in (-1,1):
                    m.box(R.choice(stones),0,sign*(width/2-.088),-.098,h-.006,.176,.196)
    walk((30.63*k,-564.394),((w+2.711)*k,-564.394),1.526)
    for a in [48.3,87.4]:
        walk((a*k,-563.581),(a*k,-555.16),1.292)
    walk((58.96*k,-565.21),(58.96*k,-574.925),1.346)
    # Open drains on the back of the return bays, with two stone channels.
    for x in [37.51,37.87]:
        for j in range(46):
            m.box(stones[j%4],k*x,-569.51-1.154*j,1.371,.177,1.146,.281)
    m.box(wet,k*37.69,-595.489,1.383,.233,53.041,.202)
    finish(m,label)

def fence(label,p,q):
    m=Mesh();x,y,d,a,u,v=frame(p,q)
    n=ceil(d/2.41);pitch=d/n
    h=[grade(x+u*i*pitch,y+v*i*pitch) for i in range(n+1)]
    for j,t in enumerate(h):
        cx=j*pitch
        m.box(stones[j%4],cx,0,t-.047,.32,.417,.365)
        m.box(limestone,cx,0,t+.134,.278,.374,.103)
        m.box(limb,cx,0,t+.812,.174,.207,1.462)
        m.box(rust,cx,0,t+1.577,.208,.232,.091)
        m.spin(rust,cx,0,[(t+1.586,.113),(t+1.683,.113),(t+1.787,.036)],8)
        for z in [.427,1.278]:
            m.box(iron,cx,0,t+z,.186,.217,.093)
            if not j:continue
            m.tube(limb,(cx-pitch,0,h[j-1]+z),(cx,0,t+z),.078,7)
        if j==n:continue
        for i in range(1,9):
            f=i/9;a0=h[j]*(1-f)+h[j+1]*f
            b=cx+pitch*f
            m.box(rust,b,-.066,a0+.873,.082,.091,1.26)
            m.spin(rust,b,-.066,[(a0+1.501,.055),(a0+1.582,.024)],5)
        for v0 in [0,1]:
            m.tube(rust,(cx,.062,t+.42+.88*v0),(cx+pitch,.062,h[j+1]+1.30-.88*v0),.043,6)
    finish(m,label,x,y,0,a)

def side(k,w):
    prefix='东' if k>0 else '西'
    def line(name,a,y,b,v,painted=False):
        return wall(prefix+name,(a*k,y),(b*k,v),painted)
    # Existing red diagonals terminate at x = ±39.8. The transverse brick
    # portal occupies the actual space between the return and the diagonal.
    portal(prefix+'夹道门',k*34.04,-564.36,k*pi/2,True)
    for delta,xx in [(0,48.3),(1,87.4)]:
        portal(prefix+'夹道  北院门 '+str(delta+1),k*xx,-561.825,0)
    portal(prefix+'夹道  南院门',58.96*k,-566.932,pi)
    for i,(a,b) in enumerate([(39.77,46.49),(50.12,85.59),(89.21,w)]):
        line('横夹道  北 '+str(i+1),a,-561.825,b,-561.825,True)
    for i,(a,b) in enumerate([(36.18,57.14),(60.786,w)]):
        line('横夹道  南 '+str(i+1),a,-566.932,b,-566.932,True)
    # The enclosures are shallow subsidiary yards, distinct from the main
    # garden perimeter. Continue the rear of each existing return in stone.
    line('南院外垣',w,-566.94,w,-628.83)
    line('南院侧垣',57.97,-628.83,w,-628.83)
    line('北院外垣',w,-561.82,w,-518.52)
    line('北院侧垣',56.145,-518.52,w,-518.52)
    court_path(prefix+'夹道  灰土与石沿',k,w)
    fence(prefix+'挡众木  转角朝房南口',(58.567*k,-629.14),(58.567*k,-635.53))
    fence(prefix+'挡众木  影壁两翼',(58.567*k,-640.47),(58.567*k,FENCE_END))

def build():
    global soil
    c=group(COL)
    if c.get('夹道建成'):return c
    s=bpy.data.scenes.get('万方安和  三园') or bpy.context.scene
    soil=s.objects.get('三园  地形与河床')
    if soil is None:raise RuntimeError('应先建立三园地形和大宫门区')
    if c.name not in s.collection.children:s.collection.children.link(c)
    bpy.context.view_layer.update()
    from mathutils.bvhtree import BVHTree
    soil=BVHTree.FromObject(soil,bpy.context.evaluated_depsgraph_get())
    R.seed(1203);grade.cache_clear()
    for k,w in WINGS:side(k,w)
    fence('挡众木  南折',(-58.567,FENCE_END),(58.567,FENCE_END))
    soil=None
    c['定位']='据故宫藏样1203、国图样式房排架001-2。夹道与院墙按已建转角房接入，参见 research/园墙.md。'
    c['边界']='院墙、夹道与木栅。横夹道向东西延展处暂收口，内外各署房屋未建全。'
    c['夹道建成']=True
    bpy.context.view_layer.update()
    return c
