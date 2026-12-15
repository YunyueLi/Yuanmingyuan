# SPDX-License-Identifier: GPL-3.0-or-later
"""Three variations on the Yuanmingyuan theme for the short films in the gallery.

Run source/score.py with --water (水殿), --springs (听泉) or neither (入苑).
Select --audio to generate only the mix, --join to join all the newly rendered
shots with the mix, or --check to perform a sample-for-sample null test.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

for variable in ('MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[variable]='1'

import numpy as np
from scipy import ndimage
from ambience import root, cmd, read, shore
import overture as o
from overture import S, TAU, ramp, db, filt, strongest, rms, solo, sweep, low, hands

# Lock the name and length of each cue to the edited shots.
CUES={
    'lakeside':('水殿','林梢 近岸 回纹 明间 莲房 上灯',[3,3,3,3,3,4]),
    'springs':('听泉','晓雾 绮春园 月牙河 机汲 锡海 午马 时辰 海晏堂',[4]*8),
    'itinerary':('入苑','过宫门 御河 正大光明 宝座 奉三无私 水殿 南明间 莲房 福海 蓬岛 重檐方亭 海晏堂 大水法 暮舟',
                 [4.5,4,4.5,4,4,5,4,3.5,5,4,4,5,5,6]),
}
TOOTH=TAU/(48*.24)


def cue_sheet(reel):
    cuts=json.loads((root/'source'/(reel+'.json')).read_text())
    title,names,durations=CUES[reel]
    if [(c[0],c[1]) for c in cuts]!=list(zip(names.split(),durations)):
        raise ValueError(f'{title} shot list changed. Conform the music before assembly.')
    return cuts


def field(name,cues,offset):
    raw=read(name+'.flac','highpass=f=105:p=2,lowpass=f=5900:p=2')
    layer=np.zeros((o.N,2),'f')
    fade=.5-.5*np.cos(np.arange(3*S)*np.pi/(3*S))
    raw[:3*S]*=np.sqrt(fade[:,None])
    raw[-3*S:]*=np.sqrt(1.-fade[:,None])
    for at in range(-offset*S,o.N,16*S):
        lo,hi=max(0,at),min(o.N,at+len(raw))
        layer[lo:hi]+=raw[lo-at:hi-at]
    return layer*db(np.interp(np.arange(o.N)/S,*zip(*cues)))[:,None]


class Players:
    def __init__(self,hall):
        self.h=hall
        self.n=hall.note
        self.rng=np.random.default_rng(1793)
        self.u=self.rng.uniform

    def bow(self,at,dur,keys,weight,rise=.51,fall=.62,bloom=0.):
        for inst,note,trim in zip(('bass','cello','viola','violin'),keys,(-.78,.0,-1.15,-2.26)):
            if note is None:
                continue
            self.n(inst,at+self.u(-.079,.04),note,dur+self.u(.18,.39),weight+trim+self.u(-.6,.54),
                   offset=self.u(.09,.41),rise=rise*self.u(.88,1.13),fall=fall*self.u(.91,1.15),
                   bloom=bloom)

    def pluck(self,at,key,level,cents=0.,vib=False,dur=2.63):
        arc=() if not cents else [(0,-cents),(.056,-.91*cents),(.138,-.3*cents),(.217,4.),(.39,0.)]
        self.n('vib' if vib else 'tranh',at,key,min(dur,o.N/S-at),level,pan=self.u(-.31,-.16),
               bend=arc,cutoff=self.u(7980,9900))

    def arpeggio(self,at,keys,gap,level,span=2.86):
        for j,key in enumerate(keys):
            self.n('harp',at+j*gap+self.u(-.01,.012),key,span,
                   level-.81*j+self.u(-.55,.58),pan=self.u(.18,.35))

    def brass(self,at,dur,voices,level,bloom=.0):
        for inst,key,trim in zip(('bones','brass','horn'),voices,(-.6,0.,-1.5)):
            if key is not None:
                self.n(inst,at+self.u(-.07,.04),key,dur+self.u(.13,.24),level+trim,
                       offset=self.u(.12,.39),rise=.49,fall=.72,bloom=bloom)

    def bell(self,at,key,level):
        self.n('chime',at-.029,key,4.87,level,pan=.38,send=.61,fall=1.40)

    def gong(self,at,level,weight='2_mp'):
        self.n('metal',at-.051,weight,5.87,level,pan=-.32,shift=self.u(-2.,-.44),
               send=.57,cutoff=10500,fall=2.09)

    def swell(self,at,level,speed=1.):
        self.n('perc',at-3.7/speed,'susp_hit_softmall_roll2_cresc',6.7/speed,
               level,shift=12*np.log2(speed),send=.57,pan=.35,rise=.59,fall=1.31,cutoff=10600)

    def wind(self,at,length,band,level,side,attack,irregular=.0):
        t=np.arange(round(length*S))/S
        cloud=filt(self.rng.normal(size=(len(t),2)),band,'bandpass')
        env=ramp(t/attack)*ramp((t[-1]-t)/(length-attack))
        if irregular:
            knots=np.arange(0.,length+.013,.013)
            env*=np.interp(t,knots,self.u(1-irregular,1+irregular,len(knots)))
        self.h.route(at,cloud*(env*db(level)/rms(cloud))[:,None],side,.19,.68)

    def bubbles(self,start,end,count,level):
        t=np.arange(round(.082*S))/S
        for _ in range(count):
            hz=2**self.u(8.95,11.86)
            y=np.sin(TAU*hz*t*(1+t*self.u(.74,4.9)))*np.exp(-t*(54+hz*.045))
            y+=.32*self.rng.normal(size=len(t))*np.exp(-133*t)
            y*=ramp(t/.0011)*ramp((t[-1]-t)/.014)*db(level+self.u(-6.,5.))
            self.h.route(self.u(start,end),y*2.21,self.u(-.67,.67),.13)

    def gear(self):
        # Global time from web/record.cjs. The first impact anticipates frame 289
        # by less than 1 ms. A wooden return trails each peg by 62, 138 and 204 ms.
        u=np.arange(S//2)/S
        rng=np.random.default_rng(173)
        for hit in np.arange(0.,16.36,TOOTH):
            if hit<=11.55:
                continue
            level=np.interp(hit,[11.55,12.42,13.96,15.31,16.36],[-39.,-30.1,-29.2,-30.6,-43.])
            for lag,pan,gain in [(0,-.44,1),(.062,.5,.46),(.138,-.6,.24),(.204,.33,.13)]:
                f=rng.uniform(.971,1.027)
                pulse=sum(np.sin(u*f*hz*TAU)*np.exp(-u*fade)*a for hz,fade,a in
                          [(108,21,.65),(287,31,.47),(507,53,.22),(918,91,.31)])
                pulse+=np.exp(-u*406)*rng.normal(0,.44,len(u))
                pulse*=ramp(u/.0014)
                self.h.route(hit+lag,pulse*db(level)*gain/strongest(pulse),pan,.19)
            self.wind(hit+.026,.41,(210,1340),level-12.,.25,.134)

    def chamber(self,shot,at,notes):
        # Only the isolated zither gets early reflections, with dimensions from
        # source/zhengda.py and the moving camera in source/itinerary.json.
        l=round(at*S)
        r=round((at+shot[1])*S)
        dry=self.h.dry[l:r].mean(1)
        for row in notes:
            self.pluck(*row)
        self.h.finger[l:r]=self.h.dry[l:r].mean(1)-dry
        self.h.interior(at,shot,(278.17,-453.75,4.26),
                        (262.696,295.304,-458.08,-444.,2.78,9.019),
                        (.50,.53,.26,.41,.51,.32),1.84)


def lakeside(v,cuts):
    """水殿。先有水波，后有筝。穿廊时让出室外的声音，夕阳下只奏一次全句。"""
    h,n,p,b,a=v.h,v.n,v.pluck,v.bow,v.arpeggio
    h.route(0.,shore()*db(-5.8),.0,.02)
    v.wind(.0,4.31,(110,791),-42.,-.24,1.27)
    n('bells',.57,'HB_2',1.81,-39.6,shift=-4.3,pan=.32,cutoff=7270)
    n('cello',.11,50,4.28,-31.6,offset=.28,rise=1.23,fall=.93,bloom=2.1)
    n('violin',.42,69,3.03,-35.1,rise=1.25,bloom=4.7)
    p(.56,57,-27.)
    p(1.53,62,-25.7,51,True)
    p(2.38,64,-27.3,19)
    a(2.71,[45,52,57],.085,-31.2)
    # 近岸。音头先到，再落下弓弦，远处有一支陶笛应和。
    b(2.77,3.20,(38,45,54,66),-28.,.67,.89,1.4)
    a(3.05,[38,50,54,57],.097,-26.1)
    solo(h,3.10,[(69,.74,-28.2,-21),(74,1.17,-26.1,-39),(71,.39,-27.2,21),
                 (69,.94,-28.1,17)],'clay',.09)
    solo(h,3.96,[(57,.61,-29.5,11),(62,1.68,-28.9,-27),
                 (59,1.26,-30.6,15)],'cellos',.24)
    # 漆器纹样到南明间，先静掉低音，只留一次低八度的回答。
    b(5.87,3.27,(None,47,54,62),-30.2,.73,.84,-3.)
    p(6.07,66,-27.,57)
    p(6.72,64,-27.5,0.,True)
    p(7.17,62,-28.,18)
    p(7.91,59,-28.,23,True)
    p(8.48,57,-28.)
    a(8.97,[45,52,57],.141,-30.2)
    n('viola',8.88,52,3.66,-34.,rise=.62,fall=.85,bloom=-1.2)
    n('violins',9.14,69,3.09,-35.,rise=.92,fall=.79,bloom=1.54)
    p(9.31,50,-26.3)
    p(10.01,57,-27.3,19,True)
    p(10.76,62,-27.,31)
    p(11.54,64,-28.1)
    # 莲房。动词交给水，在叶梢留一粒极轻的落滴。
    v.bubbles(12.14,14.63,17,-45.8)
    v.wind(11.77,3.65,(290,1840),-41.3,.28,.75,.24)
    b(11.94,3.28,(31,43,55,62),-30.6,1.09,.66,4.6)
    n('horn',12.58,50,2.83,-32.8,rise=.79,fall=.72,bloom=3.4)
    a(12.09,[43,50,55,59],.29,-30.8)
    v.swell(15.,-41.4,1.14)
    sweep(h,14.92,.64,-31.4)
    # 上灯。大提琴与独奏小提琴错身，末音渐收。
    b(14.79,3.59,(38,45,54,62),-25.8,.51,1.16,-3.1)
    low(h,15.,38,-27.2)
    v.bell(15.,62,-33.6)
    v.brass(14.83,3.16,(38,57,None),-30.6,-2.44)
    a(15.02,[38,45,50,54,57],.079,-26.7)
    solo(h,14.81,[(69,.56,-26.3,-27),(74,.77,-25.8,-39),(76,.34,-27.,0),
                  (78,.43,-26.4,-12),(76,.39,-26.2,14),(74,1.33,-26.5,19)])
    p(16.43,69,-28.6,0.,True)
    p(17.39,62,-28.2,21)
    return [(0,.71),(2.64,-.47),(3.32,.11),(6.44,-.05),(9.48,-.73),
            (11.92,-.21),(13.85,.19),(14.72,-.83),(15.41,.31),(17.24,.67),(19.,-.02)]


def springs(v,cuts):
    """听泉。木轮的间距先藏在旋律的弱拍上，镜头推近时听见木齿本身。"""
    h,n,p,b,a=v.h,v.n,v.pluck,v.bow,v.arpeggio
    h.route(0.,field('summer',[(0,-92),(2,-39),(5,-34),(8,-37),(11.2,-36),
             (12,-59),(16,-57),(18,-40),(25,-48),(30,-39),(32,-93)],7),-.11,.033)
    h.route(0.,field('lake',[(0,-84),(1.7,-36),(4,-51),(7,-51),(8.4,-31),
             (11.8,-32),(12.3,-50),(15.72,-48),(16.5,-33),(20,-28),(22,-26),
             (28,-28),(30,-32),(32,-94)],9)*db(-4.4),.13,.02)
    v.gear()
    v.wind(.08,3.93,(77,725),-40.,-.22,1.16)
    n('cello',.19,50,3.87,-33.,rise=1.16,fall=.72,bloom=2.19,offset=.24)
    n('violin',.89,69,3.31,-33.4,rise=.97,fall=.71,bloom=4.92)
    for q in [(.49,57,-26.),(1.58,62,-25.,44,True),(2.18,64,-26.7),
              (2.58,66,-25.4,71),(3.23,64,-27.1,0.,True)]: p(*q)
    a(3.44,[45,52,57,62,64,69],.103,-28.5)
    # 绮春园与月牙河。低鼓和弦群一收一放。
    low(h,4.,38,-24.4,True)
    v.gong(4.,-35.9)
    v.bell(4.,62,-30.7)
    b(3.81,2.28,(38,45,54,66),-26.2,.49,.69,1.6)
    b(6.02,2.16,(35,47,54,62),-27.7)
    b(7.87,2.23,(31,43,55,59),-26.3,.5,.61,.3)
    b(9.97,1.96,(33,45,52,64),-28.3,.59,.69,-3.33)
    v.brass(3.73,2.53,(38,50,57),-29.6)
    v.brass(7.74,2.48,(43,55,None),-31.,-3.)
    a(4.04,[38,45,50,54,57],.075,-26.4)
    a(6.15,[47,54,59,62],.101,-28.)
    a(8.09,[43,50,55,59,62],.104,-27.3)
    solo(h,3.92,[(69,.71,-27.,-47),(74,1.13,-25.1,-35),(76,.46,-26.4,-5),
                 (74,.43,-26.7,19),(71,.65,-26.,26),(69,1.31,-27.3,19)],'flute',.11)
    solo(h,7.68,[(59,.68,-27.,-12),(62,.86,-25.7,-41),(64,.44,-27.1,-8),
                 (69,.82,-25.1,-42),(66,.64,-26.,26),(64,.83,-28.,22)])
    hands(h,4.36,TOOTH,[1,.34,.64,0,.37,.73,.52,0,.71,.42],-31.9)
    p(10.23,57,-27.9,22,True)
    p(10.86,52,-29.)
    v.bubbles(8.22,11.79,42,-48.)
    # 机汲。出门后弦乐逐渐接过脉动，固定转速延续至锡海。
    n('cello',11.64,47,5.09,-36.7,offset=.32,rise=.97,fall=1.12)
    n('violin',13.97,66,2.42,-35.7,rise=.78,bloom=4.2)
    for j,key in enumerate([None,None,None,None,47,None,54,59,50,47,54,None,59,62,54,50]):
        if key is not None:
            n('spic2' if j%2 else 'spic',(22.49+j)*TOOTH+v.u(-.011,.016),
              key,.79,-35.+j*.44,pan=v.u(.19,.38))
    v.wind(15.46,2.58,(79,761),-36.5,-.21,.74)
    b(15.72,2.29,(35,47,54,62),-28.3,.67,.72,2.1)
    b(17.91,2.24,(31,43,55,59),-26.8,.47,.58,1.68)
    low(h,16.,35,-27.2)
    a(16.02,[47,54,59,62],.16,-28.9)
    a(18.07,[43,50,55,59],.15,-28.)
    v.brass(17.72,2.57,(43,55,None),-31.1,1.94)
    solo(h,16.19,[(69,.71,-28.7,-27),(71,.42,-27.2,-11),(74,1.05,-26.9,-42),
                  (71,.72,-27.3,21),(69,1.02,-28.1,19)],'clay',.09)
    # 午马一首的细水与大水池的反射分开调制。镜头拉远时收去高频。
    v.wind(16.63,5.84,(485,3130),-40.,.27,3.49,.2)
    v.wind(19.72,5.16,(1740,8240),-35.,-.26,.95,.29)
    v.wind(19.87,5.21,(216,1390),-35.6,.14,1.25,.22)
    v.wind(23.50,6.07,(537,5180),-35.,.26,2.94,.23)
    v.wind(26.69,5.22,(172,1620),-36.7,-.19,1.63,.16)
    v.bubbles(19.88,24.07,207,-42.7)
    v.bubbles(24.,28.16,275,-43.8)
    v.bubbles(28.07,31.19,63,-49.)
    b(19.86,2.23,(None,40,55,64),-29.6,.45,.59,-1.45)
    b(21.82,2.41,(35,47,54,62),-27.4)
    p(20.27,57,-27.7)
    p(21.16,62,-26.5,39,True)
    p(21.71,64,-28.1)
    p(22.41,66,-27.,61)
    p(23.19,64,-28.3,0,True)
    # 时辰。十二次拨弦只作音乐节拍，水柱走自己的节奏。
    for j,key in enumerate([43,50,55,59,62,69,45,52,57,62,64,69]):
        n('harp',24+j/3.+v.u(-.009,.014),key,2.18,
          -29.4+(1.82 if j in (0,6) else .0),pan=.19+.09*np.sin(.72*j))
    b(23.79,2.32,(31,43,55,59),-26.2,.55,.64,2.12)
    b(25.88,2.29,(33,45,52,69),-25.7,.49,.64,1.52)
    v.brass(23.75,2.5,(43,55,None),-29.8,1.8)
    v.brass(25.89,2.29,(45,57,52),-28.,2.36)
    hands(h,23.98,.333,[1,.47,0,.7,.52,.35,.98,.74,0,.64,.44],-29.8)
    low(h,24.,31,-26.1)
    v.swell(28.,-35.7)
    sweep(h,27.91,.61,-29.6)
    solo(h,23.91,[(59,.64,-27.7,-28),(62,1.11,-25.9,-47),(64,.46,-26.6,-8),
                 (69,1.18,-25.,-37),(71,.55,-26.5,-11)])
    b(27.79,3.87,(38,45,54,66),-25.4,.41,1.28,-3.2)
    v.brass(27.78,3.49,(38,57,50),-27.6,-2.5)
    low(h,28.,38,-23.7,True)
    v.bell(28.,62,-29.8)
    v.gong(28.,-34.,'mf')
    a(28.,[38,45,50,54,57,62],.076,-26.6)
    solo(h,27.82,[(69,.53,-26.7,-23),(74,.79,-25.1,-37),(76,.37,-26.,-13),
                  (78,.52,-25.3,-14),(76,.51,-26.,8),(74,1.14,-26.8,24)],'flute',.12)
    p(30.37,62,-28.6,36,True)
    return [(0,.71),(3.22,-.25),(4.09,.32),(7.87,-.03),(10.87,-.82),
            (11.76,-.26),(12.51,.26),(15.68,.52),(16.11,-.16),(19.79,-.26),
            (20.34,-.82),(23.38,-.22),(26.81,.22),(27.8,-.62),(28.43,.65),(32.,.21)]


def itinerary(v,cuts):
    """入苑。宫门低音引路，御河上转入独奏，福海与大水法两次把同一动机展开。"""
    h,n,p,b,a=v.h,v.n,v.pluck,v.bow,v.arpeggio
    h.route(0.,field('summer',[(0,-90),(2,-39),(11,-38),(13.1,-50),(16.7,-47),
            (18,-36),(24,-39),(26.8,-46),(30,-36),(34,-47),(40,-42),(44,-36),
            (52,-41),(57,-43),(61,-48),(62.5,-97)],6),-.14,.04)
    h.route(0.,field('lake',[(0,-90),(2,-49),(4,-45),(6.2,-32),(8,-34),(10,-48),
            (16,-52),(20,-43),(22,-30),(25,-31),(27,-37),(31,-29),(34,-37),(39,-29),
            (46,-31),(49,-28),(55,-26),(57,-31),(60,-33),(62.5,-99)],10)*db(-4.26),.14,.027)
    # Stone at the palace gate. Leave a long breath between the first two plucks.
    v.wind(.0,3.84,(82,594),-39.9,.24,1.29)
    v.gong(.74,-39.1)
    n('bass',.16,38,4.85,-31.7,rise=1.21,fall=.83,bloom=3.)
    n('viola',.16,57,4.83,-34.6,rise=1.51,bloom=2.3,offset=.17)
    p(.79,50,-25.7)
    p(1.94,57,-26.,19,True)
    p(2.84,62,-25.2,34)
    p(3.56,64,-27.3)
    p(3.92,66,-26.,69)
    a(3.98,[45,52,57,62,64],.09,-30.8)
    # 御河。第一道弓弦从水面上升。正大光明以鼓腔和铜声定调。
    b(4.33,2.23,(31,43,55,62),-28.8,.72,.59,1.61)
    b(6.37,2.24,(33,45,52,64),-27.6,.51,.6,2.73)
    a(4.5,[43,50,55,59],.134,-27.3)
    n('harp',6.56,45,2.77,-28.3)
    solo(h,4.46,[(64,.56,-28.3,-19),(69,.92,-26.2,-48),(71,.54,-26.4,-7),
                 (74,.71,-25.9,-36),(71,.41,-26.7,24),(69,1.22,-27.6,12)],'clay',.08)
    n('horn',6.04,57,2.72,-30.,rise=.73,fall=.59,bloom=2.37)
    v.swell(8.51,-37.3,1.12)
    hands(h,5.54,.49,[.49,0,.67,.48,.74,.84],-32.5)
    sweep(h,8.41,.56,-29.8)
    low(h,8.5,38,-23.6,True)
    v.bell(8.5,62,-30.4)
    v.gong(8.5,-34.1)
    b(8.26,2.45,(38,45,54,66),-25.9,.47,.53,1.63)
    b(10.48,2.54,(35,47,54,62),-26.3,.54,.86,-2.5)
    v.brass(8.23,2.56,(38,57,50),-27.8,.51)
    v.brass(10.44,2.39,(None,54,47),-29.5,-3.36)
    a(8.49,[38,45,50,54,57],.079,-26.9)
    a(10.71,[47,54,59,62],.107,-28.1)
    solo(h,8.28,[(69,.67,-26.4,-21),(74,1.07,-25.6,-45),(76,.42,-26.8,-17),
                 (78,.57,-25.7,-9),(76,.48,-26.1,17),(74,1.41,-27.3,31)],'flute',.17)
    solo(h,9.33,[(57,.85,-28.1,-26),(54,.71,-27.4,27),(50,1.82,-29.4,36)],'cellos',.31)
    # 宝座。把远景拉到柱网以内，近处拨弦单独计算首批反射。
    v.chamber(cuts[3],13.,[(13.32,50,-26.4),(14.16,57,-26.8,0.,True),
                          (15.14,62,-26.1,43),(15.76,64,-27.9),(16.41,66,-27.,61)])
    n('cello',12.67,50,4.6,-35.9,rise=1.44,fall=1.29,bloom=-.83)
    n('violins',13.55,69,3.74,-36.9,rise=1.31,fall=1.13,bloom=1.26)
    # 奉三无私。一路的音程改从 B 起步，厅堂外才听见弓尖和蝉。
    b(16.83,2.16,(35,47,54,62),-28.9,.47,.56,1.27)
    b(18.79,2.38,(33,45,52,64),-27.6,.49,.68,2.54)
    a(16.98,[47,54,59],.117,-28.2)
    a(19.02,[45,52,57],.121,-28.1)
    solo(h,16.91,[(59,.73,-28.2,-29),(62,.91,-26.2,-41),(64,.62,-26.9,-9),
                  (66,.56,-26.,-22),(64,1.19,-27.3,22)])
    for j,key in enumerate([47,None,54,59,45,52,None,57]):
        if key:
            n('spic2' if j%2 else 'spic',17.+.5*j+v.u(-.013,.014),key,.79,
              -32.4+j*.29,pan=v.u(.21,.39))
    v.wind(19.84,2.66,(93,723),-38.5,-.21,1.22)
    # 水殿。近岸以小调答句，经过隔扇时收去铜管。
    b(20.82,2.77,(38,45,54,66),-26.8,.49,.71,.67)
    b(23.31,2.85,(31,43,55,59),-28.2,.67,.8,-2.6)
    a(20.99,[38,45,50,54,57,62],.086,-26.4)
    a(23.52,[43,50,55,59],.13,-28.1)
    low(h,21.,38,-26.4)
    v.brass(20.76,2.97,(38,50,None),-30.5,-2.41)
    solo(h,20.93,[(69,.92,-26.8,-37),(74,1.08,-25.9,-51),(76,.51,-27.1,-18),
                  (74,.61,-26.2,12),(71,.83,-26.5,17),(69,.96,-27.1,23)],'flute',.06)
    solo(h,22.32,[(54,.63,-28.,-16),(57,.71,-27.1,-33),(59,.64,-28.,-12),
                  (55,1.29,-29.4,22)],'cellos',.21)
    b(25.81,4.36,(None,47,54,62),-32.6,.88,1.32,-2.52)
    p(26.18,57,-27.,0.,True)
    p(26.86,62,-26.4,46)
    p(27.53,64,-27.6)
    p(28.12,66,-27.,61)
    p(29.12,64,-28.4,0.,True)
    # 莲房。由近至远，先从叶下气泡中带出木管，再引向福海。
    v.bubbles(30.04,33.36,29,-47.9)
    v.wind(29.61,3.55,(285,1842),-40.4,.33,.69,.24)
    b(29.85,3.74,(33,45,52,69),-28.2,1.36,.63,5.9)
    n('horn',30.38,57,3.38,-30.7,rise=.95,bloom=4.29)
    p(30.39,57,-28.)
    p(31.13,62,-27.3,41,True)
    p(31.84,64,-28.)
    a(32.63,[45,52,57,62,64,69,71],.104,-28.)
    v.swell(33.51,-35.7,1.09)
    sweep(h,33.43,.74,-29.7)
    # 福海。将主题放回开阔的高音区。铜管低八度进入，三句错开换气。
    low(h,33.5,38,-23.1,True)
    v.gong(33.5,-33.7,'mf')
    v.bell(33.5,62,-29.1)
    b(33.27,2.75,(38,45,54,66),-25.,.49,.61,1.28)
    b(35.87,2.75,(31,43,55,71),-25.1,.52,.83,-1.52)
    v.brass(33.28,2.83,(38,50,57),-27.9,-.5)
    v.brass(35.74,2.84,(43,55,50),-28.4,-1.45)
    a(33.53,[38,45,50,54,57,62],.062,-26.2)
    a(36.09,[43,50,55,59,62],.088,-27.)
    solo(h,33.25,[(69,.83,-25.9,-43),(74,1.01,-25.1,-39),(76,.46,-26.1,-17),
                  (78,.53,-25.4,-17),(76,.81,-25.6,26),(74,1.51,-26.3,23)])
    solo(h,33.43,[(57,.78,-27.,-26),(62,.98,-26.,-33),(64,.46,-26.7,-16),
                 (66,.56,-26.,-8),(64,.79,-26.7,17),(62,1.59,-26.8,11)],'cellos',.18)
    n('violins',35.73,79,2.98,-28.6,rise=.69,fall=.88,offset=.24,bloom=1.71)
    # 蓬岛至重檐方亭。回低处看水，鼓声从远处起。
    b(38.27,2.47,(35,47,54,62),-28.2,.63,.68,-.72)
    b(40.58,2.02,(31,43,55,59),-29.1,.61,.6,-1.4)
    a(38.54,[47,54,59,62],.101,-28.6)
    p(39.21,66,-26.8,50)
    p(39.91,64,-27.6)
    p(40.83,62,-26.3,21,True)
    p(41.84,57,-28.3)
    b(42.27,2.44,(28,40,55,64),-27.9)
    b(44.58,2.04,(33,45,52,69),-27.,.49,.66,2.27)
    v.gong(42.52,-36.6)
    v.wind(42.11,2.69,(101,680),-40.9,.14,.79)
    a(42.58,[40,47,52,55,59],.137,-28.)
    a(44.98,[45,52,57,62,64],.107,-27.7)
    solo(h,42.39,[(64,.63,-28.1,-27),(69,.72,-26.7,-37),(71,.46,-27.2,-16),
                  (74,.91,-26.,-29),(71,.38,-26.8,22),(69,1.09,-27.2,16)],'clay',.09)
    # 海晏堂与大水法。细雾比落水的声像偏左，折返时留足余响。
    v.wind(46.19,5.94,(1340,7580),-36.3,-.26,1.33,.23)
    v.wind(46.28,6.09,(380,2860),-35.9,.21,2.76,.17)
    v.wind(51.03,5.87,(168,1190),-34.9,-.09,1.96,.21)
    v.wind(51.22,5.65,(1170,6420),-36.8,.26,1.63,.29)
    v.bubbles(46.58,51.55,189,-44.7)
    v.bubbles(51.54,56.71,263,-43.6)
    b(46.34,2.67,(35,47,54,62),-27.3,.48,.54,1.11)
    b(48.87,2.76,(33,45,52,64),-26.5,.46,.53,2.73)
    v.brass(48.83,2.87,(45,57,None),-28.9,2.75)
    solo(h,46.4,[(59,.72,-27.8,-31),(62,1.02,-25.9,-34),(64,.49,-27.,-14),
                 (66,.79,-26.8,-13),(69,.97,-25.7,-37),(71,.83,-26.3,-7)])
    hands(h,46.51,.417,[1,.37,0,.61,.54,.39,1,0,.48,.64,.75,.88],-29.3)
    low(h,46.5,35,-26.2)
    v.swell(51.5,-35.8)
    sweep(h,51.38,.6,-29.1)
    b(51.26,2.83,(38,45,54,66),-25.3,.43,.68,1.38)
    b(53.87,2.71,(31,43,55,71),-25.8,.58,.85,-1.66)
    v.brass(51.21,2.82,(38,57,50),-27.2,-.45)
    v.brass(53.78,2.58,(43,55,50),-28.3,-.95)
    v.gong(51.5,-34.1,'mf')
    v.bell(51.5,62,-29.2)
    low(h,51.5,38,-23.4,True)
    a(51.49,[38,45,50,54,57,62],.071,-26.3)
    a(54.08,[43,50,55,59],.096,-27.1)
    solo(h,51.31,[(69,.81,-26.3,-27),(74,.97,-25.6,-29),(76,.48,-26.8,-17),
                  (78,.69,-26.2,-17),(76,.43,-26.7,22),(74,1.15,-25.8,9),
                  (71,.61,-26.6,21),(69,1.52,-27.7,12)],'flute',.14)
    n('violins',51.27,74,2.89,-29.6,rise=.64,fall=.57,offset=.35,bloom=1.39)
    n('violins',53.99,71,2.71,-28.8,rise=.67,fall=.74,offset=.23,bloom=-1.34)
    # 暮舟。鼓和金属声消退，独奏与筝把主音交给水。
    b(56.19,2.39,(33,45,52,64),-28.7,.7,.74,-2.2)
    b(58.51,3.33,(38,45,54,62),-30.2,.85,1.13,-3.3)
    v.wind(57.43,3.78,(123,785),-41.6,-.22,1.47)
    a(58.75,[38,45,50],.13,-29.)
    p(56.71,69,-27.6,0.,True)
    p(57.53,66,-27.8,51)
    p(58.03,64,-28.6)
    p(58.83,62,-26.7,27,True)
    p(60.03,57,-29.)
    solo(h,57.61,[(57,.66,-30.2,-22),(62,1.37,-29.2,-33),(57,1.79,-31.,19)])
    return [(0,.42),(3.47,-.23),(4.57,.16),(8.07,-.69),(8.79,.18),
            (12.87,-.61),(14.04,-.91),(16.89,-.26),(21.14,.15),(25.93,-.67),
            (30.,-.39),(31.86,.06),(33.14,-1.26),(33.83,.55),(36.24,.69),
            (38.61,-.03),(42.34,-.35),(46.47,.14),(50.98,-.68),(51.74,.49),
            (54.21,.73),(56.34,-.23),(59.23,.04),(62.5,-.41)]


def master(reel,h,moves,target,check):
    """Loudness-match each performance, with stereo linked look-ahead and fresh AAC proof."""
    length=o.N
    sec=length/S
    x=filt(h.space(),30,'highpass')
    side=filt((x[:,0]-x[:,1])*.5,128)
    x[:,0]-=.8*side
    x[:,1]+=.8*side
    t=np.arange(length)/S
    x*=db(np.interp(t,*zip(*moves)))[:,None]
    x*=(ramp(t/.17)*ramp((sec-.12-t)/(1.44 if sec<40 else 1.9)))[:,None]
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as d:
        trial=Path(d)/'mix.wav'
        aac=Path(d)/'mix.m4a'
        o.encode(trial,x)
        before=o.measure(trial)
        aim={'lakeside':-16.93,'springs':-16.45,'itinerary':-16.31}[reel]
        x*=db(aim-before['i'])
        peak=ndimage.maximum_filter1d(np.abs(x).max(1),round(.13*S),origin=round(.053*S))
        gain=np.minimum(1.,db(-2.25)/np.maximum(peak,1e-6))
        x*=ndimage.uniform_filter1d(gain,round(.018*S))[:,None]
        assert np.isfinite(x).all() and not x[-4800:].any()
        print('Before',before,'maximum peak trim',round(float(-20*np.log10(gain.min())),3))
        o.encode(trial,x)
        stats=o.measure(trial)
        print('PCM',stats,'samples',length,'frames',length//2000,flush=True)
        subprocess.run([*cmd,'-i',str(trial),'-c:a','aac','-b:a','256k',str(aac)],check=True)
        proof=o.measure(aac)
        print('AAC 256k',proof,flush=True)
        decode=lambda f:np.frombuffer(subprocess.check_output(
            [*cmd,'-i',str(f),'-f','f32le','-']),'<f4').reshape(-1,2)
        ref=decode(trial)
        y=decode(aac)
        assert ref.shape==(length,2) and 0<=len(y)-length<1024
        assert abs(stats['i']-aim)<.66 and stats['tp']<=-1.84 and proof['tp']<=-1.49
        print('Stereo correlation',round(float(np.corrcoef(ref.T)[0,1]),3),
              'fold-down gain',round(float(20*np.log10(rms(ref.mean(1))/rms(ref))),2))
        i=0
        for cut in cue_sheet(reel):
            j=i+round(cut[1]*S)
            music=ref[i:j]
            rho=np.corrcoef(music.mean(1),y[i:j].mean(1))[0,1]
            assert rho>.99
            print(f'{i/S:5.1f}-{j/S:5.1f}   {cut[0]}   RMS {20*np.log10(rms(music)):5.1f}',
                  f'peak {20*np.log10(np.max(np.abs(music))):5.1f}   AAC correlation {rho:.6f}')
            i=j
        print('SHA256',hashlib.sha256(trial.read_bytes()).hexdigest(),flush=True)
        if check:
            if not np.array_equal(ref,decode(target)):
                raise ValueError(f'PCM does not match {target}')
            print(f'Matched all {length} stereo PCM sample frames.')
        else:
            trial.replace(target)


def render(reel,target,check=False):
    cuts=cue_sheet(reel)
    saved=o.N
    try:
        o.N=round(S*sum(c[1] for c in cuts))
        o.cache.mkdir(exist_ok=True,parents=True)
        for repo,fmt,notes in o.BANK.values():
            for _,stem,_,uid in notes:
                o.prepare((repo,fmt.format(stem),uid))
        hall=o.Hall()
        performance={'lakeside':lakeside,'springs':springs,'itinerary':itinerary}
        print('Scoring',CUES[reel][0],flush=True)
        curve=performance[reel](Players(hall),cuts)
        master(reel,hall,curve,target,check)
    finally:
        o.N=saved


def check_picture(cuts,title,decoded,expected):
    # These moving-camera films have no intentional black frames or holds.
    # Use the exact decoded frame dimensions and limited-range YUV420P.
    lines=decoded.splitlines()
    w,h=map(int,next(x.split()[-1] for x in lines if x.startswith(b'#dimensions')).split(b'x'))
    n=w*h
    black=hashlib.md5(bytes([16])*n+bytes([128])*(n//2),usedforsecurity=False).hexdigest().encode()
    hashes=[line.split(b',')[-1].strip() for line in lines if not line.startswith(b'#')]
    print('Decoded frames',len(hashes),'distinct',len(set(hashes)),flush=True)
    if len(hashes)!=expected or len(set(hashes))!=expected or black in hashes:
        seen=set();start=0;faults=[]
        for shot,(name,duration,*_) in enumerate(cuts,1):
            end=start+round(24*duration)
            bad=[]
            for i,md in enumerate(hashes[start:end],start):
                if md in seen or md==black:bad.append(i)
                seen.add(md)
            if bad:faults.append(f'{shot:02} {name} frames {bad[0]}..{bad[-1]} ({len(bad)} defective)')
            start=end
        raise ValueError(f'Incorrect number of distinct frames or black frame in {title}: '
                         f'{len(hashes)}/{expected}. '+', '.join(faults))


def join(reel,wav):
    """Use only the numbered camera takes. Reject gaps before creating a new print."""
    cuts=cue_sheet(reel)
    work=root/'.work'/reel
    names=[f'{i:02d}.mp4' for i in range(1,len(cuts)+1)]
    missing=[s for s in names if not (work/s).is_file()]
    if missing:
        raise FileNotFoundError(f'{work} missing {", ".join(missing)}')
    expected=round(sum(c[1] for c in cuts)*24)
    raw=subprocess.check_output([*cmd,'-i',str(wav),'-ar','48000','-ac','2','-f','s24le','-'])
    if len(raw)!=expected*2000*6:
        raise ValueError(f'Unexpected audio duration in {wav}')
    manifest=work/'sequence.txt'
    manifest.write_text(''.join(f"file '{n}'\n" for n in names))
    title=CUES[reel][0]
    desc=('Blender meshes / WebGL2. Original score. VSCO 2 CE and VCSL instruments (CC0). '
          'Field recordings: Dsw4 Waves.ogg PD, Ngguls 蝉鸣.ogg CC0, Wikimedia Commons.')
    with tempfile.TemporaryDirectory(dir=work) as d:
        movie=Path(d)/'master.mp4'
        subprocess.run([*cmd,'-f','concat','-safe','1','-i',str(manifest),'-i',str(wav),
                        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k',
                        '-metadata',f'title={title}','-metadata',f'comment={desc}',
                        '-movflags','+faststart',str(movie)],check=True)
        decoded=subprocess.check_output([*cmd,'-threads','1','-filter_threads','1','-i',str(movie),
                    '-map','0:v:0','-vf','scale=240:-2','-pix_fmt','yuv420p','-fps_mode','passthrough',
                    '-threads','1','-f','framemd5','-'])
        check_picture(cuts,title,decoded,expected)
        audio=subprocess.check_output([*cmd,'-i',str(movie),'-map','0:a:0','-f','s16le',
                                       '-ar','48000','-ac','2','-'])
        if not 0<=len(audio)//4-expected*2000<1024:
            raise ValueError(f'AAC duration mismatch in {title}')
        movie.replace(root/'gallery'/(title+'.mp4'))


def main():
    p=argparse.ArgumentParser(description='影像志配乐与合成')
    film=p.add_mutually_exclusive_group()
    film.add_argument('--water',action='store_true',help='水殿')
    film.add_argument('--springs',action='store_true',help='听泉')
    action=p.add_mutually_exclusive_group()
    action.add_argument('--audio',action='store_true',help='只渲染配乐及环境声')
    action.add_argument('--join',action='store_true',help='用现有全部分镜和混音组接影片')
    action.add_argument('--check',action='store_true',help='重演音乐，逐采样复核原混音')
    args=p.parse_args()
    reel='springs' if args.springs else 'lakeside' if args.water else 'itinerary'
    work=root/'.work'/reel
    wav=(work.parent if args.water else work)/'mix.wav'
    if not args.join:
        render(reel,wav,args.check)
    if not args.audio and not args.check:
        join(reel,wav)


if __name__=='__main__':
    main()
