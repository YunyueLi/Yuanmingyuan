#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")"/..
mkdir -p .work/web
python3 -B source/catalog.py
python3 -B source/traveller.py
if [ ! -x .work/web/node_modules/.bin/esbuild ] || [ ! -d .work/web/node_modules/playwright-core ]; then
 npm install --prefix .work/web --no-audit --no-fund esbuild@0.28.2 three@0.180.0 playwright-core@1.66.0
fi
NODE_PATH="$PWD/.work/web/node_modules" .work/web/node_modules/.bin/esbuild web/main.js --bundle --outfile=web/game.js --format=iife --target=safari17 --minify --legal-comments=none
