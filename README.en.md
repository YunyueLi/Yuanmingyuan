# Yuanmingyuan

[简体中文](README.md)　/　**English**

[![Sunset over the waterfront pavilions at Pengdao Yaotai](https://yuanmingyuan.ungetsu.net/share.jpg)](https://yuanmingyuan.ungetsu.net/)

[Explore the gardens](https://yuanmingyuan.ungetsu.net/)　[GitHub Pages](https://yunyueli.github.io/Yuanmingyuan/)　[Watch the film](https://yuanmingyuan.ungetsu.net/gallery.html#premiere)　[View the gallery](https://yuanmingyuan.ungetsu.net/gallery.html)　[UNGETSU 雲月](https://ungetsu.net/)　[Source](https://github.com/YunyueLi/Yuanmingyuan)　[Download the offline tour](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip)

A reconstruction of Beijing’s Old Summer Palace in Blender and WebGL. The project follows the paths and waterways of **Yuanmingyuan, Changchunyuan and Qichunyuan** in the years leading up to the fire of 1860.

## The 15-shot film

The 90-second film opens under the eaves, crosses the water at Wanfang Anhe, passes through the Great Palace Gate and ends aboard a boat on Fuhai. Blender Cycles rendered **2,160 frames at 1920 × 1080 and 24 fps**. The 186-second project film adds 96 seconds of WebGL footage and closing credits. Its high-bitrate 4K upload editions upscale the 1080p edit to 3840 × 2160. The gallery holds **70 stills rendered individually at native 4K**. Web previews use smaller files.

- [Shot list](m2/denoise_test/shotlist15.md), [camera paths](m2/denoise_test/src/optics15.py), [render entry point](m2/film/camera15.py) and [2,160 camera poses](m2/denoise_test/premiere15.json) connect the film to the browser tour. See the [camera notes](m2/denoise_test/README.md) for required inputs.
- The [planting scripts](m2/denoise_test/src/) build the waterfront pines and willows. The browser tour uses the revised planting, menus, shadows and water rendering.
- The web film mixes [Yuanmingyuan Imperial Overture](https://suno.com/song/de126139-74cd-4006-a77a-889dd18673d1), created by ungetsu with Suno, with field recordings and Foley. See [music and sound credits](NOTICE.en.md). The source package excludes audio, film files, original stills and baked scenes.

### Earlier 22-shot example

The [original workflow](m2/README.md), [22-shot camera](m2/film/optics.py), [interaction recorder](m2/ui/src/record.cjs) and [earlier score](m2/audio/src/score.py) document an earlier edit. Its shot numbers differ from those in the current film. The Great Palace Gate is shot 04 in the 15-shot edit and shot 05 in the example.

## Step into a film frame

[Pause at the Great Palace Gate](https://yuanmingyuan.ungetsu.net/gallery.html?t=21.25#premiere). Choose **入画行游** to take control of the camera. Walk up the steps, turn around and look back across the approach. **回到影片** takes you back to the same frame. Try the same transition from one of the 70 stills in the gallery.

| [Wanfang Anhe](https://yuanmingyuan.ungetsu.net/#shore) | [Haiyantang](https://yuanmingyuan.ungetsu.net/#fountain) | [Qichunyuan Gate](https://yuanmingyuan.ungetsu.net/#qGate) |
|:---:|:---:|:---:|
| [![Willows above the south pond](https://yuanmingyuan.ungetsu.net/web/plates/27.jpg)](https://yuanmingyuan.ungetsu.net/#shore) | [![The fountain court](https://yuanmingyuan.ungetsu.net/web/plates/海晏堂.jpg)](https://yuanmingyuan.ungetsu.net/#fountain) | [![The palace gate in Qichunyuan](https://yuanmingyuan.ungetsu.net/web/plates/绮春园宫门.jpg)](https://yuanmingyuan.ungetsu.net/#qGate) |
| Walk the covered galleries | Watch the zodiac fountains | Follow the route into the garden |

The tour currently uses Chinese labels. Use a landscape display and a desktop browser with WebGL 2.

| In the garden | Controls |
|---|---|
| Move and look around | WASD, drag to turn, scroll to zoom, hold Shift to move faster |
| Walk, take a boat or fly | 1, 2, 3 respectively. E and Q change altitude in flight. Press F at the boarding prompt. |
| 三园舆图 / Map | M to choose a destination |
| 行游录 / Walks | N to browse six routes, J to start or resume a walk. Move to take control. |
| 观日影 / Time of day | L to move the sun, T to cycle through lighting presets |
| 格物 / Object studies | V to inspect a detail from different angles |
| 摄影 / Photography | P to frame a shot and adjust focus and exposure |

## What the evidence supports

The model uses metres, with the origin at the central hall of Wanfang Anhe. Qing plans, paintings and site surveys inform the positions of buildings and waterways. Large areas contain only terrain and water. The placement of furnishings and trees, details of the timber paintwork and the lifting machinery are partly inferred. Some courtyards beside the Great Palace Gate lack interiors. The fountain sequences show the system in operation. Its condition in 1860 remains uncertain.

See [sources for individual studies](examples/HISTORY.en.md), [research notes in Chinese](research/) and [terrain documentation in Chinese](atlas/README.md). The project uses AI-assisted programming and records competing interpretations where sources disagree.

## Run locally

**Full tour.** The [offline site](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip) includes the browser scene, three shorts and 70 stills. The 90-second film streams separately from the exhibition site. See the [offline instructions](INPUTS.en.md). The editable master scene depends on additional inputs listed there.

**Camera and character demo.** From the repository root, run the following with Python 3.10 or newer. This small courtyard demo runs offline with the standard library.

```sh
python3 -B preview.py
```

The demo builds the character in memory using the skinning and walking code from the tour. Use WASD, Shift, mouse drag and the scroll wheel. Press Ctrl+C in the terminal to stop the server.

## Build an editable Blender study

Tested in Blender 5.2.1. Start from the factory scene and save a study under `out/`.

```sh
blender -b -t 2 --factory-startup --python-exit-code 1 --python build.py -- bronze
```

Replace `bronze` with any key below. Append `--check` to validate without saving or `--render` to include a 1920 × 1080 preview. Move any earlier output with the same name before rebuilding. For inscriptions, set `YMY_FONT` to the path of a Chinese font you have permission to use.

| Key | Study | Code |
|---|---|---|
| `bronze` | Bronze stag, ten hounds and jet paths at the Great Fountain | [Fountain court](source/xiyang.py) |
| `wanfang` | Submerged foundations, galleries, roofs and rooms of Wanfang Anhe | [Timber frame](source/joinery.py), [roof](source/roof.py) |
| `hall` | Zhengda Guangming Hall, terrace and flanking halls | [Audience hall](source/zhengda.py) |
| `bell` | Bronze eaves bell, suspension and ornament | [Bell](source/chime.py) |
| `lotus` | Flower, seed head, leaf veins and dew | [Lotus](source/jadeleaf.py) |
| `pump` | Waterwheel, connecting rods and pistons | [Hydraulics](source/hydraulic.py) |
| `boat` | Hull and side planking | [Skiff](source/skiff.py) |
| `traveller` | Clothing, rig and walking animation | [Character](source/traveller.py) |

## Explore the code

- [Scene assembly](source/build.py) combines the same modelling modules with furnishings, materials, daylight and cameras. [Plants](flora/) and [terrain](atlas/) have their own source trees.
- [The viewer](web/main.js) connects [movement](web/motion.js), [district loading](web/districts.js), [mesh decoding](web/mesh.js), [water](web/water.js) and [optics](web/optics.js). [Local tools](tour/) cover Blender navigation and the static server.

Run `python3 -B tools/check.py --static` for an offline check of the walking example or `python3 -B tools/check.py` to verify the source hashes, Python syntax, character mesh indices and local HTTP responses. After editing, use `--skip-hashes` to skip the original hash comparison. See [build inputs](INPUTS.en.md) for full-scene tests.

## Licence

Original software in this repository is available under [GPL-3.0-or-later](LICENSE). [Rights and credits](NOTICE.en.md) detail the separate terms for third-party code, research material, fonts, films, images, models and data.
