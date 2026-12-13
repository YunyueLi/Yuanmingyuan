# SPDX-License-Identifier: GPL-3.0-or-later
"""Modest furnishings in the eastern bay of the north duty room.
All vertices are in the architectural coordinate frame. See research/值房陈设.md.
"""
from math import pi,tau,cos,sin,sqrt
try:
    from .craft import Mesh,material
except ImportError:
    from craft import Mesh,material

FLOOR=1.32
DESK=(43.10,24.30)
TOP=.772
RACK=(44.30,27.11)
COL='06  东岸值房  '

def _surface(g,mat,rows,smooth=True,close=False,cycle=False):
    """Connect equal-width rings or open strips without duplicated vertices."""
    first=len(g.v)
    for j,row in enumerate(rows):
        row=list(row);n=len(row)
        start=g.verts(row)
        if j:
            for k in range(n if close else n-1):
                a=start+k;b=start+(k+1)%n
                g.face(mat,(a-n,b-n,b,a),smooth)
    if cycle:
        for k in range(n if close else n-1):
            q=(k+1)%n
            g.face(mat,(start+k,start+q,first+q,first+k),smooth)

def _band(g,mat,x,y,r,z,width,depth,n=56):
    rows=[]
    for rr,zz in ((r-width,z),(r,z),(r,z+depth),(r-width,z+depth)):
        rows.append([(x+rr*cos(i*tau/n),y+rr*sin(i*tau/n),zz) for i in range(n)])
    _surface(g,mat,rows,False,True,True)

def _arc(g,mat,path,radii,n=12,hollow=0):
    """Smooth swept tube with a true open mouth for the spout."""
    rings=[]
    for i,((x,y,z),r) in enumerate(zip(path,radii)):
        a=path[max(0,i-1)];b=path[min(i+1,len(path)-1)]
        dx,dy,dz=(b[k]-a[k] for k in range(3))
        size=sqrt(dx*dx+dy*dy+dz*dz)
        dx/=size;dy/=size;dz/=size
        q=sqrt(dx*dx+dz*dz)
        ux,uz=dz/q,-dx/q
        vx,vy,vz=dy*uz,dz*ux-dx*uz,-dy*ux
        rings.append([(x+r*(ux*cos(j*tau/n)+vx*sin(j*tau/n)),
                       y+r*vy*sin(j*tau/n),
                       z+r*(uz*cos(j*tau/n)+vz*sin(j*tau/n))) for j in range(n)])
    if hollow:
        for (x,y,z),r,row in zip(reversed(path),reversed(radii),list(reversed(rings))):
            f=1-hollow/r
            rings.append([(x+f*(a-x),y+f*(b-y),z+f*(c-z)) for a,b,c in row])
    base=len(g.v)
    _surface(g,mat,rings,True,True,cycle=bool(hollow))
    if not hollow:
        g.face(mat,tuple(reversed(range(base,base+n))))
        g.face(mat,tuple(range(len(g.v)-n,len(g.v))))

def _furniture(g,p,w,d,h,bench=False):
    # Framed panel with underside battens.
    xmat,ymat,upright,edge,core=p
    rail=.041 if bench else .052
    t=.035 if bench else .043
    for side in (-1,1):
        g.box(ymat,side*(w/2-rail/2),0,h-t/2,rail,d,t)
        g.box(xmat,0,side*(d/2-rail/2),h-t/2,w-2*rail,rail,t)
    panel=(w-rail*2)/3
    for i in range(3):
        g.box(core if i!=1 else ymat,(i-1)*panel,0,h-.0115,panel-.00092,d-rail*2-.001,.023)
    for sign in (-1,1):
        g.box(xmat,0,sign*d*.16,h-.035,w-.076,.027,.024)
    thick=.042 if bench else .052
    X=w/2-.061;Y=d/2-(.049 if bench else .069)
    for i in (-1,1):
        for j in (-1,1):
            x=i*X;y=j*Y
            g.box(upright,x,y,(h-t+.021)/2,thick,thick,h-t-.021)
            g.box(edge,x,y,.0105,thick-.003,thick-.003,.021)
            for z in (h-t-.034,.13 if bench else .206):
                g.tube(edge,(x+i*(thick/2-.003),y,z),(x+i*(thick/2+.00055),y,z),.004,10)
            # Stepped chamfered shoulders at the ends of the apron.
            for k in range(3):
                length=(.075,.05,.028)[k]*(.72 if bench else 1)
                g.box(ymat,x,y-j*(thick+length)/2,h-t-.073-.012*k,.026,length,.012)
                g.box(xmat,x-i*(thick+length)/2,y,h-t-.073-.012*k,length,.026,.012)
        for z,deep,high in [(h-t-.033,.031,.068),(.13 if bench else .206,.025,.027)]:
            g.box(xmat,0,i*Y,z,2*X-thick,deep,high)
        g.box(ymat,i*X,0,h-t-.033,.032,2*Y-thick,.068)
        g.box(ymat,i*X,0,.132 if bench else .234,.026,2*Y-thick,.031)
        g.box(edge,0,i*Y,h-t-.061,2*X-thick,.033,.006)
        g.box(edge,i*X,0,h-t-.061,.034,2*Y-thick,.006)

