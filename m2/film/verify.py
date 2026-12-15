# SPDX-License-Identifier: GPL-3.0-or-later
"""Decode every picture and every audio packet. Track transients across cuts."""
from pathlib import Path
import json,sys,os,subprocess as sp,re
import numpy as np
from collections import deque
import optics
F=Path(__file__).resolve().parent
V=F.parent
W=V.parent
def verify(src,count,tag):
    prefix=[os.environ['FFMPEG'],'-nostdin','-xerror','-hide_banner','-threads','3','-i',src]
    data=sp.run(prefix+['-t','0.01','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
    assert '1920x1080' in data and '24 fps' in data and '48000 Hz' in data,data[:1100]
    if count==4464:
        assert 'Subtitle: mov_text' in data
    cuts=list(optics.CUTS) if count!=2304 else [0]
    cuts.extend((0 if count==2304 else 2160)+round(s*24) for s in (9.5,17.5,30,34,40,64,72,79,83,96))
    args=prefix+['-loglevel','error','-map','0:v:0','-vf','scale=384:216:flags=area:in_range=tv:out_range=full,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
    frames=deque(maxlen=3);bad=[];flags=[];l=[];peak=[];still=[];hold=0
    with sp.Popen(args,stdout=sp.PIPE) as proc:
        while True:
            p=proc.stdout.read(384*216)
            if not p:break
            a=np.frombuffer(p,'u1').reshape(216,384).astype('i2')
            l.append(float(a.mean()));j=len(l)-1
            if l[-1]<5 and np.percentile(a,99.7)<40:bad.append(j)
            frames.append(a)
            if j>0:
                dif=float(abs(frames[-2]-a).mean())
                if dif<.02:hold+=1
                else:
                    if hold>1:still.append((j-1-hold,hold+1))
                    hold=0
            if j<2 or j in cuts or j-1 in cuts:continue
            x,y,z=frames
            delta=np.maximum(y-np.maximum(x,z),np.minimum(x,z)-y)
            frac=round(float((delta>40).mean()),6)
            jump=round(float(max(0,min(l[-2]-l[-1],l[-2]-l[-3],key=abs).__abs__() if (l[-2]-l[-1])*(l[-2]-l[-3])>0 else 0)),3)
            area=round(float((delta>38).reshape(12,18,24,16).mean(axis=(1,3)).max()),4)
            peak.append((frac,j-1,jump,area))
            if frac>.034 or jump>10 or area>.84:flags.append([j-1,frac,jump,area])
    assert proc.returncode==0
    # Check stream parity from decoded audio samples, including AAC end padding.
    audio=sp.run(prefix+['-v','error','-map','0:a:0','-ac','1','-ar','48000','-f','s16le','-'],check=True,stdout=sp.PIPE).stdout
    wave=np.frombuffer(audio,'<i2')
    drift=len(wave)/48000-count/24
    pts=sp.run(prefix+['-an','-vf','vfrdet','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
    cfr=re.search(r'VFR:([\d.]+)',pts)
    if not cfr:raise ValueError('missing timestamp audit')
    out=dict(file=src.name,frames=len(l),expected=count,variable_frame_fraction=float(cfr[1]),black=bad,suspect=flags,long_holds=still,top=sorted(peak,reverse=True)[:12],min_luma=min(l),max_luma=max(l),audio_end_padding_sec=round(drift,6),peak=float(np.abs(wave.astype('i4')).max())/32768)
    (F/(tag+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False))
    print('QC',tag,len(l),len(bad),len(flags),drift,flush=True)
    assert len(l)==count and abs(drift)<.022 and not bad and float(cfr[1])==0
    assert count>2160 or not still,still
    return out
if __name__=='__main__':
    if sys.argv[1]=='film': verify(W/'gallery/圆明园.mp4',2160,'premiere-qc')
    else:
        for tag,suffix in [('main',''),('x','X'),('open','中文字幕')]:
            verify(V/f'release/圆明园项目介绍{suffix}.mp4',4464,tag+'-qc')
