# SPDX-License-Identifier: GPL-3.0-or-later
"""《照水》. From the project root: python3 -B m2/audio/src/score.py
One continuous take. Output slices inherit the exact PCM of the 186 s master."""
from pathlib import Path
import os,sys,json,hashlib,struct,re,subprocess,math,gc
for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
OUT=HERE.parent
sys.path.insert(0,str(HERE.parents[2]/"source"))
import numpy as np
from scipy import ndimage,signal
import overture as o
from overture import S,TAU,filt,ramp,strongest,db
assert S==48000
def check():
    for row in (HERE/'SOURCE.sha256').read_text().splitlines():
        sig,fn=row.split()
        assert hashlib.sha256((HERE/fn).read_bytes()).hexdigest()==sig,fn
    for repo,patt,group in o.BANK.values():
        for _,name,_,uid in group:
            data=(o.cache/(uid+'.wav')).read_bytes()
            assert hashlib.sha1(('blob %d\0'%len(data)).encode()+data).hexdigest()==uid,name

def instruments():
    check()
    saved=o.sample
    takes={}
    def add(family,root,cents,source):
        name='%s-%s'%(family,root)
        o.BANK.setdefault(family,(None,None,[]))[2].append((root,name,cents,name))
        takes[name]=(S,source[:,None].copy())
    for family,patch,adj in [('hu','Delayed',[30,50]),('fire','Intensive',[17,51]),('bow','Regular',[45,59])]:
        data=(HERE/(patch+'.fmsi')).read_bytes()
        for k,m in enumerate(re.finditer(rb'Erhu_midi(\d+)_v1_rr1_sus\.wav',data)):
            count=struct.unpack_from('<I',data,m.start()-4)[0]
            raw=np.frombuffer(data,dtype='<f4',count=count,offset=m.end())
            pitch=int(m[1])
            # The bow is already moving when it meets the E string.
            lead=(.284 if family in ('hu','fire') and pitch==76 else .085 if family=='bow' and pitch==69 else .012)
            add(family,pitch,adj[k],raw[round(S*lead):])
        o.SEATS[family]=(-.105,.475,.088,.183,8950,1.)
    def load(name,hp):
        pcm=subprocess.check_output([*o.cmd,'-i',str(HERE/(name+'.mp3')),'-ac','1','-ar',str(S),'-f','f32le','-'])
        return filt(np.frombuffer(pcm,'<f4'),hp,'highpass',3)
    q=load('qin',54)
    # Actual open fundamentals in Hz were 65.3 73.2 86.8 97.7 110.2 130.8 146.9.
    for pitch,cents,a,b in [(36,-4,.072,.908),(38,-6,.895,1.802),(41,-9,1.794,2.605),
                           (43,-5,2.607,3.558),(45,3,3.552,4.49),(48,0,4.475,5.564),(50,1,5.568,7.09)]:
        add('qin',pitch,cents,q[round(a*S):round(b*S)])
    o.SEATS['qin']=(-.22,.40,.004,.157,8200,1.)
    f=load('xiao',182)
    # Single notes only. No melodic phrase is carried over from the performance.
    for pitch,cents,a,b in [(60,12,18.435,20.08),(62,18,28.63,29.68),(65,9,30.825,34.65),
                           (67,12,20.98,21.765),(69,9,25.50,26.28),(72,37,1.332,2.623)]:
        add('xiao',pitch,cents,f[round(a*S):round(b*S)])
    o.SEATS['xiao']=(.17,.53,.09,.18,8500,1.)
    o.sample=lambda uid: takes[uid] if uid in takes else saved(uid)
    print("Checked recordings",sorted(takes),flush=True)

def harp(h,t,notes,level,span=.43):
    for i,k in enumerate(notes):
        x=i/(len(notes)-1)
        h.note('harp',t+span*(x+.13*math.sin(math.pi*x)),k,2.44-x,
               level+.5*x-2.6*math.sin(math.pi*x),pan=.38-.13*x,send=.53)

def qin(h,t,notes,level=-26):
    for i,(delay,key,dynamic,gliss) in enumerate(notes):
        at=t+delay
        h.note('qin',at,key,1.6,level+dynamic,pan=-.235+.043*(i%3),send=.42,
               bend=[(0,0),(.04,0),(.13,gliss*.41),(.234,gliss),(.312,gliss*.88),
                     (.407,gliss*.46),(.55,1),(.8,-2)],rise=.006,fall=.15)
        # The body and sympathetic strings continue quietly after the finger damps.
        h.note('harp',at+.063,key+12,1.86,level+dynamic-13.2,offset=.031,pan=.12,rise=.11,
               fall=.57,send=.7,cutoff=2120)

