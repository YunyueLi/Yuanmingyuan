# SPDX-License-Identifier: GPL-3.0-or-later
"""Derive a reading map from the project's actual relief samples and control points.
Pillow and NumPy only. Fonts may be overridden with ATLAS_SERIF / ATLAS_SANS."""
from pathlib import Path
import numpy as np, json, os
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageColor

D=Path(__file__).parent
ink='#233b33'
light='#526559'
river='#275f68'
red='#9f3425'
paper='#f7f4e9'
gold='#a48a56'
controls=json.loads((D/'control.json').read_text(encoding='utf-8'))
W=3840;H=2440
left=65;top=195
im=Image.new('RGB',(W,H),paper)
pen=ImageDraw.Draw(im)
serif=os.getenv('ATLAS_SERIF','/System/Library/Fonts/Supplemental/Songti.ttc')
sans=os.getenv('ATLAS_SANS','/System/Library/Fonts/STHeiti Medium.ttc')
def write(x,y,txt,size=28,color=ink,align='lm',face=serif,stroke=0):
    font=ImageFont.truetype(face,size)
    pen.text((x,y),txt,fill=color,font=font,anchor=align,stroke_width=stroke,stroke_fill=paper)
def line(points,fill=ink,width=2):
    pen.line(points,fill=fill,width=width,joint='curve')
def dot(x,y,r,color=ink,outline=paper):
    pen.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=outline,width=2)
def shade(z,dx):
    # Height samples interpolated from mesh. Extra contrast is deliberate hill shading.
    z=np.array(z,dtype=np.float32)
    dzdy,dzdx=np.gradient(z,dx)
    t=np.clip(.36*(dzdx+dzdy)/np.sqrt(1+dzdx*dzdx+dzdy*dzdy),-.30,.26)
    water=np.array([78,133,139],np.float32)+np.clip((z+2.1)/2,0.,1.)[:,:,None]*[48,40,33]
    land=np.array([229,226,197],np.float32)+np.clip((z-.3)/7,0.,1.)[:,:,None]*[-92,-61,-60]
    land*=np.clip(1+t,.76,1.12)[:,:,None]
    sea=(z<0)[:,:,None]
    result=np.where(sea,water,land)
    return Image.fromarray(np.uint8(np.clip(result,0,255)))
def axis(x,y):
    return left+500+x,top+820-y
def rect(pt,w,h,fill,outline=None,width=2):
    x,y=pt
    pen.rectangle((x-w/2,y-h/2,x+w/2,y+h/2),fill,outline,width=width)
with np.load(D/'relief.npz',allow_pickle=False) as data:
    far=data['far']; near=data['near']
base=shade(far*.01,2)
near_map=shade(near[::-1]*.001,.25)
base.paste(near_map.resize((115,135),Image.Resampling.LANCZOS),(188,372))
size=(2820,2045)
base=base.resize((3030,2070),Image.Resampling.BICUBIC).crop((0,0,*size))
mask=Image.new('L',size)
rings=[]
for ring in controls['precincts'].values():
    xy=[axis(x,y) for x,y in ring]
    rings.append(xy)
    ImageDraw.Draw(mask).polygon([(x-left,y-top) for x,y in xy],fill=255)
im.paste(base,(left,top),mask)
for xy in rings:line(xy+xy[:1],'#8a764b',4)
# Survey frame, measured scale and direction. The vector is in the local palace frame.
line([(65,173),(3775,173)],ink,3)
line([(65,H-178),(3775,H-178)],ink,3)
line([(2950,235),(2950,H-220)],'#b8b7a3',2)
write(93,96,'圆明三园',81)
write(498,102,'山形水系与景区定位',50)
write(3762,105,'咸丰末年格局研究    ／    工程导览图',33,light,'rm',sans)
write(170,top+1726,'图上北',25,light,'mm',sans)
x=169;y=top+1812
pen.polygon([(x+8,y-63),(x-23,y+56),(x-2,y+37)],fill=ink)
pen.polygon([(x+8,y-63),(x-2,y+37),(x+12,y+62)],fill=gold)
for i in range(5):
    rect((335+i*100,top+1848),100,15,ink if i%2==0 else paper,ink)
for i in (0,1,2,5):
    write(285+i*100,top+1807,str(100*i)+(' 米' if i==5 else ''),26,light,'mm',sans)
write(87,H-116,'底图依据清华同衡《圆明园考古遗址公园历史桥梁形制研究》咸丰年间分区图。地形由工程网格采样，明暗表示相对起伏。',30,light,'lm',sans)
write(87,H-57,'示意范围和景区标识用于场景定位。图中水面采用统一标高，细支流、御河与部分小岛仍需复核。',27,light,'lm',sans)
def name(k,dx,dy,size=27):
    x,y=axis(*controls['landmarks'][k])
    sign=1 if dx>0 else -1
    a,b=x+dx,y+dy
    line([(x,y),(a-sign*11,b)],paper,4)
    line([(x,y),(a-sign*11,b)],ink,2)
    dot(x,y,6)
    write(a,b,k,size,ink,'lm' if sign>0 else 'rm',sans,3)
for xy,txt in [((140,1444),'圆 明 园'),((2300,90),'长 春 园'),((2080,1934),'绮 春 园')]:
    write(xy[0]+left,xy[1]+top,txt,55,red)
