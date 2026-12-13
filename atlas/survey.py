# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace the 2017 bridge plates and register them in a palace-axis local metric grid.
Run with numpy, opencv-python-headless, scipy. See atlas/README.md for input plates."""
from pathlib import Path
import cv2
import numpy as np
from scipy.interpolate import CubicSpline, LinearNDInterpolator
from scipy.spatial import Delaunay

DIR = Path(__file__).resolve().parent
TMP = DIR / '.work'
ANGLE = np.radians(6.4)
K = 200 / 220
CTR = np.array([587.,1076.])
OFFSET = np.array([500.,820.])
M = np.array([[np.cos(ANGLE), -np.sin(ANGLE)],[np.sin(ANGLE), np.cos(ANGLE)]])*K
W,H = 3030,2070
# overlays determined by SIFT + RANSAC Similarity (pixel coordinates -> base plate)
PLATES = [('mx',1.,0.,0.),('c',0.67652735,1592.57426,69.86121),('q',0.702097564,1230.37822,990.320624)]
def register():
    table = np.full([H,W,3],(215,240,255),np.uint8)
    for name,scale,u,v in PLATES:
        img=cv2.imread(str(TMP/f'{name}-002.png'))
        if img is None:raise FileNotFoundError('See atlas/README.md to extract the three historical chart plates')
        mat = np.column_stack((M*scale,OFFSET + M @ (np.array([u,v])-CTR)))
        cv2.warpAffine(img[4:-5],np.column_stack((mat[:,:2],mat[:,2]+mat[:,1]*4)),(W,H),dst=table,flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_TRANSPARENT)
    return table

def check_registration():
    """Independent image-content alignment test, separate from metric accuracy."""
    cv2.setRNGSeed(0)
    detect=cv2.SIFT_create()
    features=[detect.detectAndCompute(cv2.imread(str(TMP/f'{k}-002.png'),0),None) for k,*_ in PLATES]
    ref,desc=features[0]
    for (name,k,dx,dy),(pts,d) in zip(PLATES[1:],features[1:]):
        match=cv2.FlannBasedMatcher(dict(algorithm=1,trees=5),dict(checks=50))
        pairs=[a for a,b in match.knnMatch(d,desc,k=2) if a.distance < .70*b.distance]
        src=np.float32([pts[m.queryIdx].pt for m in pairs])
        dst=np.float32([ref[m.trainIdx].pt for m in pairs])
        a,valid=cv2.estimateAffinePartial2D(src,dst)
        err=src*k+[dx,dy]-dst
        rmse=np.sqrt(np.mean(np.sum(err[valid.ravel()>0]**2,axis=1)))
        print(name,int(valid.sum()),'inliers, map-pixel planar RMSE',round(float(rmse),3))
        if valid.sum()<750 or rmse>.9:
            raise ValueError(f'Unexpected chart registration for {name}: {a}')

# Wall centreline controls measured from the three registered plan plates, east & down.
# Names are target-era. Do not auto-fill the off-garden area in front of the palace.
import json
def load_traces():
    path=DIR/'tracing.json'
    if not path.exists():raise FileNotFoundError("Supply your own atlas/tracing.json. See INPUTS.md.")
    return json.loads(path.read_text(encoding="utf-8"))
def export_geo():
    data=load_traces()
    PRECINCTS,NODES=data["PRECINCTS"],data["NODES"]
    import json
    def world(p):return [(p[0]-500), (820-p[1])]
    out={'frame':'Local metres, X palace east, Y palace north (6.4 degrees west of map north), Z pond water = 0',
         'source':'THUPDI bridge study 2017 pp.28,166,213; schematic controls',
         'precincts':{k:list(map(world,v)) for k,v in PRECINCTS.items()},
         'landmarks':{k:world(v) for k,v in NODES.items()}}
    (DIR/'control.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf8')

def classified(img):
    # Separate colour groups. Black lettering, red and purple bridge marks are masked.
    b,g,r=np.moveaxis(img.astype(np.int16),2,0)
    water=(np.abs(g-r)<6)&(np.abs(g-b-10)<7)&(g>179)&(g<226)
    paper=(r>235)&(g>229)&(b>192)
    brown=(r>g+7)&(g>b+5)&(r-b>30)&(r<249)
    land=brown|paper
    def dist(m):return cv2.distanceTransform((~m).astype('uint8'),cv2.DIST_L2,5)
    lake=dist(water)<dist(land)+0.35
    limit=np.zeros((H,W), np.uint8)
    for n in load_traces()["PRECINCTS"].values():cv2.fillPoly(limit,[np.array(n,np.int32)],1)
    lake=lake& (limit>0)
    # labels in the water, paper seams and largely occluded ponds
    def regular(lake,area):
        count,idx,stats,cent=cv2.connectedComponentsWithStats(lake.astype('uint8'),8)
        return (idx>0)&(stats[:,4][idx] > area)
    lake=~regular(~regular(lake,85),70)
    # Remove isolated print strokes in open water.
    lake=lake.astype('uint8')
    cv2.rectangle(lake,(1410,714),(1675,821),1,-1)
    cv2.rectangle(lake,(727,949),(819,1021),1,-1)
    # Model hills from the source's graded pigments, ignoring architecture/labels.
    den = np.clip((218-r)*.057,0.,10.).astype(np.float32)
    terrain=(brown&(g>40)&(b>21)&(b<180)&(r-b>=46)&(g-b>=19)).astype(np.float32)
    bl=lambda x,k:cv2.GaussianBlur(x,(0,0),k)
    z=bl(terrain*den,8)/np.maximum(bl(terrain,8),.53)
    z=bl(np.maximum(z-.28,0.),3)*1.70
    z[limit==0]=0.
    return lake,z,limit

# 053-2 local water outline in metres. A new control point on each bank is preferable
# to a switch between disconnected meshes. The more distant southern extremity and the
# western inlet use the range visible in the registered regional plate.
FINE = (-124, -194, 106, 76)
BRIDGES = [(-17.92,26.7),(28.8,17.92),(25.6,-18.9)]

def tracing():
    data=load_traces()
    POND,STRIP,NORTH,CANAL=(data[k] for k in ("POND","STRIP","NORTH","CANAL"))
    # local water polygons with small, deterministic shoreline variation
    dx=.10
    x0,y0,x1,y1=FINE
    v=np.zeros((round((y1-y0)/dx)+1,round((x1-x0)/dx)+1),np.uint8)
    def trace(ctrl,value,seed):
        p=np.array([*ctrl,ctrl[0]],dtype=float)
        t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        f=CubicSpline(t,p,axis=0,bc_type='periodic')
        u=np.arange(0,t[-1],.10)
        edge=f(u)
        for wavelength,size in ((3,.12),(.7,.05),(.28,.018)):
            rnd=np.random.default_rng(int(wavelength*10)+seed)
            s=np.linspace(0,t[-1],int(t[-1]/wavelength))
            d=rnd.normal(0,size,(len(s),2));d[-1]=d[0]
            edge+=CubicSpline(s,d,axis=0,bc_type='periodic')(u)
        cv2.fillPoly(v,[np.rint((edge-[x0,y0])/dx).astype('int32')],value)
    trace(POND,1,132)
    trace(STRIP,0,2151)
    trace(data["ISLAND_281"],0,281)
    trace(data["ISLAND_925"],0,925)
    trace(NORTH,1,369)
    trace(CANAL,1,536)
    return v
def distance(mask,cell):
    def dist(m):return cv2.distanceTransform(m.astype('uint8'),cv2.DIST_L2,5)
    return cv2.GaussianBlur((dist(1-mask)-dist(mask))*cell,(0,0),1.05)

def noise(x,y,wavelength,seed):
    rng=np.random.default_rng(seed)
    ux=x/wavelength
    uy=y/wavelength
    ux-=ux.min()-2;uy-=uy.min()-2
    values=rng.normal(size=(int(uy.max()+3),int(ux.max()+3))).astype(np.float32)
    return cv2.remap(values,ux,uy,cv2.INTER_CUBIC)

def make_height(lake,ridge):
    # Relative elevation. River beds are actual geometry below a single datum.
    d=distance(lake,1.)
    yy,xx=np.indices(d.shape,dtype=np.float32)
    ground = 1.1 + (ridge + .17*noise(xx,yy,11,7)+.07*noise(xx,yy,3.1,6))
    ramp=np.tanh(np.maximum(d,0)*.32)
    z=ramp*ground+2.4*np.tanh(np.minimum(d,0)*.24)
    z=cv2.GaussianBlur(z,(0,0),.60)
    x0,y0,x1,y1=FINE
    x,y=np.meshgrid(np.linspace(x0,x1,(x1-x0)*4+1,dtype=np.float32),np.linspace(y0,y1,(y1-y0)*4+1,dtype=np.float32))
    D = cv2.remap(distance(tracing(),.10),(x-x0)*10,(y-y0)*10,cv2.INTER_CUBIC)
    def outer(a):return cv2.remap(a,x+500,820-y,cv2.INTER_CUBIC)
    def bump(xc,yc,rx,ry):return np.exp(-((x-xc)/rx)**2-((y-yc)/ry)**2)
    def smooth(a):
        t=a.clip(0,1)
        return t*t*(3-2*t)
    weight=(smooth((x+114)/10)*smooth((65-x)/12)*smooth((y+169)/10)*smooth((51-y)/9))
    # Keep the western inlet and the north waterway tied into the regional trace.
    weight*=1-smooth((-x-60)/25)*smooth((y-6)/18)
    D=weight*D+(1-weight)*outer(d)
    u = (1.03+3.95*bump(-68,22,11,36)+2.8*bump(-66,-21,9,25)+
         2.12*bump(-55,14,6,10)+1.6*bump(-26,31,6,2.7)+
         2.23*bump(5,33,12,3.4)+2.4*bump(12,48,17,7)+1.85*bump(-10,48,11,7)
         +.6*bump(-64,-129,10,24)+.13*noise(x,y,3.5,3)+.04*noise(x,y,1.2,9)+.017*noise(x,y,.47,127))
    # flat apron in front of the northeast service court
    u=(u-1.)*(1.-.96*smooth((x-29)/3)*smooth((48-x)/3)*smooth((y-9)/4)*smooth((31-y)/3))+1.
    for a,b in BRIDGES:
        axis=(y-b) if a<0 else (x-a)
        tangent=(x-a) if a<0 else (y-b)
        blend=smooth((4.2-np.abs(tangent))/2.3)*smooth((2.8-np.abs(axis))/1.7)
        D=(1-blend)*D+blend*(axis+.88)
        u=(1-blend)*u+blend
    h=u*smooth(D/1.88)**.58+1.96*np.tanh(np.minimum(D,0)*.53)
    for a,b in BRIDGES:
        axis=(y-b) if a<0 else (x-a)
        tangent=(x-a) if a<0 else (y-b)
        blend=smooth((4.2-np.abs(tangent))/2.3)*smooth((2.8-np.abs(axis))/1.7)
        h=(1-blend)*h+blend*(smooth((axis+.92)/.85)+1.91*np.tanh(np.minimum(axis+.92,0)*.52))
    w=smooth(np.minimum.reduce([x-x0,x1-x,y-y0,y1-y])/8)*np.maximum(weight,.43)
    local=w*h+(1.-w)*outer(z)
    return z,local

def sample(z,local):
    # Adaptive Delaunay. Extra samples at shallow water and gradients.
    yy,xx=np.indices(z.shape)
    x=xx-500;y=820-yy
    x0,y0,x1,y1=FINE
    def grid(n):return (x%n==0)&(y%n==0)
    use=grid(16)|((np.abs(z)<1.02)&grid(4))|((np.abs(z)<.47)&grid(2))|((z>1.7)&grid(7))
    use|=((xx==W-1)|(xx==0))&(yy%10==0)|((yy==H-1)|(yy==0))&(xx%10==0)
    use &= ~((x>=x0)&(x<=x1)&(y>=y0)&(y<=y1))
    far=np.column_stack([x[use],y[use],z[use]]).astype(np.float32)
    yy,xx=np.indices(local.shape)
    x=xx/4+x0;y=yy/4+y0
    near=(xx%8==0)&(yy%8==0)
    near|=((xx%5==0)&(yy%5==0))&(local>.01)
    near|= (np.abs(local)<.94)&(xx%2==0)&(yy%2==0)
    near|=(np.abs(local)<1.37)&(np.abs(x)<57)&(np.abs(y)<42)
    close=np.column_stack([x[near],y[near],local[near]]).astype(np.float32)
    pts=np.concatenate([far,close])
    mesh=Delaunay(pts[:,:2])
    faces=mesh.simplices.copy().astype(np.int32)
    terrain=LinearNDInterpolator(mesh,pts[:,2],fill_value=0.)
    near=terrain(x,y)
    far=terrain(*np.meshgrid(np.arange(0,W,2)-500,820-np.arange(0,H,2)))
    assert np.ptp(near)>4 and np.isfinite(far).all()
    print(f'metric relief mesh: {len(pts):,} verts, {len(faces):,} triangles',flush=True)
    out=TMP/'relief.npz'
    np.savez_compressed(out,vertices=pts,triangles=faces,
                        near=np.rint(1000*near).astype(np.int16),
                        far=np.rint(far*100).astype(np.int16))
    out.replace(DIR/'relief.npz')
def main():
    table=register()
    lake,ridge,limit=classified(table)
    export_geo()
    print('gross area',int(limit.sum()),'lake area',int(lake.sum()),flush=True)
    z,local=make_height(lake,ridge)
    prev=np.clip(147+local*30,0,255).astype('uint8')
    p=np.stack([prev,prev,prev],axis=2)
    p[local<0]=[159,118,72]
    for a,b in BRIDGES:cv2.circle(p,(round((a+124)*4),round((b+194)*4)),4,(36,24,235),-1)
    cv2.imwrite(str(TMP/'near.png'),p[::-1])
    p=np.clip(176+z*11,0,255).astype('uint8')
    p=np.stack([p*.7,p,p*.8],axis=2).astype('uint8')
    p[z<0]=[159,118,72]
    p[limit==0]//=2
    cv2.imwrite(str(TMP/'far.png'),p[::2,::2])
    sample(z,local)
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true',help='Only re-check the registration of the 3 source plates.')
    args=ap.parse_args()
    if args.check:check_registration()
    else:main()
