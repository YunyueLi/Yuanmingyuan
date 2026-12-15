# SPDX-License-Identifier: GPL-3.0-or-later
"""M2. Native 36 mm horizontal gate, 16:9 picture. Metres in the master ENU axes.

sample(number, t) accepts normalized time on a single shot. Pass i/(n-1);
do not interpolate across cuts. Distances of focus marks are projected onto
the forward axis, e.g. (Vector(focus)-eye).dot((aim-eye).normalized()).
EV is for scene.view_settings.exposure with cycles.film_exposure=1. Reset
camera shift to zero. Both the eye and the interest point move in 3D.
No 2D post stabilisation or lens scaling is required.

Source: source/{studio,film,chime,jadeleaf,districts,passage,plates}.py,
the tested tracks in source/{premiere,springs}.json, and the two 4K M1
takes. The titles/subjects, not the rendered imagery, are reused. The
macro lotus is on the south pond of Wanfang, not on the Fan Lake.
"""
from math import atan, cos, radians, sin, sqrt, tan
from typing import NamedTuple

FPS = 24
CUTS = (0,108,216,324,456,552,624,720,816,888,984,1056,1152,1248,1344,
        1416,1488,1572,1680,1776,1920,2040,2160)
FRAMES = tuple(b-a for a,b in zip(CUTS, CUTS[1:]))


class Take(NamedTuple):
    name: str
    districts: str
    radius: float
    # mm, T-stop, exposure, sky rotation and elevation (degrees), power, sun diameter (degrees)
    glass: tuple
    eye0: tuple
    eye1: tuple
    aim0: tuple
    aim1: tuple
    # Optional offset of the middle of the dolly rail. Zero at both ends.
    via: tuple = (0.,0.,0.)


WATER = '01 02 03 04 05 06 07 10 11 30 31 32 33 Gr Fl'
AXIS = '12 13 16 19 24 29'
EAST = '17 21 25'
TEMPLE = '18 26 36'
FOUNTAIN = '17 27 28'
ISLANDS = '15 20'
COMMON = frozenset('00 08 09 14 22 23 34'.split())
BELL = (1537.32718,192.67282,9.020534075889)   # chime.MOUTH
DEW = (3.27710,-25.61956,.38308)              # jadeleaf._shield, a=3.016, t=.297
POD = (3.401,-25.341,.632)
HORSE_EYE = (1646.037779,502.152507,4.14841) # local (.12724,-.02070,1.28841)
GATE_FOCUS = (276.,-569.05,5.94)

