# 圆明园

[![蓬岛瑶台夕照](https://yunyueli.github.io/Yuanmingyuan/share.jpg)](https://yunyueli.github.io/Yuanmingyuan/)

[进入三园](https://yunyueli.github.io/Yuanmingyuan/)　[浏览影像](https://yunyueli.github.io/Yuanmingyuan/gallery.html)　[下载离线站点](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip)

本项目以咸丰十年焚毁前的圆明园、长春园和绮春园为目标，研究建筑、山水和人在园中行走时的视线。模型以万方安和中宇为原点，以米为单位。不同区域的资料密度和制作深度有差异。具体尺度、年代判断与推演范围见 [研究笔记](research/) 和 [地形说明](atlas/README.md)。

这里公开自编程序，包括 Blender 建模、交互漫游、网页渲染、影片摄影、配乐和自动化检查。完整场景依赖外部资料与静态资源。源码仓库可直接运行下列独立样例。网页离线版含烘焙场景、四部影片与七十张照片。解压方法见[离线游览](INPUTS.md)。

## 从电影走进园中

打开[影像志](https://yunyueli.github.io/Yuanmingyuan/gallery.html#premiere)，在大宫门或正大光明殿暂停，选“入画行游”。用鼠标拖动视角，按 W、A、S、D 行走，M 查看舆图，P 取景。也可以前往万方安和，沿南池泛舟，调时辰观察水面的倒影。

## 三分钟试用

用 Python 3.10 或更新版本在仓库根目录执行。无需安装依赖或联网。请使用支持 WebGL 2 的桌面浏览器。

```sh
python3 -B preview.py
```

W A S D 行走，Shift 加速，拖动鼠标转向，滚轮调整视距。按 Ctrl+C 结束。示例庭院仅用于观察角色和跟随镜头。人物在内存中生成，使用正式工程的蒙皮和步态代码。

## 从空白场景建模

已在 Blender 5.2.1 测试。在后台空场景中运行，每次生成一个可编辑的独立工程，输出到 out 目录。

```sh
blender -b -t 2 --factory-startup --python-exit-code 1 --python build.py -- bronze
```

替换最后一个参数即可切换样例。追加 `--check` 只检查构建，`--render` 同时渲染 1920 × 1080 的预览。建筑样例默认省略题字，可用 YMY_FONT 指定有权使用的中文字体。

|参数|内容|主要源码|
|---|---|---|
|bronze|大水法铜鹿、十犬和喷水路径|[西洋楼](source/xiyang.py)|
|wanfang|万方安和的水下基础、廊庑、屋面和室内|[木构](source/joinery.py)、[屋面](source/roof.py)|
|hall|正大光明殿、月台与东西配殿|[正殿](source/zhengda.py)|
|bell|檐下铜铃、悬挂与纹饰|[檐铃](source/chime.py)|
|lotus|荷花、莲房、叶脉与露珠|[荷塘](source/jadeleaf.py)|
|pump|水车、连杆与活塞|[提水机构](source/hydraulic.py)|
|boat|小舟船体与舷板|[小舟](source/skiff.py)|
|traveller|园中行人、衣装和骨骼动作|[角色](source/traveller.py)|

独立样例与正式场景共享建模模块。全园入口为 [source/build.py](source/build.py)，包含后续陈设装配、材质、天光和摄影。参阅[输入与构建](INPUTS.md)、[示例史料](examples/HISTORY.md)及[研究目标](验收要求.md)。

## 阅读代码

- [建筑与园林](source/) 和 [植物](flora/) 负责构建可编辑几何。[地形算法](atlas/) 处理测绘输入、地形、剖面和地图。
- [网页入口](web/main.js) 组织 [地表与行走](web/motion.js)、[分区加载](web/mesh.js)、[水面](web/water.js) 和 [镜头](web/optics.js)。[本地游览](tour/) 包含 Blender 漫游和静态服务。
- [影片镜头表](source/premiere.json)、[逐帧摄影](web/record.cjs)、[序曲](source/overture.py) 与 [亮点检查](source/spark.cpp) 记录从三维视点到放映的过程。成片和录音另行管理。

## 验证与许可

`python3 -B tools/check.py` 校验源码摘要、Python 语法、角色索引和本地服务。修改源码后可用 `--skip-hashes` 跳过基准摘要比较。完整场景的测试见 [INPUTS.md](INPUTS.md)。

自编程序采用 [GPL-3.0-or-later](LICENSE)。第三方组件、文献、媒体、字库和数据的范围见 [许可清单](NOTICE.md)。本项目在人工智能辅助下制作，研究记录保留资料冲突和未核实的部分。
