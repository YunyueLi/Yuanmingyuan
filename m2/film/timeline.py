# SPDX-License-Identifier: GPL-3.0-or-later
"""Export the M2 exhibition camera and captions. No imaging or media tools.

python3 -B timeline.py         writes subtitles and exact web frame/plate data
python3 -B timeline.py --check compares the staged files with the render rig

The first 13 fields retain the original chapter contract. The final dictionary
carries each shutter-centre pose as [eye xyz, aim xyz, axial focus in m].
Keep the half-frame still camera distinct from either of its two adjacent
exposures. Projection is from the same horizontal 36 mm gate in both engines.
"""
from pathlib import Path
from math import radians, sin, cos, dist
import argparse
import json
import os
import re
import subprocess
import optics

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAPTIONS = HERE/'captions'
IDS = ('changchun shore lotus shore gate inner hall throne hall hallway hallway '
       'qichun wisdom changchun pump fountain fountain fountain cascade heaven fuhai fuhai').split()
PLATES = {5:'大宫门',16:'午马',18:'海晏堂',19:'大水法'}
# Shot timing is in frames. Shot description references the local research
# notes 大宫门, 正大光明, 万方安和, 海岳开襟, 机汲与锡海, 生肖水法 and 蓬岛瑶台.
# The mechanical reconstruction is hypothetical. The noon fountain is a
# demonstration, not a statement of serviceability in 1860.
FILM = [
    (120,203,'京西，咸丰十年夏','West of Beijing, summer 1860'),
    (337,439,'圆明园\n三园数字复原计划','Yuanmingyuan\nReconstructing the Three Gardens'),
    (473,587,'穿过大宫门，御道向北。','Beyond the Great Palace Gate,\nthe imperial way leads north.'),
    (644,766,'循清代图样，重访正大光明殿。','Qing plans guide us back\nto Zhengda Guangming Hall.'),
    (902,1037,'万方安和，三十三间，四面临水。','Water surrounds the thirty-three bays\nof Wanfang Anhe.'),
    (1066,1146,'绮春园，鉴碧亭','Jianbi Pavilion, Qichun Garden'),
    (1254,1338,'长春园，海岳开襟','Haiyue Kaijin, Changchun Garden'),
    (1350,1464,'海晏堂后，轮转水升。\n提水机件据原理推演。','Water rises behind Haiyantang.\nThe wheel design is inferred.'),
    (1500,1667,'十二兽首轮流报时。\n此处演示正午齐喷。','The zodiac fountains mark the hours.\nHere all twelve flow together at noon.'),
    (1800,1905,'福海北岸，方壶胜境','Fanghu Shengjing, north shore of Fuhai'),
    (2050,2150,'舟近蓬岛瑶台，水上余晖未尽。','Light lingers on the lake\nnear Pengdao Yaotai.'),
]
# Seconds relative to the real-time capture. Text is kept off the shutter cut,
# the projected film title and the final return to the lake.
DEMO = [
    (1.0,5.0,'在影像志里暂停，走进这一帧。','Pause the film and step into the scene.'),
    (5.6,9.1,'行走间抬眼，拉近檐下的细节。','Look up as you walk.\nZoom in on the eaves.'),
    (10.0,14.0,'从行游录选一条路，随它入园。','Choose a guided walk in the journal.'),
    (14.2,17.2,'中途停步，改由自己掌方向。','Pause the route and take the lead.'),
    (18.2,23.0,'展开舆图，找到自己所在的地方。','Open the map to find your bearings.'),
    (24.5,29.1,'点选园景，从那里继续走。','Choose where to continue your walk.'),
    (30.2,33.8,'拨动时辰，看日影移过庭院。','Move the sun across the courtyard.'),
    (34.2,39.8,'循足迹回到收藏过的景致。','Retrace your steps to a saved view.'),
    (40.1,44.3,'调整画质、步速与转向。','Set image quality, pace and turn speed.'),
    (44.6,47.0,'随时查阅行游按键。','Check the controls as you go.'),
    (48.0,53.2,'同一处园景，有六种天光。','See one place in six kinds of light.'),
    (60.2,63.7,'隐去界面，独看湖山。','Hide the controls for an open view.'),
    (64.2,67.8,'切换轮喷与正午齐喷。','Switch from hourly jets to noon spray.'),
    (68.2,71.9,'看木齿咬合，连杆起落。','Watch the wooden gears mesh.'),
    (72.3,76.0,'在格物中转动马首，细看铜面。','Turn the horse head to study the bronze.'),
    (76.1,78.9,'翻开园志，查阅复原依据。','Read the reconstruction notes.'),
    (79.2,82.95,'取景、对焦，留下一张照片。','Frame the view, focus and shoot.'),
    (83.2,87.35,'回到影像志，对照朝暮。','Compare dawn and dusk in the gallery.'),
    (88.4,93.1,'再选一帧，从画中出发。','Choose another frame and step inside.'),
]


def stamp(frame):
    # Nearest millisecond, always from the original 24 Hz clock.
    ms = (frame*1000+12)//24
    hours,ms = divmod(ms,3600000)
    minutes,ms = divmod(ms,60000)
    seconds,ms = divmod(ms,1000)
    return f'{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}'