def _teaware(g,clay,glaze,rim,tea):
    # The dimensions of the vessel follow the 12.6 cm Daoguang example.
    with g.at(-.054,-.018,0,.66):
        g.spin(clay,0,0,[(.002,.029),(.0,.032),(.0,.0365),(.002,.038),(.006,.044),
              (.013,.049),(.024,.0527),(.033,.0535),(.042,.0528),(.05,.0489),
              (.055,.040),(.057,.035),(.061,.0348),(.062,.034),(.062,.031),
              (.058,.0307),(.052,.038),(.047,.046),(.041,.049),(.031,.0503),
              (.022,.0484),(.014,.044),(.008,.036),(.007,.026)],64)
        g.spin(clay,0,0,[(.058,.0294),(.0623,.0298),(.0624,.0336),(.0638,.0343),
              (.067,.033),(.071,.027),(.073,.018),(.0735,.006)],64)
        g.spin(clay,0,0,[(.073,.007),(.075,.005),(.078,.004),(.0795,.007),
                         (.082,.0078),(.0835,.006),(.084,.003)],32)
        _arc(g,clay,[(-.042,0,.032),(-.049,0,.04),(-.054,0,.046),(-.061,0,.051),
                     (-.067,0,.054),(-.071,0,.0558)],[.012,.011,.009,.007,.0058,.0057],24,.00175)
        for side in (-1,1):
            path=[(-.035,side*.022,.047),(-.035,side*.019,.069),(-.035,side*.012,.095),
                  (-.035,side*.006,.112),(-.036,side*.001,.121)]
            _arc(g,clay,path,[.0053,.0046,.0041,.004,.0039],16)
        _arc(g,clay,[(.044,0,.043),(.0445,0,.066),(.044,0,.097),(.043,0,.109),
                      (.04,0,.116),(.036,0,.1195),(.031,0,.121),(.019,0,.121),
                      (.003,0,.119),(-.014,0,.118),(-.031,0,.1203),(-.041,0,.122)],
                      [.0058,.0043,.0042,.0041,.0042,.0041,.004,.0039,.0038,.0038,.0037,.0037],20)
    for i,(x,y) in enumerate([(.081,-.037),(.058,.081)]):
        with g.at(x,y):
            g.spin(glaze,0,0,[(.0012,.021),(.0,.023),(.0,.026),(.002,.0265),(.003,.031),
                 (.006,.044),(.009,.049),(.0105,.0495),(.011,.048),(.008,.038),(.005,.024)],48)
            with g.at(.0007,-.0013,.005):
                g.spin(glaze,0,0,[(.002,.013),(.0001,.014),(.0,.0165),(.003,.0169),
                    (.005,.019),(.01,.025),(.019,.031),(.031,.0345),(.037,.0368),
                    (.038,.0366),(.0383,.0357),(.037,.0347),(.03,.0329),(.021,.030),
                    (.012,.0245),(.007,.017),(.006,.012)],52)
                _band(g,rim,0,0,.0361,.034,.0007,.00037,52)
                if i==0:
                    g.spin(tea,0,0,[(.013,.021),(.024,.0303),(.025,.0314),
                                      (.0256,.03125),(.0251,.0303),(.025,.025)],48)

