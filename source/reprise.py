# SPDX-License-Identifier: GPL-3.0-or-later
"""Conform selected 24 fps camera retakes. Copy untouched picture and sound packets.
Example (from the repository): python source/reprise.py 水殿 04 .work/arc
All source clips must be closed GOP and begin with IDR. A mismatched proof is rejected.
"""
from pathlib import Path
import json,os,shutil,subprocess as sp,tempfile,sys
root=Path(__file__).resolve().parents[1]
ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
if not ff:
    import imageio_ffmpeg
    ff=imageio_ffmpeg.get_ffmpeg_exe()
def call(*args):
    return sp.check_output([ff,'-v','error','-xerror','-nostdin','-threads','3',*map(str,args)])
def frames(path):
    # Lossless packet copy is also checked after decoding. Check timestamps, no duplicates.
    rows=call('-i',path,'-map','0:v:0','-an','-vf','scale=256:-2:flags=area','-threads','1','-fps_mode','passthrough','-f','framemd5','-')
    records=[x.split(b',') for x in rows.splitlines() if not x.startswith(b'#')]
    for i,r in enumerate(records):
        if int(r[2])!=i:raise ValueError((path,i,r))
    return [x[-1] for x in records]
def audio(path):
    return call('-i',path,'-map','0:a:0','-c','copy','-f','hash','-')
def conform(name,replacements,folder):
    seq={'入苑':'itinerary','听泉':'springs','水殿':'lakeside'}[name]
    takes=json.loads((root/'source'/(seq+'.json')).read_text())
    master=root/'gallery'/(name+'.mp4')
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/master.name
    if master.resolve()==dest.resolve():raise ValueError('选择临时交片目录')
    assert replacements and replacements<=set(range(1,len(takes)+1))
    old=frames(master)
    with tempfile.TemporaryDirectory(dir=folder) as d:
        tmp=Path(d)
        parts=[];expected=[];index=0
        for n,(label,seconds,*_) in enumerate(takes,1):
            length=round(seconds*24)
            piece=tmp/f'{n:02}.mp4'
            if n in replacements:
                clip=root/'.work'/seq/piece.name
                values=frames(clip)
                assert len(values)==length,(label,len(values),length)
                expected+=values
                piece.symlink_to(clip.resolve())
            else:
                call('-ss',index/24,'-i',master,'-map','0:v:0','-an','-frames:v',length,'-c:v','copy',piece)
                expected+=old[index:index+length]
            index+=length
            parts.append(f"file '{piece.name}'\nduration {seconds}\n")
        assert index==len(old)
        (tmp/'parts').write_text(''.join(parts))
        target=tmp/'conform.mp4'
        call('-f','concat','-safe','0','-i',tmp/'parts','-i',master,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',target)
        actual=frames(target)
        assert len(actual)==len(expected),(len(actual),len(expected))
        mismatches=[i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b]
        assert not mismatches,mismatches[:30]
        assert audio(target)==audio(master)
        target.replace(dest)
        print(name,sorted(replacements),len(actual),'frames matched, audio packets matched.')
if __name__=='__main__':conform(sys.argv[1],set(map(int,sys.argv[2].split(','))),Path(sys.argv[3]))
