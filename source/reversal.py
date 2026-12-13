# SPDX-License-Identifier: GPL-3.0-or-later
"""Recheck the distributed films at full resolution and report repeated luminance reversals."""
from pathlib import Path
import subprocess as sp
import os, csv, json, shutil
root=Path(__file__).resolve().parents[1]
ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
if not ff:
    import imageio_ffmpeg
    ff=imageio_ffmpeg.get_ffmpeg_exe()
dest=root/os.getenv('CHECK_OUT','.work/flicker')
films=root/os.getenv('FILMS','gallery')
dest.mkdir(exist_ok=True,parents=True)
exe=dest/'reversal'
sp.run([os.getenv('CXX','c++'),'-std=c++17','-O3',root/'source/reversal.cpp','-o',exe],check=True)
for name,sequence,height in [('圆明园','premiere',1608),('听泉','springs',1608),('入苑','itinerary',1608),('水殿','lakeside',2160)]:
    if name not in os.getenv('REELS','圆明园 听泉 入苑 水殿').split():continue
    marks=json.loads((root/'source'/(sequence+'.json')).read_text())
    lengths=[str(round(row[1]*24)) for row in marks]
    output=dest/(name+'-4k.csv')
    cmd=[ff,'-nostdin','-v','error','-threads','3','-i',films/(name+'.mp4'),'-map','0:v:0','-an','-vf','extractplanes=y','-fps_mode','passthrough','-threads','1','-f','rawvideo','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as proc,output.open('wb') as f:
        sp.run([exe,'3840',str(height),*lengths],stdin=proc.stdout,stdout=f,check=True)
    assert not proc.returncode
    with output.open() as f:rows=[list(map(int,r)) for r in list(csv.reader(f))[1:]]
    assert len(rows)==sum(map(int,lengths))-4*len(marks)
    print(name,len(rows),'5-frame windows, peak total',max(r[2] for r in rows),'peak block',max(r[3] for r in rows),flush=True)
    for i,(label,*_) in enumerate(marks):
        take=[r for r in rows if r[0]==i+1]
        print(label,max(take,key=lambda r:r[3]),flush=True)
