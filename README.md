# 圆明园

**简体中文**　/　[English](README.en.md)

*Yuanmingyuan is a digital reconstruction of the Old Summer Palace in Blender and WebGL.*

[![蓬岛瑶台夕照](https://yuanmingyuan.ungetsu.net/share.jpg)](https://yuanmingyuan.ungetsu.net/)

[进入三园](https://yuanmingyuan.ungetsu.net/)　[GitHub Pages](https://yunyueli.github.io/Yuanmingyuan/)　[观看正片](https://yuanmingyuan.ungetsu.net/gallery.html#premiere)　[浏览影像](https://yuanmingyuan.ungetsu.net/gallery.html)　[UNGETSU 雲月](https://ungetsu.net/)　[开源仓库](https://github.com/YunyueLi/Yuanmingyuan)　[下载离线站点](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip)

从大宫门走到正大光明殿，再向北过水，前往九洲清晏。这个项目用 Blender 和 WebGL 重建 1860 年焚毁前的**圆明园、长春园和绮春园**。

## 十五镜正片

90 秒正片从檐下铜铃起，掠过万方安和水面，穿过大宫门，最后在福海舟上收镜。Blender Cycles 以 **1920 × 1080、每秒 24 帧**渲染，共 2,160 帧。186 秒项目介绍另接 96 秒网页实录和片尾。高码率 4K 上传版由 1080p 成片升采至 3840 × 2160。影像志的 **70 张照片均为单独渲染的原生 4K 图像**，网页预览使用缩小版。

- [分镜表](m2/denoise_test/shotlist15.md)、[摄影机轨迹](m2/denoise_test/src/optics15.py)、[渲染入口](m2/film/camera15.py)和[逐帧定位表](m2/denoise_test/premiere15.json)对应正片与网页入画机位。所需外部输入见[摄影说明](m2/denoise_test/README.md)。
- [植被脚本](m2/denoise_test/src/)生成岸边古松与垂柳。网页同步更新了配植、行游菜单、日影和水面。
- 网页正片以 ungetsu 使用 Suno 创作的 [Yuanmingyuan Imperial Overture](https://suno.com/song/de126139-74cd-4006-a77a-889dd18673d1) 混入实地录音和拟音，详见[配乐与拟音署名](NOTICE.md)。源码包不含音频、成片、照片原图或烘焙场景。

### 早期 22 镜制作示例

[制作流程](m2/README.md)、[22 镜相机](m2/film/optics.py)、[实机录制脚本](m2/ui/src/record.cjs)与[《照水》配乐](m2/audio/src/score.py)保留早期版本的制作方法。新旧镜号各自独立，大宫门在十五镜正片中为第 04 镜，在旧例中为第 05 镜。

## 从电影走进园中

[在大宫门前暂停](https://yuanmingyuan.ungetsu.net/gallery.html?t=21.25#premiere)，选 **入画行游**。沿台阶向上走，转身回看宫门前的广场。选 **回到影片**，可继续放映刚才的镜头。影像志里的 70 张照片也可以作为行游起点。

| [万方安和](https://yuanmingyuan.ungetsu.net/#shore) | [海晏堂](https://yuanmingyuan.ungetsu.net/#fountain) | [绮春园宫门](https://yuanmingyuan.ungetsu.net/#qGate) |
|:---:|:---:|:---:|
| [![南池柳荫](https://yuanmingyuan.ungetsu.net/web/plates/27.jpg)](https://yuanmingyuan.ungetsu.net/#shore) | [![水法庭院](https://yuanmingyuan.ungetsu.net/web/plates/海晏堂.jpg)](https://yuanmingyuan.ungetsu.net/#fountain) | [![绮春园宫门](https://yuanmingyuan.ungetsu.net/web/plates/绮春园宫门.jpg)](https://yuanmingyuan.ungetsu.net/#qGate) |
| 沿南池穿过水廊 | 看十二生肖喷水 | 沿月河进入园中 |

建议用支持 WebGL 2 的桌面浏览器横屏游览。

| 园中操作 | 按键 |
|---|---|
| 移动和环顾 | WASD 移动，拖动转向，滚轮调整视角，按住 Shift 加速 |
| 步行、泛舟、飞行 | 依次为 1、2、3。E 升、Q 降。水边出现提示时按 F 换乘 |
| 三园舆图 | M 选择景区 |
| 行游录 | N 选择六条游线，J 引路或续行，移动即可接手 |
| 观日影 | L 调时辰，T 切换天光 |
| 格物 | V 近看细部，拖动环视 |
| 摄影 | P 取景，调整对焦和曝光 |

## 复原依据

万方安和中宇为坐标原点，模型以米为单位。建筑与水系的位置参照清代图档、绘画与遗址测绘。三园仍有大片区域仅建成地形和水系，大宫门两侧配院的室内空间尚未建全。陈设、配植、彩画细部与提水机械包含推演。喷泉演示设备可运转时的效果，1860 年的实际运行情况仍待考证。

[示例史料](examples/HISTORY.md)　[研究笔记](research/)　[地形说明](atlas/README.md)

## 本地游览

**完整网页体验。** [离线站点](https://github.com/YunyueLi/Yuanmingyuan/archive/refs/heads/gh-pages.zip)含烘焙场景、三部短片和七十张照片。90 秒正片另从展览主站在线播放。[离线游览与输入说明](INPUTS.md)列出解压、启动方法和重建主工程所需的外部资料。

**随行镜头示例。** 用 Python 3.10 或更新版本在仓库根目录执行。无需安装依赖或联网。请使用支持 WebGL 2 的桌面浏览器。

```sh
python3 -B preview.py
```

W A S D 行走，Shift 加速，拖动鼠标转向，滚轮调整视距。按 Ctrl+C 结束。示例庭院仅用于观察角色和跟随镜头。人物在内存中生成，使用正式工程的蒙皮和步态代码。

## 从空白场景建模

已在 Blender 5.2.1 测试。在后台空场景中运行，每次生成一个可编辑的独立工程，输出到 out 目录。

```sh
blender -b -t 2 --factory-startup --python-exit-code 1 --python build.py -- bronze
```

替换最后一个参数即可切换样例。重建同名样例前，先移走已有输出。追加 `--check` 只检查构建，`--render` 同时渲染 1920 × 1080 的预览。建筑样例默认省略题字，可用 YMY_FONT 指定有权使用的中文字体。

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
- [网页入口](web/main.js) 组织 [地表与行走](web/motion.js)、[分区加载](web/districts.js)、[网格解码](web/mesh.js)、[水面](web/water.js) 和 [镜头](web/optics.js)。[本地游览](tour/) 包含 Blender 漫游和静态服务。

## 验证与许可

`python3 -B tools/check.py --static` 可离线检查行走示例。`python3 -B tools/check.py` 校验源码摘要、Python 语法、角色索引和本地服务。修改源码后可用 `--skip-hashes` 跳过基准摘要比较。完整场景的测试见 [INPUTS.md](INPUTS.md)。

自编程序采用 [GPL-3.0-or-later](LICENSE)。第三方组件、文献、媒体、字库和数据的范围见 [许可清单](NOTICE.md)。本项目在人工智能辅助下制作，研究记录保留资料冲突和未核实的部分。
