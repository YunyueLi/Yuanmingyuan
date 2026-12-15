"""海岳开襟东南檐角。以原风铎口沿为原点，尺度为米，錾刻工序为毫米。

Use pose(t) for shot 1 **before** constructing optics.make_culler. Call
setup(scene) once in place of the old fill. Does not key or render frames.
"""
from math import radians, cos, sin, pi


MOUTH = (1537.32718, 192.67282, 9.020534075889)
SUN = (.91, 1.14)  # intensity, disc in degrees


def pose(t):
    """A short lateral move around the chased front, with focus on the bronze."""
    t = min(1., max(0., float(t)))
    u = .72*t + .28*t*t*t*(10 + t*(-15 + 6*t))
    a = radians(-104.5 - 6.6*u)
    x, y, z = MOUTH
    d = 2.35 - .21*u
    right = .127 - .026*u
    eye = x+d*cos(a), y+d*sin(a), z+.248+.046*u
    aim = x-right*sin(a), y+right*cos(a), z+.080-.012*u
    # Start just below the eight-petalled boss. The mark is on the front
    # panel in its own 18-degree frame, not the centre of the instrument.
    tilt = radians(18)
    h = .116 + .04*u
    r = .0545 + (.232-h)*.106
    focus = (x+r*sin(tilt)-.012*cos(tilt), y-r*cos(tilt)-.012*sin(tilt), z+h)
    return dict(eye=eye, aim=aim, focus=focus, lens=69., stop=5.6,
                ev=.37, az=43., el=9.6)


def _metals():
    import chime
    # chime.metal uses three object-space scales of relief. The higher
    # ridges take a polished edge. Green oxide accumulates in the recesses.
    return [
        chime.metal('沉棕熟铜','886546',('48342C','B78C57','243F39','658778'),.346,.899,.553),
        chime.metal('云纹露铜','C09259',('764B2D','E7BE7C','365047','749078'),.277,.932,.618),
        chime.metal('口内熏色','564336',('2A241F','796348','253A34','445D50'),.456,.763,.514),
        chime.metal('锻铁乌色','534B42',('2C292A','7C6E56','473728','6E5A42'),.363,.856,.568),
        chime.metal('錾槽留青','493B2D',('302621','715334','1D3532','567767'),.412,.68,.488),
    ]


def _hook(chime):
    # The former low point was tangent to the *outside* of the handle.
    # Pass the iron through the space beneath the 7.5 mm arch instead.
    # At the centre the wire crown is at 266.5+7 = 281-7.5 mm. The
    # upper jaw still bears against the original chain at 371+22-7 mm.
    p = chime.Part('双钩穿桥')

    def bend(z, r, lo, hi):
        a = [radians(lo+(hi-lo)*j/48) for j in range(49)]
        return [(r*cos(t), z+r*sin(t)) for t in a]

    low = bend(285.5, 19., 157, 378)
    high = bend(371., 22., 198, -26)
    bow = chime.cubic([low[-1], (11.,313.), (-14.,340.), high[0]], 34)
    path = low[:-1]+bow+high[1:]
    radii = [4.35+2.65*(min(i,len(path)-1-i,9)/9)**.67 for i in range(len(path))]
    p.sweep(chime.IRON, [(0,y,z) for y,z in path], radii, (1,0,0), 22)
    return p


def _chasing(chime):
    p = chime.Part('口沿露铜与冠线')
    for j in range(4):
        normal = chime.rotate((0,-1,0), j*pi/2)
        for z, r, mat in [(230., .82, chime.BURNISH),
                          (228., .43, chime.RECESS),
                          (87., .65, chime.RECESS)]:
            p.sweep(mat, [chime.side(i, z, j, .15) for i in range(-72,73)],
                    r, normal, 10)
        # Follow the scallop and stop before each open heart slit.
        for a,b in [(-72,-42), (-30,30), (42,72)]:
            for z, r, mat in [(2.,.91,chime.BURNISH), (4.1,.56,chime.RECESS)]:
                path = [chime.side(i, z, j, .25) for i in range(a,b+1)]
                p.sweep(mat, path, r, normal, 10)
    return p


