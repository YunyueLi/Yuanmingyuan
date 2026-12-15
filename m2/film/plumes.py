# SPDX-License-Identifier: GPL-3.0-or-later
"""Ballistic, time-parametrised open water jets. SI units, world gravity.
The 12 mouth/destination pairs come from the model, not camera space.
The breakup, atomisation and pressure are a visualization hypothesis.
"""
import bpy,numpy as np,math
from mathutils import Vector
from xiyang import jets,COL
from jet import water
def norm(a):return np.linalg.norm(a,axis=-1,keepdims=True)
def unit(a):return a/np.maximum(1.e-7,norm(a))
def mesh(name,co,faces,mat,center):
    m=bpy.data.meshes.new(name);m.from_pydata(co.tolist(),[],faces.tolist())
    m.materials.append(mat);m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool));m.update()
    o=bpy.data.objects.new(name,m);o.location=center;bpy.data.collections[COL].objects.link(o)
    return m
class Flow:
    def __init__(self,shot):
        self.shot=shot
        rng=np.random.default_rng(1601)
        alljets=jets()
        ids=([6] if shot==16 else list(range(12)) if shot==17 else
             [i for i,(p,*_) in enumerate(alljets) if (p[0]<1700)==(shot==18)])
        p,q,h,r=zip(*(alljets[j] for j in ids));self.p=np.array(p)[:,None,:];self.q=np.array(q)[:,None,:]
        self.center=np.mean(self.p,axis=(0,1));self.p-=self.center;self.q-=self.center
        self.r=np.array(r)[:,None,None];self.d=np.sqrt(8*np.array(h)[:,None,None]/9.81)
        self.g=np.array([0.,0.,-9.81])
        self.v=(self.q-self.p)/self.d-.5*self.g*self.d
        self.u=unit(np.cross(self.v,[0.,0.,1.]))
        self.offset=rng.uniform(-4,4,(len(p),1,1))
        speed=norm(self.v)
        if shot<=18:
            miss=norm(self.p+self.d*(self.v+.5*self.g*self.d)-self.q).max()
            assert miss<1e-6
            print('TRAJECTORY',shot,len(ids),'miss_m',miss,flush=True)
        a,b,N={16:(418,42,3350),17:(112,13,590),18:(73,9,192),19:(72,9,151)}[shot]
        self.N=N;self.phase=rng.random((len(p),N,1))
        self.az=rng.uniform(0,math.tau,self.phase.shape)
        self.speed=rng.uniform(.045,1.07,self.phase.shape)
        self.rad=rng.uniform(.045,.205,self.phase.shape)*self.r*({16:1.,17:1.46,18:1.81,19:1.68}[shot])
        self.down=rng.uniform(.19,1.34,(len(p),N,1))
        self.fraction=np.linspace(-.002,1,a)[None,:,None]
        if shot==16:self.fraction=self.fraction**2
        t=self.fraction*self.d
        self.pos=self.p+t*(self.v+.5*self.g*t)
        self.vel=self.v+t*self.g;self.side=unit(np.cross(unit(self.vel),self.u))
        self.grow=(1.-np.exp(-np.maximum(0,t)*32))
        self.radius=self.r*np.sqrt(speed/norm(self.vel))*(1.1-.494*self.grow)
        self.theta=np.arange(b)[None,None,:,None]*math.tau/b
        self.filament=np.cos(self.theta)*self.u[:,:,None,:]+np.sin(self.theta)*self.side[:,:,None,:]
        self.dents=[(j,rng.uniform(39,131),rng.uniform(0,6),rng.uniform(.022,.079)) for j in range(2,10 if shot==16 else 6)]
        m0=water()
        ind=np.arange(len(p)*a*b).reshape(len(p),a,b)
        adj=np.roll(ind,-1,axis=2)
        quads=np.stack((ind[:,:-1],adj[:,:-1],adj[:,1:],ind[:,1:]),-1).reshape(-1,4)
        self.unitball=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,1],[0,0,-1]],'f')
        faces=np.array([[j,(j+1)%4,4] for j in range(4)]+[[(j+1)%4,j,5] for j in range(4)])
        idx=(np.arange(len(p)*N)[:,None,None]*6+faces[None,:,:]).reshape(-1,3)
        stream,drops=self.coords(0.)
        self.skin=mesh('水法  自由射流',stream,quads,m0,self.center)
        foam=bpy.data.materials.new('水雾  散射')
        foam.use_nodes=True
        bs=foam.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value=(.82,.92,1,1);bs.inputs["IOR"].default_value=1.333
        bs.inputs["Transmission Weight"].default_value=.65 if shot==16 else .32
        bs.inputs["Roughness"].default_value=.087
        if shot==19:
            # Backscatter from the entrained spray, only at the Great Fountain.
            bs.inputs['Transmission Weight'].default_value=.51
            bs.inputs['Roughness'].default_value=.053
            bs.inputs['Coat Weight'].default_value=.32
            bs.inputs['Coat Roughness'].default_value=.036
            bs.inputs['Coat IOR'].default_value=1.333
        self.spray=mesh('水法  破碎及溅落',drops,idx,foam,self.center)
    def coords(self,clock):
        phase=self.fraction*self.d-clock+self.offset
        f=self.grow*(1-self.fraction**7)
        wobble=self.r*f*(.19*self.u*np.sin(54*phase)+.11*self.side*np.sin(78*phase))
        a=self.theta+phase[:,:,None,:]*4.
        mod=sum(amp*np.sin(a*j+phi+phase[:,:,None,:]*freq) for j,freq,phi,amp in self.dents)
        radius=(1+mod*(.08+2.16*self.grow[:,:,None,:]))*self.radius[:,:,None,:]
        skin=(self.pos+wobble)[:,:,None,:]+self.filament*radius
        # Each particle follows the column, spreads laterally and meets the pool.
        # The last fifth are crown splashes at the measured impact points.
        age=(self.phase+clock/self.d)%1
        t=age*self.d;vel=self.v+t*self.g
        off=self.u*np.cos(self.az)+unit(np.cross(vel,self.u))*np.sin(self.az)
        dust=self.p+t*(self.v+.5*self.g*t)+off*(self.r*.92+self.speed*t*(.81-.48*age))
        gain=np.clip(age*26,0,1)*np.clip((1-age)*28,0,1)
        split=int(self.N*.78)
        w=self.down*2/9.81*age
        kick=(self.down*np.array([0.,0.,1.])+self.speed*np.concatenate((np.cos(self.az),np.sin(self.az),self.az*0),axis=2))
        impact=self.q+w*(kick+.5*self.g*w)
        dust[:,split:]=impact[:,split:];vel[:,split:]=(kick+self.g*w)[:,split:]
        u=unit(vel)[:,:,None,:];ball=self.unitball[None,None,:,:]
        drops=dust[:,:,None,:]+(gain*self.rad)[:,:,None,:]*(ball+u*np.sum(u*ball,axis=-1,keepdims=True)*1.08)
        return tuple(np.asarray(a.reshape(-1,3),dtype='f4') for a in (skin,drops))
    def update(self,t):
        for me,a in zip((self.skin,self.spray),self.coords(t)):
            me.vertices.foreach_set('co',a.ravel());me.update()
