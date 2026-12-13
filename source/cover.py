# SPDX-License-Identifier: GPL-3.0-or-later
"""Exhibition cover typeset directly on the wide shot of Pengdao."""
from pathlib import Path
import subprocess as sp
from premiere import d,ff,base,root
from lettering import headline,words
def cover():
    title=headline()
    width,height=title.size
    album=root/'gallery'
    # No interpolation, synthesized scenery or backing image. Use the graded
    # pre-encode shot if available, or the same frame of the final MP4.
    src=d/'printcut/21.mp4'
    start=0
    if not src.exists():src=album/'圆明园.mp4';start=80
    for name,img in [('title',title),('sub',words('三园数字复原计划',70,31,1152,bold=True))]:
        img.save(d/(name+'.png'))
    x,y=1920,715
    f=f'[0]eq=brightness=-0.054:contrast=1.1:gamma=.91,vignette=PI/5.8[v];[v][1]overlay={x}-overlay_w/2:{y}-overlay_h/2:format=auto[a];[a][2]overlay={x}-overlay_w/2:{y}+306-overlay_h/2:format=auto,format=yuvj444p'
    sp.run(base+['-ss',str(start+2.25),'-i',src,'-i',d/'title.png','-i',d/'sub.png','-filter_complex_threads','2','-filter_complex',f,'-frames:v','1','-q:v','1',album/'圆明园封面.jpg'],check=True)
    sp.run(base+['-i',album/'圆明园封面.jpg','-vf','crop=2848:1602:496:2,scale=2560:1440:flags=lanczos','-q:v','1',album/'圆明园封面16x9.jpg'],check=True)
if __name__=='__main__':cover()
