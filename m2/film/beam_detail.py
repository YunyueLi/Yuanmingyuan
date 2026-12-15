# SPDX-License-Identifier: GPL-3.0-or-later
"""Zhengda Guangming Hall. Rebuild the two composite members in place.

Call apply(scene) after shot culling. Uses the actual bay, sill and column
coordinates from source/zhengda.py. The ornament is a typological proposal,
not a claim that the original paint pattern has survived.
"""
from math import cos,sin,pi,tau,hypot
from types import FunctionType
import bpy
from craft import Mesh
import xuanzi as X
import zhengda as Z

BEAM='额枋  金线彩画与抬梁'
FRAME='槛框  七间落地槅扇及横披'
REV='旋子与如意雀替  01'


class Timber(Mesh):
    def box(self,m,x,y,z,w,d,h):
        if abs(d-.112)<1e-5 and abs(h-.495)<1e-5:
            self.transom=w
        super().box(m,x,y,z,w,d,h)


def line(m,path,depth,width,paint,taper=False,rounding=.0013):
    """A three-rail raised fillet, outward normal -Y on both half strips."""
    points=[]
    last=len(path)-1
    for i,(x,z) in enumerate(path):
        l=path[max(0,i-1)];r=path[min(last,i+1)]
        u,v=r[0]-l[0],r[1]-l[1]
        gain=.5*width/max(.00001,hypot(u,v))
        if taper:gain*=.065+.935*sin(i*pi/last)**.81
        points.extend(((x+v*gain,-depth,z-u*gain),(x,-depth-rounding,z),
                       (x-v*gain,-depth,z+u*gain)))
    k=m.verts(points)
    for i in range(last):
        a=k+3*i
        for b in (a,a+1):m.face(paint,(b,b+3,b+4,b+1))


def scroll(m,x,z,r,dx,dz,d,col,weight):
    path=[]
    for j in range(28):
        f=j/27
        a=f*7.29-.54
        rr=r*(1-.866*f)
        path.append((x+dx*rr*cos(a),z+dz*rr*sin(a)))
    line(m,path,d,weight,col,True)


def bracket(m,w,h):
    # Closed, stepped cloud bracket below the beam. Lower sweep mirrors
    # the former tie_end support and meets the column at a radius of .24 m.
    rail=[(.176,-.487),(.237,-.467),(.314,-.455),(.358,-.415),
          (.389,-.354),(.452,-.331),(.532,-.301),(.579,-.236),
          (.616,-.197),(.727,-.163),(.786,-.124),(.819,-.072),
          (.907,-.025),(.932,.012)]
    outline=rail+[(.178,.012)]
    n=len(outline)
    for sign in (-1,1):
        with m.at(w*sign*.5,0,-h*.5,pi if sign==1 else 0):
            k=m.verts((x,y,z) for y in (-.148,.148) for x,z in outline)
            m.face(X.ink,tuple(range(k,k+n)))
            m.face(X.ink,tuple(reversed(range(k+n,k+2*n))))
            for i in range(n):
                a,b=k+i,k+(i+1)%n
                m.face(X.blue,(a,a+n,b+n,b))
            for face in (-1,1):
                with m.at(a=pi if face<0 else 0):
                    for k,d,W,c in [(.018,.149,.027,X.green),(.023,.151,.009,X.gold),
                                    (.043,.150,.005,X.pale)]:
                        path=[(face*x,z+k) for x,z in rail if z+k<.004]
                        line(m,path,d,W,c)
                    for x,z,r in ((.33,-.234,.13),(.512,-.138,.088),(.66,-.073,.041)):
                        scroll(m,face*x,z,r,face,-1,.15,X.green,.048)
                        scroll(m,face*x,z,r,face,-1,.152,X.gold,.014)
                        scroll(m,face*x,z,r*.83,face,-1,.152,X.pale,.007)
                    line(m,[(face*x,z) for x,z in ((.183,-.052),(.326,-.06),(.391,-.093),
                          (.454,-.15),(.469,-.196),(.51,-.224))],.153,.012,X.gold,True)
            for j,mat in enumerate((X.green,X.ink,X.blue)):
                b=(.796,.623,.435)[j]
                m.box(mat,b/2,0,-.05-j*.105,b,.229,.109)