# For every shot keep the clock running on either side of the cut. A
# separate local frame range (e.g. 98+i) advances the original water waves.
TAKES = (
    # 01  The initial view looks out from under the corner eave. The two
    # end positions are analytically rebuilt from the bell's measured mouth.
    # Restrict swinging to the clapper and sail. The eye is tracking the shell.
    Take('檐铃',EAST,282,(76,8.5,1.88,148,22,.89,1.9),
         (0,0,0),(0,0,0),(0,0,0),(0,0,0)),
    # 02  Inside the tested clear route under the willows. Let the reflection
    # start high in the frame then tilt just enough to resolve the plaque.
    Take('晓雾',WATER,237,(30,5.6,.70,58,10.8,.94,1.26),
         (21.35,-34.39,1.52),(18.32,-34.50,1.81),
         (6.92,-17.89,1.91),(7.34,-17.92,2.68),(-.10,-.13,-.08)),
    # 03  Dew and the mature receptacle live in 32. Keep this collection
    # even at low samples. Focus crosses from the veins to the pod as the
    # crane rises. The pink lotus is to the left of the pod.
    Take('荷脉与青房',WATER,64,(77,13,.45,149,21,.81,1.65),
         (3.435,-25.877,.941),(3.507,-25.850,1.086),
         (3.279,-25.618,.384),(3.332,-25.347,.638),(.014,-.035,.070)),
    # 04  The west, not the east, aspect of Wanfang. Keep 31 shore trees
    # and the west pavilion on screen. The previous high crane is retired.
    Take('万方安和',WATER,366,(33,6.3,.54,107,13.4,.98,1.12),
         (-34.80,-62.2,1.82),(-27.32,-60.1,2.62),
         (-1.64,-9.35,3.35),(-.42,-10.14,3.33),(-.26,-.36,-.16)),
    # 05  Centre of this push is the signed-off M1 frame. Add entrance.detail,
    # entrance.court, the 1240 W pavement bounce and the local air box.
    Take('大宫门',AXIS,308,(27.6,2.42,.20,73,10.7,1.21,.83),
         (265.59,-590.13,2.70),(267.41,-587.37,2.90),
         (277.42,-566.46,6.32),(277.68,-566.44,6.38)),
    # 06  The real studded faces extend north from y=-563.944. Camera
    # passes between them with >0.8 m horizontal clearance from the left leaf.
    Take('穿门',AXIS,252,(28,7.1,.95,73,10.7,1.21,.83),
         (277.91,-566.73,3.78),(278.56,-561.20,3.85),
         (278.13,-526.5,4.15),(279.12,-500.1,5.41),(.03,0,-.045)),
    # 07  North of the second gate; the two edge posts lead the cut.
    Take('正大光明',AXIS,227,(27.1,6.3,.47,122,16,.86,1.05),
         (278.54,-497.15,3.28),(279.16,-491.59,3.59),
         (279,-452,7.18),(279,-452,7.16),(.092,0,-.066)),
    # 08  Keep 24 for the screen and throne. Bounce as in plates.py:
    # 70 W diameter 3.8 m at (279.35,-457.60,5.9), aim north and up
    # (0,7.43,.73). A local thin volume should end beyond the back screens.
    Take('殿内宝座',AXIS,124,(19.6,4.8,2.07,154,18.1,.46,1.15),
         (278.18,-457.89,4.46),(279.02,-456.92,4.33),
         (278.77,-450.22,5.08),(279,-450.20,5.07),(-.087,-.033,.018)),
    # 09  Focus moves from the corner bay to the painted beam. Retain
    # the near corner posts to occlude the far end of the eaves.
    Take('前檐',AXIS,161,(44,3.6,1.24,122,16,.86,1.05),
         (293.60,-463.06,5.08),(291.77,-462.39,5.46),
         (282.45,-458.14,7.34),(282.06,-458.08,7.38)),
    # 10 and 11 use the original corridor dolly limits in source/film.py.
    Take('南明间',WATER,152,(24,6.3,1.80,149,23,.74,.96),
         (8.495,-21.26,2.415),(9.232,-20.807,2.35),
         (8.91,-17.6,2.397),(8.986,-17.607,2.317)),
    Take('回纹',WATER,205,(32,7.1,.88,149,23,.74,.96),
         (-1.34,-21.035,2.60),(-.70,-21.035,2.60),
         (7.65,-21.10,2.395),(8.29,-21.10,2.395)),
    # 12  Water level is z=0 throughout. Stay inside the surveyed bed.
    Take('鉴碧亭',TEMPLE,311,(32,5.6,.54,84,16,.91,1.26),
         (1480,-804,1.21),(1476,-805,1.70),
         (1458.92,-780.35,5.14),(1457.75,-779.9,5.03),(.02,.41,-.085)),
    # 13  Offset from the temple axis, keep the stair and upper pavilion.
    Take('文殊亭',TEMPLE,193,(20.8,5.6,.57,145,19,.68,1.39),
         (1346.85,-838,3.07),(1342.65,-836,3.14),
         (1333.92,-819.12,8.52),(1333.87,-819.14,8.73),(-.23,-.16,0)),
    # 14  The returning roof corner pays off shot 01. The trajectory
    # is over water, with space below the island for the reflecting lake.
    Take('海岳开襟',EAST,438,(35,7.1,.48,111,16,.88,1.16),
         (1583,126,11.40),(1572,127,15.88),
         (1528,202,9.52),(1528,202,9.64),(.46,-.61,-.47)),
    # 15  Do not freeze the driver-controlled axles in 28 or discard the
    # enclosing roof in 17. Wheels and cam followers derive from local frame.
    Take('汲水轮',FOUNTAIN,96,(42,5,4.93,209,22,.74,1.31),
         (1716.18,512.81,5.23),(1715.59,512.71,5.09),
         (1714.087,511.215,4.90),(1714.187,511.175,4.79)),
    # 16  True M1 pose at the midpoint. Lock the eye plane. Keep both M1
    # reflection cards at 131 W and 22 W, plus the sculpted jaw and jet.
    Take('午马',FOUNTAIN,146,(53,4.7,.37,74,16.5,1.04,1.05),
         (1643.870457,502.542517,3.932),(1644.014457,502.248517,3.876),
         (1645.999288,502.351518,3.982),(1646.015288,502.339518,4.000)),
    # 17  Frame the descending path on the left and retain the actual
    # basin elevation (z=2.04). All twelve streams are needed for reflections.
    Take('时辰',FOUNTAIN,184,(22.8,6.3,.62,154,16,.87,1.46),
         (1639.41,507.81,4.09),(1640.48,505.39,3.94),
         (1647.35,503.91,3.53),(1647.31,502.89,3.55),(-.172,-.055,.042)),
    # 18  Slow pull out to balance the two flights of stairs and the shell.
    Take('海晏堂',FOUNTAIN,235,(22.2,7.1,.49,194,15,.78,1.15),
         (1625.23,504.56,3.52),(1618.68,509.84,3.96),
         (1651,509.52,6.72),(1651,510,7.12),(-.20,.22,-.14)),
    # 19  The tower fountains and the seven curved trays are in collection
    # 17. Never keep a duplicate static tube over the animated free surfaces.
    Take('大水法',FOUNTAIN,202,(24.6,5.6,.38,107,15,.82,1.19),
         (1772.19,495.16,3.51),(1770.83,498.34,3.87),
         (1771,522,6.65),(1771,522.34,6.79),(-.27,.21,.17)),
    # 20  Converge on the water pavilions, then arc west as the temples
    # resolve above them. A thin distant haze should sit behind the edge.
    Take('方壶胜境',ISLANDS,493,(32.7,6.3,.74,69,9.65,1.08,.91),
         (1228,453,3.13),(1206,446,15.27),
         (1241,548,7.06),(1241,548,5.97),(.84,1.47,-1.62)),
    # 21  Discover the whole island from the southeast. The low west sun
    # should rake the exposed ridges and carry across the cut into 22.
    Take('蓬岛瑶台',ISLANDS,650,(33,7.1,.95,21,7.65,1.04,.93),
         (1037,40,50.8),(1018,54,39.12),
         (1009,151,3.04),(1009,147,3.74),(-.76,-1.17,-.96)),
    # 22  Move the real 10 skiff with boat(t), no parent constraint or
    # roll on the camera. The stem is 1.95 m forward, z=.531 at the tip.
    Take('暮舟',ISLANDS+' 10',543,(22.7,7.1,1.04,15,6.65,.99,.92),
         (1008.88,90.96,1.155),(1008.88,94.05,1.124),
         (1009.36,134.7,3.27),(1009.04,134.7,3.54)),
)


