# SPDX-License-Identifier: GPL-3.0-or-later
"""Within-shot outlier measurement. Ignore cuts, compare with a window in BOTH adjacent frames.
This finds short-lived high-contrast blocks. It cannot establish visual quality by itself.
"""
import csv,json,subprocess,sys,shutil
from pathlib import Path
import numpy as np
from tempfile import TemporaryDirectory
root=Path(__file__).resolve().parents[1]
ff=shutil.which('ffmpeg')
if not ff:
    import imageio_ffmpeg
    ff=imageio_ffmpeg.get_ffmpeg_exe()
src=Path(sys.argv[1])
short='水殿' in src.name or src.parent.name=='lakeside'
takes=json.loads((root/'source'/('premiere.json' if '圆明园' in src.name or src.parent.name=='premiere' else 'springs.json' if '听泉' in src.name or src.parent.name=='springs' else 'lakeside.json' if short else 'itinerary.json')).read_text())
if src.stem.isdigit():takes=[takes[int(src.stem)-1]]
w=960
h=540 if short else 402
def extrema(img,op):
    a=img
    for axis in (0,1):
        for _ in range(2):
            b=a.copy()
            if axis:
                op(b[:,1:],a[:,:-1],out=b[:,1:]);op(b[:,:-1],a[:,1:],out=b[:,:-1])
            else:
                op(b[1:],a[:-1],out=b[1:]);op(b[:-1],a[1:],out=b[:-1])
            a=b
    return a.astype('i2')
def check(f):
    def read():
        pixels=np.frombuffer(f.read(h*w),np.uint8).reshape(h,w)
        return (extrema(pixels,np.minimum),extrema(pixels,np.maximum),pixels.astype('i2'))
    start=0;skip=(h%16)//2;rows=[]
    for take,seconds,*_ in takes:
        end=start+round(seconds*24);prev=read();cur=read()
        tiles=[];deltas=[abs(float(cur[2].mean())-float(prev[2].mean()))]
        for i in range(start+1,end-1):
            aft=read()
            deltas.append(abs(float(aft[2].mean())-float(cur[2].mean())))
            r=np.maximum(np.minimum(prev[0],aft[0])-cur[2],cur[2]-np.maximum(prev[1],aft[1]))
            mask=r>24;mask[:3]=mask[-3:]=False;mask[:,:3]=mask[:,-3:]=False
            sums=mask[skip:h-skip].reshape(h//16,16,w//16,16).sum(axis=(1,3))
            v,u=np.unravel_index(sums.argmax(),sums.shape)
            rows.append([take,i+1,int(mask.sum()),int((r>48).sum()),int(sums[v,u]),u*4*16,v*4*16+skip*4,int(r.max())])
            tiles.append(int(sums[v,u]));prev=cur;cur=aft
        print(take,sum(v>16 for v in tiles),'/',len(tiles),'peak',max(tiles),'frame',tiles.index(max(tiles))+start+2,'adjacent',len(deltas),'max delta',round(max(deltas),5),flush=True)
        start=end
    assert not f.read(1)
    return rows
if __name__=='__main__':
    output=Path(sys.argv[2]) if len(sys.argv)>2 else root/'.work'/(src.stem+'-temporal.csv')
    cmd=[ff,'-nostdin','-v','error','-threads','3','-i',str(src),'-map','0:v:0','-an','-vf',f'scale={w}:{h}:flags=area:in_range=tv:out_range=full,format=gray','-fps_mode','passthrough','-threads','2','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:values=check(proc.stdout)
    assert proc.returncode==0
    with output.open('w') as f:
        writer=csv.writer(f);writer.writerow(['take','frame1','local24','local48','hotTile','x','y','peak']);writer.writerows(values)