for k,dx,dy in [('大宫门',61,25),('出入贤良门',56,7),('正大光明',65,-15),('九洲清晏',36,11),
                ('安佑宫',38,-34),('日天琳宇',-46,-17),('大北门',100,-23),('长春仙馆',-44,-43),
                ('杏花春馆',-79,13),('碧桐书院',43,-16),('坦坦荡荡',-46,27),('天然图画',-21,-21),
                ('澹泊宁静',64,-23),('上下天光',44,-43),('海岳开襟',39,24),('含经堂',34,-44),
                ('曲院风荷',61,-32),('蓬岛瑶台',47,-20),('方壶胜境',-62,-44),
                ('大水法',83,24),('远瀛观',100,-48),('海晏堂',-38,21),
                ('绮春园宫门',71,39),('鉴碧亭',31,-24),('凤麟洲',55,32),
                ('长春园宫门',74,29),('正觉寺',-65,12),('清夏斋',-60,-67)]:
    name(k,dx,dy)
for k in ['前湖','后湖','福海']:
    x,y=axis(*controls['landmarks'][k])
    write(x,y+4,' '.join(k),46 if k=='福海' else 33,'#fff8e7','mm',sans)
x,y=axis(0,0)
pen.ellipse((x-43,y-48,x+43,y+48),outline=paper,width=9)
pen.ellipse((x-43,y-48,x+43,y+48),outline=red,width=5)
line([(x-42,y),(x-99,y)],red,4)
rect((x-191,y),192,63,red)
write(x-191,y,'万方安和',36,'#fff9ec','mm',sans)
dot(x,y,9,red)
# Zoom to the house. The literal footprint follows the podium code, including its turns.
L=3036;T=441;center=(L+331,T+362)
def zoom(x,y):
    return (center[0]+x*8,center[1]-y*8)
write(L,274,'万方安和',65,red)
write(L,366,'中宇为坐标原点，南明间朝向下方',32,ink,'lm',sans)
inset=near_map.crop((4*(124-331/8),4*(76-45.25),4*(124+409/8),4*(76+45.25)))
im.paste(inset.resize((740,724),Image.Resampling.BICUBIC),(L,T))
for x,y,w,h in [(25.3,17.92,7,2.48),(-17.92,24.25,1.96,4.9),(23.7,-18.9,3.8,1.9),(8.96,-23.2,2.88,2.8)]:
    rect(zoom(x,y),w*8,h*8,'#c79861','#58351a')
for width,col in [(3.88,'#f8eed6'),(3.58,'#c7b89a'),(2.59,'#74392c'),(2.2,'#ac5a3c')]:
    rect(center,16*width,16*width,col)
    for sign in (-1,1):
        rect(zoom(0,8.96*sign),16*width,8*(17.92+2*width),col)
        rect(zoom(-8.96*sign,17.92*sign),8*(17.92+2*width),16*width,col)
        rect(zoom(8.96*sign,0),8*(17.92+2*width),16*width,col)
        rect(zoom(17.92*sign,8.96*sign),16*width,8*(17.92+2*width),col)
rect(zoom(39.25,22.425),12.5*8,13.85*8,'#f3e4c9','#80664c')
for x,y,w,h in [(40.55,24.5,9.9,6.4),(46.25,24.5,1.5,3.1),(34.3,18.4,2.6,5.8),(44.15,16.9,2.7,2.8)]:
    rect(zoom(x,y),w*8,h*8,'#ac5a3c','#733e2c')
line([zoom(x,y) for x,y in [(28.8,17.92),(30.97,17.92),(30.97,13.7),(36.9,13.7),(36.9,19.4),(40.55,19.4),(40.55,21.3)]],'#a36027',5)
dot(*center,6,paper,ink)
for x,y,dx,dy,label in [(-17.92,24,0,-101,'西北桥'),(25.2,17.92,-12,-113,'东北桥'),(40.55,25,3,-104,'值房'),(23.7,-18.9,60,87,'东南桥'),(8.96,-23.2,-38,85,'南码头')]:
    px,py=zoom(x,y)
    line([(px,py),(px+dx,py+dy*.78)],ink,3)
    write(px+dx,py+dy,label,27,ink,'mm',sans,3)
rect((L+101,T+675),80,7,ink)
write(L+159,T+675,'10 米',24,ink,'lm',sans,2)
write(L,1225,'台明、桥口、码头与值房。小院位置及折路含推演。',26,light,'lm',sans)
line([(L,1292),(L+740,1292)],'#b8b7a3',2)
write(L,1364,'步行入口',46)
for i,t in enumerate(['从南廊向北，穿过明间隔扇入室。','从东南桥过水，沿廊向北转至门口。','出东北桥向右，沿院墙折入值房南门。']):
    write(L,1453+59*i,t,32,ink,'lm',sans)
line([(L,1655),(L+740,1655)],'#b8b7a3',2)
write(L,1732,'读图',46)
for i,(col,label) in enumerate([(ink,'景区定位点'),(gold,'三园范围示意'),('#4e858b','河湖水面'),('#ac5a3c','万方安和样板')]):
    a,b=L+(i%2)*335,1817+(i//2)*68
    if i==0:dot(a+23,b,10,col)
    elif i==1:line([(a,b),(a+46,b)],col,5)
    else:rect((a+23,b),46,20,col)
    write(a+70,b,label,31,ink,'lm',sans)
for i,t in enumerate(['三园共用一套米制坐标，宫苑纵轴朝上。','标注的地名用于定位，建筑复原集中在','万方安和。其余景区目前仅有地形。']):
    write(L,1990+56*i,t,31,light,'lm',sans)
im.save(D/'guide.png', optimize=True)
