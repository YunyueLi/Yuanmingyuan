# SPDX-License-Identifier: GPL-3.0-or-later
"""《圆明园》90 秒横屏版。原创器乐谱、分镜拟音、厅堂响应和立体声母带。

从项目根目录运行 python source/overture.py 。全部文件按自身路径定位。
"""
from __future__ import annotations

import concurrent.futures
import functools
import hashlib
import json
import subprocess
import urllib.parse
import warnings

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

from ambience import cmd, rate, read, root

cache = root / '.work' / 'score'
output = root / '.work' / 'premiere' / 'score.wav'
S = rate
N = 90*S
TAU = 2*np.pi
REPOS = ['VSCO-2-CE/440300901dfe9275fd84e0b7763af1f8443ae62e',
         'VCSL/c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e']
# 每个声部记录仓库、路径、原始录音的 MIDI 键位、音准修正值和原文件 Git 对象摘要。
BANK = {
    'violin': (0, 'Strings/Violin Section/susVib/VlnEns_susVib_{}_v1.wav', [
        (57, 'A2', 0, 'b86c2e7000da2a80466196acca2ddbdf6cf83fe8'),
        (62, 'D3', 0, 'e47f9a53d487475fb049039ca7846e11c1ff830a'),
        (66, 'F#3', 0, '996ca7e6b1d9541d2f2fd7f53ba88294693893e7'),
        (69, 'A3', -4, 'ec84b89a4b93ecdc7e23d0c023b897b6f151bca7'),
        (72, 'C4', 0, '6d81fcafba04ca992a8b85665a56e60337929ce0'),
    ]),
    'violins': (0, 'Strings/Violin Section/susVib/VlnEns_susVib_{}_v2.wav', [
        (59, 'B2', 0, '4f54ea9180f4c11ec3d0e92f556003be59cb0f0c'),
        (66, 'F#3', 0, '33a19df9d89a5dbb174b9f72e6ae79a07327b2b6'),
        (69, 'A3', 0, '401653718e521b65712da594a53d22184f4a207a'),
        (76, 'E4', 0, '2c33cc296b9b3654fd08fc9e9887042eabee738d'),
    ]),
    'viola': (0, 'Strings/Viola Section/susvib/ViolaEns_susvib_{}_v1_1.wav', [
        (48, 'C2', 0, 'b1cfb66c1ab03bdb9adac7e347b427bc61524b94'),
        (52, 'E2', 0, '6401156b3518b6f39e95fdaefc74cc814d6aceb2'),
        (55, 'G2', 0, '7c6dbafbe1f5de539b5861515f1bf39987e354cb'),
    ]),
    'cello': (0, 'Strings/Cello Section/susvib/susvib_{}_v1_1.wav', [
        (40, 'E1', 0, 'fcd27d29a8c0d520539cef6aad659bf9006ae730'),
        (43, 'G1', 0, '42a2731d11a4749c3026f0618e21a8c9370c2024'),
        (47, 'B1', 0, 'd6a4a2d1a688c6ccb4e1e1a56b878c9c93df468b'),
        (50, 'D2', 0, '8076f809d4f6a8057f3835e12d22751a25e39252'),
    ]),
    'cellos': (0, 'Strings/Cello Section/susvib/susvib_{}_v3_1.wav', [
        (50, 'D2', 0, 'fdb46242bb68876ad275b9b8ed10c4b8508b9292'),
        (53, 'F2', 0, 'a384e84a342ab9be12ca55b92c845a3c351b75bf'),
    ]),
    'bass': (0, 'Strings/Solo Contrabass/SusNV/BKCtbss_SusNV_{}_v1_rr1.wav', [
        (28, 'E0', 0, '3ec46c827e37588c7f5eed288055e85b75171a08'),
        (31, 'G0', 0, '1a0f1864681c12fbc9a0dd8ca118754e95bb20c6'),
        (36, 'C1', 0, 'e8b4cd7952603319926b7ad8d1ac363c07f61a67'),
    ]),
    'spic': (0, 'Strings/Cello Section/spic/spic_{}_v1_RR1.wav', [
        (43, 'G1', 0, '48331d770d78700e7681f681e99876531a07ce99'),
        (47, 'B1', -13, 'fdecb0155c8203ab685159463ed1bd64f853e98f'),
        (50, 'D2', -5, 'd5424a07cdfa0213020f9d9b042baf25adca8e93'),
        (53, 'F2', -5, '0e2f2654ecdedcf68f9c1b87985025fac5443a9d'),
        (57, 'A2', 0, '01ed4d069a05a5077d0744c08db9af7c152702a6'),
    ]),
    'spic2': (0, 'Strings/Cello Section/spic/spic_{}_v1_RR2.wav', [
        (43, 'G1', -6, 'dc77aef2b1562bbf2e7cbf7ce886fe94b32647d3'),
        (47, 'B1', 0, '6e4aec99a9c0d7ae0304e9074f9892fd038c28e1'),
        (50, 'D2', -11, '2257d013d9bef0761c28418069e69a95b7601486'),
        (53, 'F2', 7, 'b3a928c5183452964d7924dce232e30d671354f5'),
        (57, 'A2', 0, '5ab7f2a2748a9c2c5544339393e04e2a15a12405'),
    ]),
    'flute': (0, 'Woodwinds/Flute/expvib/LDFlute_expvib_{}_v1_1.wav', [
        (60, 'C3', -12, '7ad5ee7616fa365c824764750947cd1c824858ff'),
        (64, 'E3', 0, 'f5d3a85a9a3f656a8c57cd4ef0c1da1bfa701483'),
        (69, 'A3', 0, '5227a2e44dcafb78d9d265c6ccc5b2dd30627b8f'),
        (72, 'C4', 0, 'd0b324d952d80520a7201cf22ccc17891def64b7'),
        (76, 'E4', 0, 'f6fd2ab0aa0d9172a2124ef323c8d991bd2803ad'),
    ]),
    'pipe': (0, 'Woodwinds/Flute/susNV/LDFlute_susNV_{}_v1_1.wav', [
        (60, 'C3', -4, 'ac3b6e4b90480a5a64798c2c399f16ea95754015'),
        (64, 'E3', 0, '7a921854e39f8addf99a4dc8e4b3f27e187142c2'),
        (69, 'A3', 0, 'b690a4d0006b73699176dd2fab82a9249966e33b'),
        (72, 'C4', 0, 'ea9cc7ff40975e8d3917c6e8fa13f67167e142f2'),
        (76, 'E4', 0, '3f351c4623be881464381ac8de2c3cfef99ac646'),
    ]),
    'horn': (0, 'Brass/F Horn/sus/MOHorn_sus_{}_v1_1.wav', [
        (50, 'D2', 0, 'e63cadc76d2b3e56ee26ad558e52fd633cc8c4b1'),
        (53, 'F2', 0, '90c68f7833a7aa2325dea7159aad8af4c9b13a76'),
        (57, 'A2', 0, 'd358aadfb3bb1e0f28ab742d96f5418dc750057b'),
    ]),
    'harp': (0, 'Strings/Harp/KSHarp_{}_mf.wav', [
        (38, 'D2', -9, '2a9d5a18ceb32459a29995a4e68e06c8f78dff5d'),
        (45, 'A2', -8, '265383d75cb23b2882ca297e6c50908e3ec8247a'),
        (48, 'C3', -3, '20e91e167e86132bb16601f682c90444779d8a23'),
        (52, 'E3', -7, '5c6c7410ae0ff7800214931f9db9a7f52db5987e'),
        (55, 'G3', -9, 'a2f7fcc2bce81d039d9c0c529a94159f589f36e1'),
        (59, 'B3', -12, '8d06cd55bc871d19f25a2bb1b56c7a567aabbc6b'),
        (62, 'D4', -12, '342eec5072e2c0a7fb7cb03b6f5b46d84ed6ac69'),
        (69, 'A4', -10, 'acbece38a84e886cb5516e0f29d6ff5d38900fe1'),
        (72, 'C5', -10, '748b4b1366616972c2a22e81fc48a86178801c45'),
    ]),
    'tranh': (1, 'Chordophones/Zithers/Dan Tranh/Normal/{}_mf_1.wav', [
        (49, 'C#2', 2, 'a1149fe3bfb40f2eeb48f0446838e2f74e3ed9a2'),
        (56, 'G#2', 1, '16381275397d502c2e6fe39332833edc76901a2e'),
        (59, 'b2', -6, '09f91f6c04c3e72246d53306a63e9b058459cc39'),
        (61, 'C#3', 37, '5de823f46738c786c38eb7d4e2283071f39c85cd'),
        (63, 'D#3', 1, '8b01444bac5a0cbf64446e37743ad05615eba74f'),
        (66, 'F#3', -11, '53f157cf6f92096d5fa5b2c53de59e487e50d335'),
        (71, 'B3', 0, '5f5277c2ca02e9d109422003610162a5c5b6ac43'),
    ]),
    'vib': (1, 'Chordophones/Zithers/Dan Tranh/Vibrato/{}_vib_mf_1.wav', [
        (56, 'G#2', 42, '9c39c2f374160d2f0f0e367762fe9ac1fda664e7'),
        (59, 'B2', 18, '9a19e22ce5a8b80f1f4cdfb32e54d2f645c691c0'),
        (61, 'C#3', 7, 'e589818ebf13ae59dce9f36223e1fca13cc7a025'),
        (63, 'D#3', 23, '5555966a4b4af705c9479eb6965332b51d6780ff'),
        (68, 'G#3', 23, '282a50da698f1541f56133770de85e3aa259e679'),
    ]),
    'perc': (0, '{}', [
        ('bdrum_mp_1', 'VSCO 1 Percussion/drums/bass/bdrum_mp_1.wav', 0, '1d690132e16409909bd14ea4ac7406a66da5eb4f'),
        ('bdrum_f_1', 'VSCO 1 Percussion/drums/bass/bdrum_f_1.wav', 0, '73c4f779f59b275b34888b0025bb0b88b3363959'),
        ('EthnicLargeMallet_hit_mf_1', 'VSCO 1 Percussion/drums/other/ethnic/giant/mallet/EthnicLargeMallet_hit_mf_1.wav', 0, '6b95580097529fda92d6ad3c9052235f13e5a8ab'),
        ('gong_hit_pp', 'VSCO 1 Percussion/varMetal/Gong/gong_hit_pp.wav', 0, 'c67499879c0d94c5f4a0f8c83e7e0abed3ac2c45'),
        ('gong_hit_p', 'VSCO 1 Percussion/varMetal/Gong/gong_hit_p.wav', 0, 'c4d00a19cea93f64606b5e8107907997a16f5e41'),
        ('susp_hit_softmall_p', 'VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_p.wav', 0, '40cd4622fc2c53e44580e0ee963bb6b719fcc9a3'),
        ('susp_hit_softmall_roll2_cresc', 'VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_roll2_cresc.wav', 0, '36232dc58de4b92e8399133dc640ada927d4c64b'),
    ]),
    'bells': (1, 'Idiophones/Struck Idiophones/Hand Bells, Nepalese/{}.wav', [
        ('HB_2', 'HB_2', 0, 'f868c3fbb14b53adf733e4dff505f057b433fc25'),
        ('HB_3', 'HB_3', 0, '298fb36d32c2b230cd75fb442c5392effd65b218'),
    ]),
}


