# SPDX-License-Identifier: GPL-3.0-or-later
"""海岳开襟东南角风铎，按所见清方檐铃比拟。尺寸用毫米，输出米。
在 haiyue.build() 后运行 build()。独立调用不切换场景或改变摄影机。
"""
from math import cos, sin, hypot, pi, tau, sqrt, radians, copysign
from collections import Counter

COL = '25  海岳开襟  檐铃'
EAVE = '海岳开襟  下檐'
T = .963
X = 5.61 + (9.47-5.61)*T
H = 5.031 + 1.461*(1-T)*(1-.421*T) + .683*T**2 - .606
MOUTH = (1528+X, 202-X, 3.93+H)
ANGLE = radians(18)
CAST, BURNISH, SHADE, IRON, RECESS = range(5)


def shot(title, a, distance, eye_z, z, reach, lens, fstop, exposure):
    a = radians(a)
    def at(d, h):
        return (MOUTH[0]+d*cos(a), MOUTH[1]+d*sin(a), MOUTH[2]+h)
    return title, at(distance, eye_z), at(reach, z), lens, fstop, exposure


# 36 mm sensor, horizontal fit. Focus is on the chased wall, not the centre of the void.
SHOTS = (
    shot('檐铃', -48, 2.95, -.174, .145, .071, 70, 8, 1.2),
    shot('铜铎云纹', 130, 1.202, .149, .124, .071, 84, 9, 2.0),
)


