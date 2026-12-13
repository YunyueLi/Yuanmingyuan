# SPDX-License-Identifier: GPL-3.0-or-later
"""Navigation tests shared by the tour and the headless route checks. Units are metres."""
from math import ceil, hypot, sin, cos, tau

EYE=1.20
LANDING=(8.96,-28.6)
FUHAI=(1036.,90.)
# A 3.90 x 1.27 m hull turns inside 2.03 m. Leave room to rotate in place.
RADIUS=2.10
DEPTH=.32                  # .19 m draft + .13 m clearance, relative to Z=0
SUBSTEP=.15
SOUNDINGS=((0.,0.),)+tuple(
    (r*cos(tau*i/n),r*sin(tau*i/n)) for r,n in ((1.08,8),(RADIUS,16)) for i in range(n))

# Dimensions of the masonry and piles in source/podium.py, including the full
# structure outside the narrower traversable strips in walk.path(). The pinwheel
# needs four separate arms; its bounding square would close the inner coves.
def structures():
    t,b=3.88,17.92
    yield (-t,t,-b,b,'台明')
    yield (-b,b,-t,t,'台明')
    a,c,d,e=-t,b+t,-b-t,-b+t
    for _ in range(4):
        yield (a,c,d,e,'台明')
        a,c,d,e=-e,-d,a,c
    yield (8.96-1.70,8.96+1.70,-24.64,-21.8,'南踏跺')
    yield (21.8,28.8,b-1.24,b+1.24,'东北板桥')
    yield (-b-.98,-b+.98,21.8,26.7,'西北板桥')
    yield (21.8,25.6,-18.9-.95,-18.9+.95,'东南板桥')

STRUCTURES=tuple(structures())

def inside(x,y,rects,clearance):
    for x0,x1,y0,y1,name in rects:
        dx=max(0.,x0-x,x-x1)
        dy=max(0.,y0-y,y-y1)
        if dx*dx+dy*dy<=clearance*clearance:return name
    return ''

def obstruction(ground,rocks,x,y):
    # This project uses world-space vertices and an identity transform for the
    # single relief object. Its evaluated triangles, not a chart, define the bed.
    if ground is None:return '缺少河床'
    if not (-498+RADIUS<x<2526-RADIUS and -1246+RADIUS<y<818-RADIUS):return '水面界外'
    if -33<x<33 and -30<y<30:
        hit=inside(x,y,STRUCTURES,RADIUS+.14)
        if hit:return hit
    if rocks:
        hit=inside(x,y,rocks.get((x//8,y//8),()),RADIUS)
        if hit:return hit
    for dx,dy in SOUNDINGS:
        ok,p,_,_=ground.ray_cast((x+dx,y+dy,100.),(0,0,-1))
        if not ok:return '河床界外'
        if p.z>-DEPTH:return '浅滩或陆地'
    return ''

def advance(ground,rocks,x,y,dx,dy):
    """Sweep from a known clear spot. Stop at the last clear sample even on long frames."""
    steps=max(1,ceil(hypot(dx,dy)/SUBSTEP))
    a,b=x,y
    for i in range(1,steps+1):
        u,v=x+dx*i/steps,y+dy*i/steps
        hit=obstruction(ground,rocks,u,v)
        if hit:return a,b,hit
        a,b=u,v
    return a,b,''

ROUTES={
    '南踏跺至西岸':(LANDING,(-6.,-28.6),(-24.,-34.4),(-36.,-28.),(-39.,-16.),(-38.,-5.),(-35.,9.)),
    '福海环岛':(FUHAI,(990.,107.),(928.,151.),(911.,233.),(1020.,239.),(1104.,178.),(1080.,101.),FUHAI)}
FORBIDDEN={
    '台明':(0.,0.),'南踏跺':(8.96,-25.7),'东北板桥':(25.,17.92),
    '西北板桥':(-17.92,24.55),'东南板桥':(24.5,-18.90),'浅滩或陆地':(1009.,157.),
    '水面界外':(-500.,90.)}

def probe(route,ground,rocks):
    x,y=route[0]
    hit=obstruction(ground,rocks,x,y)
    if hit:return f'INVALID START at {x:.2f},{y:.2f} by {hit}'
    length=0.
    for a,b in route[1:]:
        length+=hypot(a-x,b-y)
        x,y,hit=advance(ground,rocks,x,y,a-x,b-y)
        if hit:return f'BLOCKED near {x:.2f},{y:.2f} by {hit}'
    return f'PASS {length:.1f} m, endpoint {x:.2f},{y:.2f}, eye {EYE:.2f} m'

def probes(ground,rocks=None):
    out={name:probe(route,ground,rocks) for name,route in ROUTES.items()}
    for expected,(x,y) in FORBIDDEN.items():
        hit=obstruction(ground,rocks,x,y)
        out['拒绝  '+expected]='PASS' if hit==expected else 'FAIL '+(hit or 'clear')
    # Both endpoints are open water. The obstacle strictly between them must
    # interrupt even a displacement much larger than a normal display frame.
    for x,y,dx,dy,expected in ((8.96,-28.6,0.,20.,'南踏跺'),(1009.,90.,0.,155.,'浅滩或陆地')):
        a,b,hit=advance(ground,rocks,x,y,dx,dy)
        good=(hit==expected and not obstruction(ground,rocks,a,b)
              and not obstruction(ground,rocks,x+dx,y+dy))
        out['越障  '+expected]=('PASS' if good else 'FAIL')+f' stop {a:.2f},{b:.2f} {hit}'
    return out