def line(h,t,inst,keys,level,send=.46,pan=None):
    # Portamenti couple two finger positions, with no artificial oscillator vibrato.
    for i,(pitch,span,delta,scoop) in enumerate(keys):
        last=i==len(keys)-1
        wind=inst=='xiao'
        rise=min((.113 if not i else .052) if wind else (.15 if not i else .073),span*.38)
        decay=min(.38 if last else .12,span*.49)
        end=span+.072
        bend=[(0,scoop),(min(.114,.45*span),scoop*.12),(min(.19,.64*span),0.),
              (max(.68*span,span-.088),0.),(end,(-19. if last else 7.*np.clip(keys[i+1][0]-pitch,-2.,2.)))]
        which=inst
        if inst=='hu' and i and span<1.1:which='bow'
        if inst=='fire' and span<.67:which='bow'
        h.note(which,t,pitch,end,level+delta,rise=rise,fall=decay,bend=bend,pan=pan,send=send,
               expression=[(0,-1.7),(.44*span,.2),(.82*span,-.4),(end,-1.4)])
        t+=span

def surge(h,t,dt,notes,lvl,glow=1.4,wide=False):
    o.River(h).arc(t-.14,dt+.09,notes,lvl,glow,min(.55,.24*dt),min(.60,.32*dt))
    if wide:
        for part,key,p,weight in [('bones',notes[0],.285,-5.6),('brass',notes[1],-.19,-4.1),('horn',notes[2],-.39,-5.7)]:
            if key is not None:
                h.note(part,t-.085,key,dt+.25,lvl+weight,rise=.29,fall=.47,pan=p,
                       offset=.11 if part=='brass' else .26,send=.61,bloom=glow*.63)

def fan(h,t,keys,lvl):
    """Horns answer one octave below the erhu. Separate desks stagger the line."""
    for k,d,v,b in keys:
        h.note('brass',t-.064,k-12,d+.18,lvl+v-2.4,pan=-.31,offset=.22,send=.53,
               rise=min(.245,d*.44),fall=.24,bend=[(0,b*.15),(.12,0)])
        h.note('violins',t-.079,k,d+.19,lvl+v-3.,pan=-.19,offset=.33,send=.56,
               rise=min(.247,d*.48),fall=.24,bloom=1.7)
        t+=d

