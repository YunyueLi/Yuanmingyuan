# SPDX-License-Identifier: GPL-3.0-or-later
"""Compose a 72 second in-engine gameplay coda. No generative assets."""
from pathlib import Path
import json,os,subprocess as sp,sys
from premiere import base,display,tags,reader,pipe,root,ff
from lettering import headline,words,font,line,pigment
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
d=Path('.work/launch')
raw=d/'final'
out=Path('发布')
# Position supers in free space measured on the actual screens. Keep all HUD
# labels and the photo controls in the wide frame, including at smaller sizes.
cues=[
(2.40,7.77,'入画行游','暂停影片，从这一帧走进园中',1920,1296,'Pause the film and walk into the frame.'),
(10.38,14.72,'行游录','六条游线，自选起点',2004,211,'Choose a starting point on any of six walks.'),
(14.79,17.49,'引路','跟随路线，也能随时接手',1920,264,'Follow a route or take over at any time.'),
(17.66,22.45,'三园舆图','点开景目，前往南池',1654,1400,'Pick a destination on the garden map.'),
(22.80,26.45,'泛舟','从水上回望万方安和',1880,1290,'Look back at Wanfang Anhe from the boat.'),
(26.57,29.97,'飞行','升到檐上，俯瞰四翼水殿',1910,1260,'Rise above the roof to see all four wings.'),
(30.03,33.99,'观日影','拖动时辰，从晨曦到掌灯',1920,212,'Drag the dial from dawn to lamplight.'),
(34.24,39.84,'行迹','钤印藏景，再访时还原视角与天光',1690,1400,'Save the view and its light with a seal.'),
(40.07,43.96,'水力钟','点选时辰，或看十二生肖齐喷',1920,283,'Choose one zodiac fountain or run all twelve at noon.'),
(44.10,47.88,'水车房','跟着木齿的转动，看提杆起落',2060,1286,'Follow the gears as they drive the pump rods.'),
(48.07,52.45,'格物','拖动环看，近赏十九件细部',2120,1300,'Rotate the view to inspect 19 details.'),
(52.53,54.98,'园志','查阅复原依据',928,1210,'Open the research behind each reconstruction.'),
(55.06,59.00,'取景留影','调视角，点按对焦，保存 4K 照片',1850,297,'Frame the view, tap to focus and save a 4K photograph.'),
(60.40,63.88,'影像志','同一扇窗，对照朝暮',1920,298,'Compare daylight and twilight from the same angle.'),
(64.07,69.00,'入画行游','从七十幅照片中任选一处出发',1920,292,'Enter the gardens from any of the 70 photographs.')]
def title(a,b):
    A=font(86,True);B=font(68,True)
    l=sum(A.getlength(c) for c in a)+9*(len(a)-1)
    r=sum(B.getlength(c) for c in b)+4*(len(b)-1)
    w=int((l+r+600)/2)*2
    h=386
    y,x=np.ogrid[-1:1:complex(h),-1:1:complex(w)]
    wash=np.exp(-(x/.82)**8-(y/.45)**2)*(1-x**12)*(1-y**4)
    base=Image.new('RGBA',(w,h),(4,14,14,0));base.putalpha(Image.fromarray((wash*169).astype('uint8')))
    mid=(w-l-r-124)*.5
    for txt,f,g,pos,metal in [(a,A,9,mid,True),(b,B,4,mid+l+124,False)]:
        m=Image.new('L',(w,h));line(ImageDraw.Draw(m),txt,f,pos,h/2,g,False)
        base.alpha_composite(pigment(m,metal))
    sep=ImageDraw.Draw(base)
    cx,cy=int(mid+l+61),h//2-1
    for z in range(18,83):
        for t in (-1,1):sep.line((cx-1,cy+t*z,cx+1,cy+t*z),fill=(199,166,109,int(200-74*z/83)))
    sep.polygon([(cx-9,cy),(cx,cy-11),(cx+9,cy),(cx,cy+11)],fill=(212,173,102,255))
    return base
