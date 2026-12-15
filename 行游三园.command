#!/bin/zsh
# SPDX-License-Identifier: GPL-3.0-or-later
cd "${0:A:h}" || exit 1
if command -v python3 >/dev/null; then
  exec python3 -B tour/site.py --open
else
  print -u2 '需要 Python 3.10 或更新版本。'
  exit 1
fi
