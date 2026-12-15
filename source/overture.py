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
        (56, 'G#2', 47, '9c39c2f374160d2f0f0e367762fe9ac1fda664e7'),
        (59, 'B2', 25, '9a19e22ce5a8b80f1f4cdfb32e54d2f645c691c0'),
        (61, 'C#3', 7, 'e589818ebf13ae59dce9f36223e1fca13cc7a025'),
        (63, 'D#3', 35, '5555966a4b4af705c9479eb6965332b51d6780ff'),
        (68, 'G#3', 23, '282a50da698f1541f56133770de85e3aa259e679'),
    ]),
    'solo': (0, 'Strings/Solo Violin/Arco Vib/LLVln_ArcoVib_{}_p.wav', [
        (57, 'A3', 0, '7122b440f4dbd148a81319fca1d04a550710cef3'),
        (60, 'C4', 20, '9f876cafa572a8719e2e93fc994c5303992b8e62'),
        (64, 'E4', 3, '99279ebc21258ab48aae6eb63d1eb7538f28d306'),
        (67, 'G4', -4, '7324564c663bf239802020287c217b27c76b8142'),
        (69, 'A4', 1, 'e8667671328e1cfcd769a7624c26fac133ad7b0f'),
        (72, 'C5', -2, '71f0671d77cf8b79ce1a18ba20d9661e24f086fc'),
        (76, 'E5', 4, '670865e19772aceab538850ea7a0d1a86024d955'),
    ]),
    'clay': (1, 'Aerophones/Edge-blown Aerophones/Ocarina, Typical/Sustains/Sus/StdOcarina_Sus_{}.wav', [
        (69, 'A3', 0, '125b995839f7b562e6ade1f1398682ba5ef5c85b'),
        (71, 'B3', 0, 'd1d9ca305b620c24b23bd303d0785d5f5f778d8e'),
        (74, 'D4', 4, 'f5b0f1c2d30b26cd52520280bcf81b67256f2884'),
        (76, 'E4', 0, 'dc938241a8c5f00ec53ce79c1ed0b9e77dc16db0'),
        (78, 'F#4', 4, 'ec18e8cf0b4d46981bfb471054d2e60aed4f38af'),
        (81, 'A4', 5, '70b4d1c20c7acdce9e2405faafa1d0a285cfed2e'),
    ]),
    'brass': (0, 'Brass/F Horn/sus/MOHorn_sus_{}_v2_1.wav', [
        (43, 'G1', 0, 'e09ff9550c6ed4b660baeaba5497040ca7add35e'),
        (50, 'D2', -2, '665f09cf0fe70efdcec1d93b064d5a5a32d6ebe0'),
        (53, 'F2', -2, '37655b24ac23b96a47a6bb75c091bedef6913632'),
        (57, 'A2', -1, '5ea35c7b0bf50d85195ba726380e611817f4ba9a'),
        (60, 'C3', 0, '9f89dc248404a1a1e0240035ac5fa55c89e9c9cd'),
    ]),
    'bones': (0, 'Brass/Tenor Trombone/sus/tenortbn_sus_{}_v2_1.wav', [
        (37, 'C#1', 0, '232b246c39891a738c246a41685a2ed5a7c7470d'),
        (41, 'F1', 0, 'baabbbd2f72b8e34259cef60bde4b6c2f1fd554c'),
        (46, 'A#1', 0, 'bfed422b95827132a8cd27cdf5f6bc3073dbc293'),
    ]),
    'shell': (0, 'VSCO 1 Percussion/drums/other/ethnic/giant/mallet/EthnicLargeMallet_hit_{}.wav', [
        ('f_1', 'f_1', 0, '7022ad161451093e1c7d6e38cf2064be035c4fd2'),
        ('ff_1', 'ff_1', 0, '8703b5441982fa0a0ded4260e3e054c2be87b012'),
        ('ff_2', 'ff_2', 0, '40a718cf6085d8547d9fdd63ca516bd71f94560f'),
    ]),
    'skin': (1, 'Membranophones/Struck Membranophones/Frame Drum/HDrumL_{}.wav', [
        ('HitMuted_v2_rr1_Sum', 'HitMuted_v2_rr1_Sum', 0, '401c1638c3e7bf730a275575c64cc1e0658a3e17'),
        ('Hit_v2_rr1_Sum', 'Hit_v2_rr1_Sum', 0, 'd1178f9bc9be4abd7d3e3b02916b232dafc8d470'),
        ('Hit_v2_rr2_Sum', 'Hit_v2_rr2_Sum', 0, '9090f319d7f4952ecfcf2916bdbea76b39fd5d3c'),
        ('Hit_v3_rr1_Sum', 'Hit_v3_rr1_Sum', 0, 'd8b46cb21285d02b2c70a0dad1d4d9093ff6976f'),
    ]),
    'metal': (1, 'Idiophones/Struck Idiophones/Gong 1/gong_{}.wav', [
        ('mf', 'mf', 0, '6e90170966e0955ff362264468e4e8db3f921837'),
        ('2_mp', '2_mp', 0, '3c168ec1f8f91ba2887661c26bdeb09c9a193351'),
    ]),
    'chime': (1, 'Idiophones/Struck Idiophones/Tubular Bells 1/chimes_{}.wav', [
        (50, 'D3_pp_rr3', -2, 'f21790c559a4d30e505562afdd72f0122f1b075b'),
        (54, 'F#3_p_rr1', -9, 'f2006e931140abd35e83104e839db75f18ec4a0d'),
        (58, 'A#3_pp_rr1', 7, '60db0b799ddac9b929eb409c02835cfaf1ca330d'),
        (62, 'D4_p_rr1', 7, '3d1513652d59f86ee459baaf56d0043f9214ccdf'),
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
    'solo': (-.09, .53, .16, .24, 9700, .52),
    'clay': (.045, .69, .13, .18, 9600, .58),
    'brass': (-.27, .62, .41, .58, 6600, .67),
    'bones': (.23, .65, .42, .56, 5300, .58),
    'shell': (.11, .42, .002, .34, 7200, .63),
    'skin': (.18, .42, .002, .20, 6700, .72),
    'metal': (-.37, .58, .003, 1.12, 11300, .72),
    'chime': (.32, .57, .002, .49, 10800, .69),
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
             bend=(), bloom=0., send=None, shift=0., offset=0., cutoff=None, expression=(), fingering=0):
        # A pitch contour uses seconds from attack and cents from the score.
        p, fx, attack, release, top, width = SEATS[inst]
        attack = rise if rise is not None else attack
        release = fall if fall is not None else release
        take = BANK[inst][2]
        if isinstance(key, str):
            pitch, name, cents, uid = next(r for r in take if r[0] == key)
        else:
            pitch, name, cents, uid = sorted(take, key=lambda r: abs(r[0]-key))[fingering]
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
        # This particular E3 viola take projects its fifth partial above the flute.
        # Ease that narrow resonance while keeping the player's vibrato and bow noise.
        if inst=='viola' and pitch==52:
            centre=5*440*2**((key-69)/12)
            cut=signal.lfilter(*signal.iirnotch(centre,12.,fs=S),x,axis=0)
            x=.56*x+.44*cut
        edge = ramp(t/min(attack, n/S*.49))*ramp((t[-1]-t)/min(release, n/S*.48))
        if bloom:
            edge *= db(bloom*(t/t[-1]-(1 if bloom>0 else 0)))
        if expression:
            edge *= db(np.interp(t,*zip(*expression)))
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



class River:
    """同一句旋律在筝、管、弓弦之间换手。乐谱以秒计，滑音以音分计。"""
    def __init__(self, hall):
        self.h = hall
        self.rand = hall.seed.uniform

    def z(self, at, key, level=-25, life=2.35, slide=0, *, side=-.27, muted=False):
        # 指甲先触弦，左手稍后才施力。保留拨弦瞬态，迟到的吟音渐弱。
        t = np.arange(0., life+.026, .009)
        press = -slide*(1-ramp((t-.051)/(.12+abs(slide)*.00077)))
        press += .077*slide*np.exp(-((t-.29)/.081)**2)
        v = ramp((t-.29)/.24)*np.exp(-.52*t)*np.sin(TAU*t*(4.44+.39*t))
        path = list(zip(t, press + (17 if slide else 7)*v))
        if not muted and life>1.56:
            # The soundboard answers below the picked string. A single, very quiet
            # harp course holds its undamped pitch as the fretting finger moves.
            self.h.note('harp',at+.019,key-12,life+.48,level-11.4,pan=side*.45,
                        rise=.041,offset=.038,send=.36,cutoff=3200,fall=.54)
        self.h.note('tranh',at,key,life,level-.68,bend=path,pan=side+self.rand(-.036,.036),
                    cutoff=self.rand(3250,4510) if muted else self.rand(6000,8500),
                    send=.33 if muted else .48,fall=min(.32,.37*life))

    def shake(self, at, key, span, level, lift=0.):
        # 一来一回的摇指，腕部起初放松、加速、收束。末一指让弦自行衰减。
        k = 0
        dt = 0.
        while dt < span:
            u = dt/span
            d = (.101-.044*np.sin(np.pi*u))*self.rand(.84,1.17)
            out = k%2==0
            last = dt+d>=span
            pos = -lift*(1-ramp((u-.22)/.59))
            self.h.note('tranh',at+dt,key,1.54 if last else d+.147,
                        level-(1. if out else 3.5)-4.4*np.cos(np.pi*u)**2+self.rand(-1.3,.74),
                        bend=[(0.,pos+3),(d,pos-1),(d+.044,pos)],
                        pan=-.24,offset=self.rand(.001,.016),cutoff=self.rand(5100,7100) if out else 4600,
                        fingering=1 if k%5 in (1,3) else 0,
                        rise=.002,fall=.37 if last else .149,send=.48)
            dt += d
            k += 1

    def run(self, t, keys, span, level, *, right=False):
        # 起、承、转、收。扫弦的间隔受掌心转动影响，低音余韵长于高音。
        for j, key in enumerate(keys):
            u = j/(len(keys)-1)
            at = t+span*(u+.24*np.sin(np.pi*u))+self.rand(-.005,.005)
            v = level-2.6*np.sin(np.pi*u)+self.rand(-.7,.53)
            if right:
                self.h.note('harp',at,key,3.-u,v,pan=.31,send=.54)
            else:
                self.z(at,key,v,1.63-u*.47,side=-.31+.15*u)

    def sing(self, at, score, *, bow=False, side=None, breath=1., distance=.43):
        """同一口气内留短暂的指孔交叠，长音上先平吹再放开颤动。"""
        h = self.h
        p = (.16 if not bow else -.095) if side is None else side
        if not bow and breath:
            # 吹口的空气声有两个频带，前者是吸气，后者随音头上升。
            span=sum(x[1] for x in score)
            t=np.arange(round((span+.36)*S))/S-.29
            air=filt(h.seed.normal(size=len(t)),(840,5190),'bandpass')
            lip=filt(air,(1880,2670),'bandpass')
            intake=np.exp(-((t+.108)/.073)**2)*ramp((t+.29)/.06)
            pressure=ramp((t+.03)/.083)*ramp((span-t)/.31)
            pulse=.84+.13*np.sin(TAU*t*2.76)+.06*np.sin(TAU*t*5.41)
            hiss=(.65*air+lip)*pulse*(intake+.27*pressure)
            h.route(at-.29,hiss*db(score[0][2]-18)*breath/strongest(hiss),p,.27)
        for i,(key,dt,level,bend) in enumerate(score):
            head=i==0
            last=i==len(score)-1
            attack=min(.215 if head and bow else .117 if head else .079 if bow else .056,.33*dt)
            overlap=min(.083 if bow else .066,dt*.43) if not last else .044
            release=min(.48,.43*dt) if last else overlap*1.54
            life=dt+overlap
            t=np.arange(0.,life+.012,.008)
            slip=min((.116 if bow else .088)+abs(bend)*.00064,dt*.52)
            tone=-.062*bend*np.exp(-((t-slip)/.055)**2)+bend*(1-ramp(t/slip))
            # Slide out of the old position. The player settles on the next pitch
            # a fraction after the hand moves. Avoid a fresh tongued attack.
            end=-23 if last else np.clip(score[i+1][0]-key,-2,2)*(10 if bow else 5)
            tone+=end*ramp((t-life+min(.31 if last else .074,dt*.53))/min(.31 if last else .074,dt*.53))
            depth=(9. if bow else 14. if key<75 else 9.)*ramp((t-.18)/.42)
            sway=np.sin(TAU*t*(self.rand(4.35,4.84)+.45*t)+.41)
            tone+=depth*sway
            env=-2.9*(1-ramp(t/max(.14,.4*dt)))-1.37*ramp((t-dt*.71)/(.29*dt))
            env+=sway*depth*.058+.66*np.sin(t*7.7+.25*i)
            inst='solo' if bow else 'pipe'
            h.note(inst,at,key,life,level+.31,pan=p,rise=attack,fall=release,send=distance,
                   bend=list(zip(t,tone)),expression=list(zip(t,env)),
                   cutoff=(6400 if bow else 8180)+self.rand(-430,510),
                   offset=self.rand(.15,.29) if head else self.rand(.49,1.44))
            at+=dt

    def arc(self, at, length, notes, level, swell=1., rise=.43, fall=.57):
        # 错开各弓的换向。不持续堆叠和弦，作答时常只用两条线。
        for key,inst,power in zip(notes,('bass','cello','viola','violin','violins'),
                                  (-1.3,0.,-2.1,-2.8,-3.7)):
            if key is None:
                continue
            self.h.note(inst,at+self.rand(-.09,.065),key,length+self.rand(.11,.28),
                        level+power+self.rand(-.55,.54),bloom=swell,rise=rise*self.rand(.76,1.13),
                        fall=fall*self.rand(.85,1.21),offset=self.rand(.19,.83))

    def open(self, t, root, level, bell=None):
        low(self.h,t,root,level,True)
        self.h.note('perc',t-.054,'gong_hit_pp',6.1,level-10.7,pan=.31,shift=-.63,fall=2.68)
        if bell:
            self.h.note('chime',t-.025,bell,5.71,level-7.1,pan=.32,send=.68,fall=1.8)

    def answer(self, instrument, score, **kw):
        for t,key,duration,level in score:
            self.h.note(instrument,t,key,duration,level,**kw)


def music(hall):
    r=River(hall)
    n=hall.note
    z,arc,sing=r.z,r.arc,r.sing
    # 檐铃余音里，先听到低八度的 A，跳到 E，倚 D，过 B，再回 A。
    # 第一声没有弦乐垫底。琴弦和檐铃都停下后，水面接住笛子。
    z(1.929,57,-25,3.35)
    z(2.986,62,-31,.27,muted=True)
    z(3.114,64,-23.4,1.61,113)
    z(3.967,62,-24.1,2.18)
    z(4.246,59,-26.3,.76,19)
    z(4.533,57,-23.4,3.73,42)
    n('harp',4.465,38,5.62,-30.6,pan=.32)
    sing(4.832,[(64,.29,-26,-35),(66,.14,-27,-39),(64,.58,-24.6,19),
                (62,1.28,-22.4,43),(59,.49,-25.1,32),(57,1.17,-25.,18)])
    z(7.906,50,-27.1,3.3)
    r.run(8.657,[54,57,59,62,64],.325,-29.)
    r.shake(9.018,66,1.04,-28.1,178)
    arc(8.68,3.95,(35,47,None,62),-31,4.,1.3,.93)
    sing(9.472,[(69,.82,-24.,-51),(76,1.045,-22.7,-96),(74,.36,-24.3,23),
                (71,.29,-25.1,27),(69,.99,-24.3,31)],bow=True)
    n('viola',10.75,54,2.32,-28.4,rise=.73,bloom=6.)
    n('perc',13.45-3.70/2**(-2.1/12),'susp_hit_softmall_roll2_cresc',6.7,
      -39.8,shift=-2.1,pan=-.43,rise=.46,fall=.99)
    r.run(12.86,[45,52,57,59,64,69],.394,-28.4,right=True)

    # 正片片名。圆号先走五度，琴弓托起第二句，笛子在小节之前接入。
    r.open(13.5,38,-21.7,62)
    for at,level,depth in ((13.5,-23.2,-5.8),(26.,-24.4,-4.9),
                           (65.5,-25.1,-4.5),(70.,-24.1,-4.9),(74.,-22.5,-5.4)):
        n('perc',at-.054,'bdrum_f_1' if at==74 else 'bdrum_mp_1',
          3.3,level,shift=depth,pan=.016,send=.53,cutoff=5800)
    arc(13.23,2.81,(38,45,54,66,74),-25.,1.,.4,.83)
    arc(15.85,2.82,(31,43,50,62,71),-25.8,-2.,.54,.72)
    r.answer('brass',[(13.24,50,1.15,-24.1),(14.10,57,1.74,-23.4),
                      (15.6,55,1.34,-25.),(16.68,50,1.83,-26.)],
             rise=.34,fall=.41,offset=.28)
    n('bones',13.26,38,2.84,-28.,offset=.29)
    r.run(13.464,[38,45,50,57],.217,-26.6,right=True)
    sing(13.61,[(69,.61,-24.2,-28),(76,1.14,-22.7,-62),(74,.45,-23.6,14),
                (71,.25,-25.,24),(69,.67,-23.8,21),(66,.41,-25.,11),
                (64,.214,-25.3,16),(62,1.13,-24.1,27)])
    z(16.889,59,-26.,1.92)
    z(17.39,62,-25.,1.53,36)
    z(17.662,64,-26.4,.84)
    z(18.122,69,-27.,1.43,95)

    # 大宫门。低弦逆行；齐步的重心落在第二、五、八步。
    low(hall,19.,35,-23.9)
    hands(hall,18.913,.49,[.33,.96,0,.42,.68,.28,0,.87,.36],-29.2)
    arc(18.82,3.9,(35,47,54,None),-27.1,1.2)
    r.answer('cellos',[(18.92,50,1.7,-26.2),(20.33,54,.91,-26.),
                       (20.99,57,1.57,-25.2)],rise=.26,fall=.41,pan=.23)
    sing(18.766,[(57,.234,-26.,0),(59,.443,-23.8,-113),(62,1.27,-22.6,-59),
                 (66,.672,-23.3,-73),(69,.84,-22.7,-51),(64,.53,-23.7,54),
                 (62,.46,-25.3,27)],bow=True)
    # 穿门。让门洞的早期反射单独显出，右手截断 B 弦。
    z(22.938,57,-24.6,2.02)
    z(23.317,64,-23.5,1.7,83)
    z(23.962,62,-24.3,1.8)
    z(24.218,59,-26.2,.41,muted=True)
    z(24.487,57,-24.1,1.65)
    r.shake(24.97,62,.712,-26.4,116)
    # 正殿。低音暂悬 A，随后才落 D；上声部继续上行。
    n('bones',25.48,45,2.58,-27.1,rise=.66,offset=.44)
    low(hall,26.,33,-23.4)
    arc(25.74,2.11,(33,45,52,62,69),-25.1,1.3)
    arc(27.65,2.13,(38,45,54,66,74),-26.,-3.,.51,.76)
    n('chime',25.951,57,4.4,-31.3,send=.59)
    r.answer('horn',[(25.73,52,1.15,-26.),(26.59,57,1.52,-25.),
                     (27.83,50,2.03,-25.4)],rise=.36,fall=.43)
    sing(25.994,[(64,.55,-25.,-39),(69,.98,-23.2,-65),(71,.22,-24.,-19),
                 (74,.83,-23.4,-22),(71,.28,-24.7,11),(69,1.04,-24.5,13)])
    # 宝座。两次空弦间隔拉长为四拍。第二个泛音从右侧出来。
    n('harp',30.222,38,3.82,-34.,cutoff=2460)
    z(30.336,50,-24.4,3.22,22)
    z(30.884,57,-25.8,2.34)
    z(31.149,59,-28.,.54,muted=True)
    z(31.297,62,-23.8,2.3,118)
    n('harp',32.463,74,3.48,-30.4,pan=.36,send=.66)
    z(33.317,57,-26.2,2.91)
    n('cello',33.48,50,3.59,-32.,rise=1.14,bloom=3.)
    sing(33.784,[(57,.659,-26.,-29),(64,1.28,-23.9,-107),
                 (62,.31,-24.3,29),(59,.24,-26.,32),(57,.65,-26.7,29)],bow=True)
    r.run(36.501,[54,57,59,62,66,69],.397,-29.3)

    # 临水。第一句走到高八度后不回 A，绕过 E 再落到 B。
    n('harp',36.98,43,4.56,-25.7)
    arc(36.88,3.82,(None,43,50,None,71),-28.8,.9,.54,.99)
    sing(37.078,[(69,.71,-24.,-42),(71,.19,-25.,-19),(74,1.28,-22.7,-39),
                 (76,.37,-23.1,-31),(74,.29,-24.,24),(71,1.15,-23.8,21)])
    n('harp',40.417,42,3.74,-27.8)
    z(40.886,57,-25.1,2.7)
    z(41.594,64,-25.,1.6,144)
    z(42.189,62,-25.5,1.67)
    z(42.506,59,-27.,.62)
    z(42.936,54,-26.,2.21,43)
    # 让一整口空气过去。正觉寺的钟在句末入水。
    arc(43.94,3.92,(28,40,55,None),-28.4,2.,.8,.87)
    sing(44.315,[(64,.72,-24.8,-34),(69,.94,-23.7,-74),(71,.31,-24.2,-47),
                 (74,.56,-23.3,-39),(71,.24,-25.,16),(69,.4,-25.1,26),
                 (64,1.24,-24.7,49)],bow=True)
    r.run(45.841,[47,52,59,64],.65,-28.8,right=True)
    n('perc',47.972,'gong_hit_p',7.28,-31.5,shift=-4.,pan=-.36,fall=2.32)
    arc(47.82,3.98,(35,47,None,62,69),-28.,3.)
    n('horn',48.41,54,3.68,-28.,rise=1.12,bloom=3.)
    r.shake(49.25,66,1.31,-28.1,103)
    z(50.689,64,-25.1,1.84)
    z(51.038,62,-24.4,1.43)
    z(51.332,59,-26.2,.87)
    r.run(51.695,[45,52,57,62,64],.367,-27.4,right=True)
    low(hall,52.,33,-24.8)
    arc(51.8,3.74,(33,45,52,64,69),-26.6,-1.4,.41,.94)
    sing(51.91,[(69,.66,-24.6,-24),(76,1.16,-23.1,-51),(74,.49,-24.,16),
                (71,.24,-25.5,16),(69,1.03,-24.4,16)])

    # 水法。以齿轮周期为单位，左侧琴弦和右侧跳弓相差半齿，三三二分组。
    beat=TAU/(48*.24)
    for j in range(31):
        chord=[(47,54,59),(43,50,55),(47,54,59),(43,50,55),(45,52,57)][
            int(np.searchsorted([11,17,21,25],j,side='right'))]
        hit=(j-2)%8
        if j>=2 and hit in (0,2,3,5,6,7):
            key=chord[(0,1,2,1,0,2,0,1)[hit]]
            n('spic' if j%2 else 'spic2',56.11+j*beat+r.rand(-.014,.014),
              key,.71,-30.+min(4,j*.15)-(2.6 if hit in (2,5,7) else 0),
              pan=.29,offset=.01)
        if j>=5 and hit in (0,1,3,4,6):
            z(56.11+(j+.5)*beat+r.rand(-.018,.018),chord[(hit+1)%3]+12,
              -29.3+min(j*.09,2.4),.76,muted=hit in (1,4))
    hands(hall,58.86,beat,[.73,0,.34,.68,.41,0,.77,.42,.97,0,.47,.62],-29.7)
    arc(58.85,3.11,(None,47,54,None),-28.8,4.,.82,.66)
    sing(59.41,[(62,.28,-26.,-19),(64,.23,-25.7,-29),(66,.83,-24.6,-35),
                (69,.58,-24.4,-51),(71,1.13,-23.9,-36)])
    low(hall,62.,31,-26.2)
    arc(61.88,3.45,(31,43,50,62),-27.,2.)
    sing(62.247,[(71,.53,-25.,14),(74,1.41,-23.8,-37),(76,.36,-25.,-24),
                 (74,.31,-25.,17),(69,.63,-24.,36)],bow=True)
    n('perc',65.391,'susp_hit_softmall_p',4.1,-36.1,pan=.43,shift=-.83)
    hands(hall,65.5,.537,[1,0,.51,.74,1,.33,0,.69,.88,.42,.51,.65,.97,.47],-26.5)
    for at,span,chord,lead in [(65.5,2.21,(35,47,54,66,71),54),
                               (67.64,2.41,(31,43,55,71,74),55),
                               (70.,2.69,(33,45,52,69,76),57)]:
        low(hall,at,chord[0],-24.1)
        arc(at-.18,span,chord,-26.,2.2)
        n('brass',at-.26,lead,span+.15,-26.1,rise=.48,fall=.59,bloom=2.,offset=.37)
        n('bones',at-.17,chord[1],span+.24,-28.2,rise=.64,fall=.63,offset=.31)
        r.run(at-.064,[chord[1],chord[2],chord[3]],.42,-27.4,right=True)
    sing(65.57,[(66,.43,-24.,-26),(69,.29,-25.,-29),(71,1.29,-23.8,-37),
                (74,.68,-23.3,-28),(76,.24,-24.6,-13),(74,.48,-23.9,11),
                (71,.29,-24.9,19),(69,1.13,-24.,22)])
    # At first the wheel dominates. As the jets rise, hear the wet slap of
    # the hand across the main rhythm; both wrists cut off on the same tooth.
    for at,strength in ((60.21,-31.7),(62.81,-29.6),(63.90,-29.2),(65.23,-28.1),
                        (66.32,-27.8),(67.39,-28.),(68.77,-28.2),(69.71,-26.8),
                        (70.81,-26.2),(71.34,-27.8),(71.89,-26.4)):
        n('skin',at,'Hit_v2_rr2_Sum',.64,strength,pan=-.34,shift=r.rand(-4.,-2.7),send=.42)
    r.shake(70.539,76,1.54,-26.8,174)
    n('violins',71.96,74,1.07,-25.1,rise=.39,fall=.45,bloom=3.1)
    for at,gain in [(72.11,-31.),(72.327,-30.),(72.519,-29.),(72.644,-28.7),(72.751,-28.1)]:
        n('skin',at,'HitMuted_v2_rr1_Sum',.36,gain,pan=r.rand(-.28,.23),shift=r.rand(-2.,1.))
    # 抽去最后一拍。先露出水声，扫弦只占起镜前 395 毫秒。
    r.run(73.561,[57,59,62,64,69,71,74],.395,-27.8)
    # 福海。低号与高笛相隔八度，长弓反向上行。这里才第一次到高音 A。
    r.open(74.,38,-20.7,62)
    n('metal',73.971,'mf',6.3,-33.1,shift=-1.55,pan=.32,send=.54,fall=2.3)
    r.run(73.965,[38,45,50,54,57,62],.358,-25.,right=True)
    arc(73.77,3.12,(38,45,54,66,74),-24.4,.97,.4,.8)
    arc(76.84,3.31,(31,43,55,71,74),-24.8,-1.,.51,.89)
    r.answer('bones',[(73.819,38,3.28,-26.1),(76.877,43,3.46,-27.)],
             rise=.39,fall=.76,offset=.32)
    r.answer('brass',[(73.824,57,.92,-23.8),(74.51,64,1.38,-23.),
             (75.607,62,.73,-24.2),(76.13,59,.52,-25.2),(76.459,57,1.05,-24.7),
             (77.32,55,1.23,-25.1),(78.3,50,1.97,-26.6)],rise=.27,fall=.35,offset=.33)
    sing(73.931,[(69,.72,-23.6,-28),(76,1.15,-22.1,-59),(74,.49,-23.,24),
                (71,.298,-24.,19),(69,.69,-23.3,14),(71,.36,-24.2,-27),
                (74,1.29,-23.,-41),(71,.41,-24.4,13),(69,.75,-25.,27)])
    sing(74.21,[(62,.86,-25.7,-55),(66,1.4,-24.,-51),(69,.67,-24.7,-42),
                (71,.62,-24.,-39),(74,.72,-23.1,-37),(76,.33,-24.,-27),
                (81,.96,-24.3,-52),(78,.336,-25.,32),(76,.44,-25.,18),
                (74,1.33,-24.2,27)],bow=True,side=-.27)
    r.answer('cellos',[(73.77,57,1.48,-26.2),(74.97,54,2.23,-25.7),
                       (76.87,50,3.32,-26.)],pan=.23,rise=.38,fall=.53)
    r.run(76.955,[43,50,55,59,62,69],.57,-26.6,right=True)
    # 夕照。留下三件独奏乐器。末句把片头的 A 转成 D，终止在未加三音的空五度。
    arc(79.91,2.1,(33,45,None,64),-28.4,-1.5,.66,.73)
    arc(81.92,4.53,(38,45,None,62),-31.1,-4.2,.83,1.61)
    n('chime',82.087,50,5.41,-34.7,pan=.31,fall=2.39,cutoff=5640)
    n('harp',82.05,38,5.67,-26.8,pan=.28)
    z(80.412,57,-25.1,2.49)
    z(81.334,64,-24.4,2.37,145)
    z(82.18,62,-24.4,2.53)
    z(82.497,59,-26.3,1.21)
    z(82.817,57,-24.9,2.44)
    sing(83.336,[(69,.64,-26.,-34),(76,.897,-25.3,-58),(74,2.29,-25.,21)],distance=.74)
    z(85.197,50,-26.7,3.54)
    n('harp',86.547,74,2.93,-30.9,pan=.35,send=.68,fall=1.1)


def solo(hall,at,part,inst='solo',pan=-.09):
    """Legato phrase. Each entry gives note, seconds, peak RMS and initial scoop in cents."""
    bowed=inst in ('solo','cellos','violins')
    for i,(pitch,span,level,slide) in enumerate(part):
        first=i==0
        last=i+1==len(part)
        rise=min(.33 if first else .165,span*.32)
        overlap=rise*(1.22 if not last else .83)
        fall=min(.61 if last else .23,span*(.49 if last else .38))
        if not first:
            slide*=min(1.,span*1.8)
        a=min(.17 if bowed else .11,.26*span)
        path=[(0,slide),(.30*a,slide*.89),(a,4.2),(a+min(.13,.27*span),.0),
              (span*.83,.0),(span+overlap,-8 if last else -2)]
        hall.note(inst,at,pitch,span+overlap,level,pan=pan+.04*np.sin(1.3*i),
                  rise=rise,fall=fall,bend=path,send=.53 if inst=='solo' else .62,
                  offset=.09+.30*hall.seed.random() if bowed or inst=='brass' else .035,
                  bloom=-2.04 if last else 1.05 if span>.9 else 0.)
        at+=span


def low(hall,at,key,level,open_head=False):
    """分开记录低鼓腔、手槌的擦音和鼓架向两侧传出的回声。"""
    if open_head:
        hall.note('shell',at-.017,'ff_1',2.52,level-.64,shift=-4.,send=.59,pan=-.26)
        hall.note('shell',at+.052,'ff_2',2.67,level-4.75,shift=-6.47,send=.58,pan=.27)
    else:
        hall.note('shell',at-.012,'f_1',2.13,level-2.43,shift=-4.8,send=.56,pan=-.16)
    u=np.arange(round(2.6*S))/S
    hz=440*2**((key-69)/12)
    # The dominant membrane resonance falls as the tension relaxes.
    phase=TAU*hz*(u+.017*(1.-np.exp(-u/.043)))
    body=(np.sin(phase)+.25*np.sin(phase*1.54)*np.exp(-u*4.7))*np.exp(-u*3.52)
    body*=ramp(u/.027)*ramp((2.60-u)/.4)
    hall.route(at+.024,body*db(level-3.9)/strongest(body),.0,.21)


    if key>=35:
        # A sympathetic low head below the stroke, with a brief, irregular tail.
        f=hz*.5
        tail=np.sin(TAU*f*(u+.011*(1.-np.exp(-u/.078)))+.63)
        tail*=ramp(u/.098)*ramp((2.6-u)/.66)*np.exp(-u*(1.22 if open_head else 1.8))
        hall.route(at+.054,tail*db(level-(2.7 if open_head else 4.6))/strongest(tail),.0,.075)
        if open_head:
            hall.note('bass',at-.065,key-12,2.83,level-6.8,pan=.0,offset=.47,
                      rise=.53,fall=.95,bloom=-2.49,send=.16)


def sweep(hall,at,span,level):
    # Unequal gaps follow the thumb as it picks up speed, then settles on D.
    for step,key,gain in [(1.,57,-4.1),(.73,59,-3.4),(.52,64,-2.2),
                          (.34,69,-1.3),(.2,71,-2.1),(.0,74,.0)]:
        hall.note('vib' if not step else 'tranh',at-step*span,key,1.64 if not step else .88,
                  level+gain,bend=() if step else [(0,-24),(.05,-20),(.15,3.),(.28,0.)],
                  pan=-.29+.09*(1-step),send=.45,cutoff=8700)


def hands(hall,at,step,weights,dynamic):
    """轻击鼓边的落指时差与两次真鼓录音交替。"""
    rng=hall.seed
    for i,v in enumerate(weights):
        if not v:continue
        take='HitMuted_v2_rr1_Sum' if v<.5 else ('Hit_v2_rr1_Sum','Hit_v2_rr2_Sum')[i%2]
        if v>.87:take='Hit_v3_rr1_Sum'
        hall.note('skin',at+i*step+rng.uniform(-.016,.009),take,.87,
                  dynamic+20*np.log10(v),shift=rng.uniform(-3.94,-2.52),pan=.18*(-1)**i,send=.44)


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
        bed *= (volume*(.79 if source=='lake' else .88))[:, None]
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
    # The last D of the distant flute sustains on its room reflections.
    # Pull the side return in slowly to keep this note stable on a single speaker.
    start=round(87.05*S)
    end=x[start:]
    narrow=ramp((t[start:]-87.05)/1.02)
    end *= (1.+.065*narrow[:,None])
    side=(end[:,0]-end[:,1])*.5*narrow*.87
    end[:,0]-=side
    end[:,1]+=side
    # Dim the ensemble as we pass under the timber lintel and enter the throne room.
    levels = [(0, .83), (4., -1.65), (9., -1.09), (12., -.16), (14., .45), (18., -.51),
              (21., -.67), (22.81, -.42), (24.51, -2.93), (25.61, -2.37),
              (26.38, .45), (29.22, -.51), (30.7, -.97), (32.81, -1.59),
              (34.51, -.25), (37., .02), (40.85, -1.22), (42.89, -2.05),
              (44.54, .2), (47.81, -.41), (51.41, -.35), (52.88, .17),
              (54.94, -.15), (56.46, -.55), (58.82, -.8), (63., -.07),
              (67.12, -.29), (70., -.64), (73.25, -.84), (74.72, -.26),
              (79., -.47), (82., -1.03), (85., -2.32), (89.5, -1.67)]
    x *= db(np.interp(t, *zip(*levels)))[:, None]
    # Let the three transitions into open water change the apparent size of
    # the orchestra. Pull back during the covered walk and between drum strokes.
    release = [(0,.25),(8,.32),(12.91,-.66),(13.6,.31),(17.2,.0),(19,-.7),
               (23.48,-1.6),(25.5,-.7),(26.67,.31),(29.93,-.45),(32.,-.87),
               (36.,-.23),(40.,.11),(43.,.1),(48.,-.62),(51.56,-.35),(52.46,.44),
               (55.,-.04),(56.48,-1.31),(59.,-.75),(62.,-.34),(65.8,-.18),
               (68.71,-.31),(71.5,.02),(72.91,-.68),(73.46,-1.94),
               (73.88,.30),(74.73,.69),(76.79,.84),(79.33,1.16),(80.3,.96),
               (82.27,.44),(84.64,-.53),(85.57,-1.13),(89.5,-.2)]
    x *= db(np.interp(t,*zip(*release)))[:,None]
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
    # This FLAC is the soundtrack carried in the Blender edit and both trailers.
    lossless=output.with_suffix('.flac')
    subprocess.run([*cmd,'-y','-i',str(output),'-c:a','flac','-compression_level','8',str(lossless)],check=True)
    pcm24=lambda p:subprocess.check_output([*cmd,'-i',str(p),'-f','s24le','-'])
    assert pcm24(lossless)==pcm24(output)
    print('FLAC SHA256',hashlib.sha256(lossless.read_bytes()).hexdigest(),flush=True)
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
