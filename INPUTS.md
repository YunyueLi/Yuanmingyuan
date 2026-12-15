# 输入、装配与测试

**简体中文** / [English](INPUTS.en.md)

## 离线游览

下载[网页分支压缩包](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip)，解压到源码根目录下的 out 文件夹，保留解压后的 Yuanmingyuan-gh-pages 目录名。在源码根目录运行以下命令。仅打开自己信任的版本。服务只监听本机，按 Ctrl+C 关闭。

```sh
python3 -B tools/offline.py ./out/Yuanmingyuan-gh-pages
```

网页分支含压缩后的游览数据、横版影片和 2048 像素照片。场景与三部短片可离线浏览。90 秒正片需要连接到展览主站，影片和配乐未打包进仓库。照片和影片为展览用途，许可范围见 [NOTICE.md](NOTICE.md)。源码和烘焙场景均可独立更新。只需测试绘制和行走时，也可直接在主分支运行 `python3 -B preview.py`。

## 全站前端与运行资源

正片共 15 镜。运行 `python3 -B m2/denoise_test/src/optics15.py` 可核对 2,160 帧的机位与焦点。网页默认读取 `m2/denoise_test/premiere15.json`。在全套照片和场景数据备齐后，`python3 -B source/gallery.py` 会按同一镜表生成章节与取景索引。详见[摄影与植被说明](m2/denoise_test/README.md)。

`sh web/build.sh` 使用 Python 生成角色和研究笔记索引，首次通过 npm 安装固定版本的 esbuild、Three.js、playwright-core，生成 web/game.js。源码树可完成此步。独立打开整园还需要下列外部资源，缺少时请使用示例。

|位置|来源与用途|
|---|---|
|web/data|由 web/paths.py 和 web/export.py 导出网格、实例与行走碰撞区域|
|web/daylight.js|由 web/daylight.py 与 web/irradiance.cpp 计算|
|web/surfaces.js、web/ink.ttf|场景纹理和界面字库，另查许可并准备|
|gallery、web/plates、sound|影片、影像、预览索引与录音，另行管理|
|project/Wanfang.blend|正式场景文件，独立样例不依赖它|

## 建模输入

全园重建需要 Blender 5.2.1、适用的外部输入与字体。外部 Python 工具可在虚拟环境执行 `python3 -m pip install -r requirements.txt`。另需 C++17 编译器，影片流程需 FFmpeg，浏览器测试使用 Chromium，可通过 CHROME 设置路径。

[测绘方法](atlas/README.md)说明配准方法与原图来源。为分开管理图档权利，atlas/survey.py 从 atlas/tracing.json 读取自备的描摹坐标。PRECINCTS 是园名到二维多边形的字典，NODES 是地名到二维点的字典，两者使用配准图像素坐标，向东和向下为正。POND、STRIP、NORTH、CANAL、ISLAND_281、ISLAND_925 为局部米制多边形，每项为至少三个不重复的 [x,y] 点，闭合由脚本完成。配准图放在 atlas/.work，文件名见 survey.py。另需处理 [西山地形](research/西山地形.md)。生成的 control.json、relief.npz 与 western.npz 均留在本地。

以下命令仅适用于输入齐备的工作目录。YMY_FONT 指向具备所需繁体字形且权利明确的字库。录音与音色要求见 [声景](sound/README.md) 和 [序曲](research/序曲.md)。

### 早期 22 镜示例

请在独立工作目录中运行，回到 15 镜版前用 `unset YMY_LEGACY_22` 取消旧版设置。重建前请先阅读 [M2 制作说明](m2/README.md)。以下命令依赖自行取得授权的资料。完整站点另需 FLAC 母带、图册、影片、地形数据与字体。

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

完整站点运行后可在另一个终端执行 `node web/verify.cjs` 与 `node web/walks.cjs`。录制与合成见 [成片核对](research/成片核对.md)。源码仓库不含用于重建全部三园的外部输入。