def _bronze(s):
    import bpy
    import chime
    mats = _metals()
    body = s.objects['铜铎  心形镂口与四面圆穿']
    hook = s.objects['铜铎  锻弯双钩']
    for ob in s.objects:
        if ob.type != 'MESH' or not ob.name.startswith('铜铎  '):
            continue
        for i in range(min(5, len(ob.data.materials))):
            ob.data.materials[i] = mats[i]
    part = _hook(chime)
    mesh = bpy.data.meshes.new(part.title)
    mesh.from_pydata([(x*.001,y*.001,z*.001) for x,y,z in part.v], [], part.f)
    for m in mats:
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index', part.m)
    mesh.polygons.foreach_set('use_smooth', [len(f)==4 for f in part.f])
    mesh.update()
    hook.data = mesh
    p = _chasing(chime)
    if not s.objects.get(p.title):
        chime.attach(p, body.users_collection[0], mats)


def _eaves(s):
    import craft
    # White glints on long, uniformly red cylindrical rafters read as PVC.
    # A worn satin binder follows the splayed rafter grain, with a separate
    # darker soffit. Keep the original fired glaze, moulded tiles and drops.
    old = s.objects['海岳开襟  下檐'].data.materials
    repl = {
        '海岳  朱漆':craft.material('翼角  丹砂罩漆','652A1A',.488,0,39,.00055,.5,(1,.097,1),.075),
        '棂心  紫檀色漆':craft.material('翼角  阴面髹木','48281C',.526,0,31,.00048,.46,(.086,1,1),.056),
        '海岳  藻青':craft.material('翼角  深青油饰','153841',.446,0,24,.00042,.31,(.111,1,1),.099),
        '褪金  赭黄':craft.material('翼角  泥金细边','997038',.394,.52,32,.00023,.32),
    }
    for i,m in enumerate(old):
        if m and m.name in repl:
            old[i] = repl[m.name]
    # Weathered blue-green sleeves where the exposed cylindrical timbers
    # enter the flower caps. Local -Y is the splayed rafter axis in eave.py.
    # Sleeves start 73 mm behind the cap face and overlap both members.
    mesh = craft.Mesh()
    mesh.spin(repl['海岳  藻青'], 0,0,
              [(-.134,.053),(-.131,.0555),(-.081,.0555),(-.073,.055)], 36)
    for z in (-.127, -.092):
        mesh.spin(repl['褪金  赭黄'], 0,0,
                  [(z-.002,.055),(z-.001,.0559),(z+.001,.0559),(z+.002,.055)], 36)
    mesh.v = [(x,-z,y) for x,y,z in mesh.v]
    from mathutils import Vector
    import bpy
    me = bpy.data.meshes.new('椽头青箍')
    me.from_pydata(mesh.v, [], mesh.f)
    for mat in (repl['海岳  藻青'], repl['褪金  赭黄']):
        me.materials.append(mat)
    me.polygons.foreach_set('material_index', mesh.mi)
    me.polygons.foreach_set('use_smooth', mesh.sm)
    me.update()
    for cap in list(s.objects):
        if cap.name.startswith('海岳  椽头栀花') and (cap.location-Vector(MOUTH)).length < 3.2:
            band = bpy.data.objects.new('翼角  椽头青箍', me)
            cap.users_collection[0].objects.link(band)
            band.matrix_world = cap.matrix_world.copy()


def setup(s):
    """Set up the 2 s camera test in a fresh production scene."""
    import stage
    from mathutils import Vector
    stage.s = s
    _bronze(s)
    _eaves(s)
    base = Vector(MOUTH)
    # Reflections are deliberately narrow and off-axis. None of these
    # sources faces squarely into the visible chased wall.
    for label, pos, w, h, strength, rgb in [
        ('东檐晨光',(.51,.62,.337),.139,.49,3.7,(1.,.656,.328)),
        ('云头反金',(.59,-.28,.241),.075,.405,.89,(1.,.784,.518)),
        ('水色透青',(-.35,.427,.134),.183,.416,.72,(.531,.747,1.)),
    ]:
        light = stage.light(label, base+Vector(pos), base+Vector((0,0,.147)),
                            w,h,strength,rgb)
        light.visible_camera = False
        light.visible_volume_scatter = False
    # Keep mist physically beyond the foreground, so no haze is blended
    # over the metal. It runs out over the far water and the eastern trees.
    tile = stage.light('瓦当天光',base+Vector((-.73,-.82,.69)),base+Vector((-.24,-.17,.43)),.44,.28,2.65,(.71,.834,1.))
    tile.visible_camera=False
    tile.visible_volume_scatter=False
    stage.volume((1584.,292.,12.),(170.,168.,30.),.00148)
    sky = next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
    if hasattr(sky,'aerosol_density'):
        sky.aerosol_density = 1.93
