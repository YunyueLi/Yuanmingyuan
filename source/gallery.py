# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the local photo index after rendering. No Blender or Python packages required on macOS."""
import ast
import os
import json
import pathlib
import shutil
import struct
import subprocess
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
GALLERY = ROOT/'gallery'
OUT = ROOT/'web'/'plates'
DIMS = (3840,2160)

def available(path):
    with path.open('rb') as f:
        header = f.read(24)
        if not header.startswith(b'\x89PNG\r\n\x1a\n') or len(header)<24:
            return False
        if struct.unpack('>II',header[-8:]) != DIMS:
            return False
        f.seek(-8,2)
        return f.read(4)==b'IEND'

def thumb(source,dest):
    if dest.exists() and dest.stat().st_mtime_ns>=source.stat().st_mtime_ns:
        return
    temp=dest.with_suffix('.tmp.jpg')
    if shutil.which('sips'):
        subprocess.run(['sips','-s','format','jpeg','-s','formatOptions','88','--resampleWidth','576',str(source),'--out',str(temp)],check=True,stdout=subprocess.DEVNULL)
    else:
        from PIL import Image
        with Image.open(source) as im:
            im.convert('RGB').resize((576,324),Image.Resampling.LANCZOS).save(temp,quality=88,optimize=True)
    temp.replace(dest)

def main():
    OUT.mkdir(exist_ok=True)
    lenses={};positions={}
    code=ast.parse((ROOT/'source'/'districts.py').read_text(encoding='utf8'))
    for n in code.body:
        if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='SITES':
            lenses={s[0]:s[3] for s in ast.literal_eval(n.value)}
            positions={s[0]:s[1:4] for s in ast.literal_eval(n.value)}
    from chime import SHOTS
    for title,eye,target,lens,*_ in SHOTS:
        lenses[title]=lens;positions[title]=(eye,target,lens)
    manifest=json.loads((ROOT/'web/data/world.js').read_text().split('=',1)[1].rstrip(';\n'))
    for key,view in manifest.get('plates',{}).items():
        positions.setdefault(key,view)
        lenses.setdefault(key,view[-1])
    table = '.work/m2/premiere.json' if os.getenv('YMY_LEGACY_22')=='1' else 'm2/denoise_test/premiere15.json'
    premiere=json.loads((ROOT/table).read_text(encoding='utf8'))
    for take in premiere:
        if len(take)>13 and 'plate' in take[13]:
            key,eye,aim,lens=take[13]['plate']
            positions[key]=[eye,aim,lens]
            lenses[key]=lens
        for still in (take[13].get('companionPlates',[]) if len(take)>13 else []):
            key,eye,aim,lens=still['plate']
            positions[key]=[eye,aim,lens]
            lenses[key]=lens
        if len(take)>13 and 'printView' in take[13]:
            key,eye,aim,lens=take[13]['printView']
            positions[key]=[eye,aim,lens]
            lenses[key]=lens
    records={}
    for p in sorted(GALLERY.glob('*.png')):
        if not available(p):
            print('Waiting for final 4K image:',p.name)
            continue
        name=unicodedata.normalize('NFC',p.stem)
        thumb(p,OUT/(name+'.jpg'))
        records[name]=lenses.get(name)
    data='window.photographs='+json.dumps(records,ensure_ascii=False,separators=(',',':'))+';\n'
    shots=json.loads((ROOT/'source'/'itinerary.json').read_text(encoding='utf8'))
    chapters=[(label,length) for label,length,*_ in shots]
    data+='window.viewpoints='+json.dumps(positions,ensure_ascii=False,separators=(',',':'))+';\n'
    data+='window.sequence='+json.dumps(chapters,ensure_ascii=False,separators=(',',':'))+';\n'
    lake=json.loads((ROOT/'source/lakeside.json').read_text(encoding='utf8'))
    data+='window.lakeSequence='+json.dumps([s[:2] for s in lake],ensure_ascii=False,separators=(',',':'))+';\n'
    spring=json.loads((ROOT/'source/springs.json').read_text(encoding='utf8'))
    data+='window.springSequence='+json.dumps([s[:2] for s in spring],ensure_ascii=False,separators=(',',':'))+';\n'
    data+='window.premiereSequence='+json.dumps([s[:2] for s in premiere],ensure_ascii=False,separators=(',',':'))+';\n'
    temp=OUT/'index.tmp.js'
    temp.write_text(data,encoding='utf8')
    temp.replace(OUT/'index.js')
    print('Indexed',len(records),'photographs.')

if __name__=='__main__':
    main()
