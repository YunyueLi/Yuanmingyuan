# SPDX-License-Identifier: GPL-3.0-or-later
"""Restore the five local source files from credited releases. No sound generation."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, subprocess, zipfile
src=Path(__file__).resolve().parent
hashes={row.split()[1]:row.split()[0] for row in (src/'SOURCE.sha256').read_text().splitlines()}
archive='https://github.com/funtasiaaudio/Selene-Erhu/releases/download/v1.0.0/Selene_Erhu_v1.0.0.zip'
def fetch(url,target):
    subprocess.run(['curl','--fail','--location','--retry','2','--max-time','240',url,'-o',str(target)],check=True)
def verify(name,blob):
    if hashlib.sha256(blob).hexdigest()!=hashes[name]:
        raise ValueError('Source digest changed: '+name)
def missing(name):
    path=src/name
    if not path.exists():return True
    verify(name,path.read_bytes())
    return False
with TemporaryDirectory(dir=src) as td:
    temp=Path(td)
    for name,slug in [('qin.mp3','176/176266_3274730'),('xiao.mp3','161/161912_43')]:
        if missing(name):
            fetch('https://cdn.freesound.org/previews/'+slug+'-hq.mp3',temp/name)
            verify(name,(temp/name).read_bytes())
            (temp/name).replace(src/name)
    packs=[name for name in hashes if name.endswith('.fmsi') and missing(name)]
    if packs:
        fetch(archive,temp/'selene.zip')
        with zipfile.ZipFile(temp/'selene.zip') as z:
            for name in packs:
                part=z.read('Selene Erhu/Instruments/Erhu Vibrato '+name)
                verify(name,part)
                (src/name).write_bytes(part)
            (src/'BISA-credit.txt').write_bytes(z.read('Selene Erhu/CREDITS.txt'))