def setup():
    data=[]
    def put(a,b,img,x,y,k=8,v=7):
        path=d/f'super{len(data):02d}.rgba'
        w,h=img.size
        path.write_bytes(img.tobytes())
        data.append([round(a*24),round(b*24),k,v,2*round((x-w/2)/2),2*round((y-h/2)/2),w,h,path])
    for a,b,f,p,x,y,_ in cues:put(a,b,title(f,p),x,y)
    put(69,71.87,headline().resize((1456,518),Image.Resampling.LANCZOS),1920,664,12,12)
    put(69.29,71.89,words('三园数字复原计划',68,29,1300,bold=True),1920,946,11,12)
    (d/'credits.txt').write_text(''.join(' '.join(map(str,k))+'\n' for k in data))
    moves={}
    for p in raw.glob('*.json'):moves.update(json.loads(p.read_text()))
    assert len(moves)==1728
    (d/'motion.txt').write_text(''.join(' '.join(map(str,moves[str(i)]))+'\n' for i in range(1728)))
    sp.run(['c++','-O3','-std=c++17','source/ribbon.cpp','-o',d/'ribbon'],check=True)
def printfilm():
    setup()
    count=1728
    enc=base+reader+['-c:v','libx264','-threads','4','-preset','fast','-profile:v','high','-level:v','5.1','-crf','14','-maxrate','92M','-bufsize','120M','-g','48','-bf','3','-x264-params','aq-mode=3:aq-strength=0.82:scenecut=0',*tags,'-an',d/'features.mp4']
    strip=base+['-framerate','24','-start_number','0','-i',raw/'%04d.jpg','-frames:v',str(count),'-vf','scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p','-f','rawvideo','-']
    pipe([strip,[d/'ribbon','0',str(count),d/'credits.txt',d/'motion.txt'],enc])
    print('Film strip complete',flush=True)
def compose():
    sp.run(base+['-i','gallery/圆明园.mp4','-an','-c:v','copy',d/'first.mp4'],check=True)
    (d/'pair.txt').write_text("file 'first.mp4'\nfile 'features.mp4'\n")
    sp.run(base+['-f','concat','-safe','1','-i',d/'pair.txt','-i','sound/圆明园.flac','-i',d/'music/full.wav','-filter_complex','[1:a][2:a]concat=n=2:v=0:a=1[music]','-map','0:v','-map','[music]','-c:v','copy',*display,'-c:a','aac','-ar','48000','-b:a','320k','-metadata','title=圆明园 三园数字复原计划','-movflags','+faststart+write_colr',out/'圆明园项目介绍4K.mp4'],check=True)
    print('Joined',flush=True)
# Shorter edition. Original first 90 s and click/snap cues are locked to score.
cuts=[(0,8),(10.5,13),(18.5,22.5),(22.5,25.5),(26.5,29.5),(30,34),(35.25,37.75),(40.5,44),(45.5,47.5),(49,52),(52.5,55),(60.5-1/24,64-1/24),(55.5,59),(69,72)]
def shorter():
    assert sum(b-a for a,b in cuts)==48,sum(b-a for a,b in cuts)
    filt='[0:v]scale=1920:804:flags=lanczos,split='+str(1+len(cuts))+''.join(f'[z{i}]' for i in range(1+len(cuts)))+';'
    for i,(a,b) in enumerate([(-90,0)]+cuts):filt+=f'[z{i}]trim=start_frame={round((a+90)*24)}:end_frame={round((b+90)*24)},setpts=PTS-STARTPTS[v{i}];'
    filt+=''.join(f'[v{i}]' for i in range(1+len(cuts)))+f'concat=n={len(cuts)+1}:v=1:a=0,fps=24[v];[1:a][2:a]concat=n=2:v=0:a=1[s]'
    sp.run(base+['-i',out/'圆明园项目介绍4K.mp4','-i','sound/圆明园.flac','-i',d/'music/demo.wav','-filter_complex_threads','2','-filter_complex',filt,'-map','[v]','-map','[s]','-c:v','libx264','-threads','4','-preset','fast','-profile:v','high','-level:v','4.1','-crf','16','-maxrate','15M','-bufsize','15M','-g','48','-pix_fmt','yuv420p',*tags,'-c:a','aac','-b:a','256k','-ar','48000','-metadata','title=圆明园 三园数字复原计划','-movflags','+faststart+write_colr',out/'圆明园项目介绍X.mp4'],check=True)
if __name__=='__main__':
    tasks=sys.argv[1:] or ['printfilm','compose','shorter']
    for task in tasks:globals()[task]()