theme=[(0,45,.4,0),(.73,52,1.35,24),(1.28,50,-1,0),(1.55,47,-1.15,-19),(1.93,45,-.25,5)]
def main_score(h):
    n=h.note
    # A dry attack against a diffuse, lingering bell. The first answer is entirely air.
    qin(h,1.972,theme,-24.9)
    surge(h,4.58,3.78,(None,38,45,None,64),-32,3.7)
    line(h,4.768,'xiao',[(62,.58,-1.5,-14),(66,1.18,.4,-36),(64,.49,-.9,9),(62,.84,-1.7,18)],-26,.64)
    n('harp',8.02,45,2.61,-29.4)
    qin(h,8.9,[(0,38,-1,0),(.768,45,0,18),(1.267,50,-.8,-8)])
    line(h,9.478,'hu',[(69,1.18,.3,-78),(71,.38,-1.7,-52),(74,.60,-.3,-33),(76,1.73,.1,-45)],-25)
    surge(h,9.28,4.19,(35,42,50,62),-29,4.7)
    harp(h,12.811,[40,47,52,59,62,69,76],-26,.63)
    o.low(h,13.5,38,-23.7,True)
    surge(h,13.5,2.63,(38,45,54,62,69),-25,1.8,True)
    surge(h,16.08,2.94,(31,43,50,59,66),-25.2,-1.3)
    line(h,13.62,'hu',[(69,.78,0,-73),(76,1.52,.76,-94),(74,.62,0,21),(71,.54,-1.1,33),(69,1.53,-.2,-24)],-22.3,.51)
    n('chime',13.52,50,4.44,-31,send=.74)
    qin(h,16.921,[(0,43,0,0),(.56,50,.1,16),(1.42,47,-.83,9)],-26)
    # Stone underfoot and a low procession. Drum downbeat coincides with the gate.
    o.low(h,19,38,-20.9,True)
    surge(h,19.01,2.05,(35,42,54,62,69),-25.3,1.5,True)
    surge(h,21.02,2.1,(33,40,52,61,69),-25.8,-1.8)
    for i,k in enumerate([47,54,57,62,52,57,61,64]):
        n(('spic','spic2')[i%2],19.047+i*.496,k,.52,-27.2-(i%2)*2.3,pan=.33)
    o.hands(h,19.01,.333,[.84,0,.36,.76,0,.31,.92,.39,0,.67,.5,0],-26.8)
    qin(h,22.925,theme,-24.7)
    n('chime',23.04,57,3,-34.5,pan=-.32)
    harp(h,25.44,[38,45,52,54,62,69],-27,.53)
    surge(h,26,3.94,(38,45,54,64,69),-24.8,3.5,True)
    o.low(h,26.004,38,-23)
    line(h,26.25,'hu',[(66,.65,-.6,-61),(69,.81,.3,-27),(71,.37,-1.2,1),(69,1.73,.8,16)],-22.9)
    # Bright rim of the throne. No pulse while the light crosses the screen.
    n('metal',29.95,'2_mp',3.26,-33.8,shift=-4.1,pan=-.4,send=.84)
    qin(h,30.179,[(0,38,1.6,0),(.886,50,-.37,14),(2.165,47,-.55,26)],-24.9)
    line(h,30.307,'xiao',[(66,1.29,0,-11),(64,.59,-.8,-10),(62,.88,-1.3,-8)],-27.6,.44)
    surge(h,33.84,3.17,(35,47,54,None,64),-28.1,-2.)
    n('cellos',33.54,50,3.51,-25.2,offset=.25,bloom=2.)
    line(h,34.15,'hu',[(69,1.57,.65,-106),(66,.98,-1.,37)],-24.8)
    qin(h,36.938,[(0,45,.4,0),(.59,50,.7,-15),(1.2,47,-.9,23),(2.73,43,-.4,0)])
    surge(h,37,3.8,(None,40,47,62,67),-30.1,-1.)
    line(h,38.192,'xiao',[(67,.60,.23,-18),(66,.73,-.3,3),(64,.62,-1.,11)],-26.55)
    for i,k in enumerate((45,50,57,59,64,62)):
        n('harp',41.036+i*.379,k,2.13,-27.17-math.sin(i),pan=.3-.1*i)
    qin(h,42.763,[(0,38,.4,0),(.652,45,.7,30)])
    surge(h,43.97,3.87,(31,43,50,59),-28.3,2.)
    line(h,44.053,'xiao',[(62,.8,0,-12),(66,.93,.17,-26),(67,.41,.49,3),(69,.57,1.1,-32),(67,.49,-.5,6),(66,.66,-.6,17)],-24.8)
    surge(h,47.96,2.16,(35,42,50,62,66),-26.7,2.)
    surge(h,50,2.13,(33,45,52,64,69),-26.9,2.)
    line(h,48.074,'hu',[(69,.61,.1,-34),(74,1.06,1.,-111),(71,.48,-.25,28),(69,1.59,-.6,-27)],-23.3)
    harp(h,51.489,[40,47,54,59,64,71],-26.5,.48)
    surge(h,52,3.9,(28,40,47,59,66),-25.5,2.5,True)
    o.low(h,52.05,40,-24.7)
    n('chime',52.08,52,4.6,-32.5,send=.69)
    line(h,52.293,'xiao',[(64,1.56,0,-18),(66,.68,.5,-24),(67,.54,-1,-9),(66,.78,-.2,18)],-24.86)
    qin(h,54.179,[(0,40,.8,0),(.81,47,.7,26),(1.26,50,-1.1,0)],-25)

