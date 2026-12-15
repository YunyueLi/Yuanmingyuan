# Use and Distribution

[简体中文](NOTICE.md) / **English**

Copyright 2026 Yuanmingyuan contributors

The project's own software and accompanying build scripts in this repository are licensed under the GNU General Public License, version 3 or any later version. This covers Python, C++, JavaScript, HTML, CSS, shaders, procedural modeling logic, camera configurations, tests, and example code. See [LICENSE](LICENSE) for the full text. The license identifier is `GPL-3.0-or-later`.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

## Separate Media and Data

The project reserves the rights it holds in standalone films, recordings, images, brand graphics, research texts, scene project files, and baked meshes. Where an explicit license applies to any of these materials, that license governs. The software license alone does not grant permission to redistribute the original films, website media, or data. This notice does not affect existing third-party licenses, public domain materials, or rights granted by applicable law.

The project imposes no additional licensing conditions on independent outputs you generate by running the software. Check the applicable licenses for any program code, glyphs, drawings, or other external inputs included in those outputs.

## Third-Party Sources

- The two [Three.js r180](https://github.com/mrdoob/three.js/tree/r180/build) modules in `examples/vendor` retain their [MIT license](examples/vendor/LICENSE.txt). Copyright © 2010–2025 three.js authors. The website build uses the same version. Retain the [original license text](web/THREE-LICENSE.txt) when redistributing it.
- The [Ma Shan Zheng](https://github.com/googlefonts/mashanzheng) web font is licensed under the [SIL OFL 1.1](web/FONT-LICENSE.txt). The source distribution omits the web font, system fonts, and extracted glyph meshes. Fonts for architectural inscriptions and film production must be supplied separately.
- [Poly Haven](https://polyhaven.com/license) provides four sets of scans under CC0. [Surfaces and Color Layers](research/材质.md) lists the assets and their creators. The repository does not include the scan files.
- [Overture](research/序曲.md) and [Soundscape](sound/README.md) document the creators, files, upstream versions, and licenses for the instrument samples and field recordings. The original audio files are not included. Running the score synthesizer downloads the instrument samples at the versions specified in the code.
- The repository does not include original historical images, modern survey base maps, traced polygons, finished maps, or terrain caches. [Terrain Data](research/西山地形.md) identifies Mapzen and the upstream elevation data sources. [OpenStreetMap](https://www.openstreetmap.org/copyright) served only as a reference for orientation. When adding maps or data, check the rights and attribution requirements for the version you use.
- Obtain and use Blender, compilers, Python, npm, and external dependencies under their respective licenses. The project does not bundle these runtime environments.

## Music and sound in the 15-shot edition

[UNGETSU 雲月](https://ungetsu.net/) created [Yuanmingyuan Imperial Overture](https://suno.com/song/de126139-74cd-4006-a77a-889dd18673d1) with Suno under the name ungetsu. The web film and extended project film use an edit of the creator’s WAV at its original pitch and speed, mixed with the following sounds.

- Lake waves by Dsw4, [Waves.ogg](https://commons.wikimedia.org/wiki/File:Waves.ogg), public domain. Cicadas by Ngguls, [蝉鸣.ogg](https://commons.wikimedia.org/wiki/File:蝉鸣.ogg), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Both recordings were trimmed, filtered and crossfaded.
- Versilian Studios handbell from [VCSL](https://github.com/sgossner/VCSL) and bass drum from [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), both [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The samples were resampled and spatialised. Synthesised Foley adds bell overtones, wind, wooden gears, jets, bubbles, water drops and footsteps.

The source package contains no audio files. The software licence grants no rights to the Suno track or its mixes. Publication and redistribution rights remain unverified. Check the account plan in effect when the track was created and the [applicable Suno terms](https://help.suno.com/en/articles/9601601).

## Earlier 22-shot example

[Recording credits](m2/audio/src/CREDITS.md) identify the guqin, xiao, erhu, orchestral instruments and environmental sources. The programming licence does not grant rights over third-party recordings. The [optional downloader](m2/audio/src/fetch.py) verifies five input digests. No samples, audio renders, or instrument-library archives are distributed here. Retain the applicable attribution and adaptation disclosures with any media you distribute.
