#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
V="$(cd "$(dirname "$0")/.." && pwd)";export V
F="$V/film"; D="$V/dev"; W="$(cd "$V/.." && pwd)"
B="${BLENDER_BIN:-blender}"
green(){
 if [ "$(uname -s)" = Darwin ];then
   while [ "$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo 1)" -gt 1 ]; do sleep 10;done
 fi
}
mkdir "$D/lock" || exit 1
trap 'rmdir "$D/lock"' EXIT
export MODE=$1;shift
mkdir -p "$F/logs"
cd "$W"
for TAKE in "$@";do
  export TAKE
  green
  log="$F/logs/$MODE-$TAKE.log"
  echo "START $(date) $MODE $TAKE"
  retry=0;previous=-1;stalled=0
  while ! "$B" -b --factory-startup .work/m1.blend --python-exit-code 1 -P "$F/photograph.py" > "$log" 2>&1;do
    if grep -q MEMORY_REOPEN "$log" && test "$stalled" -lt 2;then
      now=$(find "$F/$MODE/$(printf "%02d" "$TAKE")" -name '????.png'|wc -l)
      if test "$now" -le "$previous";then stalled=$((stalled+1));else stalled=0;fi
      previous=$now
      retry=$((retry+1))
      echo "Memory recovery $retry"
      green
    else
      tail -36 "$log";exit 1
    fi
  done
  grep -E 'DIRECT|DONE|peak memory' "$log"|tail -3
done