def wheel(h):
    n=h.note
    # Phrasing follows successive camera cuts, with a 3+3+2 cross-rhythm underneath.
    surge(h,56,2.93,(35,42,50,None,64),-27.6,4.8)
    for j in range(6):
        at=56.003+j*.499
        n('spic' if j%2==0 else 'spic2',at,[47,54,47,50,54,59][j],.65,-26.-j%2,pan=.18)
        n('skin',at+.031,'HitMuted_v2_rr1_Sum',.59,-30+.87*j,shift=-2.7,pan=-.35)
        if j>=3:
            n('harp',at+.156,[47,50,54][j-3],1.24,-30.+.64*j,pan=.33)
    qin(h,56.17,[(0,35,.6,13),(.99,42,-.9,29),(1.969,47,-1,0)],-25.5)
    o.low(h,57.525,35,-26.5)
    # A thin single bow line, nearly dry, over the first split in the stream.
    n('metal',58.955,'2_mp',3.5,-31.3,shift=-2.35,pan=.2)
    line(h,59.016,'hu',[(69,.66,-.75,-109),(71,.21,-1.7,-19),(74,1.62,.27,-68),(71,.41,-.45,-18)],-22.7,.32)
    surge(h,59,2.98,(31,43,50,59),-25.9,2.8)
    o.low(h,59.01,43,-23.4,True)
    o.hands(h,59.049,.25,[.91,0,0,.68,0,.25,.89,.33,.7,0,.68,.32],-25.6)
    o.low(h,60.526,43,-25.2)
    n('chime',60.54,59,3.55,-32.5,pan=.39)
    for at,length,chord,root,lvl in [(62,1.75,(28,40,47,59,66),40,-25.2),(63.75,1.75,(33,45,52,61,69),45,-24.8),
                                    (65.50,2.25,(35,42,50,62,69),35,-24.2),(67.75,2.25,(31,43,50,59,66),43,-23.75),
                                    (70,1.5,(28,40,47,59,67),40,-23.4),(71.5,1.57,(33,40,52,62,71),45,-22.9)]:
        surge(h,at,length,chord,lvl,2.89,at>=65)
        o.low(h,at,root,lvl+.92,at in (65.50,70))
        o.low(h,at+length*.66,root,lvl-3.1)
        figure=[root,root+7,root+12,root+7,root+12,root+7]
        for i,key in enumerate(figure):
            d=length/6
            when=at+i*d+h.seed.uniform(-.014,.008)
            n(('spic','spic2')[i%2],when,key,.56,lvl-1.81-1.1*(i%3),pan=.29)
            if i in (1,3,5):
                n('harp',when+.013,key+12,1.112,lvl-4.6,pan=-.33,send=.53)
        o.hands(h,at+.015,length/8,[1,0,.27,.72,.33,.68,.89,.31],lvl-2.24)
    line(h,62.081,'bow',[(66,.56,-.5,-79),(69,.41,-.3,-16),(71,.83,.86,-35),
                         (69,.52,-.71,37),(71,.37,-.68,-13),(73,.78,.5,-35)],-22.3)
    harp(h,65.042,[35,42,47,54,59,62,69],-25,.46)
    phrase=[(74,1.32,.2,-70),(76,.49,-.2,-14),(78,.65,.71,-23),(76,.74,-.43,18),(74,1.26,0,-44)]
    line(h,65.539,'fire',phrase,-21.75,.53)
    fan(h,65.497,phrase,-23.8)
    n('perc',65.49,'gong_hit_p',4.13,-32.6,shift=-3.2,send=.47)
    n('perc',69.95,'susp_hit_softmall_roll2_cresc',2.94,-29.4,rise=.42,fall=.18,bloom=8.,send=.35)
    line(h,70.028,'hu',[(71,.69,.2,-55),(74,.49,-.3,-43),(76,1.83,.69,-91)],-21.4,.52)
    n('violins',70,79,1.52,-26.37,bloom=4.21,rise=.47)
    n('violin',71.41,76,1.67,-25.35,bloom=3.2,rise=.38)
    for j in range(11):
        u=j/10
        n('shell',72.013+.91*(1.4*u-.4*u**2),('ff_2','f_1')[j%2],.71,-33+8*u,
          shift=-3.71-.58*math.sin(j),pan=(-.26,.3)[j%2],send=.36)
    # 73.0–74.0 intentionally left free. A single water droplet is added after room decay.

