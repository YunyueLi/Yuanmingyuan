# SPDX-License-Identifier: GPL-3.0-or-later
"""Encode contiguous 24 fps Blender frames with no frame interpolation. Run in the project."""
import os,subprocess,shutil,struct
from ambience import compose
from pathlib import Path
from hashlib import sha256
from collections import Counter
root=Path(__file__).resolve().parents[1]
src=Path(os.getenv('FRAMES',root/'.work'/'frames'))
ff=shutil.which('ffmpeg')
if not ff:
    from imageio_ffmpeg import get_ffmpeg_exe
    ff=get_ffmpeg_exe()
destination=root/'gallery'/'水殿.mp4'
sizes=set();hashes=Counter()
for i in range(1,457):
    img=src/f'{i:04d}.png'
    binary=img.read_bytes()
    if not (binary.startswith(b'\x89PNG\r\n\x1a\n') and binary[-8:-4]==b'IEND'):raise ValueError(img)
    sizes.add(struct.unpack('>II',binary[16:24]))
    hashes[sha256(binary).digest()]+=1
if len(hashes)!=456 or len(sizes)!=1:raise ValueError((len(hashes),sizes))
print('456 distinct frames',sizes,flush=True)
mix=root/'.work'/'mix.wav'
compose(mix)
encoded=root/'.work'/'output.mp4'
proc=['-nostdin','-hide_banner','-loglevel','error']
subprocess.run([ff,*proc,'-y','-framerate','24','-start_number','1','-i',str(src/'%04d.png'),'-i',str(mix),'-t','19','-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','224k','-ar','48000','-metadata','title=水殿','-metadata','comment=Ambient recording excerpts: Dsw4 / Waves.ogg (public domain), Ngguls / 蝉鸣.ogg (CC0), Wikimedia Commons. Edited and mixed.','-c:v','libx264','-threads','5','-preset','slow','-crf','15','-pix_fmt','yuv420p','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',str(encoded)],check=True)
info=subprocess.check_output([ff,*proc,'-v','error','-i',str(encoded),'-map','0:v:0','-f','framemd5','-'])
frames=[line for line in info.splitlines() if line and not line.startswith(b'#')]
assert len(frames)==456 and len(set(line.split(b",")[-1] for line in frames))==456
audio=subprocess.check_output([ff,*proc,'-i',str(encoded),'-map','0:a:0','-ar','48000','-ac','2','-f','s16le','-'])
assert 0<=len(audio)//4-19*48000<1024
encoded.replace(destination)
print('Verified',len(frames),'frames,',len(set(line.split(b",")[-1] for line in frames)),'different decoded frames.')

