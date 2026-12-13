# SPDX-License-Identifier: GPL-3.0-or-later
"""米制木作、瓦石作网格工具。每个工种独立可编辑，重复开间共享网格。"""
import bpy, math, random
from math import sin,cos,pi,atan2,hypot,sqrt,radians
from mathutils import Vector
from contextlib import contextmanager
R=random.Random(1860)
B=4.48
L=4*B
F=1.15
P=F+3.68
K=3.52
T=3.88
W=2.24
D=4.38
C={}
def group(name):
    if name not in C:
        c=bpy.data.collections.get(name)
        if c is None:
            c=bpy.data.collections.new(name)
            bpy.context.scene.collection.children.link(c)
        C[name]=c
    return C[name]
def rgb(h):
    if not isinstance(h,str):return tuple(h)
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def material(name,base,rough=.48,metal=0,sc=9,dist=.0013,var=.25,grain=None,coat=0):
    if bpy.data.materials.get(name):return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True
    base=rgb(base); m.diffuse_color=(*base,1); m.roughness=rough; m.metallic=metal
    n=m.node_tree.nodes; link=m.node_tree.links.new
    def node(t,x,y):
        a=n.new('ShaderNode'+t);a.location=(x,y);return a
    p=n.get('Principled BSDF');p.location=(420,130);n.get('Material Output').location=(740,130)
    for key,val in [('Base Color',(*base,1)),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.27)]:p.inputs[key].default_value=val
    if not sc:return m
    uv=node('TexCoord',-1130,0).outputs['Object']
    if grain:
        v=node('VectorMath',-930,0);v.operation='MULTIPLY';link(uv,v.inputs[0]);v.inputs[1].default_value=grain;uv=v.outputs[0]
    def noise(scale,y,detail):
        a=node('TexNoise',-700,y);a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=detail;a.inputs['Roughness'].default_value=.65
        link(uv,a.inputs['Vector']);return a.outputs['Fac']
    a=noise(sc,260,5);c=noise(sc*12,-120,3)
    ramp=node('ValToRGB',-330,360)
    for e,u,k in zip(ramp.color_ramp.elements,[.24,.76],[1-var,1+var]):
        e.position=u;e.color=(*(v*k for v in base),1)
    link(a,ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
    r=node('MapRange',-160,0);r.inputs[3].default_value=max(.04,rough-.2);r.inputs[4].default_value=min(1,rough+.2)
    link(a,r.inputs[0]);link(r.outputs[0],p.inputs['Roughness'])
    b=node('Bump',100,-200);b.inputs['Strength'].default_value=.42;b.inputs['Distance'].default_value=dist
    link(c,b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
    return m
def bs(m):return m.node_tree.nodes.get('Principled BSDF')
timber=(1.0,1.0,.085)
red=material('朱髹  丹砂薄漆','843728',.37,0,19,.00032,.38,timber,.21)
red2=material('棂心  紫檀色漆','622A1C',.36,0,24,.00021,.29,timber,.24)
green=material('檐柱  油绿','164F43',.34,0,15,.00041,.44,timber,.17)
ink=material('青黛  额枋','163945',.46,0,13,.0004,.3,(.14,1,1))
teal=material('石绿  小木作','237269',.39,0,14,.00026,.28,(.12,1,1),.11)
ochre=material('褪金  赭黄','BA863B',.47,.19,22,.0002,.28)
gold=material('熟金  金箔','EBB95E',.28,.85,25,.00016,.29)
dark=material('榫口  乌木','331B16',.48,0,9,.0004,.5,(.12,1,1))
wood=material('楠木  露明','925336',.43,0,15,.00055,.52,(.07,1,1),.1)
porcelain=material('粉青  釉面','AED4B9',.22,0,12,.0001,.19,None,.4)
bronze=material('铸铜  包浆','836035',.36,.73,10,.0004,.72)
paper=material('纱纸  米白','EED9AC',.74,0,45,.00015,.12)
def gauze(m,a):
    if any(t.type=="BSDF_TRANSLUCENT" for t in m.node_tree.nodes):return
    n=m.node_tree.nodes;link=m.node_tree.links.new
    t=n.new('ShaderNodeBsdfTranslucent');t.location=(500,-460);t.inputs[0].default_value=m.diffuse_color
    l=n.new('ShaderNodeMixShader');l.inputs[0].default_value=a;l.location=(750,-80)
    link(bs(m).outputs[0],l.inputs[1]);link(t.outputs[0],l.inputs[2]);link(l.outputs[0],n.get('Material Output').inputs[0])
gauze(paper,.62)
silk=material('灯纱  蜜色','D88039',.62,0,30,.0002)
bs(silk).inputs['Emission Color'].default_value=(1,.32,.045,1);bs(silk).inputs['Emission Strength'].default_value=.38
glaze=material('玻璃  仙楼窗','AAC7BC',.074,0,0);bs(glaze).inputs['Transmission Weight'].default_value=.94
stones=[material('湖石条基  %d'%j,h,.72,0,3.1,.009,.6) for j,h in enumerate(['938975','998D7D','817D71','A49D8B','89867D'])]
flags=[material('澄浆方砖  %d'%j,h,.41,0,4,.0026,.32) for j,h in enumerate(['635F56','65635B','6C675F','5E5B55'])]
limestone=material('艾叶青  阶沿','B7AC96',.6,0,5,.004,.37)
mortar=material('灰口','555049',.89,0,10,.007,.59)
wet=material('洇水  青苔','494933',.45,0,6,.009,.72)
tile=[material('布瓦  窑变 %d'%j,h,.59,0,4.8,.003,.45) for j,h in enumerate(['4D4F4F','525558','595A5B','484A4A','505257'])]
ridge=material('灰塑  脊','747573',.63,0,6,.0025,.54)
def rot(x,y,i):return ((x,y),(-y,x),(-x,-y),(y,-x))[i%4]
def repeat(a,b,n):
    for i in range(n+1):yield a+(b-a)*i/n
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.mi=[];self.ms={};self.sm=[];self.frame=(0.,0.,0.,1.,0.)
    @contextmanager
    def at(self,x=0,y=0,z=0,a=0):
        old=self.frame;X,Y,Z,u,v=old
        self.frame=(X+x*u-y*v,Y+x*v+y*u,Z+z,u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))
        try:yield self
        finally:self.frame=old
    def verts(self,ps):
        X,Y,Z,u,v=self.frame; k=len(self.v)
        self.v.extend((X+x*u-y*v,Y+x*v+y*u,Z+z) for x,y,z in ps)
        return k
    def face(self,m,idx,s=False):
        self.f.append(idx);self.mi.append(self.ms.setdefault(m,len(self.ms)));self.sm.append(s)
    def quad(self,m,*ps):
        i=self.verts(ps);self.face(m,(i,i+1,i+2,i+3))
    def box(self,m,x,y,z,w,d,h):
        x0,x1=x-w/2,x+w/2;y0,y1=y-d/2,y+d/2;z0,z1=z-h/2,z+h/2
        i=self.verts(((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)))
        for a,b,c,d in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):self.face(m,(i+a,i+b,i+c,i+d))
    def spin(self,m,x,y,pr,n=24,smooth=True):
        ring=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        for j,(z,r) in enumerate(pr):
            i=self.verts((x+r*u,y+r*v,z) for u,v in ring)
            if j==0:self.face(m,tuple(reversed(range(i,i+n))))
            else:
                for k in range(i,i+n):
                    l=k+1 if k<i+n-1 else i;self.face(m,(k-n,l-n,l,k),smooth)
        self.face(m,tuple(range(i,i+n)))
    def tube(self,m,p,q,r,n=10,r2=None):
        u,v=Vector(p),Vector(q);w=(v-u).normalized()
        if w.length<.1:return
        e=w.orthogonal().normalized();f=w.cross(e)
        ring=[cos(2*pi*j/n)*e+sin(2*pi*j/n)*f for j in range(n)]
        k=self.verts([u+t*r for t in ring]+[v+t*(r if r2==None else r2) for t in ring])
        self.face(m,tuple(reversed(range(k,k+n))));self.face(m,tuple(range(k+n,k+2*n)))
        for i in range(k,k+n):
            j=i+1 if i<k+n-1 else k;self.face(m,(i,j,j+n,i+n),True)
    def line(self,m,pts,r,n=7):
        for p,q in zip(pts,pts[1:]):self.tube(m,p,q,r,n)
    def finish(self,col,name,bevel=0):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f)
        for m in self.ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mi);me.polygons.foreach_set('use_smooth',self.sm);me.update()
        ob=bpy.data.objects.new(name,me);group(col).objects.link(ob)
        if bevel:
            mod=ob.modifiers.new('刨棱','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.56;mod.harden_normals=True
        return ob
def place(ob,x,y,z,a=0,copy=False):
    if copy:
        src=ob;ob=src.copy();src.users_collection[0].objects.link(ob)
    ob.location=(x,y,z);ob.rotation_euler.z=a
    return ob
def rim(w):
    return [(-w,-L-w),(L+w,-L-w),(L+w,-L+w),(w,-L+w),(w,-w),(L+w,-w)]
def edges(w):
    pts=rim(w)
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        x,y=p;dx,dy=q[0]-x,q[1]-y
        yield i,x,y,atan2(dy,dx),hypot(dx,dy)