def fuhai(h):
    n=h.note
    # The first note opens out over D major with the ninth left exposed.
    o.low(h,74.018,38,-19.25,True)
    n('perc',74,'gong_hit_p',5.24,-28.93,pan=-.34,shift=-4.23,send=.65)
    n('perc',74.054,'susp_hit_softmall_p',3.68,-30.2,shift=-3.5,send=.61)
    n('metal',74.01,'mf',4.58,-29.5,pan=.43,shift=-2.71,send=.61)
    n('chime',74,50,6.1,-27.62,send=.53)
    for at,span,voicing,dyn in [(74.02,2.95,(38,45,54,62,69),-22.7),(77,2.97,(31,43,50,59,66),-22.8),
                              (80,1.84,(35,42,50,62,69),-22.24),(81.82,1.36,(33,45,52,61,64),-22.83),
                              (83.11,2.1,(38,45,54,62,69),-23.57)]:
        surge(h,at,span,voicing,dyn,1.73 if at<82 else -3.72,True)
    # Reprise of A E D B A. The bow arrives a fraction after the horns.
    theme_long=[(69,1.51,.0,-52),(76,2.11,.7,-96),(74,.88,.4,23),(71,.59,-.2,27),(69,.973,-.6,23)]
    fan(h,74,theme_long,-21.05)
    line(h,74.035,'hu',theme_long,-20.98,.46)
    n('cellos',74.04,50,2.8,-23.67,rise=.34,bloom=2.4)
    n('violin',75.59,78,1.48,-26.,rise=.33,bloom=1.7)
    harp(h,74.036,[38,45,50,54,57,62,69,74],-25.4,.71)
    harp(h,77.25,[43,50,55,59,62,67,71],-26.3,.68)
    for t,k,l in [(75.52,38,-23.3),(76.648,38,-24.8),(77.01,43,-21.43),(78.51,43,-22.36),
                  (79.501,43,-24.8),(79.76,43,-23.64),(80.005,35,-20.12),(81.83,45,-22.5),(83.12,38,-21.36)]:
        o.low(h,t,k,l,t==80.005)
    for i in range(3):
        o.hands(h,74.03+i*3,.375,[1,.43,.59,.88,0,.43,.96,.51],-24.3-i*.4)
    ending=[(71,.73,.23,-19),(74,.47,.53,-51),(78,.75,.89,-37),(76,1.19,.67,11),(74,1.996,-.27,23)]
    line(h,80.012,'fire',ending,-20.8,.49)
    fan(h,79.998,ending,-21.33)
    n('chime',80.02,59,4.32,-29.7,pan=-.37,send=.61)
    n('violin',79.91,81,2.22,-27.,rise=.48,bloom=2.1)
    harp(h,82.637,[40,45,52,57,64,69,74],-26.,.52)
    n('cello',84.69,38,2.67,-29,offset=.33,rise=.42,fall=.91,bloom=-4.)
    # The horn stops at the crossing. One low note survives on the opposite bank.
    qin(h,84.993,[(0,45,-.2,0),(.94,52,-1.3,17),(1.50,50,-1.25,-6)],-26.2)
    line(h,85.693,'xiao',[(66,1.,-.35,-24),(64,.46,-.75,13),(62,.94,-1.9,18)],-29.3,.73)