def mix(a, b, t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def cubic(path, n=9):
    out = [path[0]]
    assert (len(path)-1)%3 == 0
    for i in range(0,len(path)-1,3):
        a,b,c,d = path[i:i+4]
        for j in range(1,n+1):
            t = j/n
            p,q,r = mix(a,b,t),mix(b,c,t),mix(c,d,t)
            out.append(mix(mix(p,q,t),mix(q,r,t),t))
    return out


def rotate(p, a):
    x,y,z = p
    return x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z


def unit(p):
    ln = sqrt(sum(t*t for t in p))
    return tuple(t/ln for t in p)


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


class Part:
    """Coordinates are relative to the mouth, to retain submillimetre cuts."""
    def __init__(self, title, bevel=0):
        self.title = '铜铎  '+title
        self.v, self.f, self.m = [], [], []
        self.bevel = bevel

    def vertex(self,p):
        self.v.append(p)
        return len(self.v)-1

    def face(self,mat,indices):
        self.m.append(mat)
        self.f.append(tuple(indices))

    def bridge(self,mat,a,b,closed=True):
        for i in range(0 if closed else 1,len(a)):
            self.face(mat,(a[i-1],a[i],b[i],b[i-1]))

    def sweep(self,mat,path,r,normal=(0,1,0),n=10,closed=False):
        """Parallel sections on a near-planar wire. 'normal' points out of the path plane."""
        for i,p in enumerate(path):
            a = path[i-1] if i or closed else p
            b = path[(i+1)%len(path)] if i+1<len(path) or closed else p
            t = unit(tuple(y-x for x,y in zip(a,b)))
            e = unit(cross(normal,t))
            f = cross(t,e)
            rr = r if isinstance(r,(float,int)) else r[i]
            ring = [self.vertex(tuple(x+rr*(u*cos(tau*j/n)+v*sin(tau*j/n))
                    for x,u,v in zip(p,e,f))) for j in range(n)]
            if i:
                self.bridge(mat,prev,ring)
            else:
                start = ring
            prev = ring
        if closed:
            self.bridge(mat,prev,start)
        else:
            self.face(mat,reversed(start))
            self.face(mat,prev)

    def turn(self,mat,profile,n=48):
        for i,(z,r) in enumerate(profile):
            ring = [self.vertex((r*cos(tau*k/n),r*sin(tau*k/n),z)) for k in range(n)]
            if i:
                self.bridge(mat,prev,ring)
            else:
                self.face(mat,reversed(ring))
            prev = ring
        self.face(mat,prev)

    def link(self,mat,z,rx,rz,wire,a=0):
        path = [rotate((rx*cos(tau*j/56),0,z+rz*sin(tau*j/56)),a) for j in range(56)]
        self.sweep(mat,path,wire,rotate((0,1,0),a),16,True)


def side(u,z,q,offset=0):
    """Bowed panels, four radiused arrises and a scalloped, accelerated flare."""
    b = max(0,(90-z)/90)
    h = z+(5.6-5.6*cos(tau*u/72))*b*b
    w = 54.5+(232-z)*.106+36*b*b+offset
    x = abs(u)
    if x>66:
        t = (x-66)*pi/24
        x,y = 66+6*sin(t), -66-6*cos(t)
    else:
        y = -72
    return rotate((copysign(x*w/72,u),y*w/72,h),q*pi/2)


def shell():
    """Make both skins from a common atlas. Only open edges become pierced returns."""
    m = Part('心形镂口与四面圆穿',.48)
    lookup, inner, boundary = {}, {}, {}
    def pair(p,b):
        key = tuple(round(x,6) for x in p)
        if key not in lookup:
            lookup[key] = m.vertex(p)
            inner[lookup[key]] = m.vertex(b)
        return lookup[key]
    def face(vertices):
        m.face(CAST,vertices)
        m.face(SHADE,(inner[j] for j in reversed(vertices)))
        for i,a in enumerate(vertices):
            b = vertices[(i+1)%len(vertices)]
            if (b,a) in boundary:
                del boundary[b,a]
            else:
                assert (a,b) not in boundary
                boundary[a,b] = True
    def strip(a,b,closed=False):
        for j in range(0 if closed else 1,len(a)):
            face((a[j-1],a[j],b[j],b[j-1]))
    for q in range(4):
        def skin(u,z):
            return pair(side(u,z,q),side(u,z,q,-(3.1+1.45*max(0,1-z/92))))
        def fan(inside,outside,steps,closed=False):
            assert len(inside)==len(outside)
            for i in range(steps+1):
                t = i/steps
                ring = [skin(*mix(a,b,t)) for a,b in zip(inside,outside)]
                if i:
                    strip(ring,last,closed)
                last = ring
        # Each cut is continuous from the heart at the waist into the lower lip.
        stem = cubic([(5.2,0),(2,14),(.8,28),(3.5,40),(5.6,49),(11,56),(11,64)],18)
        heart = cubic([(11,64),(11,69.8),(5.8,73.8),(0,67.4)],24)
        half = stem[:-1]+heart
        slit = half+[(-x,z) for x,z in reversed(half[:-1])]
        edge = [(36,j*2.5) for j in range(36)]+[(36-1.5*j,90) for j in range(48)]
        edge += [(-36,90-2.5*j) for j in range(37)]
        for c in [-36,36]:
            fan([(x+c,z) for x,z in slit],[(x+c,z) for x,z in edge],22)
        # One real opening in the centre of each flat, clear through to the clapper.
        rect = [(j*1.5-72,90) for j in range(96)]+[(72,90+142*j/52) for j in range(52)]
        rect += [(72-j*1.5,232) for j in range(96)]+[(-72,232-142*j/52) for j in range(52)]
        hole = []
        for x,z in rect:
            a,b = unit((x*.87,z-157))
            hole.append((a*7.3,b*6.35+157))
        fan(hole,rect,9,True)
        # Fold in to the crown. Leave the through bolt seat open.
        top = [skin(j*1.5-72,232) for j in range(97)]
        for t in [.08,.28,.64,1.]:
            row = []
            for j in range(97):
                p = m.v[top[j]]
                b = m.v[inner[top[j]]]
                a = unit(p[:2])
                v = (*[x*5.2 for x in a],233.8)
                row.append(pair(mix(p,v,t),mix(b,(v[0],v[1],229.7),t)))
            strip(prev if t>.08 else top,row)
            prev = row
    for a,b in boundary:
        m.face(RECESS,(b,a,inner[a],inner[b]))
    return m


def chasing():
    """Double fillets, a lobed collar and paired cloud scrolls. All crest wires have relief."""
    m = Part('双钩云头与錾线')
    for q in range(4):
        normal = rotate((0,-1,0),q*pi/2)
        def trace(pts,r=.8,loop=False,taper=False):
            radii = [r*(.42+.58*sin(pi*j/(len(pts)-1))**.6) for j in range(len(pts))] if taper else r
            m.sweep(RECESS,[side(x,z,q,-.32*r) for x,z in pts],
                    [k*1.65 for k in radii] if taper else r*1.65,normal,8,loop)
            m.sweep(BURNISH,[side(x,z,q,.67*r) for x,z in pts],radii,normal,9,loop)
        for z,r in [(91,1.15),(95.6,.44),(109,.54),(212,.52),(216.1,1.08),(226,.46)]:
            trace([(1.5*i-72,z) for i in range(97)],r)
        for s in (-1,1):
            for x,r in [(61,.82),(57.5,.38)]:
                trace([(x*s,111+2*i) for i in range(51)],r)
            def draw(controls,r):
                trace([(x*s,z) for x,z in cubic(controls)],r,taper=True)
            # Hooked cloud, its curled foot and the small return inside it.
            draw([(0,190),(15,209),(31,192),(24,181),
                  (19,173),(7,180),(14,186),(16,188),(21,187),(19,184)],1.04)
            draw([(25,192),(40,202),(51,181),(39,176),
                  (34,174),(31,181),(36,183)],.89)
            draw([(44,179),(64,162),(42,150),(34,160),
                  (30,166),(37,171),(41,166)],.86)
            draw([(49,171),(62,142),(24,152),(22,135),
                  (20,120),(45,121),(39,134),(36,139),(29,135),(32,132)],1.02)
            draw([(51,150),(46,145),(40,145),(35,145),
                  (50,142),(50,134),(47,129)],.56)
            draw([(0,134),(8,128),(6,120),(26,121),
                  (14,119),(4,117),(0,124)],.75)
            draw([(1,195),(11,209),(23,203),(28,198),
                  (36,202),(48,196),(51,188)],.49)
            # Small interrupted bead band along the waist.
            for j in range(4):
                x = j*15.3+1.4
                draw([(x,101),(x+5,110),(x+10,95),(x+14,102)],.66)
            # Fine chisel marks extending along the skirts either side of each slit.
            for sign in (-1,1):
                draw([(36+sign*9,7),(36+sign*1,43),(36+sign*13,50),(36+sign*14,64),
                      (36+sign*14,71),(36+sign*9,77),(36+sign*2,73)],.57)
            draw([(2,75),(8,66),(16,66),(13,53),
                  (8,32),(3,25),(2,12)],.64)
        for radius,delta,r in [(8.15,0,.82),(12.5,0,.49),(17.5,2.5,1.04),(21.3,2.5,.43)]:
            arc = []
            for k in range(112):
                a = tau*k/112
                d = radius+delta*cos(8*a)
                arc.append((1.147*d*cos(a),157+d*sin(a)))
            trace(arc,r,True)
    return m


def hanger():
    cap = Part('桥钮与穿心销')
    bridge = cubic([(-31,230),(-31,251),(-27,281),(0,281),
                    (27,281),(31,251),(31,230)],28)
    cap.sweep(CAST,[(x,0,z) for x,z in bridge],7.5,n=20)
    for s in (-1,1):
        for z,h,r,mat in [(233,4,13,CAST),(237,1.7,11,BURNISH),(238.7,2.3,9.8,CAST)]:
            cap.sweep(mat,[(s*30,0,z-.35),(s*30,0,z+h)],r,n=28)
    cap.turn(IRON,[(221,4.8),(234,5.1),(234.2,8.5),(235.7,9),(238,7.6),(239.8,4.1)])
    cap.turn(BURNISH,[(225.5,7),(226.8,9),(229.9,9)])
    cap.link(IRON,211,12,14,3.5)
    hook = Part('锻弯双钩')
    def arc(z,r,start,end):
        return [(r*cos(radians(t)),z+r*sin(radians(t))) for t in
                (start+(end-start)*i/38 for i in range(39))]
    low = arc(317,21.5,154,378)
    high = arc(371,22,198,-26)
    bend = low[:-1]+cubic([low[-1],(15.6,337.5),(-15.6,349.5),high[0]],24)+high[1:]
    taper = [min(i,len(bend)-1-i,6)/6 for i in range(len(bend))]
    hook.sweep(IRON,[(0,y,z) for y,z in bend],[4.5+2.5*t**.7 for t in taper],(1,0,0),18)
    chain = Part('活环与檐钉')
    chain.link(IRON,402,18,22,6)
    chain.link(IRON,435,20,23,6,pi/2)
    chain.turn(IRON,[(456,5.9),(462,8),(479,8),(480,6.8),(521,6.8)])
    chain.turn(CAST,[(468,7.8),(469,10.8),(471,12),(473,11.6),
                     (474,10.6),(480,10.6),(482,13.4),(484,14.6),(497,14.6)])
    chain.turn(BURNISH,[(475,10.5),(476.2,11.7),(478,10.7)])
    return cap, hook, chain


def clapper():
    bar = Part('内环与铎舌')
    bar.link(IRON,193.5,8.5,10,3,pi/2)
    bar.turn(IRON,[(-28,3.4),(181,3.4),(185,3.65)],24)
    bar.turn(CAST,[(-10,3.2),(-8,6),(-3,8),(-.2,14),(3,18),(7,21),
                   (11,21.6),(17,21.6),(21,20),(24,17),(27,10),(31,7),(33,3.3)])
    bar.turn(BURNISH,[(10,21.2),(12.1,21.95),(16,21.95),(17.8,21.25)])
    bar.link(IRON,-36,8.9,10.2,2.45)
    bar.link(IRON,-51.3,7,9.8,2.25,pi/2)
    leaf = Part('受风叶与折筋',.26)
    leaf.link(CAST,-65.55,7,8.5,1.8)
    # Small folded stock below the swivel, bowed towards one face.
    left = cubic([(5,-71),(6,-89),(23,-82),(29,-103),
                  (37,-129),(10,-141),(1,-189)],32)
    def foil(x,z,d=0):
        return (x,.0045*x*x+.00031*(z+71)**2+d,z)
    for i,(r,z) in enumerate(left):
        front = [leaf.vertex(foil(r*(j/10-1),z,-.58)) for j in range(21)]
        back = [leaf.vertex(foil(r*(1-j/10),z,.58)) for j in range(21)]
        if i:
            leaf.bridge(CAST,front+back,prev)
        else:
            leaf.face(CAST,front+back)
        prev = front+back
    leaf.face(CAST,reversed(prev))
    for s in (-1,1):
        leaf.sweep(BURNISH,[foil(s*w,z) for w,z in left],.79,(0,1,0),8)
        leaf.sweep(BURNISH,[foil(0,z,.52*s) for w,z in left],.86,(0,1,0),8)
        leaf.sweep(CAST,[foil(0,-78,0),foil(0,-78,s*1.44)],2.7,(0,0,1),24)
    return bar,leaf


def parts():
    return shell(),chasing(),*hanger(),*clapper()


def srgb(text):
    return tuple(((int(text[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)


def metal(name,base,colours,rough,metallic,threshold):
    """Separate worn bronze, exposed oxide and casting roughness in local metre space."""
    import bpy
    name = '铜铎  '+name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = srgb(base)
    m.roughness, m.metallic = rough, metallic
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    def node(typ,x,y,label):
        o = nodes.new('ShaderNode'+typ)
        o.location = (x,y)
        o.label = label
        return o
    bs = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.location = (650,280)
    next(n for n in nodes if n.type=='OUTPUT_MATERIAL').location = (985,280)
    co = node('TexCoord',-1430,200,'随器身运动').outputs['Object']
    def noise(scale,detail,y,label):
        n = node('TexNoise',-1210,y,label)
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .68
        link(co,n.inputs['Vector'])
        return n.outputs['Fac']
    wide = noise(11,5.6,520,'铜色深浅')
    mid = noise(133,4.2,200,'氧化斑缘')
    fine = noise(1010,2.8,-120,'铸面砂眼')
    def ramp(inp,x,y,knots,label):
        n = node('ValToRGB',x,y,label)
        c = n.color_ramp
        c.interpolation = 'EASE'
        for i,(t,value) in enumerate(knots):
            e = c.elements[i] if i<2 else c.elements.new(t)
            e.position = t
            e.color = srgb(value) if isinstance(value,str) else (value,)*3+(1.,)
        link(inp,n.inputs[0])
        return n.outputs[0]
    def blend(a,b,f,x,y,label):
        n = node('MixRGB',x,y,label)
        if isinstance(f,float):
            n.inputs[0].default_value = f
        else:
            link(f,n.inputs[0])
        for j,v in enumerate([a,b],1):
            if isinstance(v,float):
                n.inputs[j].default_value = (v,)*3+(1.,)
            else:
                link(v,n.inputs[j])
        return n.outputs[0]
    body = ramp(wide,-845,520,[(.28,colours[0]),(.72,colours[1]),(.5,base)],'色温与旧色')
    oxide = ramp(mid,-845,230,[(.35,colours[2]),(.72,colours[3])],'薄锈')
    variation = blend(wide,mid,.48,-845,-65,'斑驳')
    masks = ramp(variation,-500,100,[(threshold,0.),(threshold+.098,.94)],'深处留青')
    link(blend(body,oxide,masks,-70,455,'显铜与斑锈'),bs.inputs['Base Color'])
    shine = ramp(mid,-505,-155,[(.26,rough-.093),(.75,rough+.119)],'磨亮细痕')
    link(blend(shine,.64,masks,195,75,'粗糙度'),bs.inputs['Roughness'])
    link(blend(metallic,.17,masks,175,268,'氧化处失去金属反光'),bs.inputs['Metallic'])
    last = None
    for k,(sample,depth,power) in enumerate([(mid,.00019,.31),(fine,.000068,.48)]):
        bump = node('Bump',-230+k*262,-255,'铸面肌理')
        bump.inputs['Strength'].default_value = power
        bump.inputs['Distance'].default_value = depth
        link(sample,bump.inputs['Height'])
        if last:
            link(last,bump.inputs['Normal'])
        last = bump.outputs['Normal']
    link(last,bs.inputs['Normal'])
    return m


def palette():
    return [
        metal('旧熟铜','A47B4B',('684637','CFAB6A','334236','68907C'),.326,.88,.569),
        metal('磨亮线脚','C89A58',('91623B','E3C07F','4A563F','7D9884'),.237,.94,.645),
        metal('内膛暗铜','71543C',('3B3029','987753','25362C','637460'),.446,.72,.532),
        metal('青黑吊铁','605042',('2D2A2B','877462','50382C','806248'),.348,.78,.575),
        metal('凹线留青','684B2F',('3D3327','906644','2B443D','63957B'),.398,.67,.516),
    ]


def original_verts(mesh):
    """Check all eight lathe rings and the topology before removing the old bell only."""
    pattern = [(.409,.014,5),(.181,.014,5),(0,.118,10),(.042,.102,10),
               (.141,.077,10),(.199,.031,10),(-.156,.032,6),(.015,.012,6)]
    rows = Counter()
    selected = set()
    for v in mesh.verts:
        x,y,z = v.co
        if abs(x-X)>.119 or abs(y+X)>.119 or abs(z-H-.126)>.285:
            continue
        r = hypot(x-X,y+X)
        for i,(dz,radius,count) in enumerate(pattern):
            if abs(z-H-dz)<.00002 and abs(r-radius)<.00002:
                rows[i] += 1
                selected.add(v)
                break
    if not selected:
        return selected
    faces = {f for v in selected for f in v.link_faces}
    if ([rows[i] for i in range(8)]!=[p[2] for p in pattern] or
        any(v not in selected for f in faces for v in f.verts) or
        Counter(len(f.verts) for f in faces)!={4:41,5:2,6:2,10:2}):
        raise ValueError('海岳下檐旧件拓扑与预期不同，保留原网格。')
    return selected


def attach(part,col,materials):
    import bpy
    me = bpy.data.meshes.new(part.title)
    me.from_pydata([(x*.001,y*.001,z*.001) for x,y,z in part.v],[],part.f)
    for mat in materials:
        me.materials.append(mat)
    me.polygons.foreach_set('material_index',part.m)
    me.polygons.foreach_set('use_smooth',[len(face)==4 for face in part.f])
    me.update()
    obj = bpy.data.objects.new(part.title,me)
    col.objects.link(obj)
    obj.location = MOUTH
    obj.rotation_euler.z = ANGLE
    if part.bevel:
        bevel = obj.modifiers.new('磨圆穿口','BEVEL')
        bevel.width = .001*part.bevel
        bevel.limit_method = 'ANGLE'
        bevel.angle_limit = .90
        bevel.segments = 3
        bevel.harden_normals = True
    return obj


def cameras(scenes):
    import bpy
    from mathutils import Vector
    name = '09  三园取景'
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    for scene in scenes:
        if col.name not in scene.collection.children:
            scene.collection.children.link(col)
    result = []
    for title,eye,target,lens,fstop,ev in SHOTS:
        name = '巡景  '+title
        camera = bpy.data.objects.get(name)
        if camera is None:
            data = bpy.data.cameras.new(title)
            data.clip_start = .01
            data.clip_end = 6500
            data.lens = lens
            data.sensor_width = 36
            data.sensor_fit = 'HORIZONTAL'
            if title == '铜铎云纹':
                data.shift_y = -.017  # Keep the lower lip clear of the 16∶9 frame.
            camera = bpy.data.objects.new(name,data)
            col.objects.link(camera)
            camera.location = eye
            v = Vector(target)-Vector(eye)
            camera.rotation_euler = v.to_track_quat('-Z','Y').to_euler()
            data.dof.use_dof = True
            data.dof.aperture_blades = 9
            data.dof.aperture_fstop = fstop
            data.dof.focus_distance = v.length
            camera['exposure'] = ev
        result.append(camera)
    return result


def build():
    """Invoke once per master, after haiyue. Repeated calls preserve hand edits."""
    import bpy, bmesh
    roof = bpy.data.objects.get(EAVE)
    if not roof or roof.type!='MESH':
        raise RuntimeError('请先生成海岳开襟下檐。')
    if roof.parent or any(abs(a-b)>1e-4 for a,b in zip(roof.location,(1528,202,3.93))) or (
            any(abs(a)>1e-6 for a in roof.rotation_euler) or any(abs(a-1)>1e-6 for a in roof.scale)):
        raise ValueError('海岳开襟下檐坐标已经改动，保留原网格。')
    scenes = [s for s in bpy.data.scenes if s.objects.get(EAVE)==roof]
    if not scenes:
        raise RuntimeError('主楼下檐未链接到当前文件的场景中。')
    col = bpy.data.collections.get(COL)
    if col and len(col.objects)!=7:
        raise RuntimeError('已有同名集合，但构件数不符。保留原工程。')
    mesh = bmesh.new()
    try:
        mesh.from_mesh(roof.data)
        old = original_verts(mesh)
        if not old and not col and not roof.get('东南檐铃已替换'):
            raise ValueError('未找到海岳开襟东南角原吊件，保留原网格。')
        if col is None:
            materials = palette()
            pieces = parts()
            col = bpy.data.collections.new(COL)
            for piece in pieces:
                attach(piece,col,materials)
            col['参照'] = '清方檐铃，类比推演。见 research/檐铃.md'
        if old:
            bmesh.ops.delete(mesh,geom=list(old),context='VERTS')
            if roof.data.users>1:
                roof.data = roof.data.copy()
            mesh.to_mesh(roof.data)
            roof.data.update()
            roof['东南檐铃已替换'] = True
    finally:
        mesh.free()
    for scene in scenes:
        if col.name not in scene.collection.children:
            scene.collection.children.link(col)
    cameras(scenes)
    return col
