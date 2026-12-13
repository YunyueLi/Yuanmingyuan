# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract editable linework from the base meshes of Wanfang.blend. Run with Blender -b."""
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from xml.sax.saxutils import escape

out=Path(__file__).with_name("section.svg")
s=bpy.data.scenes['万方安和  三园']
ink='#173b37';wood='#813922';stone='#57635c';gold='#98763f';red='#a43621'
paper='#f9f6ed';grey='#647269';light='#c8c2ad'; water='#207178'; pale='#d8e7e2'
buf=[];put=buf.append
put('''<svg xmlns="http://www.w3.org/2000/svg" width="2200" height="1540" viewBox="0 0 2200 1540" role="img">
<title>万方安和　台明平面、南一路柱轴剖面及南连宇水涵</title>
<desc>由 Blender 基础网格截取。台明、周廊及木作按模型投影，局部采用推演尺度。南面向下。</desc>
<style>text{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}.head{font-family:"Songti SC","STSong","Noto Serif CJK SC",serif;font-weight:600}.number{font-family:Georgia,serif;font-variant-numeric:tabular-nums}.halo{paint-order:stroke;stroke:#f9f6ed;stroke-width:7;stroke-linejoin:round}</style>
<defs>
 <pattern id="foundation" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#f1ecdc"/><path d="M-2,2 L2,-2 M0,8 L8,0 M6,10 L10,6" stroke="#c1b597" stroke-width=".8"/></pattern>
 <pattern id="bed" width="17" height="12" patternUnits="userSpaceOnUse"><rect width="17" height="12" fill="#eae5d6"/><circle cx="4" cy="6" r=".9" fill="#bcb293"/><circle cx="12" cy="10" r=".7" fill="#bcb293"/></pattern>
</defs>''')
def rect(x,y,w,h,c,stroke='none',width=1):
    put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{stroke}" stroke-width="{width}"/>')
