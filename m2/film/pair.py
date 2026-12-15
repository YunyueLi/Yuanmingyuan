# SPDX-License-Identifier: GPL-3.0-or-later
"""Two captioned, landscape posts for X accounts with a 140-second limit."""
from pathlib import Path
from conform import call,enc,A,X,F,V,C,W,bin
from caption_layout import letter
import os, re, json
from verify import verify
os.environ['YMY_CAPTION_FACE']='Georgia'
out=X/'X分段'
out.mkdir(exist_ok=True)
def stamp(t):
    return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}'
def convert(tc):
    h,m,s,ms=map(int,re.split('[,:]',tc))
    return (3600*h+60*m+s)*1000+ms
for name,src,bg,offset,duration,tag in [
 ('01 圆明园',W/'gallery/圆明园.mp4',A/'film90.wav',0,90,'post1'),
 ('02 入画行游',V/'ui/demo.mp4',A/'tour96.wav',90,96,'post2')]:
    for lang in ['en','zh']:
        subs=[]
        for part in (C/f'full.{lang}.srt').read_text().strip().split('\n\n'):
            i,ts,*lines=part.splitlines()
            if int(i)==2 and lang=='zh':continue
            a,b=[convert(t)-offset*1000 for t in ts.split(' --> ')]
            if a<0 or b>duration*1000:continue
            subs.append(str(i)+'\n'+stamp(a)+' --> '+stamp(b)+'\n'+'\n'.join(lines))
        if lang=='en':
            feed=bin/(tag+'.srt')
            feed.write_text('\n\n'.join(subs)+'\n')
            marker=bin/(tag+'.ass')
            letter(feed,marker)
            m=marker.read_text().replace('Georgia,49,','Georgia,46,').replace('100,100,2,0,1','100,100,0.4,0,1')
            if not offset:
                m+='Dialogue: 0,0:00:14.20,0:00:18.25,Garden,,0,0,0,,{\\pos(960,965)\\fad(250,250)}Yuanmingyuan    /    Reconstructing the Three Gardens\n'
            marker.write_text(m)
        srt=out/f'{name}.{lang}.srt'
        srt.write_text('\n\n'.join(str(n+1)+'\n'+s.split('\n',1)[1] for n,s in enumerate(subs))+'\n')
    target=out/(name+'.mp4')
    call(['-i',src,'-i',bg,'-map','0:v','-map','1:a','-map_chapters','-1','-map_metadata','-1',
          '-vf',"ass=filename='"+str(marker)+"'",'-af','afade=t=in:st=0:d=0.15,afade=t=out:st='+str(duration-.42)+':d=0.42',
          *enc,'-crf','15','-maxrate','16M','-bufsize','24M','-c:a','aac','-b:a','320k','-metadata','title='+name],target)
    assert target.stat().st_size<512000000
    verify(target,24*duration,tag+'-qc')
