# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate decoded timing, stream layout, channel sync, cuts and luma excursions."""
import csv,hashlib,json,math,re,sys,shutil,os
import subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
root=Path(__file__).resolve().parents[1]
ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
if not ff:
    import imageio_ffmpeg
    ff=imageio_ffmpeg.get_ffmpeg_exe()
source=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'gallery/圆明园.mp4'
out=root/'.work/premiere/review';out.mkdir(exist_ok=True,parents=True)
takes=json.loads((root/'source/premiere.json').read_text())
marks=np.r_[0,np.cumsum([int(x[1]*24) for x in takes])]
assert marks[-1]==2160
with source.open('rb') as f:
    header=f.read(128)
    assert header[4:8]==b'ftyp' and b'moov' in header
base=[ff,'-hide_banner','-nostdin','-threads','3','-filter_threads','2','-xerror']
w,h=512,214
stride=w*h
stats=[]
# Read in presentation order and retain only the designated review frames.
tiled=Image.new('RGB',(3*w,(h+4)*11))
draw=ImageDraw.Draw(tiled)
cmd=base+['-v','info','-i',source,'-map','0:v:0','-vf',f"showinfo=checksum=0,scale={w}:{h}:flags=area,format=rgb24",'-threads','1','-fps_mode','passthrough','-f','rawvideo','-']
with (out/'decode.log').open('wb') as log,sp.Popen(cmd,stdout=sp.PIPE,stderr=log) as proc:
    for i,shot in enumerate(takes):
        n=marks[i+1]-marks[i]
        lasts=None;seen=set();light=[];dif=[];dups=0
        for j in range(n):
            frame=proc.stdout.read(stride*3)
            if len(frame)!=stride*3:raise RuntimeError(('truncated',i,j))
            stamp=hashlib.sha1(frame).digest()
            if stamp in seen:dups+=1
            seen.add(stamp)
            rgb=np.frombuffer(frame,dtype='uint8').reshape(h,w,3)
            if j in [1,n//2,n-2]:
                a=[1,n//2,n-2].index(j);x=w*a;y=(i%11)*(h+4)
                tiled.paste(Image.fromarray(rgb),(x,y))
                draw.text((x+10,y+6),'%02d  %04d'%(i+1,marks[i]+j+1),fill='white',stroke_fill='black',stroke_width=1)
            luma=.2126*rgb[:,:,0]+.7152*rgb[:,:,1]+.0722*rgb[:,:,2]
            light.append(luma.mean())
            if lasts is not None:dif.append(abs(luma-lasts).mean())
            lasts=luma
        if (i+1)%11==0:tiled.save(out/('review%d.jpg'%((i+1)//11)),quality=91)
        stats.append([shot[0],n,dups,*[round(float(z),4) for z in (light[0],light[-1],np.median(light),max(abs(np.diff(light))),max(abs(np.diff(light,2))),max(dif))]])
    assert not proc.stdout.read(1)
assert proc.returncode==0
log=(out/'decode.log').read_text()
pts=[float(x) for x in re.findall(r'\bn:\s*\d+\s+pts:\s*-?\d+\s+pts_time:([0-9.e+-]+)',log)]
assert len(pts)==2160 and np.max(abs(np.array(pts)-np.arange(2160)/24))<.0001,len(pts)
for x in ('3840x1608','bt709','24 fps','48000 Hz','stereo'):assert x in log,x
with (out/'cuts.csv').open('w') as f:
    wri=csv.writer(f)
    wri.writerow(['take','frames','repeat frames at review resolution','in','out','median','peak change','peak acceleration','peak pixel MAD'])
    wri.writerows(stats)
print('frames / pts OK',len(pts),'repeated at 512 width',sum(a[2] for a in stats))
print('Maximum average luma acceleration',max(stats,key=lambda a:a[-2]))
print('Largest cut',max([(round(abs(a[4]-b[3]),2),a[0],b[0]) for a,b in zip(stats,stats[1:])]))
def audio(path):
    samples=sp.check_output(base+['-v','error','-i',path,'-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-'])
    return np.frombuffer(samples,np.float32)
a,b=audio(source),audio(root/'sound/圆明园.flac')
assert len(b)==4320000 and abs(len(a)-len(b))<=1024
cor=[]
for k in range(0,90,3):
    sl=slice(k*48000,(k+3)*48000)
    x=a[sl];y=b[sl]
    cor.append(float(np.dot(x,y)/np.sqrt(np.dot(x,x)*np.dot(y,y))))
print('decoded audio sample frames',len(a),'minimum 3s correlation',min(cor))
assert min(cor)>.99
r=sp.run(base+['-i',source,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,check=True)
print(r.stderr.decode().rsplit('Summary:',1)[-1].strip())
print('Inspection sheets and timing log',out)