def _take(shot):
    if not isinstance(shot, int) or not 1 <= shot <= len(TAKES):
        raise ValueError('shot must be 1 to 22')
    return TAKES[shot-1]


def keep(shot):
    return COMMON.union(_take(shot).districts.split())


def radius(shot):
    return _take(shot).radius


def sun(shot):
    return _take(shot).glass[-2:]


def _lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _ease(t):
    # C2, a little velocity through the cut.
    return .62*t+.38*t*t*t*(10+t*(-15+6*t))


def _pull(t, start, end):
    q = min(1.,max(0.,(t-start)/(end-start)))
    return q*q*q*(10+q*(-15+6*q))


def _at_bell(a,r,z):
    return BELL[0]+r*cos(a),BELL[1]+r*sin(a),BELL[2]+z


def sample(shot,t):
    """Return the exact world-space eye, aim and independent focus mark."""
    take = _take(shot)
    t = min(1.,max(0.,float(t)))
    u = _ease(t)
    lens,stop,ev,az,el = take.glass[:5]
    eye = tuple(x+4*u*(1-u)*bend for x,bend in zip(_lerp(take.eye0,take.eye1,u),take.via))
    aim = _lerp(take.aim0,take.aim1,u)
    focus = aim
    if shot == 1:
        a = radians(137.-12.*u)
        eye = _at_bell(a,1.108+.213*u,.102+.104*u)
        aim = _at_bell(a,.071,.127-.011*u)
        # The lip flares out ~40 mm beyond the chased face. Keep the
        # incised face in focus through most of the shot.
        f = _pull(t,.03,.48)
        focus = _at_bell(a,.108-.038*f,.052+.09*f)
    elif shot == 3:
        # Move the nodal point ahead of the rack; hold the final subject.
        aim = _lerp(take.aim0,take.aim1,_pull(t,.045,.65))
        focus = _lerp(DEW,POD,_pull(t,.08,.63))
    elif shot == 5:
        focus = GATE_FOCUS
    elif shot == 6:
        focus = _lerp((277.052,-562.14,3.84),(279,-500.1,5.37),_pull(t,.115,.64))
    elif shot == 8:
        focus = (279.,-450.88,4.4)
    elif shot == 9:
        focus = _lerp((289.65,-461.15,5.98),(282,-458.08,7.38),_pull(t,.12,.86))
    elif shot == 16:
        focus = HORSE_EYE
    elif shot == 22:
        focus = (1009.,131.854,4.63)
    return dict(eye=eye,aim=aim,focus=focus,lens=lens,stop=stop,ev=ev,az=az,el=el)


def boat(t):
    """World origin of the unrotated skiff on shot 22. +Y is forward."""
    x,y,_ = sample(22,t)['eye']
    return x+.12,y,0.