def _rack(g,p):
    xmat,ymat,upright,edge,core=p
    for side in (-1,1):
        x=side*.514
        g.box(ymat,x,0,.047,.089,.417,.076)
        g.box(ymat,x,0,.091,.079,.348,.024)
        for sign in (-1,1):
            g.box(edge,x,sign*.146,.006,.08,.089,.012)
            # Raking timber braces taper towards the upright.
            g.tube(upright,(x,sign*.122,.099),(x,sign*.015,.374),.025,12,.017)
        g.spin(upright,x,0,[(.092,.028),(.121,.028),(.135,.024),(.158,.023),
                (.182,.021),(1.521,.021),(1.552,.024),(1.586,.023)],18)
    for z in (1.073,1.208):
        g.tube(xmat,(-.518,0,z),(.518,0,z),.016,16)
    for i in range(-6,7):
        g.box(upright,i*.074,0,1.14,.013,.018,.12)
    for sign in (-1,1):
        g.box(xmat,0,sign*.112,.071,1.005,.034,.037)
    for i in range(-10,11):
        g.box(ymat,i*.046,0,.097,.035,.255,.016)
    g.tube(xmat,(-.651,0,1.595),(.651,0,1.595),.022,22)
    for sign in (-1,1):
        g.tube(edge,(sign*.632,0,1.595),(sign*.64,0,1.595),.0234,22)
        g.tube(xmat,(sign*.65,0,1.595),(sign*.668,0,1.599),.022,22,.018)

def _towel(g,blue,indigo,white):
    # A double-sided folded cotton textile. Two sides have different drops.
    samples=[(-.024,1.595-.682*(1-j/27)) for j in range(27)]
    samples.extend([(-.024*cos(j*pi/18),1.595+.024*sin(j*pi/18)) for j in range(19)])
    samples.extend([(.024,1.595-.447*j/21) for j in range(1,22)])
    n=51
    first=len(g.v)
    back=[]
    for j,(y,z) in enumerate(samples):
        row=[]
        for i in range(n):
            t=i/(n-1)
            stretch=max(0,1.595-z)
            x=.163+.379*(t-.5)+stretch*.042*sin(8*t+.011*j)
            ripple=.013*sin(31*t+.017*j)+.006*cos(17*t-j*.051)+.002*cos(55*t)
            dy=(.004+stretch**.57)*ripple
            sign=-1 if y<0 else 1
            # Hang clear of the cross rail when the towel reaches that level.
            fall=(.022+dy)*(1-(1-min(1,stretch*4))**2)
            row.append((x,y+sign*fall,z+stretch*(.014*sin(18*t)+.011*cos(34*t))))
        start=g.verts(row)
        if j:
            for k in range(n-1):
                mat=indigo if (k in (1,48) or j in (3,5,61,63)) else white if j in (4,62) else blue
                v=start+k
                g.face(mat,(v-n,v-n+1,v+1,v),True)
        # The inner face follows the rail and does not overlap the other fold.
        h=max(0,min(pi,(j-27)*pi/18))
        back.append([(xx,yy+.0012*cos(h),zz-.0012*sin(h)) for xx,yy,zz in row])
    end=len(g.v)
    _surface(g,blue,[reversed(row) for row in back],True)
    def reverse(i):
        j,k=divmod(i-first,n)
        return end+n*j+n-1-k
    for row in (range(first,first+n),range(end-1,end-n-1,-1),
                range(first+n-1,end,n),range(end-n,first-1,-n)):
        for a,b in zip(row,row[1:]):
            g.face(indigo,(a,reverse(a),reverse(b),b))