def prepare(item):
    origin, path, uid = item
    target = cache / (uid+'.wav')

    def verified(file):
        if not file.exists():
            return False
        data = file.read_bytes()
        header = f'blob {len(data)}\0'.encode()
        return hashlib.sha1(header+data).hexdigest() == uid

    if not verified(target):
        url = 'https://raw.githubusercontent.com/sgossner/'+REPOS[origin]+'/'+urllib.parse.quote(path)
        partial = target.with_suffix('.part')
        subprocess.run(['curl', '-fsSL', '--retry', '4', '--max-time', '90', url,
                        '-o', str(partial)], check=True)
        if not verified(partial):
            raise ValueError(f'音源文件校验失败 {path}')
        partial.replace(target)


def db(power):
    return np.power(10., power/20)


def filt(x, hz, kind='lowpass', n=2):
    return signal.sosfilt(signal.butter(n, hz, btype=kind, output='sos', fs=S), x, axis=0).astype('f')


def ramp(t):
    return .5-.5*np.cos(np.pi*np.clip(t, 0., 1.))


def pan_gains(p):
    return np.array([(1-p)**.5, (1+p)**.5], 'f')


def rms(x):
    return np.sqrt(np.mean(x*x)+1e-15)


def strongest(x, n=S//12):
    frames = max(1, len(x)//n)
    if len(x)<n:
        return rms(x)
    return np.mean((x[:n*frames]**2).reshape(frames, -1), 1).max()**.5+1e-9


@functools.lru_cache(maxsize=16)
def sample(uid):
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', category=wavfile.WavFileWarning)
        sr, x = wavfile.read(cache / (uid+'.wav'))
    if x.ndim == 1:
        x = x[:, None]
    x = x.astype('f')
    x /= abs(x).max()
    # Trim just the silent lead-in, retaining the wood, breath or bow before the note.
    start = np.argmax(abs(x).max(1)>.025)
    return sr, x[max(0, start-round(sr*.026)):]


SEATS = {
    # pan, send, half-cosine attack and release, top end, stereo width
    'violin': (-.46, .48, .49, .42, 9250, .67),
    'violins': (-.24, .52, .38, .37, 8900, .74),
    'viola': (.25, .47, .48, .44, 8300, .66),
    'cello': (.41, .46, .43, .40, 7300, .68),
    'cellos': (.19, .49, .32, .36, 7450, .75),
    'bass': (.055, .20, .46, .43, 4000, .31),
    'spic': (.28, .47, .014, .070, 7400, .73),
    'spic2': (.30, .47, .014, .070, 7500, .73),
    'flute': (.11, .63, .20, .22, 11200, .42),
    'pipe': (.13, .59, .12, .16, 11700, .44),
    'horn': (-.23, .64, .43, .53, 5400, .57),
    'harp': (.29, .48, .004, .27, 9900, .68),
    'tranh': (-.22, .44, .001, .12, 8900, .54),
    'vib': (-.24, .47, .001, .12, 9200, .54),
    'perc': (.04, .52, .003, .64, 13000, .84),
    'bells': (-.17, .44, .002, .17, 15000, .82),
}


class Hall:
    def __init__(self):
        self.seed = np.random.default_rng(1860)
        self.dry = np.zeros((N, 2), 'f')
        self.send = np.zeros((N, 2), 'f')
        self.finger = np.zeros(N, 'f')

    def route(self, at, sound, pan=0., send=0., width=1.):
        start = round(at*S)
        x = sound[max(0, -start):N-start]
        if x.ndim == 1:
            x = x[:, None]
        if width < 1 and x.shape[1] == 2:
            x = (1-width)*x.mean(1, keepdims=True)+width*x
        x = x*pan_gains(pan)
        dest = slice(max(0, start), max(0, start)+len(x))
        self.dry[dest] += x
        if send:
            self.send[dest] += send*x

    def note(self, inst, at, key, duration, level, *, pan=None, rise=None, fall=None,
             bend=(), bloom=0., send=None, shift=0., offset=0., cutoff=None):
        # A pitch contour uses seconds from attack and cents from the score.
        p, fx, attack, release, top, width = SEATS[inst]
        attack = rise if rise is not None else attack
        release = fall if fall is not None else release
        take = BANK[inst][2]
        if isinstance(key, str):
            pitch, name, cents, uid = next(r for r in take if r[0] == key)
        else:
            pitch, name, cents, uid = min(take, key=lambda r: abs(r[0]-key))
            shift += key-pitch-cents/100+self.seed.uniform(-.023, .023)
        sr, raw = sample(uid)
        speed = sr/S*2**(shift/12)
        n = min(round(duration*S), int((len(raw)-sr*offset)/speed))
        t = np.arange(n, dtype='d')/S
        if bend:
            hz = np.interp(t, *zip(*bend))
            pos = np.cumsum(speed*2**(hz/1200))
        else:
            pos = t*(speed*S)
        pos += sr*offset
        # Third-order interpolation avoids losing the high harmonics of the transient.
        x = np.empty((n, raw.shape[1]), 'f')
        for i in range(raw.shape[1]):
            x[:, i] = ndimage.map_coordinates(raw[:int(pos[-1])+16, i], pos[None], order=3)
        x = filt(x, cutoff or top)
        norm = strongest(x)
        edge = ramp(t/min(attack, n/S*.49))*ramp((t[-1]-t)/min(release, n/S*.48))
        if bloom:
            edge *= db(bloom*(t/t[-1]-(1 if bloom>0 else 0)))
        x *= (edge*(db(level)/norm))[:, None]
        if inst in ('vib', 'tranh') and (22.5<at<26 or 30<at<34):
            start = round(at*S)
            self.finger[start:start+len(x)] += x.mean(1)
            fx *= .47
        self.route(at, x, p if pan is None else pan, fx if send is None else send, width)

    def interior(self, at, shot, source, walls, returns, rt):
        """First-order images of the close strings. Camera motion interpolates each echo.

        Only the plucked motif gets this perspective. The orchestra keeps its stage.
        The bounds match gate.py and zhengda.py, the decay and losses are art direction.
        """
        _, span, a, b, *_ = shot
        start = round(at*S)
        stop = round((at+span)*S)
        t = np.arange(stop-start)/S
        u = ramp(t/span)
        ear = np.array(a[:3])[:, None]+np.subtract(b[:3], a[:3])[:, None]*u
        pos = np.asarray(source, dtype='d')[:, None]
        direct = np.linalg.norm(ear-pos, axis=0)
        feed = self.finger[start:stop]*ramp(t/.24)*ramp((span-t)/.40)
        feed = filt(feed, 8700)
        # The two open ends of the entrance have zero reflectivity.
        for i, (surface, reflect) in enumerate(zip(walls, returns)):
            if not reflect:
                continue
            image = pos.copy()
            image[i//2] = 2*surface-image[i//2]
            distance = np.linalg.norm(image-ear, axis=0)
            echo = np.interp(t-(distance-direct)/343., t, feed, left=0.)
            echo *= reflect*(direct+.6)/(distance+.6)
            p = (image[0]-ear[0])/distance*.79
            self.dry[start:stop, 0] += np.sqrt(1.-p)*echo
            self.dry[start:stop, 1] += np.sqrt(1.+p)*echo
        late = np.arange(round(S*rt))/S
        rng = np.random.default_rng(round(at*97))
        for channel in (0, 1):
            spread = rng.standard_normal(len(late))*ramp((late-.028)/.048)*np.exp(-6.91*late/rt)
            impulse = filt(spread/np.linalg.norm(spread), 4800)
            tail = signal.oaconvolve(feed, impulse)
            self.dry[start:start+len(tail), channel] += tail*(.29 if rt>1. else .18)

    def space(self):
        # Independent early reflections for each ear, followed by frequency-dependent tails.
        mix = self.dry.copy()
        ir_rng = np.random.default_rng(927)
        t = np.arange(round(S*4.2), dtype='d')/S
        direct = self.send
        for i in (0, 1):
            response = np.zeros(len(t), 'f')
            for lag, gain in zip((.025, .036, .049, .053, .071, .094), (.40, .28, -.29, .20, .18, -.16)):
                response[round((lag+ir_rng.uniform(-.004, .004))*S)] = gain
            tail = np.zeros(len(t), 'f')
            for top, seconds, strength in [(1250, 3.9, .84), (4900, 3.1, .81), (14500, 1.9, .45)]:
                noise = ir_rng.normal(size=len(t))
                diffuse = noise*np.exp(-6.91*t/seconds)*ramp((t-.039)/.096)
                tail += filt(diffuse/np.linalg.norm(diffuse)*strength, top)
            ir = filt(response+tail, 112, 'highpass')
            bus = .78*direct[:, i]+.37*direct[:, 1-i]
            mix[:, i] += signal.oaconvolve(bus, ir)[:N]
        return mix


def music(hall):
    n = hall.note
    rand = hall.seed.uniform

    def line(inst, notes, **args):
        for t, midi, dur, vel in notes:
            n(inst, t, midi, dur, vel, **args)

    def pick(t, key, level, length=2.9, press=0, vib=False):
        curve = ()
        if press:
            curve = [(0, -press), (.046, -press*.97), (.136, -press*.32),
                     (.21, 5), (.31, 1), (.46, 0)]
        n('vib' if vib else 'tranh', t, key, length, level, bend=curve,
          pan=rand(-.28, -.18), cutoff=rand(7600, 10100))

    def harp(t, key, vel, dur=3.1, **kwargs):
        n('harp', t, key, dur, vel, **kwargs)

    def stroke(t, notes, delay, vel, dur=2.8):
        for i, key in enumerate(notes):
            harp(t+i*delay+rand(-.011, .011), key, vel-i*.93+rand(-.9, .9), dur)

    def breath(t, *notes):
        # Written note transitions overlap for a short connected phrase.
        for midi, beats, vol, cents in notes:
            amount = .12 if beats > .44 else .061
            curve = [(0, cents), (.035, cents*.84), (amount, 3), (amount+.08, 0)] if cents else ()
            n('flute' if beats>.9 else 'pipe', t, midi, beats+amount,
              vol, rise=min(.23, beats*.31), fall=min(.36, beats*.42),
              bend=curve, bloom=-1.35 if beats>1 else 0.)
            t += beats

    def veil(t, length, vol, harmony, growth=0., attack=.55, release=.67):
        # Four independently bowed voices: bass, cello, viola, first violins.
        for key, inst, balance in zip(harmony, ('bass', 'cello', 'viola', 'violin'),
                                      (-.6, 0., -1.6, -2.3)):
            if key is None:
                continue
            n(inst, t+rand(-.09, .045), key, length+rand(.21, .35),
              vol+balance+rand(-.65, .6), rise=attack*rand(.78, 1.14),
              fall=release*rand(.85, 1.16), bloom=growth, offset=rand(.04, .30))

    def drum(t, vol, strong=False):
        n('perc', t-.062, 'bdrum_f_1' if strong else 'bdrum_mp_1',
          3.4, vol, shift=rand(-5.7, -4.6), pan=.03, send=.52, cutoff=5100)

    def roll(t, level, pitch):
        speed = 2**(pitch/12)
        n('perc', t-3.70/speed, 'susp_hit_softmall_roll2_cresc', 6.7/speed,
          level, shift=pitch, pan=-.43, rise=.46, fall=.99, cutoff=11200)

    # 檐下。先听见风铎。乐音从铜声衰减中的 A 和 E 接过来。
    n('viola', 1.89, 57, 5.54, -39, rise=1.91, fall=1.49, bloom=4.)
    n('cello', 2.74, 50, 5.68, -34, rise=1.69, fall=1.46, bloom=2.)
    harp(4.32, 38, -31, 5.20)
    pick(4.62, 57, -26, 2.06)
    pick(5.82, 62, -24.5, 2.14, 27, True)
    pick(6.68, 64, -26, 2.24)
    pick(7.09, 66, -25.5, 2.32, 84)
    pick(8.29, 64, -27.1, 2.21, 0, True)
    harp(8.78, 47, -31)
    veil(7.19, 3.35, -34, (None, 47, 54, 62), 1.5, 1.28, .74)
    breath(8.98, (69, 1.59, -29, -23), (71, .51, -28, -20), (69, .45, -29, 12),
           (66, .99, -28, 0), (64, .78, -28, 14))
    veil(10.22, 3.41, -29, (33, 45, 52, 64), 7., 1.41, .58)
    n('violins', 10.91, 69, 2.83, -30, bloom=9., rise=1.16)
    roll(13.42, -39.5, -2.1)
    stroke(12.82, (45, 52, 57, 62, 64, 69, 71), .094, -31.1)

    # 湖山展开。首句从拨弦转给长笛，弦乐从低音向外扩张。
    drum(13.50, -21.8)
    n('perc', 13.43, 'gong_hit_pp', 6.9, -33, shift=.35, pan=.36, fall=2.5)
    veil(13.25, 2.94, -25.7, (38, 45, 54, 69), 1.5, .45, .71)
    veil(15.99, 3.03, -27.0, (31, 43, 55, 71), -1.2, .65, .70)
    n('horn', 13.17, 50, 4.63, -28, bloom=-3., rise=.84, fall=1.08)
    line('violins', [(13.29, 66, 2.98, -29.6), (16., 62, 3.41, -30)])
    stroke(13.48, (38, 45, 50, 54, 57), .053, -26.4)
    breath(13.48, (69, .86, -25.8, -33), (74, 1.28, -25.4, -47),
           (76, .50, -26.7, -5), (74, .29, -27.5, 7), (71, 1.14, -26.3, 18),
           (69, 1.66, -26.1, -11))
    harp(16.17, 43, -28.6)
    pick(17.56, 62, -28)
    pick(18.26, 59, -26.8, 1.41, 33, True)
    pick(18.77, 57, -28.6)

    # 门、桥与殿。内声部逆行，木槌在远处为长线条分句。
    veil(18.86, 4.18, -27.1, (35, 47, 54, 62), 1.7)
    veil(22.84, 3.22, -27.7, (31, 43, 50, 59), 2.2)
    veil(25.83, 2.15, -25.6, (33, 45, 52, 62), 1.9, .41, .51)
    veil(27.77, 2.45, -26.5, (38, 45, 54, 62), -3.8, .38, .80)
    for t, key in ((19., 35), (21., 42), (23., 43), (24.43, 50), (26., 45), (28., 38)):
        harp(t, key, -26.8)
    drum(19, -26.2)
    drum(26, -23.5)
    line('cellos', [(18.89, 54, 1.58, -26.9), (20.23, 57, .83, -28.3),
                    (20.82, 59, 2.28, -27.8), (22.82, 62, 1.83, -27.3),
                    (24.34, 59, .88, -27.4), (25., 57, 1.58, -28.1)], pan=.13)
    line('horn', [(25.70, 57, 2.34, -28.), (27.61, 54, 2.37, -28.5)])
    n('violin', 21.1, 66, 2.48, -32, bloom=5.)
    pick(22.87, 71, -30)
    pick(23.56, 69, -28.2, 1.92, 0, True)
    pick(24.33, 66, -26.8)
    pick(24.98, 64, -27.3)
    pick(25.29, 62, -26.9, 1.95, 16, True)
    breath(25.93, (64, .92, -28., -18), (69, .89, -27.4, -21),
           (66, .59, -27.3, 0), (64, .34, -28.5, 12), (62, 1.27, -28, 4))

    # 殿内。停掉低音脉动，空出一拍让近距离弦音和指触清楚可闻。
    n('cello', 29.55, 50, 5.32, -36.4, rise=1.38, fall=1.50)
    n('violin', 30.26, 69, 5.14, -39.4, rise=1.34, fall=1.33)
    pick(30.63, 50, -26, 3.35)
    pick(31.26, 57, -27, 2.43, 0, True)
    pick(32.30, 62, -26.5, 2.01)
    pick(32.94, 64, -27, 2.24, 46, True)
    pick(34.12, 57, -26.7, 2.34, 0)
    harp(34.98, 54, -30.3)
    harp(35.55, 59, -29.8)
    pick(36.19, 66, -28.6, 2., 56)
    pick(36.60, 69, -27.4, 2., 18, True)
    veil(34.62, 2.67, -30., (None, 47, 54, 66), 6., 1.2, .71)

    # 绮春园。笛子落句后留给水声，再从寺院传来低钟。
    veil(36.87, 3.91, -28.2, (31, 43, 55, 62), .2)
    veil(40.63, 3.54, -29.5, (30, 45, 54, 62), 2.)
    veil(43.87, 4.08, -27., (28, 40, 55, 64), -1.)
    veil(47.77, 4.36, -28., (35, 47, 54, 62), 1.8)
    veil(51.72, 4.48, -26.8, (33, 45, 52, 64), 1.4)
    stroke(36.95, (43, 50, 55, 59, 62), .079, -27.3)
    breath(37.30, (71, 1.35, -26.2, -42), (69, .71, -27.2, 9), (66, .41, -28.3, 0),
           (64, .47, -28.4, 12), (62, 1.69, -26.5, 15))
    pick(40.94, 57, -27.2)
    pick(41.69, 62, -26.2, 1.97, 54)
    pick(42.12, 66, -28.5, 1.8)
    pick(42.98, 64, -26.8, 2., 18, True)
    harp(43.97, 40, -27.)
    stroke(45.86, (47, 52, 55, 59, 64), .142, -30)
    breath(44.12, (64, .91, -27, -23), (69, 1.33, -26.6, -37), (71, .46, -27, -12),
           (74, .69, -27.4, -27), (71, 1.72, -26.2, 11))
    n('perc', 48.03, 'gong_hit_p', 6.94, -33.1, shift=-4., pan=-.36, fall=2.3)
    n('horn', 48.22, 47, 3.82, -30., rise=1.12, bloom=3.)
    line('violins', [(47.76, 66, 2.32, -31.), (49.79, 69, 2.40, -31.7),
                     (51.8, 71, 2.17, -29.3), (53.82, 69, 2.81, -28.8)])
    for t, key, dbval in [(49.21, 59, -27.), (49.98, 62, -27.5), (50.43, 66, -29.),
                          (51.23, 64, -27.6), (51.69, 62, -28.4)]:
        pick(t, key, dbval)
    stroke(51.88, (45, 52, 57, 62, 64, 69), .073, -27.8)
    drum(52.00, -25.8)
    breath(52.12, (69, .73, -26.7, -21), (71, .35, -28., -7),
           (69, 1.23, -26.6, 0), (64, 1.36, -28., 26))
    line('horn', [(51.81, 52, 2.2, -29.0), (53.76, 57, 2.78, -29.3)])

    # 长春园。先让轮齿发声，大提琴在同一速度上错开重音。
    period = TAU/(48*.24)
    for j, key in enumerate([None, 47, None, 54, 59, None, 50, 54, 47, None, 54, 59,
                             43, None, 50, 55, 59, 50, 47, 54, None, 59, 62, 54, 50,
                             45, None, 52, 57, 59, 52, 57, None]):
        if key is None:
            continue
        n('spic' if j%2 else 'spic2', 56.14+j*period+rand(-.018, .012), key,
          .88, -31.+min(j*.18, 4)+rand(-1.7, .9), pan=rand(.18, .53))
    veil(55.92, 3.04, -31.4, (None, 47, 54, None), 1.5)
    veil(58.78, 3.36, -29.4, (35, 47, 54, 62), 3.2)
    veil(61.82, 3.83, -27.1, (31, 43, 55, 62), 2.)
    veil(65.42, 2.23, -26.9, (35, 47, 54, 66), 1.)
    veil(67.48, 2.63, -26., (31, 43, 55, 71), 1.)
    veil(69.84, 2.35, -25.3, (33, 45, 52, 64), 2.)
    veil(71.79, 2.47, -25.2, (33, 45, 52, 69), 2.)
    for j, keys in [(58.88, [47, 54, 59]), (61.92, [43, 50, 59, 62]),
                    (65.39, [47, 54, 59, 66]), (67.62, [43, 50, 55, 59]),
                    (69.92, [45, 52, 57, 64]), (72.01, [52, 57, 62, 64])]:
        stroke(j, keys, .131, -27.7)
    breath(60.04, (62, .55, -29.2, -29), (64, .54, -27.9, -16),
           (66, .80, -27.7, -12), (69, 1.14, -27.5, -24),
           (71, 1.14, -26.1, -16), (74, 1.20, -27.1, -25))
    line('violins', [(62.12, 71, 1.92, -30.), (63.79, 74, 1.97, -29.5),
                     (65.28, 71, 2.68, -27.2), (67.54, 74, 2.61, -27.4),
                     (69.84, 76, 2.25, -27.4), (71.74, 74, 1.55, -28.3),
                     (73.01, 73, 1.02, -28.8)])
    n('perc', 65.36, 'susp_hit_softmall_p', 4.13, -37., pan=.48, shift=-.81)
    line('horn', [(65.15, 54, 2.85, -28.), (67.65, 55, 2.68, -28.1),
                  (69.88, 57, 4.16, -27.)], bloom=2.)
    line('cellos', [(65.37, 59, 2.61, -27.2), (67.58, 55, 2.56, -28.),
                    (69.81, 52, 2.45, -28.3), (71.85, 57, 2.42, -27.9)])
    for t, lev in ((62., -27.2), (65.5, -23.7), (67.64, -25.9), (70., -23.5),
                   (72.04, -24.8), (73.42, -26.2)):
        drum(t, lev, t == 70.)
    roll(74., -34.1, -1.6)
    stroke(73.24, (45, 52, 57, 62, 64, 69, 71, 74), .092, -27.5)

    # 福海。开头的 A D E F# E 由高一个八度的笛子回答，小提琴作对位。
    drum(74., -20.9, True)
    n('perc', 73.94, 'gong_hit_pp', 6.02, -32., shift=.27, pan=.33, fall=1.92)
    veil(73.78, 3.31, -24.2, (38, 45, 54, 66), 1., .49, .76)
    veil(76.92, 3.36, -24.5, (31, 43, 55, 71), -2.1, .65, .98)
    stroke(73.95, (38, 45, 50, 54, 57, 62), .066, -24.1)
    stroke(76.97, (43, 50, 55, 59, 62, 69), .087, -26.4)
    line('horn', [(73.72, 50, 3.57, -25.8), (76.83, 55, 3.56, -26.8)])
    line('cellos', [(73.78, 57, 1.47, -26.), (74.90, 54, 2.47, -25.9),
                    (76.89, 50, 3.60, -26.4)], pan=.19)
    line('violins', [(73.79, 69, 1.26, -26.4), (74.82, 74, 1.31, -26.),
                     (75.91, 76, 1.37, -26.6), (77.0, 74, 1.52, -27.1),
                     (78.24, 71, 2.14, -27.6)], rise=.31)
    breath(73.96, (69, .95, -25.2, -18), (74, 1.03, -25.2, -23),
           (76, .60, -25.8, -14), (78, .52, -26, -19), (76, 1.04, -26.2, 22),
           (74, 1.8, -26.5, 11))
    # 低音退去。晚霞与灯火回到最初的单音，给黑场留半秒。
    veil(79.79, 2.41, -28.1, (33, 45, 52, 64), -2., .73, .81)
    veil(81.88, 4.61, -29.6, (38, 45, 54, 62), -6., .89, 1.62)
    n('viola', 83.20, 57, 4.61, -36., rise=1.12, fall=1.88)
    pick(80.15, 69, -27., 2.3, 17, True)
    pick(80.91, 66, -27.5)
    pick(81.41, 64, -28.7)
    pick(82.17, 62, -26., 2.7, 17, True)
    harp(82.06, 38, -27., 5.54, fall=1.74)
    harp(83.91, 50, -31.1, 3.84)
    pick(85.1, 57, -29., 2.24)
    pick(86.14, 62, -29.3, 2.86, 14)


def outside(hall):
    # Wind and water sit under the instruments, their levels determined by distance to the camera.
    rng = np.random.default_rng(789)
    sec = np.arange(N)/S

    def atmosphere(source, cuts, start, passage):
        x = read(source+'.flac', passage).astype('f')
        bridge = 3*S
        length = len(x)-bridge
        x[:bridge] *= np.sin(.5*np.pi*np.arange(bridge)/bridge)[:, None]
        x[-bridge:] *= np.cos(.5*np.pi*np.arange(bridge)/bridge)[:, None]
        bed = np.zeros((N, 2), dtype='f')
        for j, pos in enumerate(range(-round(start*S), N, length)):
            p, q = max(0, pos), min(N, pos+len(x))
            bed[p:q] += (x if j%2 else x[:, ::-1])[p-pos:q-pos]
        volume = db(np.interp(sec, *zip(*cuts))).astype('f')
        bed *= volume[:, None]
        hall.route(0, bed, .085 if source=='lake' else -.08, .06)

    atmosphere('lake',
               [(0, -85), (.47, -45), (3.5, -42), (4.7, -34.), (7.2, -37),
                (9.17, -34.4), (11.57, -32), (13.34, -38.), (13.93, -47.),
                (18.92, -61), (22.31, -69), (23.19, -72.), (24.87, -76.7),
                (25.7, -76.4), (26.37, -68), (33.28, -73), (36.6, -44),
                (37.17, -32.6), (40.94, -34.4), (41.64, -41), (43.74, -39),
                (44.32, -32.1), (46.9, -32.4), (48.65, -49), (51.66, -48),
                (52.56, -33.4), (55.36, -34.8), (56.21, -49.), (58.68, -45),
                (59.39, -36), (61.9, -35), (62.81, -32.5), (65.67, -37),
                (69.62, -41), (70.26, -34.1), (73.6, -32.5), (74.36, -40.),
                (79.64, -39.4), (80.76, -34.5), (84.72, -36), (85.42, -35.6),
                (87.41, -37), (89.49, -74)], 7.26,
               'highpass=f=106:p=2,lowpass=f=6700:p=2')
    atmosphere('summer',
               [(0, -89), (.54, -46), (3.32, -45.5), (4.71, -46.4),
                (8.63, -41.7), (12.21, -43.3), (13.89, -53), (18.61, -50),
                (19.25, -39.7), (22.82, -38.1), (23.46, -42.2), (25.3, -50.2),
                (25.87, -49.6), (26.33, -40.6), (29.44, -39.6), (30.37, -58.),
                (33.73, -60), (34.39, -40.5),
                (37.9, -41.6), (41.33, -46.1), (44.72, -42), (47.81, -43.3),
                (49.4, -39.8), (51.86, -41.2), (55.56, -45), (56.69, -59.),
                (59.68, -44.5), (74.79, -48.4), (79.18, -48), (80.84, -44.2),
                (84.78, -45.5), (86.16, -52.), (89.5, -84)], 5.66,
               'highpass=f=320:p=2,lowpass=f=4800:p=2,lowpass=f=6100:p=2')

    def rush(at, duration, level, band, pan, peak, spray=False):
        t = np.arange(round(duration*S))/S
        x = filt(rng.normal(size=(len(t), 2)), band, 'bandpass')
        y = np.interp(t, np.arange(0., duration+.09, .09),
                      rng.uniform(.77, 1.23, len(np.arange(0., duration+.09, .09))))
        if spray:
            edge = ramp(t/.48)*ramp((t[-1]-t)/.7)
        else:
            edge = ramp(t/peak)*ramp((t[-1]-t)/(duration-peak))
        hall.route(at, x*(edge*y*db(level)/rms(x))[:, None], pan, .31, .73)

    # Soft air movements rather than synchronized hits at every cut.
    for at, span, vel, pan, peak in [
            (.06, 4.9, -39.4, -.31, 1.27), (3.18, 3.14, -42., .24, 1.30),
            (11.63, 4.7, -35.5, .13, 1.79), (17.52, 3.63, -39., -.48, 1.39),
            (22.11, 2.94, -37.5, .41, .92), (25.01, 3.04, -39., .28, .92),
            (28.46, 2.6, -40., -.24, 1.26),
            (33.56, 2.91, -43., .37, .99), (35.46, 3.61, -38., -.23, 1.4),
            (42.35, 3.68, -41., .37, 1.71), (50.38, 3.9, -39., -.41, 1.45),
            (72.51, 4.41, -34., -.07, 1.34), (78.81, 3.56, -39., .19, 1.25),
            (84.01, 4.27, -43., -.28, 1.33)]:
        rush(at, span, vel, (72, 583), pan, peak)
        rush(at+.135, span*.85, vel-7, (700, 3200), -.5*pan, .87*peak)

    # A single suspended clapper and its two families of inharmonic bronze modes.
    t = np.arange(S*7)/S
    tone = np.zeros(len(t))
    for f, gain, decay, split in [(435.5, .47, 1.41, 2.4), (659.6, .38, 1.52, 3.22),
                                  (878.9, 1., 1.91, .87), (1192., .22, .59, 2.9),
                                  (1701., .24, .61, 3.7), (1984.1, .34, .46, 4.8),
                                  (2516., .18, .54, 7.3), (3286., .24, .27, 7.5),
                                  (4479., .135, .13, 14.1), (6369., .16, .053, 17.8)]:
        phase = TAU*f*t+rng.random()*TAU
        tone += (np.sin(phase)+.34*np.sin(phase+TAU*t*split+.52))*gain*np.exp(-t/decay)
    tone += .26*filt(rng.normal(size=len(t)), 9300)*np.exp(-t/.0062)
    tone *= ramp(t/.0011)*ramp((t[-1]-t)/1.08)
    hall.route(.82, tone*(db(-28.4)/strongest(tone)), -.061, .53)
    hall.note('bells', .806, 'HB_2', .51, -37.5, shift=-5.9, pan=.087, cutoff=9700)
    hall.note('bells', .822, 'HB_3', 1.84, -42., shift=-1.5, pan=-.08, cutoff=9400)
    for lag, pan, gain in [(39, .57, .11), (67, -.58, .073), (152, .33, .050)]:
        hall.route(.82+lag*.001, tone*(db(-28.4)/strongest(tone)*gain), pan, .12)

    # One gear contact per tooth. The hull gives a second, shorter knock.
    period = TAU/(48*.24)
    for at in np.arange(0., 59.8, period):
        if at<55.47:
            continue
        power = np.interp(at, [55.47, 56.2, 57.91, 58.94, 59.6], [-48, -30, -29.7, -31.7, -58])
        for delay, pan, attenuation in [(0, -.24, 0.), (.021, -.16, 8.), (.072, .37, 12.2),
                                        (.138, -.54, 18.8)]:
            t = np.arange(round(.49*S))/S
            speed = rng.uniform(.91, 1.12)*(1 if delay!=.021 else 1.28)
            z = np.exp(-280*t)*rng.normal(size=len(t))*.39
            for freq, fall, gain in [(108, 20, .54), (291, 31, .43), (475, 52, .28),
                                     (916, 64, .29), (1283, 93, .28), (2352, 150, .16)]:
                z += gain*np.exp(-t*fall)*np.sin(t*TAU*freq*speed)
            z *= ramp(t/.0012)
            z = filt(z, 5400)
            hall.route(at+delay, z*(db(power-attenuation)/strongest(z)), pan, .34)
        hall.note('perc', at-.037, 'EthnicLargeMallet_hit_mf_1', .53, power-5.3,
                  pan=.31, shift=rng.uniform(-6.8, -4.8), rise=.009, cutoff=3800)
        rush(at+.038, .49, power-13.6, (289, 1600), .21, .11)

    # High-frequency sheet at the outlet, lower aeration in the basin.
    rush(58.56, 4.33, -37.2, (1690, 8750), -.28, .86, True)
    rush(58.69, 7.77, -35.4, (653, 3500), .22, 4., True)
    rush(61.76, 4.44, -35.1, (182, 1570), -.13, .87, True)
    rush(65.11, 5.17, -40., (350, 5320), .18, .84, True)
    rush(69.67, 4.95, -35.3, (160, 1600), -.18, .83, True)
    rush(69.61, 4.94, -36.8, (882, 6080), .22, .94, True)
    # Bursting cavities at the water line. Individual pitches rise as their radii shrink.
    for start, end, count, level in [(9.41, 11.88, 11, -50.),
                                     (58.91, 62.06, 93, -42.), (62.06, 65.63, 233, -43.8),
                                     (65.63, 70, 121, -50.1), (70, 74.11, 286, -43.6),
                                     (85.23, 87.85, 18, -50.)]:
        t = np.arange(int(.081*S))/S
        for j in range(count):
            at = rng.uniform(start, end)
            f = np.exp(rng.uniform(np.log(480), np.log(3850)))
            decay = 42+f*.048
            bubble = np.sin(TAU*f*t*(1.+rng.uniform(.7, 6.)*t))*np.exp(-decay*t)
            bubble += rng.normal(size=len(t))*np.exp(-128*t)*.38
            bubble *= ramp(t/.0011)*ramp((t[-1]-t)/.016)*db(level+rng.uniform(-7., 6.))
            hall.route(at, bubble*2.31, rng.uniform(-.72, .72), .17)


def encode(path, audio):
    subprocess.run([*cmd, '-y', '-f', 'f32le', '-ar', str(S), '-ac', '2', '-i', '-',
                    '-c:a', 'pcm_s24le', str(path)], input=audio.astype('<f4').tobytes(), check=True)


def measure(path):
    probe = subprocess.run([cmd[0], '-hide_banner', '-nostdin', '-i', str(path),
                            '-af', 'loudnorm=I=-16:TP=-1.8:LRA=12:print_format=json',
                            '-f', 'null', '-'], stderr=subprocess.PIPE, check=True, text=True)
    stats = json.loads(probe.stderr[probe.stderr.index('{'):probe.stderr.rindex('}')+1])
    return {k:float(stats['input_'+k]) for k in ('i', 'tp', 'lra')}


def master(hall):
    x = filt(hall.space(), 30, 'highpass')
    # Keep the low band centred, soften the narrow top and leave transient headroom.
    bass = filt((x[:, 0]-x[:, 1])*.5, 128)
    x[:, 0] -= .81*bass
    x[:, 1] += .81*bass
    x = .89*x+.11*filt(x, 5600)
    t = np.arange(len(x))/S
    x *= (ramp(t/.16)*ramp((89.5-t)/2.23))[:, None]
    # Dim the ensemble as we pass under the timber lintel and enter the throne room.
    levels = [(0, 1.9), (4., 1.4), (9., .38), (12., -.16), (14., .45), (18., -.51),
              (21., -.67), (22.81, -.42), (24.51, -2.4), (25.61, -1.75),
              (26.38, .45), (29.22, -.51), (30.7, -.97), (32.81, -.88),
              (34.51, -.25), (37., .02), (40.85, -.22), (42.89, -1.05),
              (44.54, .2), (47.81, -.41), (51.41, -.35), (52.88, .17),
              (54.94, -.15), (56.46, -.55), (58.82, -.8), (63., -.07),
              (67.12, -.29), (70., -.64), (73.25, -.84), (74.72, -.26),
              (79., -.47), (82., .20), (85., .58), (89.5, .58)]
    x *= db(np.interp(t, *zip(*levels)))[:, None]
    encode(cache / 'level.wav', x)
    first = measure(cache / 'level.wav')
    print('Before trim', first, flush=True)
    x *= db(-16-first['i'])
    peak = np.max(abs(x), axis=1)
    # Stereo linked lookahead, 8 ms attack and 110 ms release.
    ceiling = db(-2.05)
    window = ndimage.maximum_filter1d(peak, round(S*.12), origin=round(S*.051))
    target = np.minimum(1., ceiling/np.maximum(window, 1e-7))
    gain = ndimage.uniform_filter1d(target, round(S*.016))
    x *= gain[:, None]
    print('Peak reduction dB', round(float(-20*np.log10(gain.min())), 2), flush=True)
    encode(cache / 'finished.wav', x)
    measured = measure(cache / 'finished.wav')
    if measured['tp']>-1.86:
        x *= db(-1.95-measured['tp'])
        encode(cache / 'finished.wav', x)
        measured = measure(cache / 'finished.wav')
    print('PCM', measured, flush=True)
    subprocess.run([*cmd, '-y', '-i', str(cache / 'finished.wav'), '-c:a', 'aac',
                    '-b:a', '320k', str(cache / 'proof.m4a')], check=True)
    proof = measure(cache / 'proof.m4a')
    print('AAC', proof, flush=True)
    sr, pcm = wavfile.read(cache / 'finished.wav')
    assert sr==48000 and pcm.shape==(4320000, 2)
    assert not pcm[-S//2:].any()
    assert abs(measured['i']+16)<1 and measured['tp']<=-1.8 and proof['tp']<=-1.35
    assert np.isfinite(x).all()
    print('L/R correlation', round(float(np.corrcoef(x.T)[0, 1]), 3))
    (cache/'finished.wav').replace(output)
    for name in ('level.wav', 'proof.m4a'):
        (cache/name).unlink(missing_ok=True)


def main():
    cache.mkdir(exist_ok=True, parents=True)
    output.parent.mkdir(exist_ok=True, parents=True)
    tasks = [(repo, pattern.format(name), uid) for repo, pattern, items in BANK.values()
             for key, name, cents, uid in items]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(prepare, tasks))
    print(f'{len(tasks)} samples verified', flush=True)
    hall = Hall()
    music(hall)
    print('Orchestration ready', flush=True)
    shots = json.loads((root / 'source' / 'premiere.json').read_text())
    assert [s[1] for s in shots] == [4.5, 4.5, 4.5, 5.5, 4, 3, 4, 4, 3, 4, 3,
                                     4, 4, 4, 3, 3, 3.5, 4.5, 4, 6, 5, 5]
    assert shots[5][0]=='穿门' and shots[7][0]=='宝座'
    hall.interior(23., shots[5], (278.72, -562.24, 3.54),
                  (276.60, 281.40, -568.83, -559.17, 2.27, 7.14),
                  (.31, .28, 0., 0., .43, .34), .68)
    hall.interior(30., shots[7], (278.17, -453.75, 4.26),
                  (262.696, 295.304, -458.08, -444., 2.78, 9.019),
                  (.50, .53, .26, .41, .51, .32), 1.84)
    outside(hall)
    print('Ambience ready', flush=True)
    master(hall)


if __name__ == '__main__':
    main()
