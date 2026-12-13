#!/bin/zsh
# SPDX-License-Identifier: GPL-3.0-or-later
cd "${0:A:h}" || exit 1
if command -v python3 >/dev/null; then
  exec python3 -B tour/site.py --open
else
  /usr/bin/open index.html
fi
