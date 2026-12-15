# 十五镜摄影脚本 / Fifteen-shot camera studies

从工程根目录执行。镜头曲线的核验无需 Blender。场景渲染需要另行准备三园场景、测绘数据、纹理、字体和本地工作副本。详见[制作步骤](../README.md)。摄影机采样在 [optics15.py](src/optics15.py) 中。新旧大宫门镜号分别为 04 和 05。[影片定位表](premiere15.json)记录 15 镜共 2,160 帧。每镜第十四个字段中的 frames 保存逐帧相机数据。

Run from the project root. Only the path audit is independent of Blender. The rendering example requires the working scene and licensed external inputs from the [production notes](../README.md), Blender on macOS, and Metal. The local 90-second cut uses 15 shots. Each record in [premiere15.json](premiere15.json) contains per-frame camera data under index 13, key frames. The source tree contains no binary tree library. Generate it locally before using the new camera. Run jobs one at a time.

```sh
python3 -B m2/denoise_test/src/optics15.py
export T="$PWD/m2/denoise_test"
blender -b --factory-startup --python-exit-code 1 -P "$T/src/forest.py"
MODE=edition TAKE=4 INDICES=57 blender -b --factory-startup .work/m1.blend --python-exit-code 1 -P m2/film/camera15.py
```

[photography.json](photography.json) 保留五张新图的机位与光照参数。相机脚本的 15 镜表和原演示的 22 镜表分开保存。

The five still camera and lighting records are provided independently of both moving-camera sequences.

`src/forest.py` 生成本地树库，`src/orchard.py` 负责分区种植。网页导出前，在同一 Blender 会话内先执行 `src/plant_web.py`，再运行网页导出器。正大光明殿的石庭和彩画由 `../film/courts.py` 和 `../film/beam_detail.py` 处理。大水法的喷流与逆光分别见 `../film/plumes.py` 和 `../film/stage.py`。字卡脚本 `lettering.py` 读取仓库根目录下的 `web/ink.ttf`，写入 `.work/edition15/`。

Generate the local tree library with `src/forest.py`. The Cycles renderer uses `src/orchard.py` for planting. For WebGL, run `src/plant_web.py` in the same Blender session before the web exporter. The hall uses `../film/courts.py` for paving and `../film/beam_detail.py` for painted timbers. The Great Fountain uses `../film/plumes.py` for spray and `../film/stage.py` for backlighting. The title generator `lettering.py` reads `web/ink.ttf` from the repository root and writes to `.work/edition15/`.
