# SPDX-License-Identifier: GPL-3.0-or-later
"""春雨轩案上。清乾隆仿哥釉叶式洗的形态研究，尺寸见故宫故00153346。"""
from craft import *
from math import tau
from os import environ,path
from glob import glob
COL='33  春雨轩  案上清供'
X,Y,Z=102.52,-51.231,2.594
WX,WY,A=.553,.329,2.704
clay=material('哥釉  浅露砂胎','B9915D',.53,0,141,.000081,.31)
wat=material('笔洗  浮清','ABC3BE',.056,0,0)
bs(wat).inputs['Transmission Weight'].default_value=.918
bs(wat).inputs['IOR'].default_value=1.333
wetink=material('墨  松烟胶','191812',.235,0,92,.000033,.49,None,.27)
dry=material('墨  纸背','292720',.82,0,85,.000036,.67)
goldwire=material('清供  描金线','BD8C49',.326,.734,54,.000037,.38)
deep=material('笔架  素漆','421C12',.26,0,92,.00008,.51,timber,.35)
# Five lobes and a short, folded stalk. Normalisation is applied after bending.
# The fourth value controls how far the wall folds back at each groove.
EDGE=[
 (1.01,.124,.0111,.93),(.95,.184,.0134,.94),(.81,.159,.0165,.886),
 (.763,.252,.018,.993),(.858,.439,.0195,1.02),(.764,.725,.021,.983),
 (.594,.818,.019,.979),(.456,.816,.017,.964),(.328,.63,.013,.853),
 (.251,.566,.012,.821),(.18,.767,.021,.957),(.127,1.017,.0254,1.018),
 (-.008,1.062,.026,.985),(-.196,.953,.023,.952),(-.308,.802,.019,.934),
 (-.313,.58,.0147,.865),(-.402,.521,.015,.783),(-.493,.693,.018,.937),
 (-.731,.766,.019,.991),(-.859,.687,.016,1.026),(-.992,.406,.0145,1.022),
 (-.989,.186,.0175,.992),(-.908,.102,.015,.961),(-.688,.062,.0136,.85),
 (-.616,-.028,.0145,.816),(-.729,-.163,.0165,.93),(-.906,-.371,.014,.987),
 (-.887,-.552,.0135,1.032),(-.646,-.712,.0141,1.02),(-.371,-.682,.018,.963),
 (-.16,-.565,.02,.867),(-.085,-.625,.021,.852),(-.127,-.802,.013,.966),
 (-.069,-.913,.0135,1.02),(.145,-1.022,.016,1.032),(.337,-.951,.0155,1.008),
 (.579,-.796,.015,1.021),(.697,-.538,.017,.989),(.697,-.31,.019,.953),
 (.641,-.086,.0165,.862),(.69,.057,.0156,.847),(.792,.017,.0127,.974),
 (.927,-.108,.011,.953),(1.013,-.055,.0127,.905)]
N=len(EDGE)*4