def srt(rows,lang,end):
    previous = 0
    lines = []
    for i,(start,stop,zh,en) in enumerate(rows,1):
        assert previous<=start<stop<=end and stop-start>24
        previous = stop
        line = zh if lang=='zh' else en
        assert not any(chr(p) in line for p in (183,8226,8231,12539))
        assert len(line.splitlines())<=2
        assert max(map(len,line.splitlines()))<=(20 if lang=='zh' else 40),line
        assert len(line)*24/(stop-start)<=(8 if lang=='zh' else 14),line
        lines.append(f'{i}\n{stamp(start)} --> {stamp(stop)}\n{line}\n')
    return '\n'.join(lines)


def compact(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)


def frame_at(shot,t):
    m = optics.sample(shot,t)
    eye,aim = m['eye'],m['aim']
    depth = sum((f-p)*(q-p) for p,q,f in zip(eye,aim,m['focus']))/dist(eye,aim)
    return [round(x,8) for x in (*eye,*aim,depth)]


def camera_table():
    path = ROOT/'source/premiere.json'
    old = json.loads(path.read_text(encoding='utf-8'))
    assert len(old)==len(IDS)==len(optics.TAKES)
    rows = []
    for j,(prev,n,dest) in enumerate(zip(old,optics.FRAMES,IDS),1):
        assert round(prev[1]*24)==n
        sample = optics.sample(j,.5)
        # The old edition's WebGL material compensation remains separate
        # from AgX exposure. Sky direction is derived from the physical rig.
        mode = dict(prev[7] if j!=22 else old[20][7])
        az,el = map(radians,(sample['az'],sample['el']))
        mode['axis'] = [round(v,8) for v in (sin(az)*cos(el),cos(az)*cos(el),sin(el))]
        if j==22:
            mode.update(amber=1.,mist=.086,haze=.00229)
        gain = {3:.25,4:-.21,15:1.47,16:-.04,21:-.53,22:-.45}.get(j,prev[6])
        frames = [frame_at(j,k/(n-1)) for k in range(n)]
        data = dict(ev=sample['ev'],sun=optics.sun(j),frames=frames)
        if j==22:
            data['skiff'] = [[round(x,8) for x in optics.boat(k/(n-1))] for k in range(n)]
        if j in PLATES:
            p = frame_at(j,.5)
            data['plate'] = [PLATES[j],p[:3],p[3:6],sample['lens']]
        rows.append([optics.TAKES[j-1].name,n/24,frames[0][:6],frames[-1][:6],
                     sample['lens'],int(j==22),gain,mode,dest,sample['stop'],prev[10],
                     list(optics.TAKES[j-1].via),[frames[0][6],frames[-1][6]],data])
    assert sum(len(row[13]['frames']) for row in rows)==2160
    return ROOT/'.work/m2/premiere.json',rows


def plate_index(rows):
    file = ROOT/'web/plates/index.js'
    raw = file.read_text(encoding='utf-8')
    for key in ('photographs','viewpoints','premiereSequence'):
        pattern = re.compile(r'^window\.'+key+'=(.*);$',re.MULTILINE)
        data = json.loads(pattern.search(raw).group(1))
        if key=='premiereSequence':
            data = [r[:2] for r in rows]
        else:
            for j,name in PLATES.items():
                assert name in data
                mark = rows[j-1][13]['plate']
                data[name] = mark[1:] if key=='viewpoints' else mark[-1]
        raw = pattern.sub(lambda m:'window.'+key+'='+compact(data)+';',raw)
    return file,raw


def publish(file,text,check):
    before = file.read_text(encoding='utf-8') if file.exists() else None
    if check:
        if before!=text:
            raise AssertionError(f'File differs from rig: {file}')
    elif before!=text:
        file.parent.mkdir(parents=True,exist_ok=True)
        tmp = file.with_suffix(file.suffix+'.part')
        tmp.write_text(text,encoding='utf-8')
        os.replace(tmp,file)


def verify_player(rows):
    script = """const {sample}=require('./web/track.cjs')
const poses=Array.from({length:2160},(_,i)=>sample('premiere',i/24))
process.stdout.write(JSON.stringify(poses.map(p=>[...p.xyz,p.lens,p.id])))"""
    poses = json.loads(subprocess.check_output(['node','-e',script],cwd=ROOT,env=dict(os.environ,YMY_LEGACY_22='1')))
    for j,row in enumerate(rows):
        for i,f in enumerate(row[13]['frames']):
            assert poses[optics.CUTS[j]+i]==f[:6]+[row[4],row[8]],(j+1,i)
    print('Matched all 2,160 shutter centres and focal lengths with web/track.cjs')


def main(check=False):
    demo = [(2160+round(24*a),2160+round(24*b),zh,en) for a,b,zh,en in DEMO]
    for name,rows,end in (('premiere',FILM,2160),('full',FILM+demo,4464)):
        for lang in ('zh','en'):
            publish(CAPTIONS/f'{name}.{lang}.srt',srt(rows,lang,end),check)
    path,rows = camera_table()
    publish(path,'[\n'+',\n'.join(map(compact,rows))+'\n]\n',check)
    if os.getenv('YMY_LEGACY_22')=='1' and (ROOT/'web/plates/index.js').is_file():
        idx,plates = plate_index(rows)
        publish(idx,plates,check)
    verify_player(rows)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    main(p.parse_args().check)
