# SPDX-License-Identifier: GPL-3.0-or-later
"""Per-frame review for the landscape premiere, the 4K release and X cut.
  python3 -B source/checkfilm.py \
      -i 发布/圆明园项目介绍4K.mp4 发布/圆明园项目介绍X.mp4 -o .work/film-review
Pass one or several inputs. Cross-check the short edit when both editions are supplied.
No image synthesis or frame-rate conversion. One decoder thread by default.
"""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import argparse, ast, csv, json, re, shutil, subprocess as sp, tempfile, time
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
FF=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
if not FF:
    from imageio_ffmpeg import get_ffmpeg_exe
    FF=get_ffmpeg_exe()
W,H,FPS=288,120,24
MASTER=90*FPS
FEATURES=96*FPS
FULL=MASTER+FEATURES
SOCIAL=MASTER+48*FPS

def decode(src,folder,threads=1):
    """Pass through the presentation order and validate timestamps before inspection."""
    path=folder/'gray.raw'
    log=folder/'decode.log'
    cmd=[FF,'-nostdin','-nostats','-loglevel','info','-xerror','-threads',str(threads),
         '-filter_threads','1','-i',str(src),'-map','0:v:0','-an','-sn','-dn',
         '-vf',f'scale={W}:{H}:flags=bilinear:in_color_matrix=bt709:in_range=tv:out_range=full,format=gray,showinfo=checksum=0',
         '-fps_mode','passthrough','-c:v','rawvideo','-threads','1','-f','rawvideo','-']
    with path.open('wb') as output,log.open('wb') as stream:
        ret=sp.run(cmd,stdout=output,stderr=stream)
    data=log.read_text(errors='replace')
    if ret.returncode:raise ValueError(f'{src.name} failed to decode, see {log}\n'+data[-1100:])
    tb=re.search(r'config in time_base:\s*(\d+)/(\d+)',data)
    pts=re.findall(r'\bn:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:',data)
    count,remaining=divmod(path.stat().st_size,W*H)
    if not count or remaining or len(pts)!=count or not tb:
        raise ValueError(f'Invalid video timeline. Found {count} frames and {len(pts)} timestamps, see {log}')
    num,den=map(int,tb.groups())
    bad=[i for i,(n,t) in enumerate(pts) if int(n)!=i or int(t)*num*FPS!=i*den]
    entry=next((x.strip() for x in data.splitlines() if 'Stream #' in x and 'Video:' in x),'')
    summary={'frames':count,'seconds_at_24fps':count/FPS,'fps':FPS,'input_video':entry,
             'timebase':f'{num}/{den}','timestamp_errors':bad,'thumbnail':[W,H]}
    (folder/'decoded.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    log.unlink()
    return summary

# These cuts are the UI events that change the full stage in source/launch.cjs.
# Exclude mouse movements. Keep abrupt globe/map transitions inspectable even
# when the expected editorial seam is just one frame later.
UI={0:'实机演示开始',57:'从影片进入园中',96:'步行',195:'暂停',228:'游线菜单',247:'行游录',
    294:'选游线',326:'选择起点',354:'出发',406:'暂停引路',420:'舆图',460:'打开目录',496:'选择南池',
    540:'船上',636:'飞行',720:'时辰',816:'行迹',840:'印记',866:'盖印',915:'回访',
    960:'游览设置',1128:'关闭设置，切入晓雾',1440:'隐去界面',
    1536:'海晏堂',1632:'水车房',1667:'环看',1728:'午马',1836:'园志',1896:'摄影',
    1978:'快门',1992:'菜单',2024:'影像志',2067:'朝暮',2111:'选片',2153:'方壶胜境',
    2197:'照片入园',2232:'片名'}
# Soft changes get reference frames in the report, not cut exemptions. The
# weather controls animate a continuous shot until the interface disappears.
CONTROLS={984:'精细画质',1004:'行进速度',1033:'转向灵敏度',1067:'恢复默认',1094:'行游按键',
          1182:'雨霁',1232:'晴昼',1282:'云阴',1332:'斜阳',1384:'上灯',1452:'环顾'}
# UI pauses can include exact duplicates. They are documented, never silently
# deleted. Playback shots and camera moves stay subject to the strict test.
PAUSES=((0,57),(194,354),(406,420),(420,540),(720,732),(803,960),(960,1128),
        (1536,1632),(1667,1688),(1807,1896),(1929,2024),(2024,2118),(2140,2197))
def safe_num(n):
    if isinstance(n,ast.Constant) and type(n.value) in (int,float):return n.value
    if isinstance(n,ast.BinOp) and type(n.op) in (ast.Sub,ast.Add,ast.Div,ast.Mult):
        a,b=safe_num(n.left),safe_num(n.right)
        if isinstance(n.op,ast.Sub):return a-b
        if isinstance(n.op,ast.Add):return a+b
        if isinstance(n.op,ast.Mult):return a*b
        return a/b
    raise ValueError('Unsupported edit-list arithmetic')

def source_timeline():
    first={}
    n=0
    for k,take in enumerate(json.loads((ROOT/'.work/m2/premiere.json').read_text()),1):
        first[n]=f'{k:02d} {take[0]}'
        n+=round(FPS*take[1])
    if n!=MASTER:raise ValueError('Main edit is no longer 90 s')
    first.update({n+k:v for k,v in UI.items()})
    tree=ast.parse((ROOT/'source/showcase.py').read_text())
    parts=next(a.value for a in tree.body if isinstance(a,ast.Assign) and getattr(a.targets[0],'id','')=='cuts')
    short=list(range(n));trims={}
    for j,pair in enumerate(parts.elts,1):
        a,b=[n+round(FPS*safe_num(t)) for t in pair.elts]
        if not n<=a<b<=FULL:raise ValueError('Invalid social trim')
        trims[len(short)]=f'X {j:02d}'
        short.extend(range(a,b))
    if len(short)!=SOCIAL or short[-1]!=FULL-1:
        raise ValueError('The 48 s social edit must include the final frame')
    return first,np.asarray(short),trims

def timeline(mode,count):
    first,short,trims=source_timeline()
    if mode=='auto':
        mode={MASTER:'master',FULL:'4K',len(short):'X',FEATURES:'features'}.get(count,'generic')
    expected={'4K':FULL,'X':len(short),'master':MASTER,'features':FEATURES,'generic':count}[mode]
    if mode=='generic':return mode,expected,np.arange(count),{}
    index=np.arange(count)+(MASTER if mode=='features' else 0)
    if mode=='X':index[:min(count,len(short))]=short[:count]
    joins={}
    for i,n in enumerate(index):
        if not i:continue
        labels=([trims[i]] if mode=='X' and i in trims else [])+([first[n]] if n in first else [])
        if labels:joins[i]=' / '.join(labels)
    return mode,expected,index,joins

def timecode(i):
    return f'{i//1440:02d}:{(i//24)%60:02d}:{i%24:02d}'

def runs(mask):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False].astype(np.int8)))
    return [(int(a),int(b)-1) for a,b in edges.reshape(-1,2)]

