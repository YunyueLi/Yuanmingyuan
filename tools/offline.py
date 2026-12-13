# SPDX-License-Identifier: GPL-3.0-or-later
"""Open an already verified, unpacked offline website on loopback."""
import argparse,runpy,sys
from pathlib import Path
cli=argparse.ArgumentParser()
cli.add_argument("site",type=Path)
cli.add_argument("--no-open",action="store_true")
a=cli.parse_args()
site=a.site.resolve()
for item in ("index.html","web/game.js","web/data/world.js"):
    if not (site/item).is_file():cli.error("Missing file: "+item)
module=runpy.run_path(str(Path(__file__).resolve().parents[1]/"tour/site.py"),run_name="site_handler")
Garden=module['Garden']
Garden.send_head.__globals__['ROOT']=site
from http.server import ThreadingHTTPServer
from functools import partial
import webbrowser
with ThreadingHTTPServer(("127.0.0.1",0),partial(Garden,directory=str(site))) as server:
    url="http://127.0.0.1:"+str(server.server_port)+"/"
    print(url,flush=True)
    if not a.no_open:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
