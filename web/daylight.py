# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebake indoor diffuse daylight after exporting the web geometry. Python + NumPy + C++17."""
from pathlib import Path
import base64,ctypes as ct,gzip,json,subprocess,os
import numpy as np
WEB=Path(__file__).resolve().parent
ROOT=WEB.parent
# XY centre, sampling interval (in metres), source geometry
zones=[
    (0,0,.73,'palace inside'),(45,20,.34,'palace inside'),(106,-50,.32,'region30 region33'),
    (279,-564,.52,'gate region29'),(279,-500,.54,'gate region29'),(279,-452,.69,'hall region24'),
    (276,-328,.55,'region16'),(276,-283,.67,'region16'),(1009,166,.69,'region15'),
    (1242,554,.66,'region20'),(1242,595,.65,'region20'),(1528,202,.83,'region21 region25'),
    (1456,-778,.43,'region18'),(1595.5,-880,.54,'region26'),(1586,-815,.66,'region26'),
    (1582,-784,.43,'region26'),(1651,510,.79,'region17 region27'),(1696,510,.71,'region28'),
    (1771,548,.86,'region17'),(1334,-850,.86,'region36')]
def unpack(name):
    raw=gzip.decompress(base64.b64decode((WEB/'data'/(name+'.js')).read_bytes().split(b'"')[3]))
    end=4+int.from_bytes(raw[:4],'little')
    def get(kind,n):
        nonlocal end
        t=np.frombuffer(raw,dtype=kind,count=n,offset=end)
        end+=(t.nbytes+3)&~3
        return t
    for label,N,K,C,lo,hi,norm in json.loads(raw[4:end]):
        v=get('<u2',3*N).reshape(-1,3)
        v=np.add(lo,np.multiply(v,(np.array(hi)-lo)/65535.)).astype('<f4')
        pig=get('u1',4*N)
        if norm:get('i1',3*N)
        idx=get('<u2' if N<=65535 else '<u4',K).astype('<u4')
        mx=get('<f4',12*C).reshape(C,3,4)
        yield label,v,pig,idx,mx
    assert end==len(raw)
def main():
    so=ROOT/'.work/probes.so';so.parent.mkdir(exist_ok=True)
    subprocess.run([os.getenv('CXX','c++'),'-std=c++17','-fPIC','-shared','-O3',str(WEB/'irradiance.cpp'),'-o',str(so)],check=True)
    lib=ct.CDLL(str(so))
    ptr=ct.c_void_p
    lib.paint.argtypes=[ptr,ptr,ct.c_int,ptr]
    lib.solve.argtypes=[ptr,ct.c_float]
    for f in [lib.paint,lib.reset,lib.solve]:f.restype=None
    data=np.full((32,72*5,88*4,4),255,'u1')
    metadata=[]
    for j,(x,y,pitch,names) in enumerate(zones):
        lib.reset();metadata.append([x,y,pitch,0])
        for pack in names.split():
            for label,v,pig,idx,instances in unpack(pack):
                if label.startswith(('机汲','庭松','Grove.','Salix.')):continue
                for m in instances:
                    q=v@m[:,:3].T+(m[:,3]-np.array([x,y,0],dtype='f4'))
                    q/=pitch
                    if q[:,0].min()>44 or q[:,0].max()<-44 or q[:,1].min()>36 or q[:,1].max()<-36:continue
                    q+=np.array([44,36,0],dtype='f4')
                    q=np.ascontiguousarray(q,'f4')
                    lib.paint(q.ctypes.data,idx.ctypes.data,len(idx),pig.ctypes.data)
        a=np.empty((32,72,88,4),'u1')
        lib.solve(a.ctypes.data,pitch)
        i,h=72*(j//4),88*(j%4)
        data[:,i:i+72,h:h+88,:]=a
        print(j,names,'open fraction',round(float(a[:11,:,:,:3].mean())/244,3),flush=True)
    # Keep a narrow tonal step. Trilinear interpolation is done in linear space.
    data[...,:3]&=252
    out=WEB/'daylight.js'
    b=base64.b64encode(gzip.compress(data.tobytes(),compresslevel=5,mtime=0))
    tmp=out.with_suffix('.tmp')
    tmp.write_bytes(b'window.enclosures='+json.dumps(metadata).encode()+b';\nwindow.diffuseLight="'+b+b'";\n')
    os.replace(tmp,out);print('bytes',out.stat().st_size)
if __name__=='__main__':main()
