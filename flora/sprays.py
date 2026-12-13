# SPDX-License-Identifier: GPL-3.0-or-later
"""万方安和的夏梢。按现有树的木质母枝定位，保留每一株的树位与原始数据。

在主场景执行 from flora import sprays; sprays.install()，用 sprays.remove()
还原。随 Grove 及 Flora 原集合共享到昼夜和剪辑场景，网页导出 grove 与 life。
每组松槐枫夏梢以四圈四边形木管开头，梢间的小侧枝用三圈三边形。网页按前者
分组做远景轮廓，柳条另循 web/breeze.js 规定的 52 点枝、4 点叶。单位为米。
松针内层按相邻针束的共同外缘合并成分叉叶扇，外缘保留分立的双针。国槐小叶
适度放大，避免中距离闪烁。分枝和色泽均属环境推演，树种依据见 flora/README.md。

形态参考
https://www.conifers.org/pi/Pinus_tabuliformis.php
https://plants.ces.ncsu.edu/plants/styphnolobium-japonicum/
https://plants.ces.ncsu.edu/plants/acer-truncatum/
https://shflora.ibiodiversity.net/pages/Salix_matsudana.html
https://shflora.ibiodiversity.net/pages/Salix_babylonica.html
分级与运动参考
https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-4-next-generation-speedtree-rendering
https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-6-gpu-generated-procedural-wind-animations-trees
"""
from math import sin, cos, tau, pi, atan2, hypot
from random import Random
from collections import Counter
import bpy
import numpy as np
from . import Mesh, V, Z, polar, mix, mul

_TAG = '池岸夏梢'
_BASE = '夏梢原型'
_SALT = {'pine': 71, 'locust': 1237, 'maple': 2083}
_NAMES = {'pine': '油松  针束', 'locust': '国槐  羽叶', 'maple': '夏枫  掌叶'}
_GOLD = 2.3999632297
_O = V((0., 0., 0.))


def _point(line, t):
    length = len(line)-1
    i = min(int(t*length), length-1)
    return line[i].lerp(line[i+1], t*length-i)


def _axes(direction):
    y = Z.cross(direction)
    if y.length_squared < .000001:
        y = V((0, 1, 0))
    y.normalize()
    return y, direction.cross(y).normalized()


def _leaflet(m, base, direction, length, shade, u):
    # Taper at the rachis, rounded basal shoulders, a swept outer edge and
    # pointed drip tip. A shallow central keel catches light on the folded blade.
    x = direction.normalized()
    y, up = _axes(x)
    twist = u(-.67, .67)
    y = (y*cos(twist)+up*sin(twist))*(length*u(.254, .331))
    a = x*length
    fold = up*(length*u(.065, .138))
    i = m.p(base, mul(shade, .68))
    m.p(base+a*.31-y*.82+fold*.23, mul(shade, .92))
    m.p(base+a*.69-y*.86-fold*.25, shade)
    m.p(base+a-fold*.64, mul(shade, 1.17))
    m.p(base+a*.58+y-fold*.31, mul(shade, 1.025))
    m.p(base+a*.24+y*.71, mul(shade, .81))
    m.face(i, i+1, i+2, i+3)
    m.face(i, i+3, i+4, i+5)


def _compound(m, base, heading, inclination, color, u):
    scale = u(.217, .342)
    axis = (polar(heading)+Z*inclination).normalized()
    side, up = _axes(axis)
    mid = base + axis*(scale*.49) + up*(scale*.094)
    end = base + axis*scale - Z*(scale*u(.12, .39))
    line = [base, mid, end]
    m.use('Culm')
    m.tube(line, [.0022, .00163, .00091], (.113, .147, .034), 3)
    m.use('Salix')
    pairs = 3 if scale < .25 else 4 if scale < .312 else 5
    roll = u(-.46, .46)
    side = side*cos(roll)+up*sin(roll)
    size = u(.081, .113)
    for j in range(pairs):
        t = .138+.74*j/pairs
        for sign in (-1, 1):
            root = _point(line, t+sign*.016)
            direction = side*sign + axis*(u(.29, .65)+.28*t) + Z*u(-.48, .29)
            _leaflet(m, root, direction, size*(.8+.19*sin(t*pi))*u(.88, 1.16),
                     mul(color, u(.74, 1.12)+.12*t), u)
    _leaflet(m, end, axis-Z*.4, size*u(.76, 1.03), mul(color, 1.14), u)


