# SPDX-License-Identifier: GPL-3.0-or-later
"""Local preview of the public garden files. Bind only to loopback."""
import argparse, os, sys, re, webbrowser, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit,unquote
ROOT=Path(__file__).resolve().parents[1]
class Garden(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def list_directory(self,path):
        self.send_error(404)
    def send_head(self):
        name=unquote(urlsplit(self.path).path)
        if name=='/':name='/index.html'
        here=(ROOT/name.lstrip('/')).resolve()
        safe=here.is_relative_to(ROOT) and here.is_file() and not any(i.startswith('.') for i in here.relative_to(ROOT).parts)
        if safe:
            sub=here.relative_to(ROOT).parts[0]
            rel=here.relative_to(ROOT).parts
            safe=(rel in (('index.html',),('gallery.html',),('README.md',),('share.jpg',),('gallery','圆明园.en.srt'),('gallery','圆明园.zh.srt')) or
                  (len(rel)==2 and sub=='preview' and here.suffix=='.webp') or (sub in ('web','gallery','atlas','research','sound','tour','flora') and here.suffix in ('.md','.js','.png','.webp','.jpg','.css','.flac','.ttf','.svg','.mp4','.txt')))
        if not safe:self.send_error(404);return
        self.remaining=None
        if here.suffix!='.mp4':return super().send_head()
        size=here.stat().st_size
        raw=self.headers.get('Range','')
        match=re.fullmatch(r'bytes=(\d*)-(\d*)',raw.strip())
        start,end=0,size-1
        if match and any(match.groups()):
            a,b=match.groups()
            if a:start=int(a);end=min(end,int(b)) if b else end
            else:start=max(0,size-int(b))
            if start>end:
                self.send_response(416)
                self.send_header('Content-Range',f'bytes */{size}')
                self.send_header('Content-Length','0')
                self.end_headers();return
            self.send_response(206)
            self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        else:self.send_response(200)
        self.remaining=end-start+1
        self.send_header('Content-Type','video/mp4')
        self.send_header('Content-Length',str(self.remaining))
        self.send_header('Accept-Ranges','bytes')
        self.end_headers()
        f=here.open('rb');f.seek(start)
        return f
    def copyfile(self,source,outputfile):
        try:
            if self.remaining is None:return super().copyfile(source,outputfile)
            while self.remaining:
                data=source.read(min(self.remaining,262144))
                if not data:break
                outputfile.write(data);self.remaining-=len(data)
        except (ConnectionError,BrokenPipeError):pass
    def end_headers(self):
        self.send_header('Cache-Control','no-cache')
        self.send_header('X-Content-Type-Options','nosniff')
        super().end_headers()
if __name__=='__main__':
    os.chdir(ROOT)
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=18760);parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    class Server(ThreadingHTTPServer):request_queue_size=64
    try:server=Server(('127.0.0.1',args.port),Garden)
    except OSError:
        if not args.open:raise
        import urllib.request
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{args.port}/index.html',timeout=2) as src:
                if src.read()!=(ROOT/'index.html').read_bytes():raise ValueError()
        except Exception:server=Server(('127.0.0.1',0),Garden)
        else:webbrowser.open(f'http://127.0.0.1:{args.port}/');sys.exit(0)
    url=f'http://127.0.0.1:{server.server_address[1]}/'
    print('圆明园　'+url,flush=True)
    if args.open:threading.Timer(.45,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
