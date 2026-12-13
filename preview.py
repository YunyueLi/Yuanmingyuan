"""Serve only the walking example over loopback. No public file server."""
import argparse, sys, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'source'))
import traveller

FILES={'/':'index.html','/demo.js':'demo.js',
       '/vendor/three.module.min.js':'vendor/three.module.min.js',
       '/vendor/three.core.min.js':'vendor/three.core.min.js',
       '/THREE-LICENSE.txt':'vendor/LICENSE.txt'}

def resources():
    result={key:(ROOT/'examples'/value).read_bytes() for key,value in FILES.items()}
    actor=(ROOT/'web/traveller.js').read_text(encoding='utf8').replace("from 'three'", "from './vendor/three.module.min.js'")
    result['/traveller.js']=actor.encode('utf8')
    result['/traveller/figure.js']=traveller.export_web(in_memory=True).encode('utf-8')
    return result

def server(port):
    blobs=resources()
    class App(BaseHTTPRequestHandler):
        def do_GET(self):
            path=self.path.split('?')[0]
            if self.headers.get('Host','').split(':')[0].lower() not in ('127.0.0.1','localhost'):
                return self.send_error(403)
            if path not in blobs:return self.send_error(404)
            data=blobs[path]
            self.send_response(200)
            self.send_header('Content-Type',('text/html' if path=='/' else 'text/plain' if path.endswith('txt') else 'text/javascript')+'; charset=utf-8')
            self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header('Content-Length',str(len(data)))
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(data)
        def log_message(self,*args):pass
    return ThreadingHTTPServer(('127.0.0.1',port),App)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=0)
    p.add_argument('--no-open',action='store_true')
    options=p.parse_args()
    with server(options.port) as app:
        url='http://127.0.0.1:'+str(app.server_port)+'/'
        print('本地行走示例',url,'按 Ctrl+C 退出。',flush=True)
        if not options.no_open:webbrowser.open(url)
        try: app.serve_forever()
        except KeyboardInterrupt:pass