def live(h):
    """Chamber answer, keeping the motif but thinning the orchestration for reading."""
    n=h.note
    t=90
    def mkline(at,inst,notes,lvl):
        line(h,t+at,inst,notes,lvl,.46 if inst!='xiao' else .5)
    def pluck(at,notes,lvl=-25.8):
        qin(h,t+at,notes,lvl)
    def cushion(at,length,notes,lvl=-28.5):
        surge(h,t+at,length,notes,lvl,1.9)
    # From the shore to the gate. Leave space for the first step.
    pluck(.46,theme,-25.4)
    cushion(.44,3.71,(None,45,52,None,62),-29.1)
    mkline(2.35,'xiao',[(62,.81,.2,-13),(64,.33,-.42,-18),(66,1.37,-.5,-31)],-26)
    harp(h,93.89,[38,45,50,54,57,62],-27,.44)
    cushion(4.24,2.78,(38,45,54,62),-27.4)
    cushion(6.91,2.62,(31,43,50,59),-28.)
    mkline(4.373,'hu',[(66,.61,-.6,-27),(69,1.72,.3,-61),(71,.49,-.13,-16),(69,1.62,-1.2,11)],-24.84)
    o.hands(h,94.246,.535,[.86,.38,0,.71,0,.39,.91,0,.73,0],-29.6)
    # Journey journal, map, walking, changes of light.
    for start,keys in [(9.87,[47,50,54,59,62]),(13.91,[43,50,55,59,62]),(17.51,[38,45,50,57,62]),
                       (21.75,[33,40,45,52,57]),(25.62,[35,42,47,54,59]),(29.83,[31,43,50,55,59,66])]:
        for i,key in enumerate(keys):
            n('harp',t+start+i*.431+h.seed.uniform(-.027,.022),key,2.52,-26.8-.39*(i%3),
              pan=.36-.06*i,send=.57)
    pluck(10.83,[(0,47,0,0),(.7,50,.4,17),(1.61,45,-.47,-9),(2.447,43,-.9,3)])
    cushion(11.1,2.52,(None,42,54,62),-30)
    cushion(13.83,3.49,(None,43,50,59),-28.45)
    mkline(13.912,'xiao',[(62,.51,.12,-29),(64,.47,-.12,-14),(67,.76,.4,-21),(66,.31,-.43,11),(64,1.23,-1.3,15)],-25.6)
    cushion(17.65,3.91,(38,45,54,None,69),-27.6)
    o.low(h,107.604,38,-25.67)
    mkline(17.84,'hu',[(69,.65,.4,-61),(76,1.19,1.,-79),(74,.38,-.48,17),(71,.38,-.74,23),(69,1.23,.1,15)],-24.13)
    cushion(21.65,3.73,(None,40,52,61),-29.)
    pluck(22.476,[(0,45,0,0),(.66,52,.13,13),(.983,49,-1.38,-7),(1.713,45,-.67,6)])
    cushion(25.48,3.95,(35,42,50,62),-27.74)
    mkline(25.96,'hu',[(66,.74,-.83,-35),(69,.51,-.4,-37),(71,1.54,.61,-23),(69,.83,-.38,-8)],-24.9)
    cushion(29.77,4.19,(31,43,50,59,66),-28.3)
    mkline(30.11,'xiao',[(67,.49,.3,-28),(66,.33,-.94,7),(64,.53,-.33,-7),(62,.81,-.31,14),(60,1.22,-1.1,11)],-26.6)
    # Route resumes in a light asymmetric tread. No prominent beat behind the settings.
    pluck(34.13,theme,-25.66)
    cushion(34.08,2.99,(33,40,52,64))
    cushion(37.08,3.05,(38,45,54,62))
    o.hands(h,124.158,.485,[.85,0,.41,.71,.31,0,.91,.52,0,.62,0,.35],-29.83)
    harp(h,126.695,[38,45,52,57,62],-27.35,.39)
    mkline(37.14,'hu',[(69,.53,.4,-63),(71,.33,-.1,-17),(69,1.87,-.58,-23)],-25.)
    for begin,inner,upper,base in [(40,45,64,38),(44,43,59,31),(48,42,62,35),
                                  (52,47,64,40),(56,45,61,33),(60,45,62,38)]:
        cushion(begin,3.74,(None,inner,upper-12,upper),-29.36)
        n('harp',t+begin+.051,base,3.41,-27,pan=.33,send=.59)
        n('harp',t+begin+.835,inner+12,1.772,-28.73,pan=.31,send=.56)
        n('harp',t+begin+2.55,upper,1.633,-28.36,pan=.16,send=.53)
    pluck(40.53,[(0,38,0,0),(1.368,45,.66,23),(2.136,50,-.71,-11)])
    mkline(43.931,'xiao',[(62,.62,0,-18),(64,.39,-.41,-7),(67,.72,.46,-21),(66,1.68,-.45,13)],-25.62)
    pluck(48.216,[(0,35,.36,0),(.675,42,-.16,7),(1.461,47,.52,23),(2.095,50,-.07,11),(2.83,47,-.31,-9)])
    mkline(52.218,'hu',[(66,.65,-.54,-39),(67,.32,-.47,-19),(71,1.32,.28,-48),(69,.976,-.66,17)],-25.73)
    pluck(56.11,[(0,40,0,0),(.58,45,.5,13),(1.392,52,-.61,7),(2.313,49,-.83,-39)])
    mkline(59.952,'xiao',[(62,.76,.1,-14),(66,1.03,.66,-41),(67,.47,-.3,-23),(66,.36,-.88,8),(64,.86,-.72,0)],-25.85)
    # Follow the wheel back out of the interface. Its pulse is now answered by low strings.
    for j,base in enumerate([35,31,28,33]):
        at=t+64+j*2
        cushion(64+j*2,2.,(base,base+12,base+19,base+31),-27.46)
        o.low(h,at,base+12 if base<35 else base,-26)
        o.hands(h,at+.04,.25,[.78,0,.32,.64,0,.32,.59,0],-29.7)
        for i,k in enumerate([base+12,base+19,base+24,base+19]):
            n(('spic','spic2')[i%2],at+i*.49,k,.48,-28.5-.67*i,pan=.26)
    mkline(64.36,'hu',[(69,.76,0,-47),(71,.39,.3,-18),(74,1.463,.63,-47),(71,.82,-.11,22)],-23.9)
    harp(h,157.58,[40,47,52,59,64,71],-26.43,.5)
    mkline(68.1,'hu',[(71,.59,-.26,21),(76,1.08,.57,-54),(74,.58,-.13,12),(73,1.31,-.3,14)],-24.18)
    cushion(72,3.26,(38,45,54,62,69),-26.78)
    cushion(75.36,3.61,(31,43,50,59,66),-27.3)
    n('chime',162.07,50,4.52,-31.2,pan=.4,send=.53)
    pluck(72.49,theme)
    mkline(75.22,'xiao',[(67,.74,0,-24),(69,.52,.42,-11),(67,.68,-.24,-9),(66,1.28,-.41,12)],-25.62)
    cushion(79,3.88,(None,40,47,59),-28.34)
    harp(h,169.29,[40,47,52,59,64],-26.9,.73)
    pluck(80.22,[(0,52,-.5,0),(.84,47,-.77,0),(1.38,40,.54,13)])
    # Returning to the film. A second, quieter statement ends with the real instrument alone.
    o.low(h,173,38,-23.56,True)
    surge(h,173,3.44,(38,45,54,62,69),-25.79,1.84,True)
    surge(h,176.51,2.68,(31,43,50,59,66),-26.14,-1.77,True)
    surge(h,179.26,3.07,(38,45,54,62,69),-27.3,-2.58)
    motif=[(69,1.06,.28,-52),(76,1.68,.54,-91),(74,.72,.14,17),(71,.57,-.75,29),(69,1.79,-.12,-24)]
    line(h,173.09,'hu',motif,-23.14,.53)
    fan(h,173.023,motif,-26.77)
    mkline(89.22,'xiao',[(66,1.23,-.16,-27),(64,.65,-.61,9),(62,.91,-.94,17)],-26.76)
    pluck(91.56,[(0,45,.4,0),(.85,52,-.66,15),(1.52,50,-1.2,0)],-26.82)
    # A continuous perspective on the lake. Slightly dissimilar overlapping returns.
    for src,off,cues in [('lake.flac',4,[(90,-51),(97,-45),(105,-49),(116,-42),(120,-38),(127,-46),
                       (134,-44),(140,-41),(151,-42),(154,-33),(162,-35),(167,-43),(175,-40),(182,-34),(186,-36)]),
                        ('summer.flac',7,[(90,-46),(99,-37),(106,-45),(118,-45),(123,-40),(132,-46),(154,-42),(180,-47)])]:
        a=o.read(src,'highpass=f=134:p=2,lowpass=f=5890:p=2')
        tm=np.arange(len(a))/S
        fade=np.sqrt(ramp(tm/3)*ramp((19-tm)/3))
        for j in range(7):
            start=90+16*j-off
            cut=max(0,(90-start)*S)
            env=db(np.interp(tm+start,*zip(*cues)))*fade*ramp((tm+start-90)/.36)
            h.route(max(90,start),(a if j%2 else a[:,::-1])[cut:]*env[cut:,None],.04,.09)

