# SPDX-License-Identifier: GPL-3.0-or-later
"""Analyse the pitches and envelopes of downloaded notes without writing audio."""
import subprocess,sys, numpy as np, imageio_ffmpeg
for f in sys.argv[1:]:
 a=np.frombuffer(subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i',f,'-ac','1','-ar','12000','-f','f32le','-']),dtype='<f4')
 print(f,len(a)/12000)
 for i in range(0,len(a)-1200,1200):
  b=a[i:i+1200]
  freq=np.abs(np.fft.rfft(b*np.hanning(len(b)),n=24000))
  p=np.flatnonzero((freq[1:-1]>freq[2:])&(freq[1:-1]>freq[:-2]))+1
  top=p[np.argsort(-freq[p])][:3]
  print(f'{i/12000:4.1f} {int(10*np.log10(1e-10+np.mean(b**2))):3} '+','.join(f'{69+12*np.log2(k/880):.1f}' for k in top))