def _lobed(m, base, angle, scale, shade, u):
    x = (polar(angle)+Z*u(-.7, .45)).normalized()
    y, up = _axes(x)
    roll = u(-.55, .55)
    y = (y*cos(roll)+up*sin(roll))*scale*u(.51, .64)
    # Five unequal points. The leaf base and the centre of the radial folds
    # form a short petiole, so both members of each pair meet the shoot.
    rim = [(0, 0), (.16, -.42), (.24, -.92), (.34, -.52), (.69, -.86),
           (.55, -.31), (1, -.05), (.56, .34), (.75, .81),
           (.31, .49), (.23, .94), (.14, .43)]
    i = m.p(base+x*(scale*.36)+up*(.107*scale), mul(shade, 1.08))
    for j, (a, b) in enumerate(rim):
        bend = .03*sin(pi*a)-.096*a*a + .027*(j%2)
        m.p(base+x*(a*scale)+y*b+up*(scale*bend), mul(shade, .77+a*.32+.08*abs(b)))
    for j in range(len(rim)):
        m.face(i, i+j+1, i+(j+1)%len(rim)+1)


def _maple(m, base, heading, inclination, color, u):
    line = [base, base+polar(heading)*.135+Z*(.077+.1*inclination),
            base+polar(heading)*u(.21, .36)+Z*(.22*inclination)]
    m.use('Culm')
    m.tube(line, [.0035, .0022, .00135], (.122, .082, .025), 3)
    m.use('Salix')
    for k in range(3):
        a = heading+1.12+k*1.47+u(-.3, .3)
        for sign in (-1, 1):
            _lobed(m, _point(line, .227+.38*k), a+sign*pi*.5, u(.103, .18),
                   mul(color, .84+.087*k+u(-.19,.17)), u)


def _needles(m, base, heading, slope, color, u):
    axis = (polar(heading)+Z*slope).normalized()
    side, up = _axes(axis)
    span = u(.213, .365)
    line = [base, base+axis*(span*.48)-Z*.019, base+axis*span+Z*.059]
    m.use('Cortex')
    m.tube(line, [.0051, .0044, .0021], (.146, .081, .039), 3)
    m.use('Salix')
    phase = u(0, tau)
    for j in range(14):
        a = phase+j*_GOLD
        t = .023+.965*j/13
        pos = _point(line, t)
        rad = side*cos(a)+up*sin(a)
        wing = up*cos(a)-side*sin(a)
        along = (axis*(.29+t*.72)+rad+Z*(.058+.29*t)).normalized()
        tip = along*u(.105, .164)
        tint = mul(color, u(.69,1.14)+.22*t)
        # Several neighbouring needle pairs with a slit edge in the inner tier.
        w = wing*u(.023, .036)
        i = m.p(pos, mul(tint, .58))
        m.p(pos+tip*.61-w*.78, tint)
        m.p(pos+tip*1.036-w*.61, mul(tint, 1.18))
        m.p(pos+tip*.274+rad*.004, mul(tint, .89))
        m.p(pos+tip*1.088+w*.68, mul(tint, 1.14))
        m.p(pos+tip*.72+w*.81, tint)
        m.face(i,i+1,i+3)
        m.face(i+1,i+2,i+3)
        m.face(i,i+3,i+5)
        m.face(i+3,i+4,i+5)
        # Pairs diverge from the same sheath on the lit edge.
        if j%2:
            for sign in (-1, 1):
                foot = pos-wing*.00097
                i = m.p(foot, mul(tint, .76))
                m.p(foot+wing*.00194, tint)
                m.p(pos+tip*.90+rad*.022+wing*sign*u(.006, .024), mul(tint, 1.19))
                m.face(i, i+1, i+2)


def _cluster(kind, index):
    u = Random(_SALT[kind]+index*619).uniform
    pine = kind == 'pine'
    detail = {'pine': _needles, 'locust': _compound, 'maple': _maple}[kind]
    dark, light = {
        'pine': ((.009, .032, .019), (.069, .147, .039)),
        'locust': ((.015, .049, .019), (.149, .269, .047)),
        'maple': ((.019, .057, .017), (.155, .243, .036))
    }[kind]
    tone = u(.86, 1.14)
    m = Mesh()
    count = 12 if pine else 11
    for j in range(count):
        # Horizontal tiers in pine, rising then arching forks in deciduous
        # crowns. Offset the centre in the parent limb's half-plane.
        a = j*_GOLD + index*.45 + u(-.29, .29)
        out = polar(a)
        turn = polar(a+pi/2)*u(-.175, .175)
        spread = u(.48, 1.03)
        rise = u(.027, .35) if pine else u(-.19, .73)
        if j%4==0:
            rise += .21 if pine else .34
            spread *= .68
        tip = out*spread + V((.183, 0, rise))
        bow = Z*(u(-.16, .025) if pine else u(.035, .19))
        path = [_O, tip*.32+bow*.72+turn*.54, tip*.71+bow+turn, tip]
        wood = (.129, .075, .034) if pine else (.082, .069, .043)
        m.use('Cortex')
        m.tube(path, [.0107, .0072, .005, .0024], mul(wood, u(.77, 1.23)), 4)
        shade = mix(dark, light, max(.15, min(.93, u(.17, .62)+.31*rise)))
        n = 6 if pine else 7 if kind == 'locust' else 5
        for k in range(n):
            t = .12+.88*(k+u(.01,.94))/n if k<n-1 else 1.
            direction = a+(-1)**k*u(.54, 1.73) if k<n-1 else a+u(-.48, .48)
            slope = u(-.16, .68) if pine else u(-.59, .88)
            color = mul(shade, (.72+t*.38)*tone*u(.87, 1.14))
            detail(m, _point(path,t), direction, slope, color, u)
    return _finish(m, f'Grove.spray.{kind}.{index}')