def perspective(mix):
    # The room and direct sound both leave the field. Drop at 73.217 s, tiny reflection 29 ms later.
    m=mix[72*S:75*S]
    t=np.arange(len(m))/S+72.
    u=1-ramp((t-72.865)/.135)+ramp((t-74)/.023)
    m*=u[:,None]
    t=np.arange(int(.235*S))/S
    wave=(np.sin(2*np.pi*1088*t*(1+.61*t))+.12*np.sin(2*np.pi*1690*t))*np.exp(-37*t)
    wave*=ramp(t/.0019)*ramp((t[-1]-t)/.084)
    for off,g,p in [(.217,-44,.1),(.246,-54,-.44),(.276,-58,.53)]:
        j=73*S+round(S*off)
        mix[j:j+len(t)]+=o.pan_gains(p)*(wave*db(g)/strongest(wave))[:,None]
    # Automation is linked between channels. The original images on the lake remain wide.
    steps=[(0,1.6),(4.5,.85),(12,.44),(13.5,-.25),(18.5,-.35),(21.4,.11),(23.56,-.6),(26,.45),
           (29.2,0),(30.4,.85),(36,.6),(42,.3),(45,.75),(51,-.26),(55,.25),(59.,-.32),(62.,-.02),
           (65.5,-.76),(69.9,-1.25),(72.48,-1.48),(73.99,.82),(77.5,1.12),(80.,1.17),(82.,.92),
           (84.22,.53),(86.63,.41),(89,0.),(90,.55),(99.,1.43),(111.,1.2),(128,1.66),(148,1.7),
           (154.,.94),(162.,1.18),(173.,.63),(177.,.36),(185,.62)]
    for j in range(0,len(mix),8*S):
        chunk=mix[j:j+8*S]
        t=(np.arange(len(chunk))+j)/S
        gain=db(np.interp(t,*zip(*steps)))*ramp(t/.19)*ramp((186-t)/2.27)
        gain*=ramp(np.maximum((90-t)/1.11,(t-90)/.23))
        chunk*=gain[:,None]
    bass=filt((mix[:,0]-mix[:,1])*.5,127)
    mix[:,0]-=.87*bass
    mix[:,1]+=.87*bass
    mix=filt(mix,29,'highpass')
    # The bow's harshest resonances yield slightly to the fingertip and solo breath.
    low=filt(mix,4700)
    return (.88*mix+.12*low).astype('f')

