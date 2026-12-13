# SPDX-License-Identifier: GPL-3.0-or-later
"""海晏堂蓄水楼剖看。石池据考古，提水机械为同时代机械原理演示。
所有运动件各有局部原点。驱动式仅用帧号和基本函数，无需启用脚本。
"""
from math import pi, sin, cos, tau, sqrt
COL='28  海晏堂  机汲与锡海'
SHOTS=[
 ('水车房',(1718.44,514.95,3.48),(1713.96,512.28,4.89),25,4.32,6.3),
 ('汲水轮',(1715.92,512.67,5.27),(1713.98,511.24,4.72),46,5.02,4.0),
 ('锡海',(1729.2,525.6,21.4),(1699.6,510,7.6),43,.58,10)
]
# 48 upper pegs drive 24 radial pins on each camshaft. SI units.
FLOOR=2.0275
CENTER=1694.4
DX=19.57
Y=510.
H=5.28
R=.298
L=1.384
DRIVE=.24
def build():
    import bpy
    from craft import Mesh,place,group,material,Vector,stones,wood,dark,bronze,mortar,wet
    from xiyang import tube,black,stone,relief,edge,jet,pool,world,animals,jets
    oak=material('水作  硬木轮缘','684020',.42,0,8,.001,.62,(1.,1.,.19),.12)
    iron=material('水作  铁锢','383831',.43,.63,22,.00054,.66)
    red=material('水作  熟铜','9D5834',.34,.79,16,.00036,.75)
    seal=material('水作  旧铜箍','6F6650',.32,.71,13,.00042,.67)
    rope=material('水作  麻绳','A68B60',.77,0,78,.0018,.43)
    def drawn(m,name,p,bevel=0):
        return place(m.finish(COL,name,bevel),*p)
    def drive(ob,key,idx,formula):
        fc=ob.driver_add(key,idx);fc.driver.expression=formula
        ob['释义']='十八世纪机械比照，齿数尺寸、连杆与阀组属推演。'
    def segment(m,mat,r0,r1,z,w,a,b,n=4):
        for i in range(n+1):
            t=a+(b-a)*i/n
            k=m.verts([(r*cos(t),r*sin(t),z+h) for r,h in [(r0,-w/2),(r1,-w/2),(r1,w/2),(r0,w/2)]])
            if not i:m.face(mat,(k,k+1,k+2,k+3))
            else:
                for j in range(4):
                    v=k+(j+1)%4;u=k+j
                    m.face(mat,(u-4,u,v,v-4),j%2==1)
        m.face(mat,(k+3,k+2,k+1,k))
    def rim(m,mat,r,d,z,w,n=72):
        segment(m,mat,r-d,r,z,w,0,tau,n)
        # drop the two radial construction faces of a closed band
        a=len(m.f)-4*n-2
        for ar in [m.f,m.mi,m.sm]:
            del ar[-1];del ar[a]
    def pipe(m,mat,a,b,r,n=20):
        v=(Vector(b)-Vector(a)).normalized()
        m.tube(mat,a,b,r,n)
        for t in [.09,.91]:
            q=Vector(a).lerp(Vector(b),t)
            m.tube(seal,q-v*.022,q+v*.022,r*1.24,24)
    def spindle(m,x,y,z,r,h,mat):
        m.spin(mat,x,y,[(z+i*h,j*r) for i,j in [(0,1.19),(.053,1.19),(.07,1),(.89,1),(.915,1.13),(.937,1.14),(.951,1.26),(1.,1.26)]],32)
    def gear(m,main=True):
        # Model in the plane of the wheel, rotate the pinion into XZ after fabrication.
        r=1.24 if main else .62
        N=48 if main else 24
        for j in range(12):
            a=tau*j/12
            with m.at(a=a):
                if j%2==0 or main:
                    m.box(wood,r*.51,0,0,r*.89,.115 if main else .083,.119)
                    m.spin(seal,r*.811,0,[(.059,.018),(.071,.019),(.077,.011)],8,False)
            segment(m,oak if j%3 else wood,r-(.198 if main else .182),r+(.068 if main else -.075),0,.164 if main else .128,a+.001,a+tau/12-.001)
        if main:
            for k in [-1,1]:rim(m,iron,r+.071,.022,k*.051,.038)
        else:
            for k in [-1,1]:rim(m,seal,r-.097,.034,k*.063,.012)
        for i in range(N):
            t=tau*(i+(.5 if main else 0))/N
            with m.at(a=t):
                if main:
                    m.spin(oak,r,0,[(.054,.04),(.095,.04),(.099,.036),(.21,.033),(.222,.029),(.224,.024)],16)
                    m.spin(seal,r,0,[(.082,.048),(.092,.047),(.099,.043)],16)
                    for u in [-1,1]:
                        m.tube(iron,(r+.056,u*.027,0),(r+.079,u*.027,0),.013,10,.01)
                    m.tube(seal,(r,0,-.09),(r,0,-.078),.048,12)
                else:
                    m.tube(wood,(r-.116,0,0),(r+.038,0,0),.035,16,.031)
                    m.tube(oak,(r+.038,0,0),(r+.043,0,0),.031,16,.026)
                    m.tube(black,(r-.14,0,-.083),(r-.14,0,.083),.018,10)
                    m.tube(seal,(r-.087,0,0),(r-.059,0,0),.042,16,.039)
        spindle(m,0,0,-.18,.201 if main else .141,.36,iron)
    for d,end in [(-1,'西'),(1,'东')]:
        X=CENTER+d*DX
        fixed=Mesh()
        fixed.spin(stone,0,0,[(0,.399),(.132,.399),(.183,.31),(.298,.26)],16)
        spindle(fixed,0,0,.28,.16,.164,black)
        fixed.box(oak,0,0,6.041,.42,15.91,.407)
        for z0 in (.73,-.73,2.777,-2.777):
            fixed.box(wood,0,z0,5.903,11.7,.277,.312)
            for u in (-1,1):
                fixed.box(iron,u*.58,z0,5.78,.225,.312,.157)
                fixed.box(oak,u*1.81,z0,5.596,.138,.136,.408)
                fixed.tube(oak,(u*.58,z0,4.87),(u*1.81,z0,5.64),.079,8)
        fixed.box(oak,0,0,5.806,.683,.717,.145)
        spindle(fixed,0,0,5.51,.163,.221,seal)
        # Both sets of parts are centred on the bearings, with no scene-space pivot offsets.
        wheel=Mesh();gear(wheel)
        wheel.spin(wood,0,0,[(-2.125,.112),(-2.023,.146),(-1.87,.138),(2.97,.128),(3.16,.112)],16)
        for z in (-1.93,-1.36,-1.09,-.33,.31,2.75,2.972):
            wheel.spin(iron,0,0,[(z,.147),(z+.046,.147)],20)
        for k in [-1,1]:
            wheel.tube(oak,(0,0,-1.22),(k*2.469,0,-1.22),.088,14,.062)
            wheel.tube(wood,(0,0,-.405),(k*.934,0,-1.22),.058,12)
            for j in range(17):
                wheel.tube(rope,(k*(2.05+j*.022),0,-1.22),(k*(2.07+j*.022),0,-1.22),.078,16)
        theta=f'((frame-1)*{DRIVE/24})'
        ob=drawn(wheel,'机汲主盘'+end,(X,Y,4.52),.0038)
        drive(ob,'rotation_euler',2,theta)
        for sign,side in [(-1,'南'),(1,'北')]:
            label=end+side
            yo=3.85*sign
            # well interior, ledges and a reduced base. The inlet is on the outer west/east wall.
            with fixed.at(0,yo,0,pi if d==1 else 0):
                for k in [-1,1]:
                    for j in range(5):
                        z=-(j+.5)*.348
                        fixed.box(stones[(k+j)%5],k*(.89 if j<2 else .78),0,z,.24,2.578 if j<2 else 1.77,.346)
                        fixed.box(stones[(-k+j)%5],0,k*(1.403 if j<2 else 1.003),z,2.018 if j<2 else 1.782,.231,.346)
                    fixed.box(stone,k*.856,0,.076,.172,2.9,.152)
                    fixed.box(relief,0,k*1.379,.076,1.54,.18,.152)
                    fixed.box(iron,k*.853,0,.156,.137,1.726,.014)
                    for j in [-1,1]:
                        spindle(fixed,k*.846,j*1.061,.129,.097,.27,black)
                        fixed.box(oak,k*.846,j*1.061,1.534,.171,.185,2.549)
                        for h in [.42,2.49]:fixed.box(iron,k*.846,j*1.061,h,.187,.201,.076)
                    fixed.box(wood,0,k*1.061,2.788,2.119,.231,.223)
                    fixed.box(oak,k*.846,0,2.99,.234,2.379,.218)
                fixed.box(mortar,0,0,-1.801,1.45,1.97,.122)
                fixed.box(pool,0,0,-.174,1.534,2.572,.027)
                for a in range(9):
                    fixed.box(oak,0,(a-4)*.237,.168,1.665,.186,.075) if abs(a)>1 else None
                # bearing rails and the pump foot bridge
                for b in (-1,1):
                    fixed.box(iron,b*.372,0,.235,.109,2.414,.068)
                fixed.box(iron,0,0,.293,.846,.548,.089)
                spindle(fixed,0,0,-.54,.106,.84,red)
                spindle(fixed,0,0,.312,.194,.97,red)
                for k in range(12):
                    a=k*tau/12
                    spindle(fixed,cos(a)*.226,sin(a)*.226,1.27,.018,.037,black)
                spindle(fixed,0,0,1.28,.106,.16,seal)
                # copper riser passing through a dedicated sleeve. Delivery over the tank lip.
                pipe(fixed,red,(0,0,.56),(.47,0,.56),.071)
                pipe(fixed,red,(.47,0,.56),(.47,0,7.56),.071)
                for z in [.56,1.28,2.74,4.17,5.63,6.58,7.34]:spindle(fixed,.47,0,z,.081,.067,seal)
                # local +x points inward.
                b=sign if d<0 else -sign
                out=(6.48,-b*1.53,7.84)
                tube(fixed,red,[(.47,0,7.5),(.47,0,7.73),(.501,0,7.82),(.613,0,7.886),(.74,0,7.89),(2.83,-b*1.53,7.89),out,(6.6,-b*1.53,7.79),(6.63,-b*1.53,7.61)],.073,20)
                for x in [3.14,4.57,5.89]:fixed.tube(seal,(x, -b*1.53,7.89-(x-2.83)*.05/3.65),(x+.054,-b*1.53,7.89-(x-2.83)*.05/3.65),.094,20)
                tube(fixed,jet,[(6.63,-b*1.53,7.61),(6.633,-b*1.53,7.51),(6.648,-b*1.53,7.33),(6.672,-b*1.53,6.998)],[.062,.056,.046,.042],14)
            # Two transverse bearings on pedestals.
            for y in (.73*sign,2.777*sign):
                for k in [-1,1]:
                    fixed.box(oak,k*.58,y,4.36,.168,.201,2.947)
                    for z in [3.81,5.31,3.021]:
                        fixed.box(iron,k*.58,y,z,.191,.23,.045)
                fixed.box(wood,0,y,H-FLOOR-.218,1.47,.237,.208)
                for k in [-1,1]:
                    fixed.tube(oak,(k*.58,y,3.66),(k*.19,y,3.052),.068,8)
                    for z in (3.68,3.026,4.91):
                        fixed.tube(iron,(k*.58,y-.13,z),(k*.58,y+.13,z),.044,8)
                        fixed.tube(seal,(k*.58,y-.15,z),(k*.58,y+.15,z),.028,8)
                fixed.box(iron,0,y,H-FLOOR-.038,.37,.258,.256)
                fixed.tube(seal,(0,y-.157,H-FLOOR),(0,y+.157,H-FLOOR),.125,20)
            pin=Mesh();gear(pin,False)
            pin.v=[(x,-z,y) for x,y,z in pin.v]
            pin.tube(iron,(0,-sign*.68,0),(0,sign*(3.62-1.24),0),.083,24)
            for u in (2.07,3.24,3.484):
                pin.tube(seal,(0,sign*(u-1.24),0),(0,sign*(u-1.24+.075),0),.104,24)
            pin.tube(oak,(0,sign*2.378,0),(0,sign*2.378,-R),.093,16)
            pin.tube(iron,(0,sign*2.378,-R),(0,sign*2.769,-R),.063,24)
            pin.tube(edge,(0,sign*2.739,-R),(0,sign*2.79,-R),.098,24)
            ob=drawn(pin,'机汲小轮'+label,(X,Y+sign*1.24,H),.0033)
            phi=f'({2*sign}*{theta})'
            drive(ob,'rotation_euler',1,phi)
            link=Mesh()
            link.tube(oak,(0,0,0),(0,0,-L),.067,12,.051)
            for z in (0,-L):
                link.tube(seal,(0,-.077,z),(0,.077,z),.119,24)
                link.tube(iron,(0,-.081,z),(0,.081,z),.059,16)
            ob=drawn(link,'机汲连杆'+label,(X,Y+yo,H-R))
            drive(ob,'location',0,f'{X}-{R}*sin({phi})')
            drive(ob,'location',2,f'{H}-{R}*cos({phi})')
            drive(ob,'rotation_euler',1,f'-asin({R/L}*sin({phi}))')
            piston=Mesh()
            spindle(piston,0,0,-.964,.043,.962,red)
            piston.box(iron,0,0,-.126,.144,.139,.134)
            ob=drawn(piston,'机汲提杆'+label,(X,Y+yo,H-R-L))
            drive(ob,'location',2,f'{H}-{R}*cos({phi})-sqrt({L**2}-{R**2}*sin({phi})**2)')
        drawn(fixed,'锡海  双井、铜扬水管与木轴架  '+end,(X,Y,FLOOR),.004)
    # A conjectural route, ending at the first twelve independently identified mouth origins.
    line=Mesh()
    pipe(line,red,(1682.2,510,8.3),(1682.2,510,.739),.105)
    pipe(line,red,(1682.2,510,.739),(1650.4,510,.739),.105)
    for s in (-1,1):
        last=(1650.4,510,.739)
        for i in range(0 if s<0 else 1,12,2):
            p=world(tuple(list(animals())[i][1][1:]))
            q=(*p[:2],.739)
            pipe(line,red,last,q,.076);last=q
            pipe(line,red,q,(*q[:2],p[2]+1.089),.029)
            pipe(line,red,(*q[:2],p[2]+1.089),jets()[i][0],.023)
    ob=drawn(line,'锡海  生肖分水铜管（路径推定）',(0,0,0))
    ob['限制']='未见通往东侧大水法的考古证据。本管组仅接海晏堂西池。'
    for name,p,q,mm,ev,stop in SHOTS:
        data=bpy.data.cameras.new(name);data.lens=mm;data.dof.use_dof=True
        data.dof.focus_distance=(Vector(p)-Vector(q)).length;data.dof.aperture_fstop=stop;data.dof.aperture_blades=9
        ob=bpy.data.objects.new('巡景  '+name,data);ob.location=p;ob.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        ob['exposure']=ev;group('09  三园取景').objects.link(ob)
