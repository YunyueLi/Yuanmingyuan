# SPDX-License-Identifier: GPL-3.0-or-later
"""Type and seal artwork for the horizontal exhibition print. No scene plates."""
from pathlib import Path
import os
import numpy as np
from PIL import Image, ImageFont, ImageFilter, ImageDraw
base=Path(__file__).resolve().parents[1]
work=base/'.work/premiere'
ink=base/'web/ink.ttf'
song=os.getenv('YMY_SERIF','/System/Library/Fonts/Supplemental/Songti.ttc')
def font(size,bold=False):
    return ImageFont.truetype(str(song),size,index=(1 if bold else 6) if str(song).endswith('Songti.ttc') else 0)
def line(draw,text,f,x,y,tracking,center=True):
    # Use the optical centre of the ink, not a Latin font's baseline.
    widths=[f.getlength(c) for c in text]
    if center:x-=.5*(sum(widths)+(len(widths)-1)*tracking)
    for a,z in zip(text,widths):
        draw.text((round(x),int(y)),a,fill=255,font=f,anchor='lm')
        x+=z+tracking
def seal():
    # Negative-carved "三園". Small irregular losses in the cinnabar field.
    m=Image.new('L',(104,176))
    d=ImageDraw.Draw(m)
    d.rounded_rectangle((2,1,101,173),radius=9,fill=255)
    d.rounded_rectangle((7,7,96,168),radius=6,outline=0,width=3)
    for y,x in [(21,21),(43,24),(65,17)]:
        d.rounded_rectangle((x,y,103-x,y+6),radius=2,fill=0)
    d.rounded_rectangle((16,80,87,160),radius=4,outline=0,width=5)
    for a in [[28,98,74,98],[34,88,68,88],[51,85,51,98],[50,117,27,138],[41,128,41,149,55,144],[54,116,60,132,77,148],[74,123,61,134]]:
        d.line(a,0,width=5)
    d.rounded_rectangle((32,104,70,119),radius=3,outline=0,width=4)
    rng=np.random.default_rng(1860)
    a=(np.asarray(m,dtype='f4')*(.74+.26*rng.random((176,104))))
    a[rng.random((176,104))>.964]*=.41
    out=Image.new('RGBA',m.size,(191,54,29,0))
    out.putalpha(Image.fromarray(a.astype('uint8')))
    return out
def pigment(mask,metal):
    bg=Image.new('RGBA',mask.size,(0,0,0,0))
    shade=Image.new('RGBA',mask.size,(7,8,8,0))
    shade.putalpha(mask.filter(ImageFilter.GaussianBlur(19 if metal else 7)).point(lambda p:min(175,int(p*(.78 if metal else 2.13)))))
    bg.alpha_composite(shade,(0,5))
    shade.putalpha(mask.filter(ImageFilter.GaussianBlur(2 if metal else 3.5)).point(lambda p:int(p*(.29 if metal else .93))))
    bg.alpha_composite(shade,(0,2))
    if metal:
        w,h=mask.size
        rng=np.random.default_rng(1707)
        level=np.linspace(0,1,h,dtype='f4')[:,None]
        nodes=[0,.28,.54,.67,.83,1.]
        shine=np.interp(level,nodes,[.77,1.05,.82,1.,.69,.97])
        texture=np.asarray(Image.fromarray((rng.random((h//18,w//18))*255).astype('uint8')).resize((w,h)),dtype='f4')/255.
        shine=shine+.11*(texture-.5)+.083*rng.standard_normal((h,w))
        face=np.clip(shine[:,:,None]*np.array([255,223,163]),0,255).astype('uint8')
        fill=Image.fromarray(face)
    else:fill=Image.new('RGB',mask.size,(253,244,217))
    fill.putalpha(mask)
    bg.alpha_composite(fill)
    return bg
def headline():
    m=Image.new('L',(1712,608))
    d=ImageDraw.Draw(m)
    for c,x,y,size in zip('圆明园',[381,785,1197],[302,287,310],[397,426,389]):
        d.text((x,y),c,font=ImageFont.truetype(str(ink),size),fill=255,anchor='mm')
    img=pigment(m,True)
    img.alpha_composite(seal().resize((83,140)),(1436,287))
    return img
def words(s,height,spacing,w,metal=False,bold=False):
    img=Image.new('L',(w,height*3 if height%2==0 else height*3+1))
    line(ImageDraw.Draw(img),s,font(height,bold),w/2,img.height/2,spacing)
    return pigment(img,metal)
def make():
    dest=work/'type';dest.mkdir(parents=True,exist_ok=True)
    items=[]
    def put(a,b,img,cx,cy,rise=.4,fall=.4):
        p=Path('.work/premiere/type')/('%02d.rgba'%len(items))
        (base/p).write_bytes(img.tobytes())
        items.append([round(a*24),round(b*24),round(rise*24),round(fall*24),
                      2*round((cx-img.width/2)/2),2*round((cy-img.height/2)/2),*img.size,p.as_posix()])
    def lower(a,b,text):
        put(a,b,words(text,68,5,2160,bold=True),1920,1418)
    put(4.98,8.47,words('北京西郊　咸丰十年夏',71,16,1120,bold=True),820,1320,.68,.55)
    put(13.62,18.89,headline(),1920,724,.96,.65)
    put(14.34,18.73,words('三园数字复原计划',64,34,1120),1920,1042,.66,.64)
    lower(19.7,25.35,'大宫门的基址，东西长约二十二米')
    lower(26.53,31.5,'依据清代图样和遗址测绘，复原正大光明殿')
    lower(37.42,43.57,'万方安和，三十三间屋宇伸入水中')
    put(44.28,47.91,words('绮春园',88,22,468,bold=True),496,1312)
    put(52.14,55.86,words('长春园',88,22,468,bold=True),496,1312)
    lower(56.3,61.58,'海晏堂后，水车将水提入楼上的蓄水池')
    lower(62.32,68.95,'十二生肖轮流报时，正午一同喷水')
    put(74.65,79.6,words('福海北岸　方壶胜境',73,15,976,bold=True),775,1342,.65,.55)
    put(85.88,89.82,words('从任一帧走进圆明园',90,16,1680,True,True),1920,749,.70,.79)
    put(86.17,89.77,words('三园仍在复原中　部分细节为推演',64,7,1592),1920,888,.48,.56)
    (work/'type.dat').write_text(''.join(' '.join(map(str,q))+'\n' for q in items))
if __name__=='__main__':make()
