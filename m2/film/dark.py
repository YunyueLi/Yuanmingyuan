# SPDX-License-Identifier: GPL-3.0-or-later
"""Flag sudden local dropouts independently from full-frame luminance tests.
A preceding dark or nearby edge within ~20 native px suppresses genuine motion.
"""
import numpy as np,os,sys,subprocess as sp
from pathlib import Path
def detect(p,q):
    # p and q are presentation-adjacent. Examine both occlusion directions.
    local=p.copy()
    for axis in (0,1):
        for step in (1,2):
            a=np.moveaxis(local,axis,0)
            m=a.copy()
            np.minimum(a[:-step],m[step:],out=a[:-step])
            np.minimum(a[step:],m[:-step],out=a[step:])
    gap=((local>q+44)&(q<60)) | ((local>q+75)&(q<86))
    return int(gap.sum()),int(gap.reshape(18,12,32,12).sum(axis=(1,3)).max())
def run(frames,proc):
    prev=None;rows=[]
    for idx in range(frames):
        data=proc.stdout.read(384*216);now=np.frombuffer(data,'u1').astype('i2').reshape(216,384)
        if idx:
            v,b=detect(prev,now);w,c=detect(now,prev)
            rows.append((max(v,w),max(b,c),idx,v,w))
        prev=now
    return rows
if __name__=='__main__':
    for name in sys.argv[1:]:
        path=Path(name);frames=len(list(path.glob('????.png')))
        with sp.Popen([os.environ['FFMPEG'],'-v','error','-nostdin','-threads','1','-filter_threads','1','-i',path/'%04d.png','-vf','scale=384:216:flags=area,format=gray','-frames:v',str(frames),'-f','rawvideo','-'],stdout=sp.PIPE) as proc:
            vals=run(frames,proc)
        assert proc.returncode==0
        print(path,sorted(vals,reverse=True)[:8])