def _basket(g,straw,gold,shade):
    # Plain close-set splints. Warp and weft vary in radius in opposite phase.
    n=48;bands=11
    def point(a,t,d):
        r=.101+.026*t-.009*t*t+d
        return (r*cos(a),r*sin(a),.009+.139*t)
    g.spin(shade,0,0,[(0,.088),(.002,.098),(.009,.103),(.013,.1),(.014,.09)],48)
    for k in range(n):
        a=k*tau/n
        rows=[]
        for j in range(2*bands+1):
            t=j/(2*bands)
            d=.00128*cos(pi*(k+bands*t))
            rows.append([point(a+delta*tau/n,t,d) for delta in (-.375,0,.375)])
        # Fold back the strip at its edges to give the woven wall a section.
        extruded=[]
        for row in rows:
            extruded.append(row+[(x*.995,y*.995,z) for x,y,z in reversed(row)])
        mat=straw if k%5 else gold
        first=len(g.v)
        _surface(g,mat,extruded,True,True)
        g.face(mat,tuple(range(first+5,first-1,-1)))
        g.face(mat,tuple(range(len(g.v)-6,len(g.v))))
    for k in range(1,bands):
        rows=[]
        for side in (-.47,.47):
            t=(k+side)/bands
            rows.append([point(i*tau/(2*n),t,-.00137*cos(pi*(k+i*.5))) for i in range(2*n)])
        rows.extend([[(x*.995,y*.995,z) for x,y,z in row] for row in reversed(rows)])
        _surface(g,straw if k%3 else gold,rows,True,True,True)
    _band(g,shade,0,0,.121,.139,.007,.012)
    _band(g,gold,0,0,.122,.144,.002,.003)
    _band(g,shade,0,0,.105,.007,.005,.008)
    for i in range(0,n,3):
        a=i*tau/n
        g.tube(straw,(.1213*cos(a),.1213*sin(a),.137),(.1213*cos(a),.1213*sin(a),.152),.00181,6)
    path=[(-.115*cos(pi*i/30),0,.124+.186*sin(pi*i/30)) for i in range(31)]
    _arc(g,shade,path,[.0066]*31,10)
    for j in range(-6,7):
        x=.0066*j
        z=.124+.186*sqrt(1-(x/.115)**2)
        g.tube(straw,(x-.0025,0,z+.07*x),(x+.0025,0,z-.07*x),.00745,10)

def build():
    """Return the six editable objects without modifying the architecture."""
    objects=[]
    def save(g,section,title,bevel=0):
        if not all(42.70<=x<=45.12 and 23.25<=y<=27.39 and z>=FLOOR-.00001 for x,y,z in g.v):
            raise ValueError('Furniture outside eastern bay: '+title)
        ob=g.finish(COL+section,title,bevel)
        ob['provenance']='research/值房陈设.md'
        objects.append(ob)
    def mat(name,color,grain,rough=.49,scale=18,dist=.00039,variation=.38,coat=.08):
        return material('值房  '+name,color,rough,0,scale,dist,variation,grain,coat)
    p=(mat('横向榆木','805537',(.078,1.,1.)),mat('纵向榆木','895D3B',(1.,.081,1.)),
       mat('榆木立材','795034',(1.,1.,.075)),mat('旧榫与脚口','573422',(1.,1.,.13)),
       mat('攒板心','966746',(1.,.058,1.)))
    g=Mesh()
    with g.at(*DESK,FLOOR):_furniture(g,p,.664,1.16,TOP)
    save(g,'坐具与桌案','榆木桌  三拼面心',.0021)
    g=Mesh()
    with g.at(43.097,25.174,FLOOR,-.146):_furniture(g,p,.565,.288,.452,True)
    save(g,'坐具与桌案','榆木板凳  退离桌沿',.0023)
    g=Mesh()
    with g.at(43.097,24.153,FLOOR+TOP,-.084):
        g.box(p[3],0,0,.006,.387,.312,.012)
        for s in (-1,1):
            g.box(p[0],0,s*.151,.018,.387,.01,.016)
            g.box(p[1],s*.188,0,.018,.011,.292,.016)
        with g.at(0,0,.012):
            _teaware(g,mat('素砂','793E33',None,.576,398,.000087,.24,.044),
                     mat('白釉','D7D7C1',None,.225,75,.000057,.063,.39),
                     mat('碗缘青线','3C536C',None,.241,101,.000052,.29,.31),
                     mat('茶汤','613719',None,.066,0,0,.024,.42))
    save(g,'当值茶具','素提梁壶  白盏与余茶')
    g=Mesh()
    with g.at(*RACK,FLOOR):_rack(g,p)
    save(g,'衣架与竹器','近北壁  榆木衣架',.0016)
    g=Mesh()
    with g.at(*RACK,FLOOR):
        _towel(g,mat('蓝布','48606B',None,.899,512,.00034,.26,0),
               mat('布边','263D4B',None,.864,457,.00031,.27,0),
               mat('纬白','BEB19A',None,.864,457,.00031,.27,0))
    save(g,'衣架与竹器','搭巾  靛蓝棉布')
    g=Mesh()
    with g.at(RACK[0]-.236,RACK[1],FLOOR+.105,-.153):
        _basket(g,mat('竹篾','A77941',None,.625,102,.00026,.37,.05),
                mat('旧篾','986B35',None,.689,132,.00031,.31,.04),
                mat('竹骨','745024',None,.547,95,.00032,.41,.06))
    save(g,'衣架与竹器','架下  交织竹提篮')
    return objects
