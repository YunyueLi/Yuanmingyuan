# SPDX-License-Identifier: GPL-3.0-or-later
"""Stereo soundscape and original sparse plucked-string figure for the three live-engine films."""
import json,sys,subprocess,wave
from ambience import read,cmd,root,rate,np
water='--water' in sys.argv
springs='--springs' in sys.argv
source='springs' if springs else 'lakeside' if water else 'itinerary'
title='听泉' if springs else '水殿' if water else '入苑'
cuts=json.loads((root/'source'/(source+'.json')).read_text())
seconds=sum(x[1] for x in cuts)
length=round(seconds*rate)
work=root/'.work'/source;work.mkdir(exist_ok=True,parents=True)
wav=(work.parent if water else work)/'mix.wav'
def bed(name,cues,offset):
    raw=read(name+'.flac','highpass=f=105:p=2,lowpass=f=5900:p=2')
    tracks=np.zeros((length,2));pitch=16*rate;n=rate*3
    w=.5-.5*np.cos(np.arange(n)*np.pi/n)
    raw[:n]*=np.sqrt(w[:,None]);raw[-n:]*=np.sqrt(1-w[:,None])
    for j in range(-offset,length,pitch):
        end=min(length,j+len(raw))
        tracks[max(0,j):end]+=raw[max(0,-j):end-j]
    ax=np.arange(0,length)/rate
    db=np.interp(ax,*zip(*cues))
    return tracks*10**(db[:,None]/20)
def mix():
    score=bed('summer',[(0,-90),(2,-39),(11,-38),(13.1,-50),(16.7,-47),(18,-36),(24,-39),(26.8,-46),(30,-36),(34,-47),(40,-42),(44,-36),(52,-41),(57,-43),(61,-48),(seconds,-97)],6*rate)
    score+=bed('lake',[(0,-90),(2,-49),(4,-45),(6.2,-32),(8,-34),(10,-48),(16,-52),(20,-43),(22,-30),(25,-31),(27,-37),(31,-29),(34,-37),(39,-29),(46,-31),(49,-28),(55,-26),(57,-31),(60,-33),(seconds,-99)],10*rate)
    # Inharmonic modes with increasingly short high partials. This is an original underscore.
    notes=[(1.26,45,.93),(4.14,52,.67),(5.22,55,.55),(8.6,50,.84),(10.23,52,.38),(13.19,43,.92),(18.47,50,.6),(20.8,57,.92),(22.42,60,.61),(23.29,62,.44),(25.94,55,.78),(30.3,64,.32),(32.2,62,.42),(33.54,48,.81),(35.69,55,.46),(38.8,57,.63),(43.12,52,.5),(44.61,55,.42),(46.7,50,.53),(49.92,55,.56),(51.74,57,.52),(54.69,52,.46),(56.82,45,.89),(57.65,52,.47)]
    if springs:
        score=bed('summer',[(0,-92),(2,-38),(5,-31),(8,-37),(11.2,-36),(12,-59),(16,-57),(18,-40),(25,-48),(30,-39),(32,-93)],7*rate)
        score+=bed('lake',[(0,-84),(1.7,-36),(4,-51),(7,-51),(8.4,-31),(11.8,-32),(12.3,-50),(15.72,-48),(16.5,-33),(20,-27),(22,-24),(28,-28),(30,-32),(32,-94)],9*rate)
        notes=[(1.04,43,.86),(2.93,50,.52),(4.22,55,.65),(5.81,57,.39),(7.33,50,.7),(8.92,52,.56),(10.44,45,.66),(15.79,43,.83),(17.42,50,.64),(18.86,57,.52),(19.71,62,.42),(21.72,64,.38),(23.82,55,.74),(25.72,60,.52),(26.16,57,.33),(27.63,50,.6),(28.37,43,.93),(29.19,55,.34)]
        # One damped contact per wooden peg and a room reflection. Phase follows the 48-tooth shaft.
        rng=np.random.default_rng(173)
        for hit in np.arange(0,seconds,2*np.pi/(48*.24)):
            if not 11.55<hit<16.36:continue
            n=rate//2;u=np.arange(n)/rate
            for lag,pan,gain in [(0,-.44,1),(.062,.5,.46),(.138,-.6,.24),(.204,.33,.13)]:
                i=round((hit+lag)*rate)
                f=rng.uniform(.971,1.027)
                pulse=sum(np.sin(u*f*hz*2*np.pi)*np.exp(-u*fade)*a for hz,fade,a in [(108,21,.65),(287,31,.47),(507,53,.22),(918,91,.31)])
                pulse+=np.exp(-u*406)*rng.normal(0,.44,n)
                score[i:i+n]+=pulse[:,None]*np.minimum(u*700,1)[:,None]*.034*gain*np.array([1.-pan,1.+pan])
        # Aerated spray, stereo decorrelation. Lower the cutoff as the camera draws back.
        from scipy.signal import butter,sosfilt
        tt=np.arange(length)/rate
        hiss=sosfilt(butter(3,[450,8600],fs=rate,btype='bandpass',output='sos'),rng.normal(0,1,score.shape),axis=0)
        score+=hiss*np.interp(tt,[0,15,18,19.8,20.38,23.9,26,28,30,32],[0,0,.0007,.0011,.006,.0047,.0058,.0039,.0028,0])[:,None]
    for i,(at,note,gain) in enumerate(notes):
        f=440*2**((note-69)/12)
        i0=round(at*rate);t=np.arange(min(6*rate,length-i0))/rate
        phi=2*np.pi*f*(t+.00045*(1-np.exp(-14*t))+.000036*np.sin(25*t)*np.minimum(t,.8))
        z=sum(np.sin(phi*k*np.sqrt(1+.000116*k*k)+.3*k)*np.sin(k*.56)*np.exp(-t*(.73+.24*k+.025*k*k))/k**1.05 for k in range(1,14))
        z*=np.minimum(1,t*180)*gain*.075
        for lag,amp,pan in [(0,1,.1*np.sin(i)),(.079,.28,-.43),(.122,.22,.47),(.241,.163,-.16),(.42,.1,.21),(.57,.053,-.3),(.691,.03,.34)]:
            pos=i0+round(lag*rate);dur=min(len(z),length-pos)
            score[pos:pos+dur]+=z[:dur,None]*amp*np.array([1-pan,1+pan])
    score[-rate:]*=np.linspace(1,0,rate)[:,None]
    score*=min(1.24,.82/np.max(np.abs(score)))
    with wave.open(str(wav),'wb') as dst:
        dst.setnchannels(2);dst.setsampwidth(2);dst.setframerate(rate)
        dst.writeframes((score*32767).astype('<i2').tobytes())
    print('Stereo',seconds,'s',20*np.log10(abs(score).max()),'dB peak')