def _finish(m, name):
    me = m.done(name)
    me[_TAG] = 1
    return me


def _read(me):
    p = np.empty((len(me.vertices), 3), 'f4')
    me.vertices.foreach_get('co', p.ravel())
    return p


def _body(me):
    # Extract the actual edited Cortex surfaces. The 16-vertex terminal
    # tubes in groves.py contain four cross-sections with four vertices each.
    xyz = _read(me)
    original = me.name
    slot = next(i for i, mat in enumerate(me.materials) if mat.name == 'Flora  Cortex')
    mat = np.empty(len(me.polygons), 'i4')
    me.polygons.foreach_get('material_index', mat)
    wood = np.flatnonzero(mat == slot)
    polys = [tuple(me.polygons[int(i)].vertices) for i in wood]
    keep = np.unique(np.fromiter((i for face in polys for i in face), dtype='i4'))
    mapping = np.empty(len(xyz), 'i4')
    mapping[keep] = np.arange(len(keep))
    colors = np.empty((len(xyz), 4), 'f4')
    me.color_attributes['Pigment'].data.foreach_get('color', colors.ravel())
    m = Mesh()
    m.use('Cortex')
    for i in keep:
        m.p(xyz[i], colors[i,:3])
    for face in polys:
        m.face(*(int(mapping[i]) for i in face))
    forks = []
    for i, face in enumerate(polys):
        # Cap winding is reversed in Mesh.tube. Look ahead past 12 quads
        # to the end cap so contiguous primary/root cylinders cannot match.
        if len(face)!=4 or tuple(face)!=tuple(range(face[0], face[0]-4, -1)):
            continue
        start = face[-1]
        if i+13 >= len(polys) or polys[i+13]!=tuple(range(start+12, start+16)):
            continue
        forks.append(tuple(V(p) for p in xyz[start:start+16].reshape(4,4,3).mean(1)))
    if len(forks) != (80 if '.pine.' in original else 70):
        raise ValueError((original, '母枝拓扑已经改变', len(forks)))
    me.name = '留存  '+original
    body = _finish(m, original)
    body[_BASE] = me
    return body, forks


def _willow(index, falling):
    m = Mesh()
    u = Random(5167+index*137).uniform
    for j in range(5 if falling else 6):
        a = u(-1.23, 1.23)
        axis = polar(a)
        bend = polar(a+pi/2)*u(-.132, .104)
        span = u(.71, 1.36) if falling else u(.59, 1.046)
        fall = u(.84, 2.55) if falling else u(.09, .48)
        lift = u(.14, .53)
        path = []
        for k in range(13):
            t = k/12
            reach = 1-(1-t)**3.9 if falling else t
            path.append(axis*(span*reach)+bend*sin(pi*t)+Z*(lift*t+.197*sin(pi*t)-fall*t**1.47))
        m.use('Culm')
        m.tube(path, [.0048*(1.127-k/12)**1.12 for k in range(13)], (.131,.116,.034), 4)
        m.use('Salix')
        shade = mix((.027,.078,.016), (.154,.278,.048), u(.18,.92))
        n = int(27*(span+.64*fall))
        for k in range(n):
            t = .067+.927*(k+u(.06,.94))/n
            root = _point(path, t)
            angle = a+_GOLD*k+u(-.32,.32)
            direction = (_point(path, t+.005)-_point(path, t-.005)).normalized()
            along = (direction*.67+polar(angle)*u(.35, .82)-Z*u(.18, .69)).normalized()
            length = u(.098, .158) if falling else u(.064, .109)
            twist = u(-.96, .95)
            side, up = _axes(along)
            wing = (side*cos(twist)+up*sin(twist))*length*u(.049,.084)
            mid = root+along*(length*.43)
            col = mul(shade, u(.81,1.17)+.098*t)
            i = m.p(root, mul(col, .59))
            m.p(mid+wing+up*(.033*length), col)
            m.p(mid-wing, mul(col, .87))
            m.p(root+along*length-Z*(.138*length), mul(col, 1.14))
            m.face(i,i+1,i+2)
            m.face(i+2,i+1,i+3)
    return _finish(m, f'Salix.tuft.spray.{falling}.{index}')


