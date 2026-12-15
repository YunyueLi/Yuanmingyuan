# 使用与分发

**简体中文** / [English](NOTICE.en.md)

Copyright 2026 Yuanmingyuan contributors

本仓库的自编程序及配套构建脚本按 GNU 通用公共许可证第三版或任何后续版本发布。此范围包括 Python、C++、JavaScript、HTML、CSS、着色器、程序化建模逻辑、镜头配置、测试与示例代码。许可证全文见 [LICENSE](LICENSE)。许可标识为 `GPL-3.0-or-later`。

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

## 独立媒体和数据

项目方就其享有权利的独立影片、录音、图像、品牌图形、研究文字、场景工程和烘焙网格保留权利，另有明确许可的部分按该许可执行。仅凭程序许可无法获得原片、网站媒体或数据的再分发授权。已有第三方许可、公共领域资料以及适用法律赋予的权利不受此声明影响。项目方对运行者自行生成的独立输出不主张额外授权条件。输出包含的程序代码、字形、图档及其他外部输入仍需按其实际许可判断。

## 第三方来源

- examples/vendor 中的两个 [Three.js r180](https://github.com/mrdoob/three.js/tree/r180/build) 模块沿用 [MIT 许可](examples/vendor/LICENSE.txt)，版权归 2010–2025 three.js authors。网页构建使用同一版本，再分发时保留 [原许可文本](web/THREE-LICENSE.txt)。
- 网页字体 [Ma Shan Zheng](https://github.com/googlefonts/mashanzheng) 对应 [SIL OFL 1.1](web/FONT-LICENSE.txt)。字库、系统字体、提取的字形网格均未随源码分发。建筑题字和制片所用字体需另备。
- [Poly Haven](https://polyhaven.com/license) 的四组扫描素材按 CC0 提供，作者和具体资产见 [表面与色层](research/材质.md)。仓库未收录这些扫描文件。
- 音色及环境录音的具体作者、文件、上游版本和许可见 [序曲](research/序曲.md) 与 [声景](sound/README.md)。没有附带原始音频。运行配乐合成器会按代码列出的版本下载音色。
- 史料原图、现代测绘底图、描摹多边形、地图成图和地形缓存均不随仓库分发。[地形资料](research/西山地形.md)记录 Mapzen 及上游高程数据来源。[OpenStreetMap](https://www.openstreetmap.org/copyright) 仅用于方位参照。引入实际地图或数据时按所选版本确认权利及署名。
- Blender、编译器、Python、npm 和外部依赖分别依照各自的许可获取和使用。项目没有打包这些运行环境。

## 十五镜正片与项目介绍的配乐和拟音

[UNGETSU 雲月](https://ungetsu.net/) 以 ungetsu 名义使用 Suno 创作 [Yuanmingyuan Imperial Overture](https://suno.com/song/de126139-74cd-4006-a77a-889dd18673d1)。网页正片与项目介绍使用作者提供的 WAV，按原速、原调剪辑，叠加以下录音与拟音。

- 湖浪取自 Dsw4 的 [Waves.ogg](https://commons.wikimedia.org/wiki/File:Waves.ogg)，属公有领域。蝉鸣取自 Ngguls 的 [蝉鸣.ogg](https://commons.wikimedia.org/wiki/File:蝉鸣.ogg)，按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 提供。两段录音经剪辑、滤波、交叉淡化。
- 手铃来自 Versilian Studios 的 [VCSL](https://github.com/sgossner/VCSL)，大鼓来自 [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)，均按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 提供，经变速和空间处理。檐铃泛音、微风、木轮齿、喷流、气泡、水滴与脚步为合成拟音。

源码包不含音频文件。程序许可不涵盖 Suno 原曲与混音。公开发行与再分发授权尚未核实，使用前应核对创作时的账户方案与[适用条款](https://help.suno.com/en/articles/9601601)。

## 早期 22 镜制作示例

[实录音源署名](m2/audio/src/CREDITS.md)列明古琴、洞箫、二胡、管弦乐和环境声的来源、许可及改编情况。外部录音按各自许可使用。[可选下载脚本](m2/audio/src/fetch.py)会校对五项输入的摘要。源码包不分发采样、音频母带或乐器库压缩包。发布音视频时应保留相关署名和改编说明。
