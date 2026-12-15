"""New tree cells on existing ground. Roots, understory and canopy share the same axis."""
import bpy,sys,os,math
from random import Random
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from atlas.terrain import height
HERE=Path(__file__).parent
def plan(area):
 r=Random(19017)
 rows=[]
 def put(kind,x,y,h,z=None,angle=None):
    if z is None:z=height(x,y)
    if z<-.21 and kind!='reed':return
    rows.append((kind,x,y,z-(.065 if kind in ('reed','shrub') else .19),h,angle if angle!=None else r.random()*6.283,r.uniform(.87,1.14)))
 def copse(x,y,n,rad,species='shrub',hs=(.55,1.53)):
    for i in range(n):
      a=r.random()*6.283;b=r.random()**.5*rad
      put(species,x+b*math.cos(a),y+b*math.sin(a),r.uniform(*hs))
 if area=='bank':
    put('pine',25.75,-26.42,11.18,angle=2.3)
    put('willow',23.68,-33.85,8.16,angle=3.5)
    put('white',26.04,-15.4,10.18)
    put('willow.b',25.97,-9.95,8.5)
    for x,y in [(33.1,-12),(33,-17.3),(32.95,-21),(31.9,-27.8),(32.25,-31),(30.8,-37.1),(32,-43.1),(33,-49.2),(28.3,-3.6),(33,1.85)]:
      put(r.choice(['pine.b','cypress','locust.b','white']),x,y,r.uniform(9.2,15.4))
      copse(x,y,4,2.3)
    for i in range(17):
      y=r.uniform(-42,-5)
      x=r.uniform(35,47)
      put(r.choice(['pine.b','locust.b','white','cypress']),x,y,r.uniform(10.4,17.8))
    for k in range(11):
      put('bamboo',32+r.random()*2,-7-2.7*k,r.uniform(3.2,6.4))
    for k in range(39):
      y=-9-k*.77
      x=next((j/10 for j in range(216,277) if height(j/10,y)>.04),None)
      if x is None or -20<y<-17.9:continue
      if r.random()<.69:put('shrub',x+r.uniform(.35,.9),y,r.uniform(.55,1.24))
      if r.random()<.8:put('reed',x-r.uniform(0,.49),y,r.uniform(.46,1.16))
 elif area=='gate':
    for side in [-1,1]:
      for dx,y,h,kind in [(16,-553,12.15,'locust'),(22,-556,12.8,'pine'),(29,-550,15.3,'white'),(14.7,-545.2,10.,'cypress'),(33,-545.2,14.6,'pine.b'),(40,-543,14.,'locust.b'),(38,-557.5,10.9,'locust.b'),(51,-549,14.,'pine.b')]:
        put(kind,279+side*dx,y,h*r.uniform(.96,1.06),1.51)
      for j in range(9):
        put('bamboo',279+side*(16.5+r.random()*21),r.uniform(-559,-555),r.uniform(5.9,7.8),1.5)
 elif area=='hall':
    for side in [-1,1]:
      for dx,y,h,kind in [(24,-447,13.8,'pine.b'),(28,-448,11.2,'locust.b'),(34,-441,15.2,'cypress'),(21,-431,11.4,'white'),(39,-453,12.3,'locust')]:
        put(kind,279+side*dx,y,h,1.5)
 elif area=='cascade':
    for side in [-1,1]:
      for i in range(11):
        dx=r.uniform(15.5,29.2);y=r.uniform(525,538)
        put(r.choice(['locust.b','pine.b','white','cypress']),1771+side*dx,y,r.uniform(9.2,15.7),2.04)
      for i in range(12):
        put('shrub',1771+side*r.uniform(10.3,14.1),r.uniform(506.,510.),r.uniform(.53,1.36),2.04)
 elif area=='lake':
    for j in range(120):
      x=r.uniform(628,1360);y=r.uniform(318,471)
      if .65<height(x,y)<4.3:
        put(r.choice(['pine.b','willow.b','locust.b']),x,y,r.uniform(8,15))
 return rows
def add(scene,areas):
 rows=[(area,*row) for area in areas for row in plan(area)]
 needed={row[1] for row in rows}
 with bpy.data.libraries.load(str(HERE/'trees.blend'),link=False) as (src,dst):
    dst.meshes=['Imperial.'+k for k in sorted(needed)]
 meshes={m.name[9:]:m for m in dst.meshes}
 for area in areas:
    col=bpy.data.collections.new(dict(bank='07  汀岸松柳',gate='12  夹道林荫',hall='13  殿后松槐',cascade='17  西洋楼林缘',lake='34  福海林冠')[area])
    scene.collection.children.link(col)
    for site,kind,x,y,z,h,yaw,ratio in rows:
      if site!=area:continue
      me=meshes[kind];o=bpy.data.objects.new('苑林  '+kind,me);col.objects.link(o)
      f=h/me['Height'];o.location=(x,y,z);o.rotation_euler.z=yaw;o.scale=(f*ratio,f/ratio,f)
 bpy.context.view_layer.update()
 print('CANOPIES',areas,len(rows),len(needed),flush=True)