def line(points,c=ink,w=1,dash=''):
    put('<polyline points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+f'" stroke="{c}" fill="none" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
def label(x,y,text,n=21,c=ink,align='start',cl=''):
    put(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{n}" fill="{c}" text-anchor="{align}" class="{cl}">{escape(str(text))}</text>')
def title(x,y,num,txt,sub):
    label(x,y,num,29,red,'start','number')
    label(x+62,y,txt,32,ink,'start','head')
    label(x+62,y+36,sub,18,grey)
def dim(a,b,y,text,colour=grey):
    line([(a,y),(b,y)],colour,1)
    for x in (a,b):
        line([(x,y-10),(x,y+10)],colour,.88)
        line([(x-4,y+4),(x+4,y-4)],colour,2)
    label((a+b)/2,y-6,text,19,colour,'middle','number halo')
def callout(pt,elbow,x,y,text,colour=ink):
    line([pt,elbow,(x,y-7)],colour,1.3)
    put(f'<circle cx="{pt[0]}" cy="{pt[1]}" r="3.6" fill="{colour}"/>')
    a=1 if elbow[0]<x else -1
    label(x+a*8,y,text,20,colour,'start' if a>0 else 'end','halo')
# Intersect the scene's world-space base mesh triangles with a plane. No raster tracing.
items=sorted({o for c in s.collection.children if c.name[:2] in ('01','02','03','04','05','06')
              for o in c.all_objects if o.type=='MESH' and not o.hide_render},key=lambda o:o.name)
def intersect(ob,axis,level,order,win):
    matrix=ob.matrix_world
    bounds=np.array([matrix@Vector(p) for p in ob.bound_box])
    valid=lambda v: v.min() < level and v.max()>=level
    if not valid(bounds[:,axis]):return
    lo,hi,bot,top=win
    if bounds[:,order[0]].min()>hi or bounds[:,order[0]].max()<lo or bounds[:,order[1]].min()>top or bounds[:,order[1]].max()<bot:return
    me=ob.data
    co=np.empty(3*len(me.vertices),dtype='f')
    me.vertices.foreach_get('co',co)
    m=np.array(matrix)
    co=co.reshape(-1,3)@m[:3,:3].T + m[:3,3]
    ind=np.empty(3*len(me.loop_triangles),dtype='i')
    me.loop_triangles.foreach_get('vertices',ind)
    ind=ind.reshape(-1,3)
    # Restrict expensive interpolation to triangles that cross the section.
    cmp=(co[:,axis]<level)[ind]
    hit=(cmp[:,0]!=cmp[:,1])|(cmp[:,0]!=cmp[:,2])
    if not hit.any():return
    tri=ind[hit];side=cmp[hit]
    cut=side!=side[:,[1,2,0]]
    p=co[tri[cut]];q=co[tri[:,[1,2,0]][cut]]
    t=(level-p[:,axis])/(q[:,axis]-p[:,axis])
    seg=(p+(q-p)*t[:,None])[:,order].reshape(-1,2,2)
    keep=((seg[:,:,0].max(1)>=lo)&(seg[:,:,0].min(1)<=hi)&(seg[:,:,1].max(1)>=bot)&(seg[:,:,1].min(1)<=top))
    return seg[keep]
def draw_cut(ident,axis,level,order,win,cx,cy,k):
    x,X,y,Y=win
    put(f'<clipPath id="clip{ident}"><rect x="{cx+x*k}" y="{cy-Y*k}" width="{(X-x)*k}" height="{(Y-y)*k}"/></clipPath>')
    put(f'<g id="{ident}" clip-path="url(#clip{ident})" stroke-linecap="round" fill="none">')
    total=0
    for ob in items:
        cut=intersect(ob,axis,level,order,win)
        if cut is None or len(cut)==0:continue
        col=ob.users_collection[0].name[:2]
        c,w={'01':(stone,1.1),'02':(wood,1.9),'03':(ink,1.15),'04':(ink,1.12),'05':(ink,1.46),'06':(gold,1.25)}.get(col,(ink,1.2))
        p=cut*[k,-k]+[cx,cy]
        if axis==2:w*=.84
        if '柏木钉' in ob.name:c=wood
        pieces=[f'M{a:.2f} {b:.2f}L{d:.2f} {e:.2f}' for a,b,d,e in p.reshape(-1,4) if (a-d)**2+(b-e)**2>.0025]
        if pieces:
            put(f'<path stroke="{c}" stroke-width="{w:.2f}" d="{"".join(pieces)}"><title>{escape(ob.name)}</title></path>')
            total+=len(pieces)
    put('</g>')
    print('SECTION',ident,total,flush=True)
    assert total>100
rect(0,0,2200,1540,paper)
label(65,92,'万方安和',62,ink,'start','head')
label(364,89,'水殿平面与剖面',36,ink,'start','head')
label(2134,85,'圆明三园    /    咸丰末年复原研究　　　　建筑图录   01',22,grey,'end')
line([(64,128),(2136,128)],ink,2)
line([(1153,164),(1153,1408)],light,1.2)
title(67,194,'01','平面与出入口','园北向上。水平剖切标高 +1.94 米，底色补示台明、桥面与南码头。')
cx=581;cy=811;k=18.17
def plan(x,y):return cx+k*x,cy-k*y
def box(x,y,w,h,c=paper,stroke=stone):
    rect(*plan(x-w/2,y+h/2),k*w,k*h,c,stroke,1.05)
rect(64,266,1052,1070,pale)
# Infill continuous plinth using the footprint. Top edges in plan include projections.
for sign in (-1,1):
    box(0,8.96*sign,7.76,25.68,paper,'none')
    box(8.96*sign,0,25.68,7.76,paper,'none')
    box(8.96*sign,-17.92*sign,25.68,7.76,paper,'none')
    box(17.92*sign,8.96*sign,7.76,25.68,paper,'none')
for x,y,w,h in [(25.3,17.92,7.,2.48),(-17.92,24.25,1.96,4.9),(23.7,-18.90,3.8,1.90),(8.96,-23.20,2.88,2.80)]:
    box(x,y,w,h,'#e5d6b6')
    n=8 if x==8.96 else round(max(w,h)/.29)
    for i in range(1,n):
        if w>h and x!=8.96:pts=[(x-w/2+i*w/n,y-h/2),(x-w/2+i*w/n,y+h/2)]
        else:pts=[(x-w/2,y-h/2+i*h/n),(x+w/2,y-h/2+i*h/n)]
        line([plan(*p) for p in pts],gold,.64)
draw_cut('plan',2,1.9401,[0,1],(-28.45,29.42,-28,28),cx,cy,k)
for x,y0,y1,t in [(6.72,-24.78,-11.32,'A'),(.01,-14.6,-3.2,'B')]:
    line([plan(x,y0),plan(x,y1)],red,1.65,'15 4 2 4')
    for y,sg in [(y0,-1),(y1,1)]:
        px,py=plan(x,y+sg*.90)
        put(f'<circle cx="{px}" cy="{py}" r="14.8" fill="{red}"/>')
        label(px,py+6,t,18,'#fff','middle','number')
for x,y,text in [(-8.96,9,'隔水观戏'),(9,24,'东北板桥'),(-24.6,24,'西北桥'),(23,-24,'东南桥'),(13.8,-25.4,'码头'),(0,1.4,'中宇'),(-9.5,.44,'观妙音'),(-8.55,17.92,'戏台'),(13.82,-17.92,'南明间')]:
    px,py=plan(x,y)
    label(px,py+6,text,19,water if '隔水' in text else ink,'middle','halo' if text in ('中宇','观妙音','戏台','南明间') else '')
line([plan(-13.44,2.2),plan(-13.44,15.6)],water,1.35,'5 5')
for x in [-21.80,21.80]:
    a,b=plan(x,-21.80);line([(a,b),(a,1386)],grey,.96,'4 4')
dim(plan(-21.8,0)[0],plan(21.8,0)[0],1383,'43.60')
for i in range(4):rect(240+i*k*2.5,1298,k*2.5,9,ink if i%2==0 else paper,ink)
for i in [0,2,4]:label(240+i*k*2.5,1285,('0','5','10 m')[i//2],19,ink,'middle','number')
line([(1066,350),(1066,297)],ink,2)
put(f'<path d="M1066 290l-10 33 10-6 10 6Z" fill="{ink}"/>')
label(1066,380,'园北',17,ink,'middle')
# Long and cross sections of the southern arm, true aspect ratio for both axes.
title(1202,194,'02','南一路柱轴横剖    A–A','由南向北读图，左为池面。柱中距取 1.28、4.48、1.28 米。')
mx=1660;my=635;ka=48.
def A(y,z):return mx+ka*y,my-ka*z
for a,b in [(-8.7,-4.305),(4.305,8.7)]:
    rect(*A(a,0),(b-a)*ka,ka*1.96,pale)
    edge=-3.94 if a<0 else 3.94
    rect(*A(min(edge,-4.305 if a<0 else 4.305),0),ka*.365,ka*.365,pale)
    line([A(a if a<0 else edge,0),A(edge if a<0 else b,0)],water,1.75)
rect(*A(-4.305,-1.96),ka*8.61,ka*1.43,'url(#bed)')
rect(*A(-4.305,-.365),ka*8.61,ka*1.595,'url(#foundation)')
rect(*A(-3.88,1.085),ka*7.76,ka*1.45,'url(#foundation)')
draw_cut('AA',0,6.7201,[1,2],(-26.62,-9.22,-3.4,7.82),mx+ka*17.92,my,ka)
for a,b,txt in [(-3.52,-2.24,'1.28'),(-2.24,2.24,'4.48'),(2.24,3.52,'1.28')]:
    dim(A(a,0)[0],A(b,0)[0],835,txt)
for a in [-3.52,-2.24,2.24,3.52]:line([A(a,1.15),A(a,-4.25)],grey,.7,'4 4')
callout(A(-2.24,5.32),(1454,327),1400,334,'金柱与梁架',wood)
callout(A(1.12,6.51),(1854,302),1944,309,'卷棚屋面')
callout(A(3.52,3.18),(1889,449),1968,456,'外檐柱',wood)
callout(A(-3.87,1.15),(1439,554),1368,561,'地坪  +1.15')
label(1250,my-10,'水面  ±0.00',19,water)
callout(A(4.3,-1.96),(1921,762),1957,769,'基底  −1.96')
line([(1200,874),(2132,874)],light)
title(1202,933,'03','南连宇水涵纵剖    B–B','过水方向垂直图面。净空与涵位为推演，水平虚线示工程水位。')
mb=1176;kb=76
def B(y,z):return mx+y*kb,mb-kb*z
rect(*B(-5.4,-1.96),10.8*kb,.95*kb,'url(#bed)')
rect(*B(-5.4,1.085),10.8*kb,(1.085+1.96)*kb,'url(#foundation)')
rect(*B(-.71,-.7),1.42*kb,.955*kb,pale)
draw_cut('BB',0,.0001,[1,2],(-14.36,-3.56,-2.91,1.22),mx+kb*8.96,mb,kb)
line([B(-5.6,0),B(5.6,0)],water,1.7,'10 7')
label(1250,1165,'±0.00',18,water,'start','number halo')
dim(B(-.71,0)[0],B(.71,0)[0],1041,'1.42',water)
for u in (-.71,.71):line([B(u,1.96),B(u,-.7)],water,1,'4 4')
callout(B(.72,-1.21),(1822,1246),1900,1253,'净高  0.955',water)
callout(B(-1.6,-.49),(1430,1129),1373,1136,'涵洞顶板')
label(1660,1375,'墙基与涵洞的分段、错缝和收分仍待发掘图校核。',18,grey,'middle')
line([(64,1440),(2136,1440)],ink,1.6)
label(65,1495,'单位为米。线条取自主工程构件的基础网格，省去倒角及剖面以外的投影。色块与标注另绘。',20,grey)
label(2135,1495,'复原推演图　 /　 非遗址实测图',22,red,'end','head')
out.write_text('\n'.join(buf)+ '\n</svg>\n',encoding='utf-8')