def make_culler(shot):
    """Return discard(mesh_object, collection_prefix).

    Run once BEFORE the addition of hero objects, after scene evaluation.
    All endpoints and seven internal poses share ONE immutable visibility set.
    The conservative sphere includes the world transform of a noncentral
    local bound (e.g. an entire court modelled relative to its axis).
    The distance window is the one in TAKES, in metres plus object radius.
    Protect near occluders, small shadow casters, the mirrored view on
    horizontal water and an angular guard band for the moving dolly.
    """
    from mathutils import Vector as V
    groups = keep(shot)
    limit = radius(shot)
    # For tall, lit architecture keep side wings for bounce. For the macro
    # setups, preserve the reflected environment despite a very narrow FOV.
    guard = 38 if shot in (1,3,5,8,15,16,17,18,19) else 29
    eyes = []
    z = V((0.,0.,1.))
    for i in range(9):
        m = sample(shot,i/8)
        eye = V(m['eye'])
        forward = (V(m['aim'])-eye).normalized()
        right = forward.cross(z).normalized()
        up = right.cross(forward)
        tx = tan(atan(18/m['lens']) + radians(8.0))
        ty = tan(atan(10.125/m['lens']) + radians(7.0))
        # Positive signed distance to each plane is inside the field.
        sides = tuple(v.normalized() for v in (
            forward*tx-right, forward*tx+right, forward*ty-up, forward*ty+up))
        eyes.append((eye,forward,sides))

    def discard(o,prefix):
        if o.type!='MESH':
            return False
        if o.name == '汎舟  小艇':
            return shot != 22
        p = prefix[:2]
        if o.hide_render or p not in groups:
            return True
        if p in ('00','08','09'):
            return False
        # The new trees reuse a live source tree. As on M1 retain the local
        # source pool (and the stones, wooden cornice and paired lions).
        if shot in (5,6,7) and (p in ('12','29') or
                        (o.name.startswith(('岸槐','山松')) and
                         (o.matrix_world.translation-V((279,-564,4))).length <= 300)):
            return False
        if shot in (16,17,18) and p=='27':
            return False
        if shot==15 and p=='28':
            return False
        if shot==3 and p=='32':
            return False
        if shot==1 and p=='25':
            return False
        bb = o.bound_box
        if not bb:
            return False
        a,b = V(bb[0]),V(bb[6])
        world = o.matrix_world
        center = world @ ((a+b)*.5)
        # An enclosing sphere for the eight local corners. Use the actual
        # world basis for non-uniform scaling, rotation and parent shear.
        half = (b-a)*.5
        basis = world.to_3x3()
        vx,vy,vz = (basis.col[j]*half[j] for j in range(3))
        size = sqrt(max((vx+vy+vz).length_squared,(vx+vy-vz).length_squared,
                        (vx-vy+vz).length_squared,(vx-vy-vz).length_squared))
        if size >= 124.:
            return False
        # In the light path below, no object is culled individually by
        # projected pixel size. Even a tiny highlight is held for the shot.
        pad = guard+size
        if (center-eyes[4][0]).length>limit+size+20.:
            return True
        reflected = V((center.x,center.y,-center.z))
        for eye,forward,sides in eyes:
            d = center-eye
            if d.length <= pad:
                return False
            if d.length>limit+size:
                continue
            for delta in (d,reflected-eye):
                if delta.dot(forward)>=-pad and all(delta.dot(n)>=-pad for n in sides):
                    return False
        return True
    return discard


def _audit():
    """Check endpoints, optics, focal planes and angular velocity without bpy."""
    from math import acos,degrees,dist
    assert len(TAKES)==len(FRAMES)==22 and sum(FRAMES)==FPS*90
    for j,frames in enumerate(FRAMES,1):
        last=None
        turn=0.
        for k in range(frames):
            s = sample(j,k/(frames-1))
            eye,aim,focus = s['eye'],s['aim'],s['focus']
            ray = tuple((b-a)/dist(aim,eye) for a,b in zip(eye,aim))
            depth = sum((x-y)*z for x,y,z in zip(focus,eye,ray))
            assert depth>.035 and s['stop']>0 and s['lens']>0
            if last is not None:
                turn=max(turn,degrees(acos(max(-1.,min(1.,sum(a*b for a,b in zip(last,ray)))))))
            last=ray
        print(f'{j:02d}  {frames:3d} frames   peak {turn*FPS:.3f} degrees/sec   {_take(j).name}')
    assert dist(sample(5,.5)['eye'],(266.50,-588.75,2.80))<1e-5
    assert dist(sample(16,.5)['eye'],(1643.9423828125,502.3955078125,3.903999805))<1e-4


if __name__=='__main__':
    _audit()
