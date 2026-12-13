# SPDX-License-Identifier: GPL-3.0-or-later
"""Mix the two archival field excerpts at picture time. Python 3, NumPy and FFmpeg."""
from pathlib import Path
import subprocess,shutil
import numpy as np
root=Path(__file__).resolve().parents[1]
fx=root/'sound'
ff=shutil.which('ffmpeg')
if not ff:
    from imageio_ffmpeg import get_ffmpeg_exe
    ff=get_ffmpeg_exe()
cmd=[ff,'-nostdin','-loglevel','error']
rate=48000
def read(name,filters):
    block=subprocess.check_output([*cmd,'-i',str(fx/name),'-af',filters,'-ac','2','-ar',str(rate),'-f','f32le','-'])
    arr=np.frombuffer(block,dtype='<f4').reshape(-1,2)
    assert len(arr)==19*rate
    return arr/(np.mean(arr*arr)**.5+1e-10)
def envelope(cues):
    # Half-cosine ramps carry over the cuts without resetting the field audio.
    sec=np.arange(rate*19)/rate
    env=np.zeros_like(sec)
    for (start,db1),(end,db2) in zip(cues,cues[1:]):
        pick=(sec>=start)&(sec<end)
        t=(sec[pick]-start)/(end-start)
        env[pick]=10**(db1/20)+(10**(db2/20)-10**(db1/20))*(.5-.5*np.cos(np.pi*t))
    return env[:,None]
def compose(target):
    lap=read('lake.flac','highpass=f=115:p=2,lowpass=f=5700:p=2')
    trees=read('summer.flac','highpass=f=310:p=2,lowpass=f=4850:p=2,lowpass=f=6300:p=2')
    # Remain close to the right-hand bank in the gallery. Duck behind the screen,
    # open back out over the lotus pond, then let the insects recede at twilight.
    wet=envelope([(0,-96),(.8,-36),(2.4,-34),(3.4,-29),(5.4,-27),(6.5,-32),(8.5,-32),(9.65,-40),(11.55,-41),(12.45,-29),(14.35,-28),(15.45,-26),(17.5,-30),(19,-96)])
    air=envelope([(0,-96),(.7,-40),(2.1,-39),(4.6,-44),(6.2,-42),(8.4,-43),(9.6,-52),(11.35,-52),(12.45,-44),(14.35,-43),(16,-51),(18,-52),(19,-96)])
    mix=wet*lap+air*trees
    mix[6*rate:9*rate,0]*=1-.18*np.sin(np.arange(3*rate)*np.pi/(3*rate))**2
    mix*=min(1,.75/np.max(abs(mix)))
    print('Peak/RMS dBFS',20*np.log10([np.max(abs(mix)),np.mean(mix**2)**.5]))
    target.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run([*cmd,'-y','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-c:a','pcm_s24le',str(target)],input=mix.astype('<f4').tobytes(),check=True)
if __name__=='__main__':compose(root/'.work'/'mix.wav')
