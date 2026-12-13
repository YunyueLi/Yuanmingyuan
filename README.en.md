# Yuanmingyuan

[简体中文](README.md)　/　**English**

[![Sunset over the waterfront pavilions at Pengdao Yaotai](https://yunyueli.github.io/Yuanmingyuan/share.jpg)](https://yunyueli.github.io/Yuanmingyuan/)

[Explore the gardens](https://yunyueli.github.io/Yuanmingyuan/)　[Watch the film](https://yunyueli.github.io/Yuanmingyuan/gallery.html#premiere)　[View the gallery](https://yunyueli.github.io/Yuanmingyuan/gallery.html)　[Download the offline tour](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip)

A reconstruction of Beijing’s Old Summer Palace in Blender and WebGL. The project follows the paths and waterways of **Yuanmingyuan, Changchunyuan and Qichunyuan** in the years leading up to the fire of 1860.

## Step into a film frame

[Pause at the Great Palace Gate](https://yunyueli.github.io/Yuanmingyuan/gallery.html?t=21#premiere). Choose **入画行游** to take control of the camera. Walk up the steps, turn around and look back across the approach. **回到影片** takes you back to the same frame. Try the same transition from one of the 70 stills in the gallery.

| [Wanfang Anhe](https://yunyueli.github.io/Yuanmingyuan/#shore) | [Haiyantang](https://yunyueli.github.io/Yuanmingyuan/#fountain) | [Qichunyuan Gate](https://yunyueli.github.io/Yuanmingyuan/#qGate) |
|:---:|:---:|:---:|
| [![Willows above the south pond](https://yunyueli.github.io/Yuanmingyuan/web/plates/27.jpg)](https://yunyueli.github.io/Yuanmingyuan/#shore) | [![The fountain court](https://yunyueli.github.io/Yuanmingyuan/web/plates/海晏堂.jpg)](https://yunyueli.github.io/Yuanmingyuan/#fountain) | [![The palace gate in Qichunyuan](https://yunyueli.github.io/Yuanmingyuan/web/plates/绮春园宫门.jpg)](https://yunyueli.github.io/Yuanmingyuan/#qGate) |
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

The model uses metres, with the origin at the central hall of Wanfang Anhe. Historical plans, paintings and surveys inform the placement of buildings and water. Some stretches of the three gardens contain only terrain and waterways. Evidence for particular fittings, plants and machines varies. The fountain sequences show the system in operation. Its condition in 1860 remains uncertain.

See [sources for individual studies](examples/HISTORY.en.md), [research notes in Chinese](research/) and [terrain documentation in Chinese](atlas/README.md). The project uses AI-assisted programming and records competing interpretations where sources disagree.

## Run locally

**Full tour.** The [offline site](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip) includes the browser scene, four films and 70 stills. See the [offline instructions](INPUTS.en.md). The editable master scene depends on additional inputs listed there.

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
- Follow a shot from the [camera list](source/premiere.json) through [frame capture](web/record.cjs), [score](source/overture.py), [highlight review](source/spark.cpp) and [edit checks](source/checkfilm.py). The finished films and recordings are managed separately.

Run `python3 -B tools/check.py` to verify the source hashes, Python syntax, character mesh indices and local HTTP responses. After editing, use `--skip-hashes` to skip the original hash comparison. See [build inputs](INPUTS.en.md) for full-scene tests.

## Licence

Original software in this repository is available under [GPL-3.0-or-later](LICENSE). [Rights and credits](NOTICE.en.md) detail the separate terms for third-party code, research material, fonts, films, images, models and data.
