# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the 24 fps exhibition print from the native WebGL negatives."""
import os,shutil,json,subprocess as sp,sys,time,hashlib,argparse
from pathlib import Path
import lettering
root=Path(__file__).resolve().parents[1]
os.chdir(root)
d=root/'.work/premiere'
d.mkdir(exist_ok=True,parents=True)
ff=os.getenv('FFMPEG') or shutil.which('ffmpeg')
if not ff:
    import imageio_ffmpeg
    ff=imageio_ffmpeg.get_ffmpeg_exe()
base=[ff,'-nostdin','-loglevel','error','-y','-threads','2','-filter_threads','2']
raw=['-f','rawvideo','-pix_fmt','yuv420p']
reader=raw+['-colorspace','bt709','-color_range','tv','-s','3840x1608','-r','24','-i','-']
tags=['-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv']
# Keep AVC VUI and the MP4 colour box consistent when copying packets.
display=['-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0:sample_aspect_ratio=1/1',*tags]
# Exposure offset, dye density, warmth, and green-magenta bias.
look=[
 (-.20,.97,.7,-1),(.06,.97,-2.2,-1.2),(-.18,.89,-2.3,-1.4),(-.39,.88,-1.6,-1.2),
 (-.06,.92,.15,-.8),(-.10,.95,-.25,-.5),(-.13,.91,-.3,-.1),(.12,.91,.16,-1.2),
 (.01,.92,-.25,-1.1),(-.13,.91,-.75,-.7),(.06,.84,-.1,-.8),(.13,.94,.1,-.5),
 (-.11,.81,-.12,-.5),(-.23,.96,-.15,-.3),(.22,.91,.3,-.9),(-.34,.87,-1,-1),
 (-.45,.84,-1.2,-1.35),(-.37,.92,-1,-1.3),(-.28,.89,-.45,-1.3),(-.21,.99,-.75,-.7),
 (-.16,1.04,.52,-.6),(.10,.88,-1.4,-.85)]
takes=json.loads((root/'source/premiere.json').read_text())
assert len(look)==len(takes)==22
def prep():
    for name in ['print','spark']:
        file=root/'source'/(name+'.cpp')
        if not (d/name).exists() or file.stat().st_mtime_ns>(d/name).stat().st_mtime_ns:
            sp.run([os.getenv('CXX','c++'),'-O3','-std=c++17',file,'-o',d/name],check=True)
    lettering.make()
def cuts():
    start=0
    for i,t in enumerate(takes,1):
        n=int(24*t[1])
        yield i,'%02d'%i,start,n
        start+=n
    assert start==2160
def pipe(commands):
    stages=[]
    for j,cmd in enumerate(commands):
        inp=stages[-1].stdout if stages else None
        stages.append(sp.Popen(cmd,stdin=inp,stdout=sp.PIPE if j<len(commands)-1 else None))
        if inp:inp.close()
    if any([p.wait() for p in stages]):raise RuntimeError(commands)
def scan(i,tag,start,n,proof,frame=None):
    src=d/(tag+'.mp4')
    absolute=frame if frame is not None else n//2
    if proof and not src.exists():
        # Single-frame contact sheet only. The print path refuses missing frames.
        read=base+['-i',d/(tag+'m.jpg'),'-vf','scale=3840:1608:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p']
    else:
        if not src.exists():raise FileNotFoundError(src)
        read=base+(['-ss',str(absolute/24)] if proof else [])+['-i',src,'-an']
    if proof:
        n=1;start+=absolute;read+=['-frames:v','1']
    cmd=[read+raw+['-']]
    if not proof and i in [2,3,4,11,12,14,17,18,19,20,21,22]:
        rect='0,680,3840,928' if i in [2,11,12,14,17,18,19,20,21,22] else '0,0,3840,1608'
        cmd.append([d/'spark',*(['--basin'] if i==18 else []),'--roi',rect,'--report',d/(tag+'-spark.csv')])
    cmd.append([d/'print',str(start),str(n),*map(str,look[i-1]),d/'type.dat'])
    return cmd
def preview(selection):
    for i,tag,start,n in cuts():
        if selection and i not in selection:continue
        cmd=scan(i,tag,start,n,True)
        cmd.append(base+reader+['-frames:v','1','-vf','scale=1440:604:in_color_matrix=bt709:out_range=full:flags=lanczos','-q:v','2',d/(tag+'d.jpg')])
        pipe(cmd)
def conform(wait,selection=None):
    cache=d/'printcut';cache.mkdir(exist_ok=True)
    pending=[q for q in cuts() if not selection or q[0] in selection]
    while pending:
        for i,tag,start,n in pending.copy():
            src=d/(tag+'.mp4')
            if not src.exists():
                if not wait:raise FileNotFoundError(src)
                continue
            dest=cache/(tag+'.mp4')
            state=cache/(tag+'.sha')
            key=hashlib.sha256()
            for p in (src,d/'print',d/'spark',Path(__file__),Path(lettering.__file__),root/'source/premiere.json'):
                key.update(p.read_bytes())
            if not(dest.exists() and state.exists() and state.read_text()==key.hexdigest()):
                cut=cache/(tag+'.part.mp4')
                t=time.monotonic()
                cmd=scan(i,tag,start,n,False)
                cmd.append(base+reader+['-c:v','libx264','-preset','fast','-threads','4','-profile:v','high','-level:v','5.1','-crf','14','-maxrate','92M','-bufsize','120M','-g','48','-bf','3','-x264-params','aq-mode=3:aq-strength=0.82:scenecut=0',*tags,'-an',cut])
                pipe(cmd)
                cut.replace(dest);state.write_text(key.hexdigest())
                print(tag,takes[i-1][0],n,round(time.monotonic()-t,2),'s',flush=True)
            pending.remove((i,tag,start,n))
        if pending:time.sleep(4)
    if selection:return
    concat=cache/'list.txt';concat.write_text(''.join('file '+tag+'.mp4\n' for i,tag,start,n in cuts()))
    score=d/'score.wav'
    if not score.exists():score=root/'sound/圆明园.flac'
    out=d/'master.mp4'
    sp.run(base+['-f','concat','-safe','1','-i',concat,'-i',score,'-map','0:v:0','-map','1:a:0','-c:v','copy',*display,'-c:a','aac','-b:a','320k','-ar','48000','-metadata','title=圆明园','-metadata','comment=圆明三园数字复原计划阶段影像','-movflags','+faststart+write_colr',out],check=True)
    print(out,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--proof',action='store_true');p.add_argument('--watch',action='store_true')
    p.add_argument('--cuts',type=int,nargs='*')
    args=p.parse_args()
    prep()
    if args.proof:preview(args.cuts)
    else:conform(args.watch,args.cuts)