def measured(x,path,target):
    o.encode(path,x)
    first=o.measure(path)
    x*=db(target-first['i'])
    # Linked stereo peak limiter, 10 ms lookahead, 110 ms hold.
    pk=np.max(abs(x),axis=1)
    window=ndimage.maximum_filter1d(pk,round(S*.12),origin=round(S*.05))
    target_gain=np.minimum(1.,db(-2.12)/np.maximum(window,1.e-8))
    gain=ndimage.uniform_filter1d(target_gain,round(S*.017))
    x*=gain[:,None]
    print('First pass',first,'max reduction dB',round(float(-20*np.log10(gain.min())),2),flush=True)
    o.encode(path,x)
    stats=o.measure(path)
    if stats['tp']>-1.88:
        x*=db(-1.98-stats['tp'])
        o.encode(path,x)
        stats=o.measure(path)
    assert np.isfinite(x).all() and stats['tp']<=-1.8
    return stats

def audit(x):
    tmp=OUT/'master186.part.wav'
    assert len(x)==186*S
    stats={'master186':measured(x,tmp,-16.)}
    tmp.replace(OUT/'master186.wav')
    report={}
    for name,a,b in [('climax55-85',55,85),('film90',0,90),('tour96',90,186),('master186',0,186)]:
        path=OUT/(name+'.wav')
        if name not in stats:
            tmp=OUT/(name+'.part.wav')
            o.encode(tmp,x[a*S:b*S])
            tmp.replace(path)
            stats[name]=o.measure(path)
        grab=subprocess.run([*o.cmd,'-i',str(path),'-f','s24le','-'],stdout=subprocess.PIPE,check=True)
        assert len(grab.stdout)==(b-a)*S*6
        report[name]=dict(**stats[name],samples=(b-a)*S,pcm24_sha256=hashlib.sha256(grab.stdout).hexdigest())
        if name=='master186':
            for sub,start,end in [('climax55-85',55,85),('film90',0,90),('tour96',90,186)]:
                assert hashlib.sha256(grab.stdout[start*S*6:end*S*6]).hexdigest()==report[sub]['pcm24_sha256']
        print(name,report[name],flush=True)
        del grab
    for start,end in [(70,73),(73,74),(74,80),(80,85),(85,90),(90,99.5)]:
        report[f'{start}-{end}s RMS dBFS']=round(float(20*np.log10(o.rms(x[round(start*S):round(end*S)]))),2)
    assert report['73-74s RMS dBFS']<report['74-80s RMS dBFS']-20
    (OUT/'levels.json').write_text(json.dumps(report,indent=2)+'\n')
    for name in ('climax55-85','master186'):
        path=OUT/(name+'.m4a')
        subprocess.run([*o.cmd,'-y','-i',str(OUT/(name+'.wav')),'-c:a','aac','-b:a','320k',
                        '-movflags','+faststart',str(path)],check=True)
        print(path.name, o.measure(path),flush=True)
    print('OK. 48 kHz, 24-bit stereo. Every excerpt matches the master sample for sample.',flush=True)

def render():
    instruments()
    o.N=186*S
    hall=o.Hall()
    # Adapt the project's existing diegetic sound bed. It spans only the first 22 shots.
    o.N=90*S
    o.outside(hall)
    o.N=186*S
    for part in (main_score,wheel,fuhai,live):
        print('Scoring',part.__name__,flush=True)
        part(hall)
    print('Room and master',flush=True)
    x=hall.space()
    del hall
    gc.collect()
    x=perspective(x)
    audit(x)

if __name__=='__main__':
    if '--check-sources' in sys.argv:
        check()
        print('Source digests passed')
    else:
        render()
