"""15 cuts, 90 s, 24 fps, SI metres in master ENU space, 36 mm gate.

Editorial numbers 1..15 are independent of rig numbers. For a fresh copy
of the single-shot renderer, before making the culler:

    shot = optics15.clip(edit).rig
    optics = optics15.bind(edit)

The old renderer continues to use shot for lighting, set dressing, water,
frame count and culling. Keep paths keyed by edit in a new output tree.
Use chime_test.setup for rig 1. See ../shotlist15.md for the setup notes.
Running this file directly only checks camera geometry, never starts bpy.
"""
from math import acos, cos, degrees, dist, hypot, radians, sin
from pathlib import Path
from typing import NamedTuple
from importlib.util import module_from_spec, spec_from_file_location

FPS = 24
CUTS = (0,132,288,456,600,744,888,1056,1200,1344,1488,1632,1776,1908,2028,2160)
FRAMES = tuple(b-a for a,b in zip(CUTS,CUTS[1:]))
HERE = Path(__file__).resolve().parent


def _read(name, path):
    spec = spec_from_file_location(name, path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_chime = _read('_bell15', HERE/'chime_test.py')


class Clip(NamedTuple):
    name: str
    rig: int
    # lens, f-stop, EV, sun rotation, elevation, intensity, disc
    glass: tuple
    eye0: tuple
    eye1: tuple
    aim0: tuple
    aim1: tuple
    # Eye offset at the middle of the rail (metres).
    bow: tuple = (0.,0.,0.)


# Rig 1 inherits both the camera and the sun from the accepted chime test.
# The two endpoints are also recorded so downstream previs can inspect them.
_a, _b = _chime.pose(0.), _chime.pose(1.)
TAKES = (
    Clip('檐铎', 1, (*(_a[k] for k in ('lens','stop','ev','az','el')), *_chime.SUN),
         _a['eye'],_b['eye'],_a['aim'],_b['aim']),
    # Midpoint matches the actual orchard.bank photo. Slide east above
    # the water, allowing the willow to cross the pine on the far bank.
    Clip('松柳汀岸', 2, (27,7.1,.46,246,15.,.94,1.26),
         (10.27,-46.72,1.44),(14.13,-44.12,2.74),
         (20.06,-21.46,3.44),(21.74,-19.34,5.58),(0,-.18,.16)),
    # Preserve water and unobstructed space above the western aspect.
    Clip('水殿', 4, (33.,6.3,.54,107,13.4,.98,1.12),
         (-35.35,-62.49,1.33),(-26.86,-59.77,2.45),
         (-2.37,-10.12,3.53),(.11,-9.61,4.34),(-.23,-.55,-.18)),
    # At u=.5 the rail passes through the approved gate view.
    Clip('大宫门', 5, (27.6,2.42,.20,73,10.7,1.21,.83),
         (264.90,-590.70,2.33),(268.10,-586.80,3.27),
         (277.24,-566.30,5.98),(277.86,-566.60,6.72)),
    # Stay north of the inner gate. The flagstones are at 1.498 m and
    # the first tread starts at y=-477.60. Diagonal, never through a column.
    Clip('正大光明', 7, (23.5,5.6,.47,106,12.7,.99,.92),
         (267.32,-493.62,2.26),(273.42,-490.01,3.12),
         (278.63,-453.24,6.46),(278.93,-453.65,7.27),(-.48,-.11,-.18)),
    Clip('御座', 8, (20.8,4.8,2.07,154,18.1,.46,1.15),
         (278.14,-457.86,4.35),(279.05,-456.61,4.48),
         (278.77,-450.25,5.11),(279.01,-450.26,5.08),(-.099,-.063,.023)),
    # Stay on the water side of the real 2.88 m railing opening. The bright
    # screen and timber seat are framed by the real doorway at y=-20.16.
    Clip('万方安和南明间', 10, (24.,5.2,1.80,149,23,.74,.96),
         (8.09,-24.61,2.57),(9.32,-23.03,2.37),
         (8.83,-17.62,2.34),(9.06,-17.57,2.39),(-.04,-.12,.018)),
    Clip('绮春园鉴碧亭', 12, (32.8,5.6,.54,84,16,.91,1.26),
         (1480.59,-803.61,.98),(1475.21,-805.42,1.86),
         (1459.30,-780.43,4.73),(1457.46,-779.78,5.14),(.04,.54,-.12)),
    Clip('长春园海岳开襟', 14, (35.,7.1,.48,111,16,.88,1.16),
         (1583.48,125.37,9.70),(1570.51,127.73,16.39),
         (1529.1,201.56,8.81),(1527.64,202.46,9.71),(.42,-.89,-.72)),
    # East drive, looking past the near pinion towards the main wheel.
    Clip('海晏堂提水机', 15, (39.5,5.,4.93,209,22,.74,1.31),
         (1716.20,512.86,5.32),(1715.56,512.64,5.01),
         (1713.99,511.31,5.06),(1714.18,511.17,5.04),(.04,.04,-.032)),
    # Flow(17) animates all twelve streams. Flow(16) would animate just
    # the horse. Retreat diagonally, clear of the moving water and plinths.
    Clip('午马与十二泉', 17, (30.5,5.6,.48,74,16.5,1.04,1.05),
         (1643.70,502.13,3.65),(1639.62,507.14,2.84),
         (1646.04,502.25,4.02),(1647.91,504.01,3.69),(-.30,-.16,-.07)),
    # North of the canopy and cranes. Rise over the paving on the
    # approach to the deer pool. Keep the seven cascades and spray key.
    Clip('大水法', 19, (22.8,5.6,.42,34.,13.2,.82,1.19),
         (1773.23,495.95,2.73),(1770.37,499.78,6.11),
         (1771.13,521.12,5.99),(1770.81,522.26,7.02),(-.28,.12,-.44)),
    # The centre line of the bridge and the hall is actually x=1242.
    Clip('方壶胜境', 20, (33.2,6.3,.74,69,9.65,1.08,.91),
         (1228.82,452.68,2.68),(1211.62,447.15,14.77),
         (1242.4,549.74,7.84),(1241.95,546.91,5.77),(.44,1.09,-1.76)),
    # Close the offset to the Pengdao axis before cutting to the bow.
    Clip('蓬岛瑶台', 21, (33.,7.1,.95,21,7.65,1.04,.93),
         (1034.86,41.11,50.13),(1015.65,56.12,37.28),
         (1009.1,151.26,3.18),(1008.87,146.15,3.72),(-.86,-1.3,-.87)),
    Clip('暮舟', 22, (22.7,7.1,1.04,15,6.65,.99,.92),
         (1008.88,90.64,1.141),(1008.88,94.47,1.114),
         (1009.43,134.7,3.16),(1009.04,134.7,3.54),(0.,0.,-.008)),
)
RIGS = tuple(c.rig for c in TAKES)
HORSE_EYE = (1646.037779,502.152507,4.14841)


def clip(n):
    if type(n) is not int or not 1 <= n <= len(TAKES):
        raise ValueError('Expected editorial number 1..15')
    return TAKES[n-1]


def sun(n):
    return clip(n).glass[5:]


def _mix(a,b,t):
    return tuple(x+t*(y-x) for x,y in zip(a,b))


def _ease(t):
    return t*t*t*(10+t*(-15+6*t))


def _pull(t,lo,hi):
    return _ease(min(1.,max(0.,(t-lo)/(hi-lo))))


def _diff(a,b):
    return tuple(x-y for x,y in zip(a,b))


def _unit(a):
    d = hypot(*a)
    return tuple(x/d for x in a)


def _dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def sample(n,t):
    """Normalized local time in a single edit. Never interpolate a cut."""
    c = clip(n)
    t = min(1.,max(0.,float(t)))
    if n == 1:
        return _chime.pose(t)
    # Enter and leave with velocity. Keep the water-level ride nearly
    # uniform. The crane eases away from the paving into the final lift.
    ease = {7:.27,11:.18,12:.39,13:.22,14:.16,15:.055}.get(n,.31)
    u = t + ease*(_ease(t)-t)
    eye = tuple(x+k*4*u*(1-u) for x,k in zip(_mix(c.eye0,c.eye1,u),c.bow))
    aim = _mix(c.aim0,c.aim1,u)
    focus = aim
    if n == 2:
        focus = _mix((23.68,-33.85,3.84),(25.6,-26.4,4.70),_pull(t,.04,.50))
    elif n == 4:
        focus = (276.,-569.05,5.94)
    elif n == 5:
        focus = (279.,-460.01,7.80)
    elif n == 6:
        focus = (279.,-450.88,4.4)
    elif n == 7:
        # The pull never enters the empty aperture: it runs between
        # the front of the wooden seat and the screen immediately behind.
        focus = _mix((8.96,-18.27,1.98),(8.96,-17.348,2.78),_pull(t,.09,.77))
    elif n == 10:
        focus = _mix((1714.27,511.24,5.28),(1714.28,511.14,4.61),_pull(t,.18,.78))
    elif n == 11:
        # A target lerp would pan much faster close to the muzzle, then
        # stall. Interpolate the direction instead, with the same endpoints.
        v = _unit(_mix(_unit(_diff(c.aim0,c.eye0)), _unit(_diff(c.aim1,c.eye1)),u))
        depth = dist(c.eye0,c.aim0)*(1-u)+dist(c.eye1,c.aim1)*u
        aim = tuple(x+depth*w for x,w in zip(eye,v))
        focus = _mix(HORSE_EYE,(1647.384,503.764,4.08),_pull(t,.43,.89))
    elif n == 12:
        focus = _mix((1771.,517.,4.01),(1771.,523.496,8.48),_pull(t,.16,.91))
    elif n == 13:
        focus = (1242.,548.21,8.32)
    elif n == 14:
        focus = (1009.,134.70,5.92)
    elif n == 15:
        focus = (1009.,131.854,4.63)
    lens,stop,ev,az,el = c.glass[:5]
    return dict(eye=eye,aim=aim,focus=focus,lens=lens,stop=stop,ev=ev,az=az,el=el)


def boat(t):
    """Keep the skiff on its northbound heading, 12 cm to starboard of the eye."""
    x,y,_ = sample(15,t)['eye']
    return x+.12,y,0.


def timeline(frame):
    """Zero-based absolute frame -> (edit number, rig, local frame, t)."""
    from bisect import bisect_right
    if type(frame) is not int or not 0 <= frame < CUTS[-1]:
        raise ValueError('Expected absolute frame 0..2159')
    n = bisect_right(CUTS,frame)
    i = frame-CUTS[n-1]
    return n,clip(n).rig,i,i/(FRAMES[n-1]-1)


def bind(n):
    """Return a private rig-number adapter for the existing renderer.

    The legacy optics module in sys.modules, its lens table and all other
    processes stay untouched. The culler samples the new motion at all
    nine poses, using the original district, radius and visibility guards.
    """
    rig = clip(n).rig
    base = _read('_original_culler15', HERE.parent.parent/'film'/'optics.py')
    def check(j):
        if j != rig:
            raise ValueError(f'Edit {n} uses rig {rig}, got {j}')
    def local(j,t):
        check(j)
        return sample(n,t)
    def sunlight(j):
        check(j)
        return sun(n)
    base.FRAMES = tuple(FRAMES[RIGS.index(j)] if j in RIGS else 0 for j in range(1,23))
    base.sample,base.sun,base.boat = local,sunlight,boat
    return base


def make_culler(n):
    return bind(n).make_culler(clip(n).rig)


def _audit():
    """Check the distribution's 2,160 poses against the Cycles camera."""
    import json
    records = json.loads((HERE.parent/'premiere15.json').read_text(encoding='utf-8'))
    assert len(set(RIGS))==len(FRAMES)==15 and CUTS[-1]==FPS*90
    assert len(records)==len(FRAMES)
    for n,frames in enumerate(FRAMES,1):
        rig = clip(n).rig
        bound = bind(n)
        assert bound.FRAMES[rig-1]==frames and bound.sun(rig)==sun(n)
        row = records[n-1]
        meta = row[13]
        assert (row[0],row[1]*FPS,meta['rig'])==(clip(n).name,frames,rig),n
        assert len(meta['frames'])==frames and tuple(meta['sun'])==sun(n),n
        assert (row[4],row[9],meta['ev'])==clip(n).glass[:3],n
        prev = None
        speeds,turns,depths = [],[],[]
        for i in range(frames):
            t=i/(frames-1)
            assert timeline(CUTS[n-1]+i)==(n,rig,i,t)
            data=sample(n,t)
            assert data==bound.sample(rig,t)
            eye=data['eye']
            fwd=_unit(_diff(data['aim'],eye))
            depths.append(_dot(fwd,_diff(data['focus'],eye)))
            # The public table rounds metres to nine decimal places.
            pose = (*eye,*data['aim'],depths[-1])
            assert dist(meta['frames'][i],pose)<2e-9,(n,i)
            if prev:
                speeds.append(dist(eye,prev[0])*FPS)
                turns.append(degrees(acos(min(1.,max(-1.,_dot(prev[1],fwd)))))*FPS)
            if n==15:
                assert abs(eye[0]-(boat(t)[0]-.12))<1e-7 and eye[1]==boat(t)[1]
                assert dist(meta['skiff'][i],boat(t))<2e-9,(n,i)
            prev = eye,fwd
        assert min(depths)>.035
        print(f'{n:02d}/{rig:02d} {frames}  {min(depths):.2f}..{max(depths):.2f}m'
              f'  {max(speeds):.2f}m/s  {max(turns):.2f}deg/s  {clip(n).name}')


if __name__ == '__main__':
    _audit()