def replace_beam(m,width,z,d=.34,h=.488):
    # Scale only in section. The xuanzi module lays out the central field,
    # rotating petals and gold bands from the measured width of each bay.
    piece=Mesh()
    X.painted(piece,0,0,0,width,big=True)
    # Compress the raised pigment shell against the timber face. Preserve
    # separate depth planes for pastel, white and relief gold at grazing angles.
    def depth(y):
        return d*.5*y/.144 if y>=-.144 else -d*.5+(y+.144)*.52
    start=m.verts((x,depth(y),z+p*h/.58) for x,y,p in piece.v)
    materials=list(piece.ms)
    for face,index,smooth in zip(piece.f,piece.mi,piece.sm):
        m.face(materials[index],tuple(start+j for j in face),smooth)
    if width>2.2:
        with m.at(z=z):bracket(m,width,h)


def transom(m,x,y,z,r,col):
    """A smaller blue-green brocade and gilt scroll below the secondary beam."""
    w=m.transom
    with m.at(x,0,z):
        for s in (-1,1):
            m.box(X.green,0,-.0565,s*.217,w-.005,.004,.043)
            m.box(X.gold,0,-.0585,s*.194,w-.012,.003,.008)
            m.box(X.pale,s*(w*.5-.02),-.0565,0,.009,.003,.377)
        # Cartouche with the lobes on the diagonals and a red dot at its heart.
        def ring(rad,lobes=.09):
            return [(rad*(1+lobes*cos(4*a))*cos(a),rad*(1+lobes*cos(4*a))*sin(a))
                    for a in (tau*j/48 for j in range(49))]
        line(m,ring(r*.95),.057,.028,X.blue)
        line(m,ring(r*.983),.059,.009,X.gold)
        line(m,ring(r*.85),.059,.005,X.pale)
        m.tube(X.vermilion,(0,-.055,0),(0,-.061,0),.043,24)
        m.tube(X.gold,(0,-.06,0),(0,-.063,0),.018,16)
        for j in range(6):
            a=j*tau/6
            for offset,color,W,b in ((0,X.green,.038,.057),(.147,X.pale,.009,.059)):
                path=[]
                for i in range(16):
                    t=i/15
                    angle=a+1.38*t+offset-.159*sin(tau*t)
                    q=.036+.081*t
                    path.append((q*cos(angle),q*sin(angle)))
                line(m,path,b,W,color,True)
        for s in (-1,1):
            x0=w*.29*s
            scroll(m,x0,0,.113,s,1,.057,X.green,.047)
            scroll(m,x0,0,.113,s,1,.059,X.gold,.011)
            for side in (-1,1):
                path=[(s*(.145+(w*.48-.145)*j/23),
                       side*(.086+.078*sin(j*pi/23))) for j in range(24)]
                line(m,path,.059,.009,X.pale,True)


def generate(fn,target):
    # Inject build callbacks into a private copy. Never duplicate the original
    # columns, brackets, shutters or other linked objects in the live project.
    result=[]
    def record(m,name,*args,**kw):
        if name==target:result.append(m)
        return True
    skip=lambda *a,**kw:None
    scope=dict(fn.__globals__,Mesh=Timber,part=record,beam=replace_beam,
               bead=transom,place=skip,clone=skip,bracket=skip,shutter=skip)
    FunctionType(fn.__code__,scope,fn.__name__,fn.__defaults__,fn.__closure__)()
    if len(result)!=1:raise RuntimeError(target)
    return result[0]


def apply(scene):
    for name,fn in ((BEAM,Z.frame),(FRAME,Z.envelope)):
        ob=scene.objects.get(name)
        if ob is None:raise RuntimeError('本镜缺少正大光明殿构件 '+name)
        if ob.data.get('殿檐彩画')==REV:continue
        m=generate(fn,name)
        old=ob.data
        me=bpy.data.meshes.new(name+'  旋子')
        me.from_pydata(m.v,[],m.f)
        for mat in m.ms:me.materials.append(mat)
        me.polygons.foreach_set('material_index',m.mi)
        me.polygons.foreach_set('use_smooth',m.sm)
        me.update()
        me['殿檐彩画']=REV
        ob['彩画依据']='沿用正大光明殿柱网和梁架尺寸。旋花、沥粉与如意雀替按同类做法推演，未据原物测色。'
        ob.data=me
        if not old.users:bpy.data.meshes.remove(old)
        me.name=name
        print('ZHENGDA',name,len(me.vertices),len(me.polygons),flush=True)
        del m
    bpy.context.view_layer.update()
