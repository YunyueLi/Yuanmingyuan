# SPDX-License-Identifier: GPL-3.0-or-later
"""Encode only this shoot. No fallback to staged releases or old recordings."""
from pathlib import Path
import os,sys,subprocess as sp,hashlib,struct,json,shutil,re
import optics
F=Path(__file__).resolve().parent;V=F.parent;W=V.parent;A=V/'audio';X=V/'release';C=F/'captions';bin=F/'intermediate'
base=[os.environ['FFMPEG'],'-hide_banner','-nostdin','-y','-v','error','-xerror','-threads','3','-filter_complex_threads','3','-filter_threads','3']
tags=['-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv']
enc=['-c:v','libx264','-profile:v','high','-g','48','-threads','4','-preset','fast','-video_track_timescale','24000',*tags]
def call(args,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    dest=target.with_suffix('.tmp'+target.suffix)
    sp.run([*base,*args,'-movflags','+faststart+write_colr',dest],check=True)
    dest.replace(target)
def cuts():
    bin.mkdir(exist_ok=True,parents=True)
    for i,count in enumerate(optics.FRAMES,1):
        inputs=F/'film'/f'{i:02}'
        out=bin/f'{i:02}.mp4'
        frames=sorted(inputs.glob('*.png'))
        assert [a.name for a in frames]==[f'{j:04}.png' for j in range(count)],(i,len(frames),count)
        src=[]
        for f in frames:
            with f.open('rb') as fp:
                assert struct.unpack('>IIBB',fp.read(26)[16:26])==(1920,1080,16,2),f
                fp.seek(-12,2)
                assert fp.read()[4:8]==b'IEND',f
            src.append(f.stat().st_mtime_ns)
        if out.exists() and out.stat().st_mtime_ns>max(src+[Path(__file__).stat().st_mtime_ns]):continue
        args=['-framerate','24','-start_number','0','-i',inputs/'%04d.png']
        # Five frame local filter. Neighbouring exposures contribute only within
        # a small bounded intensity range. No crossing cuts, warping or interpolation.
        filters='scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd,format=yuv444p10le,atadenoise=0a=0.010:0b=0.019:1a=0.009:1b=0.018:2a=0.009:2b=0.018:s=5'
        if i==4:
            for name in ('title','sub'):
                args+=['-loop','1','-framerate','24','-i',W/'.work/premiere'/f'{name}.png']
            filters=('[0:v]'+filters+'[p];'
                     '[1:v]scale=622:-2:flags=lanczos,format=rgba,fade=in:st=.18:d=.92:alpha=1,fade=out:st=4.34:d=.76:alpha=1[h];'
                     '[2:v]scale=409:-2:flags=lanczos,format=rgba,fade=in:st=.88:d=.82:alpha=1,fade=out:st=4.17:d=.68:alpha=1[t];'
                     '[p][h]overlay=x=(W-w)/2:y=H*.51-h/2:shortest=1:format=auto[p2];'
                     '[p2][t]overlay=x=(W-w)/2:y=H*.64-h/2:shortest=1:format=auto,format=yuv420p[v]')
            args+=['-filter_complex',filters.replace('st=.','st=0.').replace('d=.','d=0.'),'-map','[v]']
        else:args+=['-vf',filters+',format=yuv420p']
        print('CONFORM',i,count,flush=True)
        call([*args,'-an','-frames:v',str(count),*enc,'-crf','12'],out)
    (bin/'shots.txt').write_text(''.join(f"file '{i:02}.mp4'\n" for i in range(1,23)))
    call(['-f','concat','-safe','1','-i',bin/'shots.txt','-i',A/'film90.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-metadata','title=圆明园','-metadata','comment=三园数字复原计划  阶段复原影像'],W/'gallery/圆明园.mp4')
    for ln in ('zh','en'):shutil.copyfile(C/f'premiere.{ln}.srt',W/f'gallery/圆明园.{ln}.srt')
    print('CONFORMED PREMIERE',flush=True)
def tracks():
    X.mkdir(exist_ok=True,parents=True)
    for ln in ('zh','en'):
        text=(C/f'full.{ln}.srt').read_text()
        if ln=='zh':
            lines=text.strip().split('\n\n')
            assert '三园数字复原计划' in lines[1]
            lines.pop(1)
            text='\n\n'.join(str(k+1)+'\n'+v.split('\n',1)[1] for k,v in enumerate(lines))+'\n'
        (X/f'圆明园项目介绍.{ln}.srt').write_text(text)
    shutil.copyfile(A/'src/CREDITS.md',X/'原声署名.md')
def release():
    tracks()
    # Maintain the original 24p timing. The second source starts on its true
    # first presentation timestamp. A single 186 s mix spans the join.
    cuts=bin/'reel.txt'
    cuts.write_text("file '../../.."+"/gallery/圆明园.mp4'\nduration 90\nfile '../../ui/demo.mp4'\nduration 96\n")
    metadata=bin/'chapters.ffmeta'
    points=[(0,'檐下'),(19,'入苑'),(37,'四面临水'),(56,'水法'),(74,'福海'),(90,'从画中出发'),(107.5,'三园舆图'),(130,'时辰与行游'),(154,'机关与格物'),(169,'取景与影像志'),(186,'')]
    metadata.write_text(';FFMETADATA1\ntitle=圆明园 三园数字复原计划\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(t*1000)}\nEND={round(e*1000)}\ntitle={name}\n' for (t,name),(e,_) in zip(points,points[1:])))
    subs=['-i',X/'圆明园项目介绍.zh.srt','-i',X/'圆明园项目介绍.en.srt']
    inputs=['-i',W/'gallery/圆明园.mp4','-i',V/'ui/demo.mp4','-i',A/'master186.wav',*subs,'-i',metadata]
    cut='[0:v]trim=end_frame=2160,settb=1/24,setpts=N[a];[1:v]trim=end_frame=2304,settb=1/24,setpts=N[b];[a][b]concat=n=2:v=1:a=0,fps=24,setsar=1'
    submap=['-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:1','language=eng','-disposition:s:0','default','-disposition:s:1','0']
    for name,limit,crf in [('圆明园项目介绍',34,13),('圆明园项目介绍X',13,16)]:
        out=X/(name+'.mp4')
        call([*inputs,'-filter_complex',cut+'[v]','-map','[v]','-map','2:a','-map','3','-map','4','-map_metadata','5','-map_chapters','5',*enc,'-maxrate',f'{limit}M','-bufsize',f'{limit*2}M','-crf',str(crf),'-c:a','aac','-b:a','320k',*submap],out)
        print(out,flush=True)
    # Platform uploads can discard text tracks. Also provide a Chinese open-caption edition.
    from caption_layout import letter
    subpath=str(bin/'release.ass')
    letter(C/'full.zh.srt',Path(subpath))
    call([*inputs,'-filter_complex',cut+",ass=filename='"+subpath+"'[v]",'-map','[v]','-map','2:a','-map','4','-map_metadata','5','-map_chapters','5',*enc,'-crf','14','-c:a','aac','-b:a','320k','-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','0'],X/'圆明园项目介绍中文字幕.mp4')
if __name__=='__main__':
    {'film':cuts,'full':release,'tracks':tracks}[sys.argv[1]]()