def metrics(frames):
    # All differences use full-range luma levels [0,255]. A three-frame
    # excursion is nonzero only where the centre lies outside both neighbours.
    def blocks(y):
        # Half-overlapping 12x12 regions. A coherent flash affects their
        # signed mean, unlike fine lattice edges passing the camera.
        b=y.reshape(20,6,48,6).mean((1,3))
        return .25*(b[1:,1:]+b[1:,:-1]+b[:-1,1:]+b[:-1,:-1])
    res=np.zeros((len(frames),11),np.float64)
    older=prev=None
    for i,plane in enumerate(frames):
        y=plane.astype('i2')
        res[i,:2]=y.mean(),y.max()
        if prev is not None:
            diff=np.abs(y-prev)
            res[i,2:4]=diff.mean(),diff.max()
        if older is not None:
            exc=np.maximum(np.minimum(older,y)-prev,prev-np.maximum(older,y))
            big=exc>42
            bins=big.reshape(10,12,24,12).sum((1,3))
            m0,mc,m1=res[i-2:i+1,0]
            swing=max(0,min(mc-m0,mc-m1),min(m0-mc,m1-mc))
            res[i-1,4:9]=swing,big.sum(),bins.max(),np.abs(older-y).mean(),exc.max()
            if bins.max()>=25:
                a,b,c=map(blocks,(older,prev,y))
                score=np.maximum(np.minimum(a,c)-b,b-np.maximum(a,c))
                res[i-1,9:]=np.max(score-1.5*np.abs(a-c)),score.max()/(.01+np.mean(np.maximum(score,0)))
        older,prev=prev,y
    return res

