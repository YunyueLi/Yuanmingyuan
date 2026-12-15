# SPDX-License-Identifier: GPL-3.0-or-later
"""Spatial and temporal QA on native PNG sequences. Detection only, never patch images."""
import json,sys,os,subprocess as sp
from pathlib import Path
import numpy as np
from dark import run
from optics import FRAMES
F=Path(__file__).resolve().parent
out={}
for i,n in enumerate(FRAMES,1):
    d=F/f'film/{i:02}';frames=sorted(d.glob('????.png'))
    if len(frames)!=n:raise RuntimeError((i,len(frames),n))
    meta=d/'continuity.json'
    if not meta.exists() or max(f.stat().st_mtime_ns for f in frames)>meta.stat().st_mtime_ns:
        with sp.Popen([os.environ['FFMPEG'],'-v','error','-nostdin','-threads','2','-filter_threads','2','-i',d/'%04d.png','-vf','scale=384:216:flags=area,format=gray','-frames:v',str(n),'-f','rawvideo','-'],stdout=sp.PIPE) as proc:
            vals=run(n,proc)
        assert proc.returncode==0
        meta.write_text(json.dumps(dict(peaks=sorted(vals,reverse=True)[:8],events=[v for v in vals if v[0]>100 or v[1]>71])))
    report=json.loads(meta.read_text());out[i]=report
    print('CHANGE',i,report['peaks'][0],len(report['events']),flush=True)
(F/'continuity.json').write_text(json.dumps(out,indent=1))
