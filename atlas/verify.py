# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify geometry and water area in project coordinates. No Blender installation needed."""
from pathlib import Path
import numpy as np
from terrain import height, BRIDGES, CONTROLS

def check():
    with np.load(Path(__file__).with_name('relief.npz'),allow_pickle=False) as data:
        xyz=data['vertices'].astype(np.float64)
        tri=data['triangles']
        assert np.isfinite(xyz).all() and tri.min()>=0 and tri.max()<len(xyz)
    p,q,r=xyz[tri].transpose(1,0,2)
    a=np.cross(q-p,r-p)[:,2]*.5
    assert np.min(a)>0, 'Flipped or vertical terrain triangle'
    z0,z1,z2=np.sort(xyz[tri,2],axis=1).T
    fraction=(z2<0).astype(float)
    i=(z0<0)&(z1>=0)
    fraction[i]=z0[i]**2/((z1[i]-z0[i])*(z2[i]-z0[i]))
    i=(z1<0)&(z2>=0)
    fraction[i]=1-z2[i]**2/((z2[i]-z1[i])*(z2[i]-z0[i]))
    water=float(np.sum(a*fraction))
    assert 1e6<water<1.4e6
    print(f'Water at Z=0 {water/10000:.2f} ha')
    for k,v in CONTROLS['precincts'].items():
        x,y=np.array(v).T
        ha=abs(x@np.roll(y,-1)-y@np.roll(x,-1))*.5/10000
        print(k,round(float(ha),2),'ha')
    for x,y in BRIDGES:
        print('landing',x,y,round(height(x,y),3))
        assert abs(height(x,y)-1.)<.04
    wet={'福海','后湖','前湖','万方安和中宇'}
    for k,pt in CONTROLS['landmarks'].items():
        assert (height(*pt)<0)==(k in wet),k
    print('Checked',len(CONTROLS['landmarks']),'controls and',len(tri),'triangles.')

if __name__=='__main__':check()
