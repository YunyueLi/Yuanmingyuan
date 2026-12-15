#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")"/..
mkdir -p .work/web
if [ "${YMY_LEGACY_22:-0}" = 1 ]; then
 python3 -B m2/film/timeline.py
 legacy=1
else
 python3 -B m2/denoise_test/src/optics15.py
 legacy=0
fi
python3 -B source/catalog.py
python3 -B source/traveller.py
if [ ! -x .work/web/node_modules/.bin/esbuild ] || [ ! -d .work/web/node_modules/playwright-core ]; then
 npm install --prefix .work/web --no-audit --no-fund esbuild@0.28.2 three@0.180.0 playwright-core@1.66.0
fi
NODE_PATH="$PWD/.work/web/node_modules" .work/web/node_modules/.bin/esbuild web/main.js --bundle --define:process.env.YMY_LEGACY_22=\"$legacy\" --outfile=web/game.js --format=iife --target=safari17 --minify --legal-comments=none
if [ -f web/data/world.js ] && [ -f gallery/圆明园.zh.srt ] && [ -f gallery/圆明园.en.srt ]; then
 node deploy/edition.mjs
fi
