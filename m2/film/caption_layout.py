# SPDX-License-Identifier: GPL-3.0-or-later
"""Open captions in the 1920 × 1080 delivery frame, positioned outside the active controls."""
import os,re
from pathlib import Path
def letter(src: Path,out: Path):
    face=os.environ.get('YMY_CAPTION_FACE','Noto Serif CJK SC')
    assert not any(c in face for c in ',\n\r')
    pre=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Garden,{face},49,&H00EAF6FE,&H00FFFFFF,&H65121110,&H80121110,0,0,0,0,100,100,2,0,1,2.4,2,2,80,80,75,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # Keys use the original timeline cue numbers. The second title is on the negative.
    positions={12:(960,186),13:(960,919),14:(1030,163),15:(960,171),
               16:(960,1026),17:(960,942),18:(960,165),19:(960,994),
               20:(1300,968),21:(1300,968),22:(960,965),23:(960,965),
               24:(960,864),25:(960,915),26:(968,955),27:(628,978),
               28:(960,865),29:(960,178),30:(960,162)}
    def clock(tag):
        h,m,s,ms=map(int,re.split('[,:]',tag))
        cs=round((3600*h+60*m+s)*100+ms/10)
        return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
    events=[]
    for part in src.read_text().strip().split('\n\n'):
        id,span,*lines=part.splitlines()
        if int(id)==2:continue
        x,y=positions.get(int(id),(960,1003))
        a,b=map(clock,span.split(' --> '))
        line=r'\N'.join(lines)
        events.append(fr'Dialogue: 0,{a},{b},Garden,,0,0,0,,{{\pos({x},{y})\fad(100,135)\blur0.55}}'+line)
    out.write_text(pre+'\n'.join(events)+'\n')
