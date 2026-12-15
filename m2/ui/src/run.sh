#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Local review only. Do not run alongside rendering, sound production, or another capture.
set -eu
here=$(CDPATH= cd "$(dirname "$0")" && pwd)
out=$(CDPATH= cd "$here/.." && pwd)
renew=$(CDPATH= cd "$out/../.." && pwd)
cd "$renew"
mode=${1:-screens}
case "$mode" in
  screens|proof|record|encode) ;;
  *) printf '%s\n' 'run.sh screens | proof | record | encode' >&2; exit 2;;
esac
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
ulimit -n 4096 2>/dev/null || :
export NODE_PATH="$PWD/.work/web/node_modules"
export PORT=${PORT:-18769}
export DEMO_WIDTH=${DEMO_WIDTH:-1920}
python="${PY:-python3}"
ffmpeg="${FFMPEG:-ffmpeg}"
guard="$renew/m2/dev/lock"
if ! mkdir "$guard" 2>/dev/null; then
 printf '%s\n' 'Serial review lock present. Check the render, scoring or capture queue.' >&2
 exit 2
fi
server=
finish(){
 if [ -n "$server" ];then
  kill "$server" 2>/dev/null || :
  wait "$server" 2>/dev/null || :
 fi
 server=
}
trap 'finish; rmdir "$guard"' EXIT
trap 'exit 130' INT TERM HUP
green(){
 if [ "$(uname -s)" = Darwin ]; then
   while [ "$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo 1)" -gt 1 ]; do
     sleep 10
   done
 fi
}
green
if [ "$mode" != encode ]; then
 sh web/build.sh
 test -s web/edition.js
 "$python" tour/site.py --port "$PORT" > "$here/site.log" 2>&1 &
 server=$!
 ready=
 for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15;do
  kill -0 "$server" 2>/dev/null || { cat "$here/site.log" >&2; exit 1; }
  if grep -q "127.0.0.1:$PORT" "$here/site.log"; then ready=yes;break;fi
  sleep 1
 done
 test "$ready" = yes
 if [ "$mode" = screens ];then
   node "$here/screens.cjs"
   exit 0
 fi
 if [ "$mode" = proof ];then
   PROOF=1 node "$here/record.cjs"
   exit 0
 fi
 if [ -n "${TAKE:-}" ];then
   PROOF=0 node "$here/record.cjs"
   exit 0
 fi
 # Release the GL context after each set of related takes. No simultaneous browsers.
 for group in gate,paths,map,time,trace settings water,study photo,album;do
   green
   TAKE="$group" PROOF=0 node "$here/record.cjs"
 done
 finish
fi
green
node "$here/check.cjs"
# Validate the capture schedule and decoded picture before promoting the cut.
"$ffmpeg" -nostdin -loglevel error -xerror -y -threads 2 -framerate 24 -start_number 0 -i "$out/frames/%04d.png" \
 -an -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p' -frames:v 2304 \
 -c:v libx264 -profile:v high -preset fast -threads 4 -crf 12 -g 48 \
 -color_primaries bt709 -colorspace bt709 -color_trc bt709 -movflags +faststart "$out/.demo.part.mp4"
"$ffmpeg" -nostdin -loglevel error -xerror -y -threads 2 -i "$out/.demo.part.mp4" -an \
 -vf 'scale=96:54:flags=area,format=gray' -f rawvideo "$here/review.gray"
"$python" "$here/check.py" "$here/review.gray"
mv -f "$out/.demo.part.mp4" "$out/demo.mp4"
printf 'Verified %s\n' "$out/demo.mp4"
