# SPDX-License-Identifier: GPL-3.0-or-later
"""《圆明园》实机演示的两版无旁白续曲。

python source/showcase_audio.py 生成 48 秒 demo.wav 和 72 秒 full.wav。
python source/showcase_audio.py --check 只重演并逐采样复核现有音轨。
单音记录与声场算法来自 overture.py，出处见 research/序曲.md。
"""
import argparse
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import wave

sys.dont_write_bytecode = True
for threadvar in ('MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[threadvar] = '1'

import numpy as np
from scipy import ndimage
from scipy.io import wavfile
import overture as o
from overture import S, TAU, db, ramp, filt, rms, strongest

folder = o.root / '.work' / 'launch' / 'music'


def validate():
    # Keep a single cache shared with the opening ninety seconds.
    records = [(origin, pattern.format(name), uid)
               for origin, pattern, keys in o.BANK.values()
               for key, name, cents, uid in keys]
    if not o.cache.is_dir():
        o.cache.mkdir(parents=True, exist_ok=True)
    for item in records:
        o.prepare(item)
    print('Verified', len(records), 'individual source recordings', flush=True)


def play(h):
    n = h.note
    def bow(at, span, voicing, level, swell=0., attack=.43, release=.57):
        for inst, key, relative in zip(('bass', 'cello', 'viola', 'violin'), voicing,
                                       (-.55, 0., -1.9, -2.4)):
            if key is not None:
                n(inst, at+rand(-.072, .028), key, span+rand(.19,.32),
                  level+relative+rand(-.6, .46), rise=attack*rand(.9,1.07),
                  fall=release*rand(.83,1.24), offset=rand(.04,.18), bloom=swell)

    def fingers(at, keys, spacing, level, dur=2.9):
        for i, key in enumerate(keys):
            n('harp', at+spacing*i+rand(-.008, .012), key, dur,
              level-.74*i+rand(-.53, .46), pan=rand(.18, .32))

    def silk(at, key, level, press=0, vib=False, duration=2.25):
        contour = ((0,-press),(.055,-press*.83),(.151,-press*.23),(.224,4.1),(.38,.41)) if press else ()
        n('vib' if vib else 'tranh', at, key, duration, level,
          bend=contour, pan=rand(-.29,-.15), cutoff=rand(8100,10300))

    def phrase(at, *notes):
        for key, span, velocity, grace in notes:
            n('flute' if span>.72 else 'pipe', at, key, span+.092, velocity,
              rise=min(.18, span*.29), fall=min(.29, span*.37),
              bend=[(0, grace),(.053, grace*.67),(.12, 1.7),(.24,0)],
              bloom=-1.12 if span>.7 else 0.)
            at += span

    def pulse(at, series, velocity, period=.50):
        for i, key in enumerate(series):
            if not key:
                continue
            n('spic' if i%2 else 'spic2', at+period*i+rand(-.014,.013),key,.81,
              velocity+rand(-1.1,.65)+(1.05 if i%4==0 else 0.),pan=rand(.16,.39))

    def bassdrum(at, level):
        n('perc',at-.061,'bdrum_mp_1',3.5,level,pan=-.025,
          shift=rand(-5.9,-4.5),send=.47,cutoff=4040)

    # The times below belong to the music. The X picture edit is an independent
    # 14-shot montage. Its exact frame intervals live in showcase.py, not here.
    # 00:00  The last D of the film returns in harmonics, then steps through the gate.
    n('viola', .1, 57, 4.18, -35., rise=.94, fall=.82, bloom=3.)
    n('cello', .19, 50, 4.19, -31., rise=1.3, fall=.74, bloom=2.)
    silk(.48, 69,-28.5, 15,True)
    fingers(1.03, (50,57,62), .26,-30.5)
    silk(1.81, 66,-29.7)
    n('harp', 2.423, 74, 2.3,-28.7,pan=.08)
    silk(2.98,64,-30.2,24)
    silk(3.49,62,-28.5)
    bow(3.84,2.7,(38,45,54,66),-27.,1.)
    bow(6.33,3.29,(31,43,55,62),-27.9,-1.4)
    bassdrum(4.,-26.1)
    fingers(3.97, (38,45,50,57), .072,-26.)
    pulse(4.39,(50,54,None,57,54,43,None,50,55,59),-31.1)
    phrase(4.30,(69,.7,-26.9,-27),(74,.98,-26.1,-37),
           (76,.37,-27.2,-12),(74,.53,-27,17),(71,1.18,-26.5,-7),
           (69,.88,-27.2,13))
    fingers(6.51,(43,50,55,59),.22,-28.5)
    silk(8.52, 62,-28.4,41,True)
    silk(9.04, 59,-29.3)

    # 00:09.5  Drop the bass and horns. Small interlocking figures surround the map.
    bow(9.36,2.76,(None,47,54,None),-31.,.7,.72,.71)
    bow(11.91,2.68,(None,45,52,64),-30.,3.,.64,.49)
    for at,key,level,bend,vib in [(9.87,57,-27.8,0,True),(10.55,62,-26.6,34,False),
                                   (11.03,64,-28.3,0,False),(11.54,66,-27.1,73,False),
                                   (12.52,64,-28.2,0,True),(13.33,62,-27.4,15,True)]:
        silk(at,key,level,bend,vib)
    fingers(10.13,(47,54,59),.49,-31.)
    fingers(13.82,(45,52,57,62,64,69),.103,-29.2)
    n('violins',13.14,69,1.87,-32.,bloom=3.7,rise=.79)

    # 00:14.5  Two oar strokes, a breath, then wide strings lifting away from the lake.
    bow(14.32,2.41,(38,45,54,62),-27.6,-1.)
    bow(16.53,2.06,(33,45,52,64),-28.4,1.7)
    fingers(14.51,(38,45,50,57),.111,-27.3)
    phrase(14.84,(66,.64,-27.,-33),(69,1.16,-26.8,-25),(71,.49,-27.7,-14),
           (69,.31,-27.,18),(64,.94,-27.2,19))
    n('horn',17.41,57,2.98,-29.1,rise=1.13,fall=1.13,bloom=3.)
    n('perc',15.042,'susp_hit_softmall_roll2_cresc',5.7,-39.,shift=1.12,pan=-.36,cutoff=7500)
    fingers(17.96,(45,52,57,62,64,69),.077,-30.2)
    bow(18.31,1.99,(31,43,55,71),-25.4,1.15,.37,.46)
    bow(20.15,1.96,(33,45,52,69),-26.,-1.3,.44,.77)
    bassdrum(18.51,-22.1)
    n('cellos',18.26,50,2.33,-27.9,rise=.48,pan=.25)
    n('cellos',20.16,52,2.23,-27.1,pan=.23)
    fingers(18.51,(43,50,55,59,62),.059,-27.3)
    phrase(18.52,(71,.75,-26.,-36),(74,.81,-25.9,-24),
           (76,.81,-25.8,-13),(74,.33,-27.,16),(69,.74,-27.,14))

    # 00:22  Long shadows move across the ground. The colour darkens to B minor.
    bow(21.84,2.22,(35,47,54,62),-27.6,-1.)
    bow(23.89,2.15,(31,43,55,59),-29.4,-2.8)
    n('violin',21.84,66,2.87,-31.7,rise=.62,bloom=-3.)
    silk(22.25,69,-27.6,23,True)
    silk(23.08,66,-27.9)
    silk(23.61,64,-29.)
    silk(24.15,62,-27.,48,True)
    fingers(24.02,(43,50,55,59),.19,-29.)
    # 00:26  The cello pulse starts in the spray and passes to the waterwheel.
    bow(25.89,2.22,(28,40,55,64),-28.2,1.2)
    bow(27.96,2.34,(35,47,54,62),-28.9,-1.)
    fingers(26.042,(40,47,52,55),.087,-28.4)
    n('perc',25.94,'susp_hit_softmall_p',3.2,-39.8,pan=.4,shift=-.74,cutoff=9200)
    phrase(26.49,(64,.51,-27.5,-13),(66,.46,-27.2,-11),
           (69,.88,-27.,-24),(71,1.18,-26.6,-13))
    period = TAU/(48*.24)
    pulse(26.34,(40,47,None,52,54,59,54,None,47,54,None,59,57,None),-30.6,period)
    bow(30.06,2.1,(None,47,54,None),-30.8)
    bow(32.02,2.24,(33,45,52,64),-28.,3.)
    silk(31.18,59,-28.4,0,True)
    silk(32.26,62,-28.)
    silk(32.82,64,-27.2,32,True)
    fingers(33.39,(45,52,57,62,64,69),.081,-29.1)

    # 00:34  Scale closes in, the bow drops away and the full figure passes hand to hand.
    bow(33.86,2.46,(38,45,54,66),-28.1,-1.2)
    bow(36.14,2.51,(None,47,54,62),-29.1,-2.)
    fingers(34.03,(38,45,50),.131,-27.4)
    silk(34.42,57,-26.5)
    silk(35.13,62,-26.3,32,True)
    silk(35.81,64,-27.6)
    silk(36.33,66,-26.5,68)
    silk(37.26,64,-28.,0,True)
    n('harp',37.86,62,2.21,-28.4)
    n('viola',38.21,55,3.31,-33.7,rise=.74,fall=.83)
    n('cello',38.29,43,3.21,-32.,rise=.84,fall=.61)
    fingers(39.06,(43,50,55,59),.256,-30.)
    silk(40.26,59,-29.6,6)
    # 00:41  Rack focus. Make room for the shutter, then close on an open fifth.
    bow(40.89,2.92,(33,45,52,64),-27.9,.95,.72,.91)
    phrase(41.23,(64,.44,-28.,-24),(69,.88,-26.8,-21),
           (66,.55,-27.1,9),(64,.54,-28.2,18))
    fingers(42.12,(45,52,57,62),.175,-29.5)
    n('violin',42.35,69,2.28,-31.9,bloom=-3.,fall=.88)
    bow(44.76,2.61,(38,45,54,62),-27.1,-5.,.37,1.12)
    bassdrum(45.03,-28.)
    fingers(44.99,(38,45,50,54,57),.059,-27.3)
    silk(45.31,62,-26.3,23,True)
    n('harp',45.86,74,1.72,-31.8,pan=.04)


def live(h, extend=None):
    sec = np.arange(N)/S
    def bed(path, cut, points, offset):
        if extend:
            points=extend(path,points)
        rec = o.read(path+'.flac',cut).astype('f')
        taper = np.sin(.5*np.pi*np.arange(2*S)/(2*S))
        rec[:2*S] *= taper[:,None]
        rec[-2*S:] *= taper[::-1,None]
        layer = np.zeros((N,2),'f')
        for i, at in enumerate(range(-round(offset*S),N,17*S)):
            lo,hi = max(0,at),min(N,at+len(rec))
            side = rec if i%2 else rec[:,::-1]
            layer[lo:hi] += side[lo-at:hi-at]
        layer *= db(np.interp(sec,*zip(*points)))[:, None]
        h.route(0.,layer, -.11 if path=='summer' else .12,.055)
    bed('lake','highpass=f=117:p=2,lowpass=f=5900:p=2',
        [(0,-80),(2.4,-53),(3.5,-63),(13.91,-66),(14.85,-32),(16.48,-30.5),
         (18.45,-31.2),(19.78,-45),(21.53,-49),(23.5,-41),(25.5,-43.2),
         (26.4,-34.7),(28.88,-32.1),(30.23,-48),(33.97,-47),(34.81,-38),
         (37.89,-40.3),(38.91,-55),(41.53,-40.7),(44.5,-41),(45.4,-49),
         (47.88,-85)], 4.137)
    bed('summer','highpass=f=340:p=2,lowpass=f=5200:p=2,lowpass=f=6200:p=2',
        [(0,-77),(2.24,-59),(3.69,-39),(9.05,-41.7),(9.69,-56),
         (14.21,-54),(14.87,-41.5),(18.5,-42.1),(20.91,-51.9),(22.43,-42),
         (23.56,-39.8),(25.44,-51.7),(26.31,-45.4),(29.67,-44),
         (30.52,-59.5),(33.85,-58.),(34.74,-44.),(38.1,-44.8),
         (38.83,-58.),(41.58,-41.6),(44.5,-44.),(45.31,-57),(47.94,-88)],11.6)

    def rustle(at, span, gain, band, pan, peak, send=.21, crackle=0.):
        u = np.arange(round(span*S))/S
        x = filt(rng.normal(size=(len(u),2)), band, 'bandpass')
        w = ramp(u/peak)*ramp((u[-1]-u)/(span-peak))
        if crackle:
            grid = np.arange(0.,span+.009,.009)
            w *= np.interp(u,grid,rand(1.-crackle,1.+crackle,len(grid)))
        h.route(at,x*(w*db(gain)/rms(x))[:,None],pan,send,.62)

    def wood(at, gain, pan, pitch, snap=1., send=.23):
        t = np.arange(round(.32*S))/S
        y = rng.normal(0.,.36,len(t))*np.exp(-510*t*snap)
        for f, amount, decay in [(171,.54,50),(329,.61,61),(678,.48,91),
                                  (1130,.36,98),(2177,.35,170),(3900,.17,229)]:
            y += amount*np.sin(TAU*f*pitch*t)*np.exp(-decay*t*snap)
        y = filt(y,7200)*ramp(t/.0009)
        # Bound transient crest to keep the actions lighter than the score.
        h.route(at,y*db(gain)/max(strongest(y),abs(y).max()*.128),pan,send)

    def page(at, direction):
        rustle(at-.05,.47,-37.7,(630,4850), direction*.31,.18,.22,.67)
        rustle(at+.066,.51,-40.3,(170,1150), -direction*.18,.19,.14,.60)
        rustle(at+.211,.26,-42.2,(1600,8200), -direction*.48,.07,.12,.74)
        for j in (.026,.117,.278,.356):
            wood(at+j,-46.8+rand(-2.,2.),direction*(.51-j*2),rand(1.37,2.12),1.8,.08)

    # Transition breath only where the camera moves fast or the interface changes depth.
    for at, span, level, pan, peak in [
            (.03,2.12,-43.4,-.19,.86),(2.19,1.74,-35.7,.20,.51),
            (5.68,1.13,-43.1,.31,.48),(9.03,1.23,-40.5,-.24,.49),
            (13.62,1.74,-38.1,.13,.69),(17.98,3.11,-34.8,-.08,1.03),
            (20.36,2.46,-38.8,.26,1.),(23.19,2.27,-38.7,-.28,.98),
            (33.28,1.81,-40.,.13,.79),(40.36,1.31,-40.,-.31,.62),
            (44.39,1.74,-37.9,.12,.6)]:
        rustle(at,span,level,(78,697),pan,peak)
        rustle(at+.085,span*.79,level-8.,(740,3900),-pan,.73*peak)

    # Button at 2.4 s. Two small pieces of wood and the tail of a damped handbell.
    wood(2.398,-33.6,.095,1.71,1.23)
    wood(2.426,-38.9,.02,1.18,1.51)
    h.note('bells',2.412,'HB_2',.48,-39.6,pan=.08,shift=-8.1,cutoff=7750)
    for at, key, pan in [(11.71,74,-.09),(13.84,76,.24),(22.14,69,-.23),(25.98,74,.28),
                         (34.01,69,-.19),(41.74,74,.17)]:
        wood(at,-39.7,pan,1.61,1.63)
        h.note('harp',at+.018,key,1.41,-34.3,pan=pan,send=.44)
    # Alternating sole contact under the third-person view.
    for j,at in enumerate((4.34,4.93,5.50,6.09,6.67,7.23,7.79,8.34,8.91)):
        pos = .135*(-1)**j
        amt = rand(-.8,.75)-.57*abs(j-3)
        wood(at,-35.7+amt,pos,rand(.64,.78),.73,.35)
        rustle(at-.009,.145,-36.8+amt,(78,336),pos,.027,.28,.38)
        rustle(at+.019,.216,-40.2+amt,(710,3650),pos,.032,.17,.71)
        rustle(at+.083,.147,-44.2+amt,(470,2130),pos,.021,.13,.79)

    page(9.47,1)
    page(38.48,-1)
    rustle(39.12,.89,-46.1,(830,5020),-.17,.36,.17,.75)
    for at,side in [(14.78,-.43),(16.75,.42)]:
        rustle(at,1.05,-35.8,(216,1440),side,.21,.17,.45)
        rustle(at+.083,1.16,-38.8,(910,5360),side,.29,.21,.56)
        wood(at+.036,-40.4,side,.72,.49)
    rustle(25.87,4.33,-33.8,(468,2530),.24,2.12,.16,.19)
    rustle(25.78,4.35,-36.7,(1770,6770),-.29,1.76,.13,.33)
    for at,span,count,lev in [(14.88,1.06,38,-43.),(16.88,1.09,49,-44.),(26.,4.,233,-42.)]:
        t = np.arange(round(.08*S))/S
        for j in range(count):
            hz=2**rand(8.95,11.83)
            u=np.sin(TAU*hz*t*(1.+rand(.68,4.36)*t))*np.exp(-(53+hz*.043)*t)
            u += rng.normal(0.,.17,len(t))*np.exp(-113*t)
            u *= ramp(t/.0014)*ramp((t[-1]-t)/.015)
            h.route(at+rand(.04,span),u*db(lev+rand(-4.,7.)),rand(-.53,.54),.16)

    # One impact for each tooth, taking over from the short bowed notes.
    period = TAU/(48*.24)
    for j in range(8):
        at = 30.048+j*period
        level = -31.8+rand(-.6,.83)-.64*abs(3-j)
        wood(at,level,-.22,rand(.73,.84),.52,.41)
        wood(at+.029,level-6.6,.36,rand(1.23,1.42),.68,.36)
        wood(at+.083,level-12.4,.12,rand(.74,.94),.51,.39)
        h.note('perc',at-.027,'EthnicLargeMallet_hit_mf_1',.56,level-5.1,
               pan=.27,shift=rand(-6.4,-4.7),cutoff=4200,send=.39)
        rustle(at+.037,.41,level-11.4,(259,1694),-.13,.09,.32,.48)

    # Focus friction followed by a small spring shutter at 44.4 s.
    rustle(42.52,.53,-44.1,(478,2980),.07,.17,.15,.57)
    wood(43.31,-40.,-.038,2.09,1.38,.13)
    wood(44.398,-32.4,.02,1.92,1.50,.18)
    wood(44.427,-35.4,-.06,1.35,1.84,.21)
    wood(44.48,-34.9,.044,1.71,1.47,.24)
    rustle(44.398,.096,-34.4,(1400,7850),.03,.013,.15,.77)
    rustle(44.47,.138,-39.4,(371,4720),-.13,.023,.21,.62)


def music_time(t):
    # The strings occasionally lead a picture cut by about 0.16 s.
    return t+(24 if t>=44.66 else 14 if t>=25.76 else 8 if t>=9.23 else 0)


class Shift:
    """Translate the attack of each base-score note; let its natural decay stand."""
    def __init__(self, orchestra):
        self.h = orchestra

    def note(self, inst, t, *args, **kwargs):
        self.h.note(inst, music_time(t), *args, **kwargs)

    def route(self, t, *args, **kwargs):
        self.h.route(music_time(t), *args, **kwargs)


def extend(name, curve):
    # Keep the ambiences continuous under the three new cue groups.
    extra = {
        'lake': [(9.8,-56.),(12.7,-45.),(16.6,-48.),(17.63,-54.),
                 (34.36,-50.5),(36.53,-55.),(39.88,-46.),
                 (59.41,-48.1),(62.58,-54.),(65.29,-52.),(66.4,-37.8),
                 (68.22,-34.5),(69.13,-45.)],
        'summer': [(9.78,-50.4),(12.82,-45.),(15.81,-40.6),(17.34,-49.3),
                   (34.21,-54.),(39.24,-53.),(40.21,-46.),
                   (59.35,-49.),(62.59,-54.1),(65.69,-47.1),(67.91,-42.),
                   (69.0,-51.7)],
        'master': [(9.39,-.47),(11.1,-.66),(14.26,-.09),(16.88,-.22),(17.71,-.89),
                   (34.31,-.31),(36.42,-.63),(38.86,.04),(39.89,.08),
                   (59.12,-.16),(61.66,-.47),(64.33,-.24),(66.39,.27),
                   (68.4,-.14),(68.89,-.41)]
    }
    return sorted([(music_time(at),level) for at,level in curve]+extra[name])


def insert(h):
    rand=np.random.default_rng(1729)
    n=h.note

    def ensemble(t,duration,voices,weight,rise=.48,fall=.53,bloom=0.):
        for inst,key,adj in zip(('bass','cello','viola','violin'),voices,(-.35,0.,-1.64,-2.1)):
            if key is None:
                continue
            n(inst,t+rand.uniform(-.073,.032),key,duration+rand.uniform(.18,.37),
              weight+adj+rand.uniform(-.46,.47),rise=rise*rand.uniform(.8,1.12),
              fall=fall*rand.uniform(.92,1.16),offset=rand.uniform(.02,.2),bloom=bloom)

    def turn(at,keys,every,vel):
        for i,key in enumerate(keys):
            n('harp',at+i*every+rand.uniform(-.01,.01),key,2.91,
              vel-i*.66+rand.uniform(-.72,.64),pan=rand.uniform(.21,.33))

    def pinch(t,key,vel,bend=0.,vibrato=False):
        pitch=[(0.,-bend),(.058,-.88*bend),(.14,-.32*bend),(.20,4),(.349,.01)] if bend else ()
        n('vib' if vibrato else 'tranh',t,key,2.55,vel,
          bend=pitch,pan=rand.uniform(-.29,-.17),cutoff=rand.uniform(7880,10120))

    def wind(at,phrase):
        for key,length,level,slur in phrase:
            n('flute' if length>.8 else 'pipe',at,key,length+.091,level,
              bend=[(0,slur),(.05,.72*slur),(.139,3.),(.26,0.)],rise=min(.20,length*.31),
              fall=min(.33,length*.41),bloom=-1.1 if length>.86 else 0.)
            at+=length

    # 行游录。弓弦模拟脚步的落点，木管应答，重回舆图前收笔。
    ensemble(9.34,2.18,(None,43,55,62),-29.7,bloom=-1.2)
    ensemble(11.36,2.19,(38,45,54,66),-28.3,bloom=1.3)
    ensemble(13.36,2.32,(31,43,55,62),-27.76)
    ensemble(15.53,2.09,(33,45,52,64),-28.,bloom=-1.52)
    turn(9.59,(43,50,55),.13,-29.8)
    for t,key,dbv,bend,vib in [(9.91,59,-27.7,29,True),(10.52,62,-27.3,0,False),
                              (11.04,64,-28.1,11,False),(11.53,66,-26.5,56,False),
                              (12.33,64,-27.9,0,True),(12.99,62,-27.3,0,True)]:
        pinch(t,key,dbv,bend,vib)
    for j,key in enumerate((50,54,57,None,43,None,50,55,None,52,57,52)):
        if key is not None:
            n('spic' if j%2 else 'spic2',11.33+j*.5+rand.uniform(-.012,.014),
              key,.79,-32.+rand.uniform(-1.,1.4),pan=rand.uniform(.17,.35))
    turn(13.46,(43,50,55,59),.131,-27.2)
    wind(13.71,[(69,.51,-27.1,-22),(71,.43,-27.,-14),(74,.96,-26.55,-37),
                 (71,.48,-27.,12),(69,1.11,-27.3,17)])
    n('harp',15.63,45,2.99,-28.2)
    pinch(16.89,57,-28.9)

    # 行迹。给印面留出真正的停顿，以木的低响接手上一个段落的弱拍。
    ensemble(33.82,2.39,(None,47,54,None),-30.5,rise=.61)
    ensemble(36.05,1.99,(None,50,54,62),-29.6,rise=.55)
    ensemble(37.88,2.21,(33,45,52,64),-28.8,bloom=1.45)
    turn(34.17,(47,54,59),.223,-29.1)
    pinch(34.79,62,-27.9,31,True)
    pinch(35.37,59,-28.3)
    n('perc',36.17,'bdrum_mp_1',2.06,-30.9,shift=-5.37,pan=.03,send=.34,cutoff=1590)
    n('harp',36.28,50,2.4,-28.4)
    pinch(36.84,57,-27.5,20,True)
    pinch(37.56,62,-27.1,0,False)
    pinch(38.04,64,-27.4,46,True)
    n('violins',38.14,69,2.19,-32.,rise=.78,bloom=4.)
    turn(39.26,(45,52,57,62,64),.112,-29.4)

    # 影像志。昼夜共用这组音型，先由筝独奏，选中照片时转为弦乐合奏。
    ensemble(58.83,2.62,(38,45,54,66),-28.,rise=.42,bloom=-2.2)
    ensemble(61.35,2.58,(35,47,54,62),-29.1)
    ensemble(63.82,2.32,(31,43,55,62),-28.1,bloom=1.1)
    ensemble(66.02,1.81,(33,45,52,64),-26.5,rise=.32,bloom=1.25)
    ensemble(67.68,1.47,(33,45,52,69),-27.2,rise=.29,fall=.44,bloom=-1.)
    turn(59.11,(38,45,50,57),.118,-28.7)
    pinch(59.64,57,-28.)
    pinch(60.23,62,-27.3,44,True)
    pinch(60.94,64,-27.8)
    pinch(61.39,66,-26.7,64)
    pinch(62.28,64,-27.9,0,True)
    pinch(63.03,62,-27.)
    n('harp',61.59,47,3.32,-29.)
    turn(64.03,(43,50,55,59,62),.14,-28.3)
    n('horn',64.36,50,2.03,-30.6,rise=.73,bloom=3.)
    n('horn',65.97,57,3.18,-28.6,rise=.57,bloom=-1.6)
    n('cellos',65.86,52,2.07,-29.1,rise=.49)
    n('cellos',67.53,57,1.62,-28.7,rise=.31)
    wind(64.16,[(69,.57,-26.7,-26),(71,.48,-27.3,-15),
                 (74,.91,-26.7,-32),(76,.61,-26.4,-21),(74,.41,-27.2,14),
                 (71,.47,-27.2,9),(69,.99,-26.9,21)])
    turn(66.27,(45,52,57,62),.076,-27.9)
    turn(68.54,(45,52,57,62,64),.078,-29.6)
    n('perc',66.01,'bdrum_mp_1',2.81,-26.7,shift=-5.7,pan=.02,send=.42,cutoff=3610)
    n('perc',66.04,'susp_hit_softmall_p',2.88,-38.2,pan=-.37,shift=-1.45,cutoff=9300)


def effects(h):
    seed=np.random.default_rng(38610)
    def breeze(t,span,band,peak,gain,pan,grain):
        u=np.arange(round(span*S))/S
        x=filt(seed.normal(size=(len(u),2)),band,'bandpass')
        grid=np.arange(0,span+.008,.008)
        env=ramp(u/peak)*ramp((u[-1]-u)/(span-peak))
        env*=np.interp(u,grid,seed.uniform(1.-grain,1.+grain,len(grid)))
        h.route(t,x*(env*db(gain)/rms(x))[:,None],pan,.22,.65)

    def knock(t,pitch,weight,pan):
        u=np.arange(round(.34*S))/S
        wave=.19*seed.normal(size=len(u))*np.exp(-u*386)
        for f,w,k in [(139,.64,42),(365,.47,52),(616,.43,88),(1177,.32,124),(2422,.32,192)]:
            wave += w*np.sin(TAU*f*pitch*u)*np.exp(-k*u)
        wave=filt(wave,6960)*ramp(u/.00087)
        h.route(t,wave*db(weight)/max(o.strongest(wave),abs(wave).max()*.125),pan,.22)

    for at,side in ((9.47,-.41),(34.02,.31),(59.08,-.26),(62.11,.2)):
        breeze(at-.059,.431,(724,5330),.176,-38.9,side,.61)
        breeze(at+.047,.513,(242,1630),.193,-40.7,-side,.64)
        knock(at+.139,1.62,-41.3,-side)
    for at,side in [(11.84,-.17),(12.88,.23),(35.12,-.12),(38.76,.19),
                    (60.42,-.22),(62.21,.18),(64.47,-.11),(65.91,.09)]:
        knock(at,1.64,-36.3,side)
        knock(at+.029,1.22,-40.7,side*.7)
        h.note('harp',at+.024,74,1.38,-34.4,pan=side,send=.46)
    for j,at in enumerate((13.56,14.14,14.71,15.25,15.84,16.37,16.96)):
        pan=.12*(-1)**j
        knock(at,.73,-36.9,pan)
        breeze(at-.013,.163,(69,328),.037,-37.1,pan,.33)
        breeze(at+.019,.213,(612,3430),.04,-41.7,pan,.74)
    # A stamp lands, pauses, then lifts from the paper.
    breeze(35.91,.43,(180,1860),.26,-39.9,-.16,.47)
    knock(36.218,.69,-31.4,-.06)
    knock(36.246,1.63,-37.5,.17)
    breeze(36.216,.13,(840,6340),.013,-36.2,.22,.71)
    breeze(36.51,.25,(622,4770),.071,-41.7,.13,.69)
    for at,span,peak,pan,gain in [(12.44,1.44,.68,.21,-40.1),(16.96,1.37,.53,-.2,-39.4),
                                  (33.54,1.34,.49,.21,-40.5),(39.42,1.39,.57,-.22,-39.6),
                                  (61.45,1.54,.71,.21,-38.9),(65.12,2.32,.91,-.12,-34.9),
                                  (68.45,1.76,.59,.19,-37.6)]:
        breeze(at,span,(68,676),peak,gain,pan,.09)
        breeze(at+.084,.84*span,(598,4070),.79*peak,gain-7.,-pan,.15)


def verify_level(data):
    command = [o.cmd[0],'-nostdin','-hide_banner','-threads','1']
    if isinstance(data, np.ndarray):
        source = ['-f','f32le','-ar','48000','-ac','2','-i','-']
        payload=data.astype('<f4',copy=False).tobytes()
    elif isinstance(data,bytes):
        source=['-f','aac','-i','-']
        payload=data
    else:
        source=['-i',str(data)]
        payload=None
    p=subprocess.run(command+source+['-filter_threads','1','-af',
                     'loudnorm=I=-16:TP=-2:LRA=11:print_format=json','-f','null','-'],
                     input=payload,stderr=subprocess.PIPE,check=True)
    report=p.stderr.decode()
    fields=json.loads(report[report.index('{'):report.rindex('}')+1])
    return {k:float(fields['input_'+k]) for k in ('i','tp','lra')}


def master(h, target, extend, check):
    x = filt(h.space(),30,'highpass')
    low = filt((x[:,0]-x[:,1])*.5,134)
    x[:,0] -= low*.79
    x[:,1] += low*.79
    t = np.arange(N)/S
    curve = [(0,.9),(2.7,.6),(4.61,-.28),(9.16,-.29),(11.,-.81),
             (13.96,.05),(16.,-.28),(18.5,.32),(20.8,.18),(22.3,-.47),
             (25.7,-.63),(27.4,-.12),(30.75,.42),(33.34,.24),(37.8,-.26),
             (39.45,-.62),(41.18,.17),(43.38,.14),(44.35,-.46),(45.16,.18),(47.9,-.42)]
    if extend:
        curve=extend('master',curve)
    x *= (ramp(t/.23)*ramp((N/S-.16-t)/1.49)*db(np.interp(t,*zip(*curve))))[:,None]
    a=verify_level(x)
    x *= db(-16.45-a['i'])
    base = np.abs(x).max(1)
    peak = ndimage.maximum_filter1d(base,round(.13*S),origin=round(.053*S))
    gain = np.minimum(1.,db(-2.22)/np.maximum(peak,1e-6))
    x *= ndimage.uniform_filter1d(gain,round(.018*S))[:,None]
    print('Before master',a,'Maximum trim',round(float(-20*np.log10(gain.min())),2),'dB',flush=True)
    assert np.isfinite(x).all()
    if check:
        # The FFmpeg raw PCM muxer writes to RAM. Existing files stay untouched.
        pcm24=subprocess.check_output([*o.cmd,'-f','f32le','-ar',str(S),
                          '-ac','2','-i','-','-c:a','pcm_s24le','-f','s24le','-'],
                          input=x.astype('<f4',copy=False).tobytes())
        with wave.open(str(target),'rb') as wav:
            if (wav.getframerate(),wav.getnchannels(),wav.getsampwidth(),wav.getnframes())!=(S,2,3,N):
                raise ValueError(f'Unexpected PCM format in {target}')
            if pcm24!=wav.readframes(N):
                raise ValueError(f'Rendered PCM differs from {target}')
        print('Matched all',N,'stereo PCM sample frames',flush=True)
    else:
        o.encode(target,x)
    stats=verify_level(target)
    sr,pcm=wavfile.read(target)
    assert sr==48000 and pcm.shape==(N,2) and pcm.dtype==np.int32 and not pcm[-5000:].any()
    print('PCM',stats,'Samples',len(pcm),'Stereo corr',round(float(np.corrcoef(x.T)[0,1]),3),flush=True)
    proxy=subprocess.check_output([*o.cmd,'-threads','1','-i',str(target),'-c:a','aac','-b:a','320k','-f','adts','-'])
    compressed=verify_level(proxy)
    print('AAC 320k',compressed,flush=True)
    times=[0,2.4,4,9.5,14.5,18.5,22,26,30,34,38.5,41,44.4,45,48]
    if extend:
        times=[0,2.4,4,9.5,17.5,22.5,26.5,30,34,40,44,48,52.5,55,58.4,59,69,72]
    for a,b in zip(times,times[1:]):
        y=x[round(a*S):round(b*S)]
        print(f'{a:5.1f}–{b:4.1f} s   RMS {20*np.log10(rms(y)):5.1f}   peak {20*np.log10(np.abs(y).max()):5.1f}   mono {20*np.log10(rms(y.mean(1))/rms(y)):5.1f}')
    assert abs(stats['i']+16.45)<.8 and stats['tp']<=-1.82 and compressed['tp']<=-1.53
    print('WAV SHA256',hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)

def render(long_version, check):
    global N, rng, rand
    # The opening score's sampler and the two editions share a 48 kHz clock.
    # Reset both the frame count and the humanisation seed for each playback.
    N = o.N = (72 if long_version else 48)*S
    rng = np.random.default_rng(186121)
    rand = rng.uniform
    target = folder/('full.wav' if long_version else 'demo.wav')
    print(target.name,flush=True)
    hall=o.Hall()
    base=Shift(hall) if long_version else hall
    timing=extend if long_version else None
    play(base)
    live(base,timing)
    if long_version:
        insert(hall)
        effects(hall)
    master(hall,target,timing,check)


def main():
    parser=argparse.ArgumentParser(description='实机演示续曲')
    parser.add_argument('--edition',choices=['4K','X','both'],default='both',
                        help='4K 为 72 秒，X 为 48 秒。默认生成两版。')
    parser.add_argument('--check',action='store_true',
                        help='重演乐谱并比对已有 WAV 的 PCM 采样，不改音视频。')
    args=parser.parse_args()
    if not args.check:
        folder.mkdir(exist_ok=True,parents=True)
    validate()
    for long_version in ([False,True] if args.edition=='both' else [args.edition=='4K']):
        render(long_version,args.check)


if __name__=='__main__':
    main()
