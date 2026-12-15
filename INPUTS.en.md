# Inputs, assembly and testing

[简体中文](INPUTS.md) / **English**

[Back to the project overview](README.en.md)

## Explore the gardens offline

Download the [website archive](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip) and extract it into `out` at the root of the source repository. Keep the extracted folder name `Yuanmingyuan-gh-pages`. Only open a version you trust. Run the following command from the repository root. The server listens only on your computer. Press Ctrl+C to stop it.

```sh
python3 -B tools/offline.py ./out/Yuanmingyuan-gh-pages
```

The `gh-pages` branch includes compressed scene data, landscape-format films and photographs 2,048 pixels wide. The tour and three shorts work offline. The 90-second film and its score stream from the exhibition site and are not in the archive. The photographs and films are provided for exhibition. See the [licensing notices](NOTICE.en.md) for permitted uses.

You can update the source code and the baked scene independently. To test just the rendering and walking controls, run `python3 -B preview.py` directly from the main branch.

## Build the web app and supply runtime assets

Run `python3 -B m2/denoise_test/src/optics15.py` to verify the camera position, target and focus at all 2,160 frames. The web build uses `m2/denoise_test/premiere15.json` by default. Once the full photo collection and scene data are available, run `python3 -B source/gallery.py` to create the corresponding chapter and viewpoint index. See the [camera and planting notes](m2/denoise_test/README.md).

Run `sh web/build.sh` to build `web/game.js`. The script uses Python to generate the character and index the research notes. On the first run, it uses npm to install pinned versions of esbuild, Three.js and playwright-core.

You can build the web app from the source repository alone. Running the full tour from your own build also requires the assets below. If you do not have them, use the standalone examples.

| Path | Source and purpose |
|---|---|
| `web/data` | Meshes, instances and collision data for walking, exported by `web/paths.py` and `web/export.py` |
| `web/daylight.js` | Lighting data computed by `web/daylight.py` and `web/irradiance.cpp` |
| `web/surfaces.js`, `web/ink.ttf` | Scene textures and the interface font. Check their licenses and supply them separately. |
| `gallery`, `web/plates`, `sound` | Films, photographs, the preview index and audio recordings, all managed separately |
| `project/Wanfang.blend` | The production scene. The standalone examples run without it. |

## Inputs for the full reconstruction

Rebuilding all three gardens requires Blender 5.2.1, the external inputs described below and a suitable font. For the tools that run outside Blender, install the Python dependencies in a virtual environment with `python3 -m pip install -r requirements.txt`. You also need a C++17 compiler. The film workflow uses FFmpeg. Browser tests use Chromium. Set `CHROME` to the path of its executable if needed.

The [survey notes](atlas/README.md) describe how the maps were aligned and identify the original images. To keep the rights to the source maps separate from the code, `atlas/survey.py` reads your own traced coordinates from `atlas/tracing.json`.

- `PRECINCTS` maps each garden name to a 2D polygon. `NODES` maps each place name to a 2D point. Both use pixel coordinates on the aligned map, with positive x pointing east and positive y pointing down.
- `POND`, `STRIP`, `NORTH`, `CANAL`, `ISLAND_281` and `ISLAND_925` are polygons in the local coordinate system, in metres. Supply at least three distinct `[x, y]` points for each polygon. The script closes it for you.

Place the aligned images in `atlas/.work` using the filenames specified in `survey.py`. You also need to prepare the [terrain of the Western Hills](research/西山地形.md). Keep the generated files `control.json`, `relief.npz` and `western.npz` local.

Run the commands below only in a working directory with all inputs in place. Choose a font that covers the required Traditional Chinese glyphs and confirm you have permission to use it. Set `YMY_FONT` to the path of that font file. See the [soundscape notes](sound/README.md) and the [overture notes](research/序曲.md) for the recordings and instrument samples you will need.

### Earlier 22-shot example

Run the following commands in a separate working copy. Run `unset YMY_LEGACY_22` before returning to the 15-shot edition. Read [M2 production notes](m2/README.md) before building. The commands below assume separately cleared inputs. Supply the FLAC master, gallery photographs, movies, generated maps and fonts before attempting a full local tour.

```sh
export YMY_LEGACY_22=1
python3 -B m2/film/timeline.py
python3 -B atlas/survey.py
python3 -B atlas/verify.py
python3 -B source/ambience.py
python3 -B source/score.py --audio
python3 -B source/score.py --springs --audio
blender -b --factory-startup --python-exit-code 1 -P source/build.py
blender -b --factory-startup .work/rebuild.blend --python-exit-code 1 -P source/check.py
blender -b --factory-startup .work/rebuild.blend --python-exit-code 1 -P web/paths.py -P web/export.py
python3 -B web/daylight.py
python3 -B source/gallery.py
sh web/build.sh
python3 -B web/route_check.py --bundle --controller
python3 -B tour/site.py
```

Once the full site is running, open a second terminal and run `node web/verify.cjs` and `node web/walks.cjs`. The [film review notes](research/成片核对.md) cover recording and compositing. The source repository does not include the external inputs needed to rebuild all three gardens.