def assess(m,mode,index,joins):
    n=len(m)
    means,peaks,diff,largest,swing,area,tile,skip,exc_max,coherent,focus=m.T
    cuts=set(joins)
    warnings=[];holds=[];blacks=[];motion=[]
    def add(target,kind,i,end=None,extra=None):
        item={'kind':kind,'frame':i,'timecode':timecode(i),'end':i if end is None else end,
              'master_frame':int(index[i]),'luma':round(float(means[i]),2),
              'incoming_mae':round(float(diff[i]),2),
              'outgoing_mae':round(float(diff[i+1]),2) if i+1<n else None}
        if extra:item.update(extra)
        target.append(item)
    def ui(i):
        return mode!='generic' and any(MASTER+a<=index[i]<MASTER+b for a,b in PAUSES)
    def fade(i):
        return mode!='generic' and (index[i]<12 or MASTER-80<=index[i]<MASTER+14 or FULL-18<=index[i]<FULL)
    dark=(means<3.9)&(peaks<40)
    for a,b in runs(dark):
        isolated=(a>0 and b<n-1 and min(means[a-1],means[b+1])>12)
        if isolated or not (fade(a) and fade(b)):
            add(warnings,'black-frame' if a==b else 'black-run',a,b)
        else:add(blacks,'edit-fade',a,b)
    # A held menu is reported separately. Repeated thumbnails are not proof
    # that full-resolution pixels are identical.
    mask=(diff<=.045)&(means>5)&(largest<=9)
    mask[0]=False
    for i in cuts:mask[i]=False
    for a,b in runs(mask):
        first=a-1
        identical=int(np.sum(largest[a:b+1]==0))
        length=b-first+1
        abrupt=first>=1 and b+1<n and min(diff[first],diff[b+1])>1.2
        if length<4 and not (identical and abrupt):continue
        expected=all(ui(k) for k in range(first,b+1))
        add(holds if expected else warnings,'ui-hold' if expected else 'freeze',first,b,
            {'length':length,'identical_thumbnail_pairs':identical})
    fast=(diff>14)
    for a,b in runs(fast):
        if b-a>=2:add(motion,'rapid-motion',a,b)
    for i in range(1,n-1):
        if dark[i]:continue
        left,right=diff[i:i+2]
        change=min(left,right)
        at_seam=i in cuts or i+1 in cuts
        sustained=(i+2<n and min(diff[i-1],diff[i+2])>.62*change and skip[i]>.46*change)
        # A flash inside a moving shot usually returns to the pre-flash
        # image. A stray frame before a cut instead has two high-error sides.
        data={'luma_reversal':round(float(swing[i]),2),'outside_pixels':int(area[i]),
              'peak_tile_pixels':int(tile[i]),'neighbour_mae':round(float(skip[i]),2)}
        if (swing[i]>=5.5 and (not at_seam or change>10) and
                (skip[i]<max(8.,change*1.5) or swing[i]>18)):
            add(warnings,'flash',i,extra=data)
        elif (not sustained and change>12 and area[i]>.032*W*H and
              (skip[i]<change*.9 or
               (diff[i-1]<change*.32 and (i+2==n or diff[i+2]<change*.32)))):
            add(warnings,'isolated-frame',i,extra=data)
        elif (not at_seam and area[i]>=55 and tile[i]>=34 and skip[i]<max(change*1.54,1.3)
              and coherent[i]>=32 and focus[i]>22 and max(left,right)>.1):
            add(warnings,'local-flash',i,extra=data)
        elif i not in cuts and left>=20 and left>4*max(diff[i-1],right,1.):
            add(warnings,'unexpected-cut',i,extra=data)
    return sorted(warnings,key=lambda a:a['frame']),holds,blacks,motion