def sample(i):
    j=int(i//4);t=(i%4)/4
    def value(v):
        a,b,c,d=(EDGE[(j+p)%len(EDGE)][v] for p in (-1,0,1,2))
        return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    return [value(k) for k in range(4)]

def ware():
    """Irregular craze lines under a glossy glaze. Both scales follow the solid."""
    title='仿哥釉  细片与铁线'
    if bpy.data.materials.get(title):return bpy.data.materials[title]
    m=material(title,'C7C3AE',.221,0,0)
    p=bs(m);p.inputs['Coat Weight'].default_value=.39
    p.inputs['Coat Roughness'].default_value=.102
    p.inputs['IOR'].default_value=1.528
    n=m.node_tree.nodes;link=m.node_tree.links.new
    p.location=(830,125);n.get('Material Output').location=(1170,125)
    def box(kind,x,y):
        node=n.new('ShaderNode'+kind);node.location=(x,y);return node
    uv=box('TexCoord',-1380,240).outputs['Object']
    a=box('TexNoise',-1170,295)
    a.inputs['Scale'].default_value=41.;a.inputs['Detail'].default_value=4.6
    a.inputs['Roughness'].default_value=.55;link(uv,a.inputs[0])
    v=box('VectorMath',-930,320);v.operation='SCALE';link(a.outputs['Color'],v.inputs[0]);v.inputs['Scale'].default_value=.005
    r=box('VectorMath',-705,329);r.operation='ADD';link(uv,r.inputs[0]);link(v.outputs[0],r.inputs[1])
    def cracks(sc,y,line):
        t=box('TexVoronoi',-482,y);t.feature='DISTANCE_TO_EDGE';t.voronoi_dimensions='3D'
        t.inputs['Scale'].default_value=sc;link(r.outputs[0],t.inputs[0])
        edge=box('ValToRGB',-246,y);link(t.outputs[0],edge.inputs[0])
        for elem,u,c in zip(edge.color_ramp.elements,(.0013,line),(.081,1.)):
            elem.position=u;elem.color=(c,c,c,1)
        return edge.outputs[0]
    broad=cracks(69.,515,.018)
    thin=cracks(167.,117,.012)
    glaze=box('ValToRGB',-236,-259);link(a.outputs[0],glaze.inputs[0])
    for elem,u,c in zip(glaze.color_ramp.elements,(.249,.682),('A69472','D9DDCF')):
        elem.position=u;elem.color=(*rgb(c),1)
    def mult(first,second,fac,x,y):
        j=box('MixRGB',x,y);j.blend_type='MULTIPLY';j.inputs[0].default_value=fac
        link(first,j.inputs[1]);link(second,j.inputs[2]);return j.outputs[0]
    tex=mult(broad,thin,.361,49,458)
    tint=mult(glaze.outputs[0],tex,.922,315,372)
    link(tint,p.inputs['Base Color'])
    b=box('Bump',503,-16)
    b.inputs['Strength'].default_value=.286;b.inputs['Distance'].default_value=.000038
    link(tex,b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
    return m

def solid():
    # Ruled saddle sections with independent interior, rounded lip and underside.
    glaze=ware()
    rim=[sample(i) for i in range(N)]
    def pt(i,t,lower=False,rimoff=0.,zoff=0.):
        x,y,z,n=rim[i]
        # Fold narrows inwards near the rim. The flat foot turns up into a sloped wall.
        f=t*(1+(n-1)*t**5)+rimoff
        # The stalk folds back over the adjacent lobes. Blend the floor into a
        # convex inner bowl so radial sections cannot cross below the wash line.
        a=tau*i/N+.083
        t1=min(1.,max(0.,(t-.67)/.33))
        k=.108*t**4+.892*t1*t1*(3-2*t1)
        x=.802*cos(a)*(1-k)+x*k
        y=.849*sin(a)*(1-k)+y*k
        drift=.022*sin(2*pi*i/N+.74)*t*t
        r=1. if not lower else 1.045
        u=x*f*r+.034*(1-t)+drift
        v=y*f*r+.053*(1-t)-.041*sin(2*pi*i/N*3)*t*t
        rise=max(0,(t-.265)/.735)
        h=(.00416 if not lower else 0.)+(z-.00416)*rise**2.343
        if lower:h+=.00211*t**6
        return u,v,h+zoff
    ts=[.031,.113,.212,.281,.351,.409,.472,.531,.591,.65,.711,.771,.825,.866,.904,.938,.964,.986,1.]
    rows=[[pt(i,t) for i in range(N)] for t in ts]
    for dr,dz in ((.006,.00063),(.017,.000856),(.027,.00053),(.035,-.000273),(.0392,-.001081)):
        rows.append([pt(i,1.,False,dr,dz) for i in range(N)])
    rows.extend([[pt(i,t,True) for i in range(N)] for t in reversed(ts)])
    scale=[];offset=[]
    for k,l in enumerate((.177,.128,.024)):
        v=[p[k] for row in rows for p in row]
        scale.append(l/(max(v)-min(v)))
        offset.append(.5*(max(v)+min(v)) if k!=2 else min(v))
    def adjust(p):return tuple((v-o)*s for v,o,s in zip(p,offset,scale))
    m=Mesh()
    for i,verts in enumerate(rows):
        b=m.verts(adjust(p) for p in verts)
        if not i:m.face(glaze,tuple(range(N)),True)
        else:
            for k in range(N):
                j=(k+1)%N;m.face(glaze,(a+k,b+k,b+j,a+j),True)
        a=b
    m.face(glaze,tuple(reversed(range(b,b+N))),True)
    ob=place(m.finish(COL,'叶式洗  卷沿薄胎'),X+WX,Y+WY,Z,A)
    ob['实物参照']='故宫故00153346，长 17.7 厘米，宽 12.8 厘米，高 2.4 厘米。形态为据图推演。'
    m=Mesh()
    for i in range(6):
        ang=i*tau/6+.222
        m.spin(clay,.0139*cos(ang),.0087*sin(ang),[(-.000027,.00114),(.000031,.00118)],12)
    place(m.finish(COL,'叶式洗  六处支钉痕'),X+WX,Y+WY,Z,A)
    # Intersect each ceramic section with a physical water plane, rather than
    # using a scaled copy of the lip. Water rises slightly at the contact line.
    m=Mesh()
    level=.00593
    def surface(i,t,h):
        a,b=.246,.997
        for k in range(16):
            mid=.5*(a+b)
            if adjust(pt(i,mid))[2]<h:a=mid
            else:b=mid
        x,y,_=adjust(pt(i,(a+b)*.5))
        return x*t,y*t,h
    for i,(r,h) in enumerate(((1.002,level+.000656),(.995,level+.000294),(.971,level+.000069),
                              (.93,level),(.76,level),(.422,level),(.126,level))):
        b=m.verts(surface(k,r,h) for k in range(N))
        if i:
            for k in range(N):
                j=(k+1)%N;m.face(wat,(a+k,a+j,b+j,b+k),True)
        a=b
    m.face(wat,tuple(range(a,a+N)),True)
    place(m.finish(COL,'叶式洗  洗水与弯月面'),X+WX,Y+WY,Z,A)

def brush():
    m=Mesh()
    # Two half-saddles seat the existing brush 10 mm above the table surface.
    inclination=atan2(-.024,.273)
    for t in (.191,.807):
        with m.at(.017+.273*t,-.228-.024*t,0,inclination):
            m.box(deep,0,0,.0039,.018,.042,.0077)
            m.box(goldwire,0,0,.00796,.0184,.0424,.00063)
            m.box(deep,0,0,.00912,.0175,.041,.00198)
            for s in (-1,1):
                m.tube(deep,(-.009,s*.0147,.01148),(.009,s*.0147,.01148),.005,15)
    with m.at(.017,-.228,.02,inclination):
        for a,b,mat,r in [(0,.029,deep,.01037),(.002,.0031,goldwire,.01055),(.005,.0057,goldwire,.01048),
            (.024,.02494,goldwire,.0105),(.027,.028,goldwire,.01052),(.25,.2743,deep,.01042),
            (.251,.252,goldwire,.01061),(.255,.2557,goldwire,.01061),(.272,.2732,goldwire,.0106)]:
            m.tube(mat,(a,0,0),(b,0,0),r,24)
        m.tube(deep,(.2742,0,0),(.281,0,0),.01044,24,.00445)
        m.line(deep,[(.281+.021*(1-cos(t)),.0067*sin(t),-.012*(1-cos(t))*.678) for t in repeat(0,tau,21)],.000862,7)
        fiber=material('清供  笔锋','433020',.47,0,216,.000041,.7)
        for i in range(59):
            a=tau*i/59
            def strand(u):
                r=.01203*(1-u)+.00099*sin(u*pi)
                return -.0381*u,cos(a)*r,sin(a)*r
            for k in range(4):
                m.tube(fiber if k<2 else wetink,strand(k/4),strand((k+1)/4),.000194*(4-k)/4,4,.000194*(3.16-k)/4)
    place(m.finish(COL,'案上  描金笔管与双承'),X,Y,Z)
    # Lacquered turning around the existing brush cylinder. Bands follow its flare.
    m=Mesh()
    for h,r in ((.011,.07114),(.0172,.07118),(.037,.06449),(.0391,.0646),
                (.137,.06621),(.1393,.06623),(.1494,.06632)):
        m.spin(goldwire,.742,.119,[(h,r),(h+.00063,r+.00005)],48)
    for i in range(20):
        def p(t,z):
            r=.06449+.0154*(z-.031)
            return .742+r*cos(t),.119+r*sin(t),z
        a=tau*i/20
        for z0,sign in ((.0447,1),(.132,-1)):
            pts=[p(a+u*tau/20,z0+sign*(.00579*sin(pi*u)**2)) for u in repeat(0,1,12)]
            m.line(goldwire,pts,.000313,5)
    place(m.finish(COL,'笔筒  描金细弦及水纹'),X,Y,Z)
    # Raised ink cake, gilt border, shallow wet reflection in the inkstone.
    m=Mesh()
    m.spin(wetink,.574,-.084,[(.03097,.05964),(.03142,.05934),(.03153,.05387)],44)
    purplestone=material('清供  紫石砚沿','423032',.369,0,111,.000145,.48)
    for s in (-1,1):
        m.box(purplestone,.57+s*.0784,-.104,.0309,.0095,.189,.0061)
        m.box(purplestone,.57,-.104+s*.09,.0309,.149,.0095,.0061)
    for r,h in ((.0632,.0304),(.0667,.0294)):
        m.line(purplestone,[(.574+r*cos(a),-.084+r*sin(a),h) for a in repeat(0,tau,65)],.00161,7)
    with m.at(.741,-.128,0,-.203):
        m.box(deep,0,0,.003,.053,.161,.00584)
        for s in (-1,1):
            m.box(deep,0,.048*s,.008,.053,.012,.006)
            m.box(goldwire,0,.048*s,.01119,.054,.0124,.00056)
        m.box(wetink,0,0,.02039,.032,.136,.018)
        for s in (-1,1):
            m.box(goldwire,.0125*s,0,.02954,.00061,.125,.00041)
            m.box(goldwire,0,.0624*s,.02954,.0254,.00062,.00039)
        for i in range(3):
            with m.at(y=.035*(i-1),z=.02985):
                for k in range(8):
                    a=tau*k/8
                    def p(t):return (.0078*cos(t),.0078*sin(t),0.)
                    m.line(goldwire,[p(a),p(a+.26),(0,0,0),p(a)],.000259,5)
    place(m.finish(COL,'松烟  墨锭、墨床与砚池',.00021),X,Y,Z)

def writing():
    # A reading copy, not an attempt to reproduce an imperial facsimile.
    candidates=[environ.get('YMY_FONT','')]+glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/BiauKai.ttc')+glob('/System/Library/Fonts/Supplemental/Kaiti.ttc')+glob('/System/Library/Fonts/Supplemental/Songti.ttc')
    face=next((a for a in candidates if path.isfile(a)),None)
    if not face:raise ValueError('请将 YMY_FONT 指向可读的中文楷书字体。')
    font=bpy.data.fonts.load(face,check_existing=True)
    for i,txt in enumerate(('春雨軒對雨作','春雨名軒果是奇','自茲春雨每逢之')):
        cu=bpy.data.curves.new('诗稿','FONT');cu.font=font
        cu.align_x=cu.align_y='CENTER';cu.size=.0275 if i==0 else .0331
        cu.space_line=1.202;cu.body='\n'.join(txt);cu.resolution_u=5
        tmp=bpy.data.objects.new('字坯',cu);group(COL).objects.link(tmp)
        bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.materials.append(dry);me.name='春雨轩对雨作  '+txt
        ob=bpy.data.objects.new(me.name,me);group(COL).objects.link(ob)
        place(ob,X-.256+i*.064,Y+(-.054 if i==0 else .003),Z+.01013,pi)
        bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cu)
    # Slender ruled mounting strips inside the paper margins.
    m=Mesh()
    border=material('卷边  淡赭','B38751',.533,0,165,.000027,.29)
    for sign in (-1,1):
        for j in (0,1):
            m.box(border,0,sign*(.186+j*.0028),.010092,.743,.00061,.00008)
    place(m.finish(COL,'诗稿  笺栏'),X,Y,Z)

VIEWS=(
    ('叶式洗',(.609,.645,.206),(.553,.329,.011),55,4.61,14),
    ('墨池',(.894,.733,.469),(.549,.252,.037),50,4.91,11),
    ('雨诗',(-.29,.707,.482),(-.146,.013,.018),43,4.25,16),
)
def cameras():
    col=group('09  三园取景')
    for label,e,t,lens,ev,f in VIEWS:
        title='巡景  '+label
        if col.objects.get(title):continue
        eye=Vector((X,Y,Z))+Vector(e);aim=Vector((X,Y,Z))+Vector(t)
        data=bpy.data.cameras.new(label)
        data.lens=lens;data.clip_start=.003;data.clip_end=6800.
        data.dof.use_dof=True;data.dof.focus_distance=(aim-eye).length
        data.dof.aperture_fstop=f;data.dof.aperture_blades=9
        ob=bpy.data.objects.new(title,data)
        ob.location=eye;ob.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler()
        ob['exposure']=ev;ob['朝向目标']=list(aim)
        col.objects.link(ob)

def build():
    c=group(COL)
    if c.get('清供齐备'):return c
    solid();brush();writing();cameras()
    for scene in bpy.data.scenes:
        if not scene.objects.get('三园  地形与河床'):continue
        for col in (c,group('09  三园取景')):
            if col.name not in scene.collection.children:scene.collection.children.link(col)
    c['清供齐备']=True
    c['依据']='清乾隆仿哥釉叶式洗，故宫故00153346。详见 research/近邻.md。'
    bpy.context.view_layer.update()
    return c
