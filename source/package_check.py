# SPDX-License-Identifier: GPL-3.0-or-later
"""Read back the entire local exhibition. Pass --manifest to refresh the SHA-256 list after review."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import unquote
import os,ast,base64,gzip,json,re,sys,struct,unicodedata,zlib
root=Path(__file__).resolve().parents[1]
def norm(s):return unicodedata.normalize('NFC',s)
def files():
    for p in sorted(root.rglob('*')):
        if any(x.startswith('.') or x=='__pycache__' for x in p.relative_to(root).parts):continue
        if p.name=='SHA256SUMS' or not p.is_file():continue
        assert not p.is_symlink() and p.stat().st_size,p
        yield p
def digest(p):
    h=sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def table(p):
    return {line.split('=',1)[0].removeprefix('window.'):json.loads(line.split('=',1)[1].rstrip(';'))
            for line in (root/p).read_text().splitlines() if line.startswith('window.')}
def photo(p):
    with p.open('rb') as f:
        assert f.read(8)==b'\x89PNG\r\n\x1a\n',p
        while True:
            n,kind=struct.unpack('>I4s',f.read(8))
            data=f.read(n)
            assert len(data)==n and zlib.crc32(data,zlib.crc32(kind))==int.from_bytes(f.read(4),'big'),p
            if kind==b'IHDR':assert struct.unpack('>II',data[:8])==(3840,2160),p
            if kind==b'IEND':break
        assert not f.read(1),p
# Keep captions and asset labels consistent across the gallery, guide and editor.
def caption_check(text,where):
    bad=[code for code in (183,8226,8231,12539) if chr(code) in text]
    assert not bad,(where,bad)
def check():
    album=table('web/plates/index.js')
    web=table('web/data/world.js')['YMY']
    shots=set(album['photographs'])
    buttons=re.findall(r"^ \['([^']+)'",(root/'web/album.js').read_text(),re.M)
    assert len(shots)==len(buttons) and set(buttons)==shots,(len(shots),set(buttons)^shots)
    assert shots=={norm(p.stem) for p in (root/'gallery').glob('*.png')}
    numbers={int(c[0][:2]) for c in web['cameras']}
    for item in shots:
        photo(root/'gallery'/(item+'.png'))
        assert (root/'web/plates'/(item+'.jpg')).is_file(),item
        assert item in album['viewpoints'] or int(item.removeprefix('dusk-')) in numbers,item
    for title,key in [('圆明园','premiereSequence'),('入苑','sequence'),('水殿','lakeSequence'),('听泉','springSequence')]:
        with (root/'gallery'/(title+'.mp4')).open('rb') as f:
            h=f.read(128)
            assert h[4:8]==b'ftyp' and b'moov' in h,title
        print(title,len(album[key]),'镜',round(sum(p[1] for p in album[key])*24),'帧')
    legacy=os.getenv('YMY_LEGACY_22')=='1'
    table='.work/m2/premiere.json' if legacy else 'm2/denoise_test/premiere15.json'
    shotlist=json.loads((root/table).read_text())
    assert [a[:2] for a in shotlist]==[a[:2] for a in album['premiereSequence']]
    assert len(shotlist)==(22 if legacy else 15) and sum(int(t[1]*24) for t in shotlist)==2160
    captions=(root/'gallery/圆明园.en.srt').read_text().strip().split('\n\n')
    def stamp(s):
        hh,mm,ss,ms=map(int,re.split('[:,]',s))
        return 3600000*hh+60000*mm+1000*ss+ms
    end=0
    assert len(captions)==11
    for i,block in enumerate(captions,1):
        number,interval,words=block.split('\n',2)
        assert int(number)==i and words.strip()
        start,stop=map(stamp,interval.split(' --> '))
        assert end<=start<stop<=90000 and stop-start>1000
        end=stop
    for name,w,h in [('圆明园封面',3840,1608),('圆明园封面16x9',2560,1440)]:
        cover=(root/'gallery'/(name+'.jpg')).read_bytes()
        assert cover[:2]==b'\xff\xd8' and cover[-2:]==b'\xff\xd9'
        at=cover.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',cover,at+5)==(h,w)
    light=table('web/daylight.js')
    assert len(light['enclosures'])==20 and all(len(cell)==4 and cell[2]>0 for cell in light['enclosures'])
    voxels=gzip.decompress(base64.b64decode(light['diffuseLight'],validate=True))
    assert len(voxels)==352*360*32*4
    assert min(voxels[::4])<80 and max(voxels[::4])>220
    assert all(a==255 for a in voxels[3::4])
    print('20 个室内光照采样区通过检查')
    packs=set(web['packs'])|{'axis','walk','beds'}|{p.stem for p in (root/'web/data').glob('walk_*.js')}
    for k in sorted(packs):
        stream=(root/'web/data'/(k+'.js')).read_text()
        name,content=json.loads('['+stream.split('(',1)[1].rsplit(')',1)[0]+']')
        assert k==name,k
        raw=gzip.decompress(base64.b64decode(content,validate=True))
        count=struct.unpack_from('<I',raw)[0]
        entries=json.loads(raw[4:4+count])
        assert entries and len(raw)>count+4,k
        for entry in entries:caption_check(entry[0],k)
        if k in ('land','forest','region17'):
            # A mesh record stores local coordinates, pigments, optional
            # normals, triangle indices and affine transforms, 4-byte aligned.
            offset=count+4
            for label,n,indices,instances,lo,hi,normals in entries:
                assert n>2 and indices%3==0 and instances>0,label
                for size in (n*(12 if k=='land' else 6),4*n,normals*n*3,
                             indices*(2 if n<=65535 else 4),instances*48):
                    offset+=(size+3)&~3
            assert offset==len(raw),(k,offset,len(raw))
            if k=='forest':
                pairs=[j for j,e in enumerate(entries) if e[0].startswith('Crown.')]
                assert len(pairs)==40
                for j in pairs:
                    close,far=entries[j:j+2]
                    assert close[0]=='Crown.'+far[0] and close[1]>4*far[1]
            elif k=='region17':
                assert any('逐鹿与八道角泉' in n and count==1 for n,_,_,count,*_ in entries)
                assert any('水猎  铜犬' in n and count==10 for n,_,_,count,*_ in entries)
            else:assert sum(e[0].startswith('京西  田塍  ') for e in entries)==9
    print(len(shots),'张 4K 图片及机位、',len(packs),'个几何和碰撞数据文件通过检查')
    with (root/'project/Wanfang.blend').open('rb') as f:
        assert f.read(4) in (b'BLEN',b'\x28\xb5\x2f\xfd')
    sums=[]
    for p in files():
        if p.suffix in ('.md','.html','.css','.svg','.json','.py','.cjs','.js','.srt','.cpp') and (p.parent.name!='data' or p.name=='world.js'):
            caption_check(p.read_text(encoding='utf-8'),p)
        if p.suffix=='.md':
            for uri in re.findall(r'\]\(([^)]+)\)',p.read_text()):
                if '://' in uri:continue
                loc=(p.parent/unquote(uri.split('#')[0].split('?')[0])).resolve()
                assert loc.is_relative_to(root) and loc.exists(),(p,uri)
        if p.suffix=='.py':ast.parse(p.read_text(),filename=str(p))
        sums.append(digest(p)+'  '+norm(p.relative_to(root).as_posix())+'\n')
    dest=root/'SHA256SUMS'
    text=''.join(sorted(sums,key=lambda x:x[66:]))
    if '--manifest' in sys.argv:dest.write_text(text)
    else:assert text==dest.read_text(),'SHA-256 manifest changed'
    print(len(sums),'files OK')
if __name__=='__main__':check()