def _willow_forks(me):
    points = _read(me)
    ends = [tuple(f.vertices) for f in me.polygons if f.loop_total==5]
    forks = []
    for a,b in zip(ends[::2], ends[1::2]):
        if b[-1]-a[-1]!=34:
            continue
        forks.append(tuple(V(x) for x in points[a[-1]:b[-1]+1].reshape(7,5,3).mean(1)))
    if len(forks)!=240:
        raise ValueError((me.name, '柳枝拓扑已经改变', len(forks)))
    return forks


def _attach(parent, collection, me, title, root, heading, scale):
    obj = bpy.data.objects.new(title, me)
    collection.objects.link(obj)
    obj.parent = parent
    obj.location = root
    obj.rotation_euler.z = heading
    obj.scale = scale
    obj[_TAG] = 1
    return obj


def install():
    """Add summer foliage once. Call remove() before recalculating after edits."""
    scene = bpy.data.scenes.get('万方安和  三园') or bpy.context.scene
    if scene.get(_TAG):
        return dict(scene[_TAG])
    bpy.context.view_layer.update()
    trees = {}
    willows = {}
    for obj in scene.objects:
        if obj.type!='MESH' or obj.hide_render:
            continue
        name = obj.data.name.split('.')
        if len(name)==4 and name[0]=='Grove' and name[1] in _SALT and name[2]=='0':
            trees.setdefault(obj.data, []).append(obj)
        if name[:2]==['Salix', 'skeleton'] and hypot(*obj.matrix_world.translation.xy)<80:
            willows[obj] = _willow_forks(obj.data)
    cache = {}
    tally = Counter()
    try:
        for model, items in trees.items():
            _, kind, _, variant = model.name.split('.')
            body, forks = _body(model)
            tally['木骨'] += 1
            for j, obj in enumerate(items):
                obj.data = body
                coll = obj.users_collection[0]
                rng = Random(_SALT[kind]+103*int(variant)+j*29)
                u = rng.uniform
                tally['乔木'] += 1
                for k, line in enumerate(forks):
                    end = line[-1]
                    axis = end-line[-2]
                    angle = atan2(axis.y, axis.x)
                    # Keep the lower branches tighter where visitors pass.
                    at = u(.9,1.22) if end.z > 2.73 else u(.75, .97)
                    for inner in range(1 + int(k%(4 if kind == 'locust' else 5)==2 and end.z>3.1)):
                        key = (kind, rng.randrange(9))
                        if key not in cache:
                            cache[key] = _cluster(*key)
                        size = at*(.72 if inner else 1.)
                        root = _point(line, .48) if inner else end
                        a = angle+u(-.73,.73)+(1.37 if inner else 0)
                        _attach(obj, coll, cache[key], _NAMES[kind], root, a,
                                (size, size*u(.83,1.16), size*u(.81,1.16)))
                        tally[kind] += 1
        for obj, forks in willows.items():
            falling = obj.name.startswith('垂柳')
            rng = Random(347+int(obj.data.name.split('.')[2]))
            coll = obj.users_collection[0]
            u = rng.uniform
            for j, line in enumerate(forks):
                if rng.random()>.42:
                    continue
                root = _point(line, u(.33, .78))
                axis = root-line[0]
                angle = atan2(axis.y, axis.x) + u(-1.25, 1.25)
                key = ('willow', falling, rng.randrange(7))
                if key not in cache:
                    cache[key] = _willow(key[2], falling)
                z = min(u(.87,1.16), (root.z-1.76)/2.61) if falling else u(.78,1.21)
                if z<.41:
                    continue
                _attach(obj, coll, cache[key], '柳条  侧梢', root, angle,
                        (u(.89,1.2), u(.8,1.18), z))
                tally['柳梢'] += 1
        tally['枝梢原型'] = len(cache)
        scene[_TAG] = dict(tally)
        bpy.context.view_layer.update()
        return dict(tally)
    except Exception:
        remove()
        raise


def remove():
    """Restore original datablocks and remove only the attached child objects."""
    scene = bpy.data.scenes.get('万方安和  三园') or bpy.context.scene
    leaves = [o for o in scene.objects if o.get(_TAG)]
    if leaves:
        bpy.data.batch_remove(ids=leaves)
    for obj in list(scene.objects):
        if obj.type=='MESH' and obj.data.get(_BASE) is not None:
            body = obj.data
            original = body[_BASE]
            if not body.name.startswith('替换  '):
                name = body.name
                body.name = '替换  '+name
                original.name = name
            obj.data = original
    unused = [me for me in bpy.data.meshes if me.get(_TAG) and me.users==0]
    if unused:
        bpy.data.batch_remove(ids=unused)
    if _TAG in scene:
        del scene[_TAG]
    bpy.context.view_layer.update()