def join():
    manifest=work/'sequence.txt';manifest.write_text(''.join(f"file '{i:02d}.mp4'\n" for i in range(1,len(cuts)+1)))
    movie=work/'master.mp4'
    subprocess.run([*cmd,'-y','-f','concat','-safe','1','-i',str(manifest),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-metadata',f'title={title}','-metadata','comment=Blender meshes / WebGL2. Original synthesis. Field layers: Dsw4 Waves.ogg PD, Ngguls 蝉鸣.ogg CC0, Wikimedia Commons.','-movflags','+faststart',str(movie)],check=True)
    log=subprocess.run([*cmd,'-i',str(movie),'-map','0:v:0','-vf','scale=240:-2','-fps_mode','passthrough','-f','framemd5','-'],capture_output=True,check=True).stdout
    hashes=[line.split(b',')[-1] for line in log.splitlines() if not line.startswith(b'#')]
    print('Decoded frames',len(hashes),'distinct',len(set(hashes)),flush=True)
    assert len(hashes)==round(seconds*24)==len(set(hashes))
    audio=subprocess.check_output([*cmd,'-i',str(movie),'-map','0:a:0','-f','s16le','-ar','48000','-ac','2','-'])
    assert abs(len(audio)//4-length)<2048
    movie.replace(root/'gallery'/(title+'.mp4'))
if __name__=='__main__':
    if '--join' not in sys.argv:
        if water:
            from ambience import compose
            compose(wav)
        else:mix()
    if '--audio' not in sys.argv:join()
