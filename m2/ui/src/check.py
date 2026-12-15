# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure decoded frames from the UI-only cut. Sustained darkness is reported separately from flashes."""
import json, sys
from pathlib import Path
import numpy as np
path=Path(sys.argv[1])
pixels=np.fromfile(path,np.uint8).reshape(-1,54,96)
if len(pixels)!=2304:raise SystemExit(f'Unexpected frame count {len(pixels)}')
levels=pixels.mean(axis=(1,2))
black=np.flatnonzero((levels<6)&(pixels.max(axis=(1,2))<36)).tolist()
# Require a two-sided, same-position jump and immediate return. Scene changes
# and time transitions have a different signature than a single GPU dropout.
flashes=[]
for n in range(1,len(levels)-1):
 a,b,c=pixels[n-1:n+2].astype(np.int16)
 left,right,bridge=[float(abs(x-y).mean()) for x,y in ((a,b),(b,c),(a,c))]
 if min(left,right)>20 and bridge<min(left,right)*.38:flashes.append([n,round(left,2),round(right,2)])
report=dict(frame_count=len(levels),fps=24,seconds=len(levels)/24,black=black,flash_candidates=flashes,
            low_luma=round(float(levels.min()),2),high_luma=round(float(levels.max()),2))
path.with_name('decode.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
if black or flashes:raise SystemExit('Check flagged captures before conform')
path.unlink()
