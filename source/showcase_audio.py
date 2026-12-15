# SPDX-License-Identifier: GPL-3.0-or-later
"""《圆明园》实机演示的两版无旁白续曲。

python source/showcase_audio.py 生成 48 秒 demo.wav 和 96 秒 full.wav。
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
    """从暂停键到湖岸。前六秒共用引子，两版从地图开始各走自己的时钟。"""
    r=o.River(h)
    n=h.note
    arc,z,sing=r.arc,r.z,r.sing
    # 接续上一曲的 D。前三秒没有鼓与低音，手指按下按钮才放开弦。
    n('harp',.23,74,2.42,-29.1,pan=.35,send=.76)
    z(.527,50,-26.7,2.99)
    z(1.12,57,-26.,1.53,26)
    z(1.684,64,-25.,1.42,103)
    z(1.998,62,-26.1,.82)
    z(2.593,59,-25.,1.56)
    z(2.953,57,-25.3,1.69)
    r.run(3.527,[45,52,57,62,64],.37,-28.7,right=True)
    o.low(h,4.,38,-24.6)
    n('chime',3.975,50,4.57,-31.9,pan=-.31,send=.63,fall=1.5)
    arc(3.815,2.63,(38,45,54,66),-26.4,1.15,.4,.63)
    n('brass',3.723,50,2.89,-27.,rise=.49,offset=.22,bloom=-2.1)
    sing(4.115,[(69,.42,-24.6,-39),(76,.83,-23.3,-69),(74,.31,-24.1,11),
                (71,.17,-25.,19),(69,.68,-24.1,16)])
    if N==96*S:
        arc(6.28,2.88,(31,43,50,None,71),-27.1,-1.3)
        sing(6.417,[(62,.33,-25.7,-19),(66,.55,-25.,-61),(69,.42,-25.3,-36),
                    (71,.92,-24.2,-31),(69,.81,-25.3,16)],bow=True)
        r.answer('spic',[(4.931,50,.66,-29.),(6.095,54,.74,-29.6),
                          (6.631,43,.71,-28.7),(7.815,50,.8,-29.1),
                          (8.89,55,.74,-30.6)],pan=.29)
        # 第一张地图打开时停掉弓。行走时细碎的动作声与低音错半拍。
        z(9.774,59,-25.4,2.71)
        z(10.227,66,-24.7,2.32,111)
        z(10.909,64,-25.8,1.61)
        z(11.307,62,-24.6,1.74,73)
        z(12.343,57,-26.9,1.64)
        r.run(12.731,[45,52,57,62],.638,-28.,right=True)
        arc(12.943,4.25,(None,45,52,64),-29.,2.6,.67,.72)
        o.hands(h,13.553,.577,[.93,.38,0,.78,.54,.43,.82],-30.6)
        sing(13.381,[(64,.42,-25.6,-22),(69,.972,-24.,-67),(71,.21,-25.,-21),
                     (69,.29,-25.2,14),(66,.69,-24.1,33),(64,1.31,-25.2,27)])
        # 换页后，低音脱开，笛子的最后三个音在琴上倒过来。
        z(17.815,64,-25.9,1.2)
        z(18.392,66,-24.9,1.4,86)
        z(18.889,69,-25.1,1.62)
        n('harp',19.038,47,3.71,-28.,pan=.31)
        arc(19.277,2.93,(None,47,54,62),-29.4,3.1,.6,.49)
        sing(19.686,[(59,.58,-24.9,-35),(62,.67,-24.1,-37),(66,.47,-24.9,-47),
                     (64,.31,-25.,17),(62,.61,-25.3,12)],bow=True)
        r.run(21.967,[57,59,62,64,69],.464,-28.6)
        deck=22.5
    else:
        n('harp',6.646,47,3.84,-27.9,pan=.36)
        z(6.879,59,-25.1,2.67)
        z(7.302,66,-24.6,1.82,113)
        z(7.892,64,-26.8,1.04)
        z(8.111,62,-25.9,1.62)
        z(8.641,59,-26.,1.24)
        arc(8.916,2.83,(None,45,52,64),-29.4,3.3,.59,.54)
        sing(9.176,[(57,.463,-25.,-33),(64,.917,-24.,-72),(62,.34,-24.5,22),
                    (59,.267,-25.3,21),(57,.79,-25.,29)],bow=True)
        deck=12.
    # 上船前收弓，桨入水才重新唱。第二桨之后短版直入下一镜。
    long=N==96*S
    r.run(deck-.03,[38,45,50,54],.387,-27.2,right=True)
    arc(deck-.159,2.7,(38,45,54,None),-28.4,-1.7,.54,.92)
    sing(deck+.457,[(66,.42,-25.6,-22),(69,.87,-24.,-61),(71,.31,-24.9,-21),
                     (69,.57,-24.7,13),(64,1.16,-25.6,29)])
    if long:
        arc(24.84,1.66,(None,45,52,64),-28.7,2.1)
        r.shake(25.45,69,.72,-27.1,126)
        o.low(h,26.5,31,-24.1)
        r.run(26.456,[43,50,55,59,62],.38,-27.,right=True)
        arc(26.317,2.06,(31,43,55,62,71),-25.3,1.3)
        arc(28.171,1.75,(33,45,52,64,69),-26.,-2.)
        n('brass',26.24,55,2.25,-27.1,offset=.32)
        n('brass',28.11,57,2.16,-27.8,offset=.21)
        sing(26.543,[(71,.53,-24.1,-36),(74,1.08,-23.3,-62),
                     (76,.52,-24.6,-21),(74,.36,-24.,13),(69,.95,-24.5,39)],bow=True)
    else:
        arc(15.19,1.77,(33,45,52,64),-27.8,3.)
        r.run(16.238,[45,52,57,62,64],.55,-27.9,right=True)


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
        layer *= (db(np.interp(sec,*zip(*points)))*(.78 if path=='lake' else .9))[:, None]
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
    # Alternating footfalls from the walking camera.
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
    rustle(25.87,4.33,-35.7,(468,2530),.24,2.12,.16,.19)
    rustle(25.78,4.35,-38.8,(1770,6770),-.29,1.76,.13,.33)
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
    # Timing map for the original gesture and ambient tracks. Music is scored directly.
    return t+(48 if t>=44.66 else 38 if t>=25.76 else 8 if t>=9.23 else 0)


class Shift:
    """Translate the attack of each base-score note; let its natural decay stand."""
    def __init__(self, orchestra, clock=music_time):
        self.h = orchestra
        self.clock = clock

    def note(self, inst, t, *args, **kwargs):
        at=self.clock(t)
        if at is not None:
            self.h.note(inst, at, *args, **kwargs)

    def route(self, t, *args, **kwargs):
        at=self.clock(t)
        if at is not None:
            self.h.route(at, *args, **kwargs)


def weather_time(at):
    return at+24 if at>=40.05 else at


# The 17 picture cuts on the X release. These map *only* the diegetic attacks.
# The X score, including the sustain under the jump from dawn to night, is continuous.
X_CUTS=((0,6.5),(10.5,13),(19.5,22.5),(22.5,25),(26.5,29),(30,33),
        (35.25,37.75),(41,44.5),(47.25,49.25),(58,60),(65.5,68),
        (69.5,71.5),(73,75.5),(76.5,78.5),(84.8,87.8),(79.5,82.5),(93,96))


def cut_time(at):
    clock = 0
    for start,end in X_CUTS:
        if start<=at<end:
            return clock+at-start
        clock += end-start
    return None


def short_ambience(name,curve):
    # Use separate envelopes for the shortened lakeside and dashboard shots.
    # Otherwise the water and cicadas would jump on the hard picture cuts.
    return {
        'lake':[(0.,-80),(2.4,-53.),(3.5,-63.),(11.54,-61.),(12.31,-34.),
                (14.4,-31.),(16.3,-35.),(16.96,-46.),(19.95,-39.7),(20.44,-52.),
                (24.4,-53.),(26.08,-36.4),(29.7,-39.),(30.53,-32.1),(32.73,-48.),
                (34.48,-46.),(35.,-38.),(36.88,-40.3),(37.49,-55.),(41.97,-52.),
                (42.36,-40.7),(44.94,-41.),(45.4,-49.),(47.88,-85.)],
        'summer':[(0.,-77),(2.24,-59.),(3.69,-39.),(6.24,-41.7),(6.69,-56.),
                  (11.8,-54.),(12.4,-41.5),(16.44,-41.6),(17.54,-50.2),
                  (18.78,-43.8),(19.97,-43.),(22.67,-54.),(25.87,-51.),
                  (26.31,-41.5),(27.75,-41.8),(28.46,-53.),(29.7,-51.),
                  (30.45,-45.4),(32.51,-48.),(33.1,-59.5),(34.79,-44.1),
                  (36.9,-44.4),(37.44,-58.),(41.53,-54.),(42.61,-41.6),
                  (44.9,-44.),(45.31,-57.),(47.94,-88.)]
    }[name]


def short_effects(h):
    # The travel log, settings, and archive get their own sounds after recutting.
    # The new stamp still lands on the frame calculated from the 96 second edit.
    assert abs(cut_time(music_time(44.398))-44.898)<1e-6
    assert abs(cut_time(36.218)-20.968)<1e-6
    assert abs(cut_time(95.999)-47.999)<1e-6
    effects(Shift(h,lambda at:cut_time(weather_time(at))))
    for at in (6.53,9.,22.51,23.33,24.08,24.54,25.33,25.96,28.,39.):
        h.note('skin',at-.01,'HitMuted_v2_rr1_Sum',.28,
               -35.6 if at in (6.53,9.,22.51,25.96,28.,39.) else -41.,
               shift=.53,pan=-.09,cutoff=3800,send=.32)
    # The fountain is already running when this shot enters. Fade in its spray
    # just ahead of the cut. Isolated droplets keep the original clock above.
    dice=np.random.default_rng(1747)
    t=np.arange(round(2.78*S))/S
    for band,side,gain in [((468,2530),.21,-33.5),((1770,6770),-.26,-36.7)]:
        spray=filt(dice.normal(size=(len(t),2)),band,'bandpass')
        env=ramp(t/.24)*ramp((t[-1]-t)/.54)
        grid=np.arange(0.,t[-1]+.018,.018)
        env*=np.interp(t,grid,dice.uniform(.82,1.18,len(grid)))
        h.route(29.87,spray*(env*db(gain-2.33)/rms(spray))[:,None],side,.16,.62)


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
    sky={
        'lake':[(40.27,-51.),(45.31,-47.),(47.26,-34.7),(49.8,-34.3),(53.62,-39.),
                (56.21,-38.),(58.1,-35.),(60.32,-32.4),(63.14,-32.7)],
        'summer':[(40.16,-55.),(46.54,-51.),(47.31,-43.),(49.41,-49.),(51.57,-39.8),
                  (55.73,-40.9),(58.12,-51.),(62.36,-53.4)],
        'master':[(40.45,-.63),(44.5,-.14),(47.11,.32),(51.33,.49),(54.14,-.21),
                  (57.69,.71),(58.77,.52),(60.16,-.17),(62.45,-.1),(63.44,-.59)]
    }
    return sorted([(music_time(at),level) for at,level in curve]+
                  [(weather_time(at),level) for at,level in extra[name]]+sky[name])


def insert(h):
    """图鉴、行迹和设置。空出钤印起落的时间，琴弦与按键交替答句。"""
    r=o.River(h)
    n=h.note
    arc,z=r.arc,r.z
    long=N==96*S
    view=30 if long else 17
    stamp=36.218 if long else 20.968
    n('chime',view+.127,54,3.88,-34.,send=.51)
    arc(view-.122,2.68,(35,47,54,62),-28.2,-2.)
    z(view+.227,69,-25.,2.23,43)
    z(view+.891,66,-25.3,1.73)
    z(view+1.241,64,-26.8,1.24)
    z(view+1.794,62,-24.9,2.07,64)
    if long:
        r.run(32.412,[43,50,55,59],.67,-27.4,right=True)
        r.sing(32.815,[(62,.46,-25.,-21),(69,.78,-24.,-83),
                         (66,.34,-25.,29),(64,.33,-25.5,16),(62,.87,-25.3,32)])
        arc(32.74,2.8,(None,43,55,None),-29.7,-1.6)
    else:
        r.run(19.282,[43,50,55,59],.52,-27.6,right=True)
        z(20.021,62,-26.,.811)
    # 抬印后才进低弦，让动作先于音符。
    n('harp',stamp+.196,38,4.11,-26.9,pan=.25)
    if long:
        r.sing(36.668,[(57,.59,-24.7,-26),(64,.94,-24.,-73),(62,.36,-24.8,19),
                       (59,.34,-25.2,29),(57,.998,-25.,21)],bow=True)
        arc(36.521,3.14,(None,50,54,None),-29.4,-.9)
        z(40.119,50,-25.2,2.36)
        z(40.726,57,-26.2,2.21)
        z(41.263,59,-26.9,1.33,43)
        z(41.699,62,-24.5,1.79,118)
        z(42.476,64,-25.8,1.54)
        z(43.239,62,-24.9,2.14)
        n('harp',42.711,47,3.47,-28.4,pan=.29)
        r.run(44.617,[45,52,57,62],.727,-27.9,right=True)
        arc(44.398,2.44,(33,45,None,64),-29.,5.,.75,.55)
        r.shake(45.644,69,.883,-28.2,127)
    else:
        z(21.522,57,-26.,2.24)
        z(22.218,64,-24.7,1.77,136)
        z(22.793,62,-25.1,1.48)
        z(23.229,59,-26.3,1.32)
        z(23.793,57,-25.2,1.71)
        arc(23.249,2.77,(None,45,52,64),-28.3,3.1)
        r.run(25.074,[45,52,57,62,64],.537,-28.,right=True)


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


def weather(h):
    """同一视点的天色用一口中音笛接高弓。后四秒的界面和乐队一起隐去。"""
    r=o.River(h)
    n=h.note
    arc,z,sing=r.arc,r.z,r.sing
    if N==48*S:
        arc(25.836,2.074,(38,45,54,69),-26.3,-1.2)
        n('chime',25.976,62,3.73,-31.4,pan=.25,fall=1.31)
        n('metal',27.927,'2_mp',2.95,-36.4,pan=-.24,fall=1.1)
        sing(26.154,[(69,.62,-24.1,-38),(76,.95,-23.,-53),(74,.43,-23.8,23),
                     (71,.317,-25.,17),(69,1.161,-24.4,29)])
        arc(27.845,1.96,(35,47,54,62),-27.,-1.)
        r.shake(29.091,66,.618,-27.8,106)
        return
    dice=np.random.default_rng(1744)
    r.run(46.96,[38,45,50,57],.34,-27.9,right=True)
    arc(46.82,2.29,(None,45,54,69),-28.7,-1.)
    sing(47.114,[(69,.65,-24.6,-32),(76,.94,-23.8,-61),(74,.49,-24.6,18),
                (71,.31,-25.,19),(69,.68,-24.7,21),(66,.847,-25.3,33)])
    arc(49.098,2.28,(35,47,54,62),-27.3,2.1)
    z(49.624,59,-26.,1.67)
    z(50.184,62,-25.6,1.83,33)
    z(50.697,66,-24.7,1.26,116)
    o.low(h,51.34,31,-24.8)
    r.run(51.31,[43,50,55,59,62],.385,-27.,right=True)
    arc(51.17,2.23,(31,43,55,62,71),-25.2,1.4)
    arc(53.197,2.24,(28,40,55,None,64),-27.2,-1.4)
    sing(51.242,[(62,.42,-24.6,-35),(66,.71,-24.,-58),(69,.46,-23.7,-63),
                 (71,1.136,-23.,-36),(69,.61,-24.,29),(64,.86,-25.,41)],bow=True)
    r.run(53.542,[40,47,52,59],.716,-27.7,right=True)
    arc(55.31,2.31,(33,45,52,64,69),-25.7,1.6)
    arc(57.442,2.62,(38,45,54,66,74),-24.7,-2.8,.4,.86)
    n('brass',55.27,57,2.37,-26.,offset=.19,rise=.56,bloom=1.28)
    n('brass',57.407,50,2.56,-26.4,offset=.28,bloom=-2.1)
    sing(55.389,[(69,.56,-24.1,-29),(71,.27,-24.,-34),(74,.67,-23.8,-44),
                 (76,.74,-23.3,-38),(74,1.61,-24.2,18)])
    r.run(57.038,[57,59,62,64,69,71,74],.577,-28.6)
    o.low(h,57.67,38,-24.3)
    n('metal',57.54,'2_mp',4.85,-35.3,pan=.32,cutoff=8680,send=.65)
    n('chime',57.618,62,5.28,-31.2,pan=.19,send=.67,fall=1.73)
    n('bones',57.431,38,2.69,-28.7,offset=.24,rise=.58,bloom=-1.9,fall=.86)
    z(60.307,57,-26.,2.29,side=.1)
    z(61.134,64,-24.7,1.97,131,side=.17)
    z(61.919,62,-25.6,1.72,side=.14)
    z(62.312,59,-26.6,.817,side=.15)
    z(62.659,57,-26.1,1.79,side=.11)
    # 几次木质轻响对应画质选择、拖动、还原与隐藏界面。
    for at,pan,mass in [(41.,-.15,-36.7),(41.83,-.19,-41.),(42.58,-.13,-40.),
                        (43.04,-.18,-42.),(43.83,-.12,-40.),(44.46,-.19,-36.2),
                        (46.98,.17,-38.),(60.,.14,-39.1)]:
        n('skin',at-.01,'HitMuted_v2_rr1_Sum',.32,mass,shift=4.2,pan=pan,
          fall=.17,send=.24,cutoff=4600)
    # 雨后叶尖的滴水，事件强度跟随画面，没有额外的雨幕。
    for at in (49.37,49.82,50.07,50.15,50.88):
        t=np.arange(round(.13*S))/S
        note=dice.uniform(930,1720)
        a=np.sin(TAU*note*t*(1.+t*5.9))*np.exp(-104*t)*ramp(t/.001)
        h.route(at, a*.024, dice.uniform(-.5,.6), .36)


def reprise(h,wide):
    """轮齿、镜头和影像志。短版的最后一声快门落在片名之前。"""
    r=o.River(h)
    n=h.note
    arc,z,sing=r.arc,r.z,r.sing
    t=64. if wide else 30.
    o.low(h,t,35,-24.2)
    n('metal',t-.069,'2_mp',3.78,-35.6,pan=.21,fall=1.38)
    beat=TAU/(48*.24)
    for j in range(21 if wide else 12):
        chord=(47,54,59) if j<6 else (43,50,55) if j<10 else (45,52,57)
        pos=j%8
        if pos in (0,3,5,6):
            n('spic' if j%2 else 'spic2',t+j*beat+r.rand(.018,.037),
              chord[(0,1,2,1,2,0,2,1)[pos]],.81,-27.2+r.rand(-.8,.5),pan=.28)
        if pos in (0,2,4,6,7):
            z(t+(j+.52)*beat,chord[(j+1)%3]+12,-28.4,.81,muted=pos in (0,4))
    o.hands(h,t+.064,beat,[.94,0,.41,.57,0,.39,.76,.34,.97,0,.58,.37],-28.9)
    arc(t-.14,3.34,(35,47,54,62),-27.5,1.6)
    sing(t+.179,[(62,.513,-25.,-33),(64,.318,-25.,-24),(66,.89,-24.,-24),
                 (69,.367,-24.2,-35),(71,1.15,-24.5,-26)])
    arc(t+3.109,2.31,(31,43,55,71),-26.6,1.5)
    arc(t+5.191,2.03,(33,45,52,69),-26.2,-1.6)
    r.run(t+3.212,[43,50,55,59,62],.48,-27.1,right=True)
    r.shake(t+5.618,69,.868,-27.1,135)
    if wide:
        o.hands(h,70.574,beat,[.95,.44,0,.74,.36,.53,.72,.49],-30.4)
        arc(71.027,2.84,(38,45,54,69),-26.1,-1.5)
        arc(73.604,2.66,(35,47,54,62),-28.4,-2.4)
        n('horn',70.851,50,3.03,-27.1,offset=.31,rise=.59,bloom=-2.4)
        sing(70.921,[(57,.68,-24.,-31),(64,.94,-23.3,-92),(62,.4,-24.2,22),
                     (59,.31,-25.,19),(57,.96,-24.6,26),(59,.35,-24.3,-38),
                     (62,1.27,-24.,-42)],bow=True)
        z(75.472,66,-25.1,1.41,64)
        z(75.968,64,-25.7,1.64)
        z(76.291,62,-25.3,1.94)
        n('harp',77.091,43,3.79,-26.9,pan=.34)
        r.run(77.829,[50,55,59,62],.571,-28.2,right=True)
        arc(78.741,3.33,(None,45,52,64),-29.,2.5)
        sing(79.141,[(64,.54,-25.,-31),(69,.95,-24.,-34),
                     (66,.617,-25.,24),(64,.78,-25.4,25)])
        # 82.398 秒的快门单独发声，影像志出现时复现第一句。
        arc(82.924,2.49,(38,45,54,66),-28.,-1.2)
        arc(85.232,2.72,(35,47,54,62),-27.6,2.3)
        z(83.318,57,-25.,2.47)
        z(84.224,64,-24.3,1.87,124)
        z(85.119,62,-24.7,2.16)
        z(85.389,59,-26.1,1.11)
        z(85.711,57,-25.1,2.21)
        r.run(86.492,[47,54,59,62],.764,-27.6,right=True)
        arc(87.819,2.33,(31,43,55,62,71),-25.8,1.6)
        arc(89.884,2.82,(33,45,52,69,76),-25.1,1.1)
        sing(87.858,[(69,.57,-24.6,-26),(71,.36,-24.,-22),(74,1.02,-23.1,-47),
                     (76,.587,-23.8,-22),(74,.371,-24.2,14),(71,.314,-24.4,23),
                     (69,1.124,-23.5,29)],bow=True)
        n('brass',87.68,55,2.49,-27.2,offset=.39,rise=.54,bloom=1.61)
        n('brass',89.79,57,2.79,-26.2,offset=.31,rise=.52,bloom=1.98)
        n('bones',89.94,45,2.87,-29.1,offset=.28,rise=.55,bloom=2.3)
        r.run(92.403,[57,59,62,64,69,71,74],.48,-28.6)
    else:
        # 先翻到影像志，最后一秒为调焦与快门留空。
        z(37.298,57,-25.,2.23)
        z(37.944,64,-24.3,1.63,112)
        z(38.414,62,-25.,1.31)
        z(38.769,59,-25.7,.72)
        z(39.084,57,-25.7,1.72)
        arc(38.874,2.24,(31,43,55,62,71),-26.4,1.6)
        arc(40.916,3.26,(33,45,52,69),-25.7,-1.6)
        n('brass',40.852,57,3.28,-26.6,offset=.31,bloom=1.1)
        sing(39.301,[(69,.524,-24.3,-24),(71,.34,-24.,-23),(74,1.12,-23.1,-41),
                     (76,.519,-23.8,-31),(74,.365,-24.2,18),(71,.349,-24.3,22),
                     (69,1.19,-23.8,21)],bow=True)
        r.run(43.299,[45,52,57,62,64],.538,-27.7,right=True)
    title=93 if wide else 45
    n('chime',title-.043,62,2.92,-29.9,pan=.28,send=.69,fall=1.14)
    n('metal',title-.072,'2_mp',2.81,-33.8,pan=-.36,fall=1.41)
    o.low(h,title,38,-23.4,True)
    arc(title-.125,2.61,(38,45,54,66,74),-25.9,-4.,.33,1.21)
    n('brass',title-.083,50,2.71,-26.3,rise=.43,bloom=-2.42,fall=.87)
    n('bones',title-.102,38,2.67,-27.8,rise=.42,bloom=-2.8,fall=.84)
    n('harp',title+.014,38,2.81,-26.3,pan=.22)
    z(title+.36,62,-25.3,2.41,48)
    n('harp',title+.87,74,1.88,-29.3,pan=.34,send=.57,fall=.86)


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
    # 两种剪辑的呼吸位置不共用。压低打开面板和翻页时的伴奏，
    # 保留快门前的停顿与最后一个和弦的呼应。
    if extend:
        dynamics = [(0,-2.8),(2.6,-2.7),(3.57,-1.4),(4.33,.5),(8.91,-.5),
                    (9.61,-1.42),(13.28,-1.2),(14.13,.08),(17.46,-1.5),
                    (19.71,-1.3),(22.58,.04),(26.5,.26),(29.36,.1),
                    (31.88,-.41),(35.57,-.76),(36.09,.3),(36.53,.31),
                    (39.73,-1.79),(43.19,-2.08),(46.78,-.8),(50.68,.13),
                    (51.46,.17),(54.12,-.43),(57.68,.44),(59.27,.2),
                    (60.5,-1.47),(63.07,-1.81),(64.38,.42),(68.29,.13),
                    (72.28,.3),(76.45,-.83),(81.65,-1.35),(82.37,.14),
                    (82.69,.29),(83.69,-1.45),(86.68,-.66),(88.76,.41),
                    (91.84,.68),(92.54,.23),(93.17,.75),(95.81,.1)]
    else:
        dynamics = [(0,-2.97),(2.4,-2.61),(3.28,-2.38),(4.13,.54),(5.91,.39),
                    (6.79,-1.36),(8.9,-1.79),(11.13,-1.46),(12.37,-.09),
                    (15.8,.13),(17.46,.4),(20.1,-1.37),(20.87,.28),(21.17,.2),
                    (21.79,-1.94),(24.22,-2.48),(25.19,-1.91),(26.44,.74),
                    (29.26,.11),(30.22,.34),(33.34,.38),(36.65,-.54),
                    (37.57,-1.73),(38.81,-1.33),(40.13,.72),(42.63,.89),
                    (44.48,-.52),(44.89,.27),(45.16,.99),(47.8,.21)]
    control = np.interp(t,*zip(*curve))+np.interp(t,*zip(*dynamics))
    x *= (ramp(t/.23)*ramp((N/S-.16-t)/1.49)*db(control))[:,None]
    del t,low,control
    a=verify_level(x)
    x *= db(-16.45-a['i'])
    base = np.abs(x).max(1)
    peak = ndimage.maximum_filter1d(base,round(.13*S),origin=round(.053*S))
    gain = np.minimum(1.,db(-2.22)/np.maximum(peak,1e-6))
    x *= ndimage.uniform_filter1d(gain,round(.018*S))[:,None]
    print('Before master',a,'Maximum trim',round(float(-20*np.log10(gain.min())),2),'dB',flush=True)
    del peak,base,gain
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
    bitrate='320k' if extend else '256k'
    proxy=subprocess.check_output([*o.cmd,'-threads','1','-i',str(target),'-c:a','aac','-b:a',bitrate,'-f','adts','-'])
    compressed=verify_level(proxy)
    print('AAC',bitrate,compressed,flush=True)
    times=[0,2.4,4,6.5,9,12,14.5,17,20,22.5,26,28,30,32.5,34.5,37,39,42,45,48]
    if extend:
        times=[0,2.4,4,9.5,17.5,22.5,26.5,30,34,40,47,49.25,51.33,53.42,55.5,57.67,60,64,68,72,76.5,79,82.4,83,93,96]
    for a,b in zip(times,times[1:]):
        y=x[round(a*S):round(b*S)]
        print(f'{a:5.1f}–{b:4.1f} s   RMS {20*np.log10(rms(y)):5.1f}   peak {20*np.log10(np.abs(y).max()):5.1f}   mono {20*np.log10(rms(y.mean(1))/rms(y)):5.1f}')
    assert abs(stats['i']+16.45)<.8 and stats['tp']<=-1.82 and compressed['tp']<=-1.53
    print('WAV SHA256',hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)

def render(long_version, check):
    global N, rng, rand
    # The opening score's sampler and the two editions share a 48 kHz clock.
    # Reset both the frame count and the humanisation seed for each playback.
    N = o.N = (96 if long_version else 48)*S
    rng = np.random.default_rng(186121)
    rand = rng.uniform
    target = folder/('full.wav' if long_version else 'demo.wav')
    print(target.name,flush=True)
    hall=o.Hall()
    base=Shift(hall) if long_version else hall
    timing=extend if long_version else None
    play(hall)
    insert(hall)
    weather(hall)
    if long_version:
        live(base,timing)
        effects(Shift(hall,weather_time))
    else:
        live(Shift(hall,lambda t:cut_time(music_time(t))),short_ambience)
        short_effects(hall)
    reprise(hall,long_version)
    o.sample.cache_clear()
    master(hall,target,timing,check)


def main():
    parser=argparse.ArgumentParser(description='实机演示续曲')
    parser.add_argument('--edition',choices=['4K','X','both'],default='both',
                        help='4K 为 96 秒，X 为 48 秒。默认生成两版。')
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
