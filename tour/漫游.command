#!/bin/zsh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
base="${0:A:h}"
scene="$base/../project/Wanfang.blend"
if [[ ! -f "$scene" ]]; then
  print -u2 "未找到主场景 $scene"
  exit 1
fi
paths=( "${BLENDER_BIN:-}" )
if command -v blender >/dev/null 2>&1; then paths+=("$(command -v blender)"); fi
for bin in "${paths[@]}"; do
  if [[ -x "$bin" && -f "$bin" ]]; then
    exec "$bin" --factory-startup --disable-autoexec "$scene" --python "$base/walk.py"
  fi
done
print -u2 "找不到 Blender。可将 BLENDER_BIN 设为 Blender 可执行文件的路径。"
exit 1
