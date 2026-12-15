# SPDX-License-Identifier: GPL-3.0-or-later
"""Local, dependency-free integrity and walking-demo checks."""
from pathlib import Path
import sys,hashlib,threading,http.client,ast,struct,base64,json
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
import preview

def validate_rig(body):
    values={line.split()[2].split('=')[0]:json.loads(line.split('=',1)[1]) for line in body.decode().splitlines() if line.startswith('export const ')}
    assert len(values['joints'])>=20
    points=base64.b64decode(values['points'],validate=True)
    assert len(points)%12==0
    n=len(points)//12
    faces=base64.b64decode(values['triangles'],validate=True)
    fmt='<H' if n<=65535 else '<I'
    assert len(faces)==sum(values['sizes'])*struct.calcsize(fmt)
    assert max(i for i, in struct.iter_unpack(fmt,faces))<n
    print('Rig',len(values['joints']),'bones',n,'vertices',sum(values['sizes'])//3,'triangles')

def check():
    manifest=(base/'SOURCE.sha256').read_text('utf-8').splitlines()
    for line in ([] if '--skip-hashes' in sys.argv else manifest):
        sha,name=line.split('  ',1)
        assert hashlib.sha256((base/name).read_bytes()).hexdigest()==sha,name
    for f in (base/line.split('  ',1)[1] for line in manifest if line.endswith('.py')):
        if f.is_relative_to(base/'out'):continue
        ast.parse(f.read_text('utf-8'),str(f))
    if '--static' in sys.argv:
        bundle=preview.resources()
        assert set(bundle)==set(preview.FILES)|{'/traveller.js','/traveller/figure.js'}
        assert all(bundle.values())
        assert b"from './vendor/three.module.min.js'" in bundle['/traveller.js']
        validate_rig(bundle['/traveller/figure.js'])
        print('PASS',len(manifest),'files and in-memory walking example')
        return
    with preview.server(0) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
            for path in list(preview.FILES)+['/traveller.js','/traveller/figure.js','/source/craft.py','/../README.md']:
                conn.request('GET',path)
                response=conn.getresponse();body=response.read()
                assert response.status==(404 if path in ['/source/craft.py','/../README.md'] else 200),path
                if path.endswith('/figure.js'):
                    validate_rig(body)
            conn.close()
        finally:
            server.shutdown()
            thread.join()
    print('PASS',len(manifest),'files, geometry and local HTTP checks')
if __name__=='__main__':check()