def dump(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def captions(src,total):
    """Check the optional English sidecar on the same frame grid as the edit."""
    path=src.with_suffix('.en.srt')
    if not path.is_file():return None
    def frame(stamp):
        if not re.fullmatch(r'\d\d:[0-5]\d:[0-5]\d,\d{3}',stamp):
            raise ValueError(f'{path.name} invalid cue time {stamp}')
        h,m,s,ms=map(int,re.split('[:,]',stamp))
        t=((h*60+m)*60+s)*1000+ms
        f=round(t*FPS/1000)
        if round(f*1000/FPS)!=t:
            raise ValueError(f'{path.name} off-grid cue at {stamp}')
        return f
    cues=path.read_text(encoding='utf-8-sig').strip().split('\n\n')
    last=0
    for i,cue in enumerate(cues,1):
        number,interval,text=cue.split('\n',2)
        a,b=map(frame,interval.split(' --> '))
        if number!=str(i) or not text.strip() or not last<=a<b<=total:
            raise ValueError(f'{path.name} invalid subtitle {i} at {interval}')
        last=b
    return {'file':path.name,'count':len(cues),'end_frame_exclusive':last}

def contact(frames,events,path):
    # Sample a triplet across each potential defect or expected splice. Rows
    # are always labelled in display order, using zero-based sequence numbers.
    if not events:
        path.unlink(missing_ok=True)
        return
    w,h=W,H
    rows=min(len(events),24)
    cols=2 if rows>9 else 1
    sheet=Image.new('RGB',(cols*w*3,((rows+cols-1)//cols)*(h+20)),(12,17,20))
    pen=ImageDraw.Draw(sheet)
    for r,e in enumerate(events[:rows]):
        a,b=e['frame'],e.get('end',e['frame'])
        x=(r%cols)*3*w;y=(r//cols)*(h+20)
        for j,index in enumerate((max(0,a-1),a,min(len(frames)-1,b+1))):
            sheet.paste(Image.fromarray(frames[index]),(x+j*w,y))
            title=f'{index:04d}   {timecode(index)}'
            if j==1:title+='   '+e.get('kind','splice')
            pen.text((x+j*w+7,y+h+2),title,fill=(249,204,119) if j==1 else (219,222,221))
    sheet.save(path,quality=91,subsampling=0)

def inspect_clip(src,folder,raw,summary,mode='auto'):
    n=summary['frames']
    if mode=='auto':
        if '介绍4K' in src.stem:mode='4K'
        elif '介绍X' in src.stem:mode='X'
    mode,total,index,seams=timeline(mode,n)
    samples=np.memmap(raw,dtype='u1',mode='r',shape=(n,H,W))
    m=metrics(samples)
    suspicious,holds,fades,motion=assess(m,mode,index,seams)
    points=[{'frame':i,'timecode':timecode(i),'master_frame':int(index[i]),
             'label':lab,'incoming_mae':round(float(m[i,2]),2)} for i,lab in seams.items()]
    controls=[{'frame':i,'timecode':timecode(i),'master_frame':int(k),
               'label':CONTROLS[k-MASTER]} for i,k in enumerate(index)
              if mode!='generic' and k-MASTER in CONTROLS]
    result={**summary,'source':src.name,'profile':mode,'expected_frames':total,
            'indexing':'zero based, MM:SS:FF at 24 fps',
            'english_subtitles':captions(src,total) if mode in ('master','4K','X') else None,
            'suspicious':suspicious,'joins':points,'controls':controls,'planned_fades':fades,
            'static_interface':holds,'rapid_motion':motion,
            'limitations':'288 x 120 full-range luma review. Small highlights, chroma-only issues and fine flicker can escape detection.'}
    dump(folder/'report.json',result)
    with (folder/'frames.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        w.writerow(('n','MM:SS:FF','master_n','splice','mean_y','max_y','mae_previous','max_diff',
                    'brightness_reversal','pixels_over_42','tile_peak','mae_neighbours','max_reversal','block_reversal','concentration'))
        for i,line in enumerate(m):
            w.writerow([i,timecode(i),index[i],seams.get(i,''),*[round(float(t),4) for t in line]])
    contact(samples,suspicious,folder/'suspects.jpg')
    for k in range(0,len(points),18):
        contact(samples,points[k:k+18],folder/f'joins-{k//18+1}.jpg')
    contact(samples,motion,folder/'motion.jpg')
    contact(samples,holds,folder/'holds.jpg')
    contact(samples,controls,folder/'controls.jpg')
    print(f'{src.name}   {n}/{total} frames, {len(summary["timestamp_errors"])} PTS errors, '
          f'{len(points)} edit or UI markers, {len(suspicious)} suspects, {len(holds)} UI holds, '
          f'{len(motion)} rapid sequences',flush=True)
    for item in suspicious[:24]:
        print(f'  {item["kind"]}  {item["frame"]}-{item["end"]}  {item["timecode"]}',flush=True)
    return result

def pair_release(paths,out):
    if not {'4K','X'}<=paths.keys():return None
    _,short,_=source_timeline()
    def load(mode):
        raw,n=paths[mode]
        return np.memmap(raw,dtype='u1',mode='r',shape=(n,H,W))
    a=load('4K');b=load('X')
    if len(a)!=FULL or len(b)!=len(short):return None
    # Compute in small chunks, never allocate a re-indexed feature-length movie.
    diffs=[]
    for i in range(0,len(short),48):
        idx=short[i:i+48]
        diffs.extend(np.abs(a[idx].astype('i2')-b[i:i+len(idx)]).mean((1,2)).tolist())
    def entry(i):
        i=int(i)
        return {'frame':i,'timecode':timecode(i),'master_frame':int(short[i]),'mae':round(diffs[i],4)}
    bad=[entry(i) for i,t in enumerate(diffs) if t>4]
    # The social cut moves the album comparison in front of the photo mode.
    # Locate that backward edit in the rounded map, not at a fixed timecode.
    album=[int(i)+1 for i in np.flatnonzero(np.diff(short)<0)]
    report={'checked_frames':len(short),'luma_mae':round(float(np.mean(diffs)),4),
            'worst':entry(np.argmax(diffs)),'suspects':bad,
            'album_seam':[entry(i) for j in album for i in range(max(0,j-3),min(j+3,len(short)))]}
    dump(out/'X-vs-4K.json',report)
    contact(b,bad,out/'mapping-suspects.jpg')
    print(f'X edit map   {len(short)} frames, mean MAE {report["luma_mae"]}, '
          f'max {report["worst"]["mae"]}, {len(bad)} above 4/255.',flush=True)
    return report

def self_test():
    rng=np.random.default_rng(893)
    f=rng.integers(35,148,(64,H,W),dtype='u1')
    plate=f[0].copy()
    for i in range(len(f)):f[i]=np.roll(plate,i,axis=1)
    f[6]=0
    f[13]=225
    f[29:36]=f[28]
    # Controlled camera motion across a patch flash.
    for i in range(16,25):f[i]=np.clip(plate.astype('i2')+(i-20)*2,0,255)
    f[20,58:74,80:96]=255
    f[44]=10;f[45:]=np.clip(f[45:].astype('i2')+70,0,255)
    rows=metrics(f)
    alerts,_,_,_=assess(rows,'generic',np.arange(len(rows)),{45:'cut'})
    got={(q['kind'],q['frame']) for q in alerts}
    if not {('black-frame',6),('flash',13),('local-flash',20),('freeze',28)}<=got:
        raise ValueError(f'Missed injected defect {sorted(got)}')
    if not any(i==44 for kind,i in got):raise ValueError('Missed stray frame before splice')
    # Identical pixels may persist in settings. They must still trigger a
    # warning in the locked weather view and during the clean-camera pan.
    held=metrics(f[28:36])
    for offset,menu in ((41,True),(48,False),(61,False)):
        frames=MASTER+offset*FPS+np.arange(len(held))
        alerts,holds,_,_=assess(held,'4K',frames,{})
        if menu:
            if alerts or not holds:raise ValueError('Settings pause was not classified')
        elif not any(q['kind']=='freeze' for q in alerts):
            raise ValueError(f'Missed a frozen garden at {offset} s')
    print('Injected black, flash, local defect, freeze and extra frame recognized.',flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-i','--input',type=Path,nargs='+')
    parser.add_argument('-o','--output','--out',type=Path,default=ROOT/'.work/film-review')
    parser.add_argument('--threads',type=int,choices=[1,2],default=1)
    parser.add_argument('--mode',choices=('auto','4K','X','master','features','generic'),default='auto')
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--strict',action='store_true',help='Exit 2 if review flags are present')
    args=parser.parse_args()
    try:os.nice(12)
    except (AttributeError,OSError):pass
    if args.self_test:self_test()
    if not args.input:
        if args.self_test:return
        parser.error('Supply --input video.mp4 [video2.mp4 ...]')
    args.output.mkdir(exist_ok=True,parents=True)
    reports=[];paths={}
    with tempfile.TemporaryDirectory(dir=args.output,prefix='checking-') as tmp:
        for i,src in enumerate(args.input):
            if not src.is_file():raise FileNotFoundError(src)
            folder=args.output/src.stem
            folder.mkdir(exist_ok=True)
            temp=Path(tmp)/str(i);temp.mkdir()
            print('Decoding',src.name,flush=True)
            t=time.monotonic()
            stat=src.stat()
            summary=decode(src,temp,args.threads)
            if (stat.st_mtime_ns,stat.st_size)!=(src.stat().st_mtime_ns,src.stat().st_size):
                raise RuntimeError('Movie changed during decode')
            raw=temp/'gray.raw'
            report=inspect_clip(src,folder,raw,summary,args.mode)
            reports.append(report)
            paths[report['profile']]=(raw,report['frames'])
            print('Checked in',round(time.monotonic()-t,1),'s  ',folder/'report.json',flush=True)
        pair=pair_release(paths,args.output)
    if any(r['frames']!=r['expected_frames'] or r['timestamp_errors'] for r in reports):
        raise SystemExit('Frame count or presentation timestamps differ from the timeline')
    if args.strict and (any(r['suspicious'] for r in reports) or (pair and pair['suspects'])):
        raise SystemExit(2)

if __name__=='__main__':main()
