# 三园影像制作 / M2 production

[简体中文使用说明](../README.md)　[English guide](../README.en.md)　[实录署名 / Recording credits](audio/src/CREDITS.md)

这是源码预览。独立行走示例和机位检查可以离线运行。完整制作需要自行准备具有相应使用权的测绘输入、地形、扫描材质、字体、环境录音、实录单音以及既有分片和照片。请参考[输入清单](../INPUTS.md)和[许可范围](../NOTICE.md)。部分景区只重建了地形和水系。陈设、植被和喷泉运行包含推演。

This is a source preview. The walking example and camera comparison run offline. See [inputs](../INPUTS.en.md) and [rights](../NOTICE.en.md) before attempting a full build. Supply your own licensed survey material, terrain, scans, fonts, field recordings, instrument samples, existing shorts and photographs. Some places have only land and water. Interiors, planting and operating fountains include interpretive work.

## 正片与入画行游 / Film and camera matching

[十五镜摄影说明](denoise_test/README.md)列出了相机、植被与场景输入。默认网页构建直接使用 [15 镜实拍机位](denoise_test/premiere15.json)。以下两项检查只需 Python 标准库，分别核对示例网格和 2,160 帧的相机位置、目标与焦点。无需影片或 Blender。

The [15-shot guide](denoise_test/README.md) describes camera, planting and scene inputs. The web build uses the [15-shot camera table](denoise_test/premiere15.json) by default. Both checks below run offline with the Python standard library. They validate the sample mesh and all 2,160 camera poses, including projected focus distances.

~~~sh
python3 -B tools/check.py --static
python3 -B m2/denoise_test/src/optics15.py
~~~

## 早期 22 镜制作示例 / Earlier 22-shot example

以下流程仅供复现早期版本，使用独立工作目录。环境变量 `YMY_LEGACY_22=1` 让网页构建和照片索引沿用 22 镜表。切回正片时请取消此变量。旧示例中的配乐制作与成片原声分别管理。

The remaining steps reproduce the earlier cut in a separate working copy. Set `YMY_LEGACY_22=1` only for this example and unset it for the current film. This also selects the older gallery index and browser camera track. The score example is independent of the exhibition soundtrack.

在仓库根目录运行。后两行通过 Python 和 Node.js 计算 22 镜共 2,160 个快门中心，逐帧核对 Cycles 与网页取景坐标、焦距和景区。仅有相机参数也可运行。若存在图册索引，会同步其中的四处机位。

Run from the repository root. Python and Node.js compare the position, target, focal length and destination of every shutter centre. The generated camera table goes under .work/m2 and bilingual caption files under m2/film/captions. An existing plate index will also be updated.

~~~sh
export YMY_LEGACY_22=1
python3 -B m2/film/timeline.py
python3 -B m2/film/timeline.py --check
~~~

### 22 镜全工程 / Full 22-shot example

用 Python 3.12 或更新版本、Blender 5.2、Node.js、npm 和含字幕滤镜的 FFmpeg。安装 requirements.txt 中的依赖。给 BLENDER_BIN、CHROME、FFMPEG 设置可执行文件，给 YMY_FONT、YMY_SERIF 设置有权使用的字库路径，另备 web/ink.ttf。YMY_CAPTION_FACE 控制开放字幕字体。仅在能接受 CPU 渲染时间时才设 YMY_ALLOW_CPU=1。旧网页录制器、旧配乐和旧编码脚本保留供早期版本研究。新版主体采用 Cycles，WebGL 用于操作演示。

Use Python 3.12+, Blender 5.2, Node.js, npm and FFmpeg with libass. Install the dependencies in requirements.txt. Set BLENDER_BIN, CHROME and FFMPEG to executables, and YMY_FONT and YMY_SERIF to licensed fonts. Supply web/ink.ttf separately. Use YMY_CAPTION_FACE for open captions. Metal is preferred. Set YMY_ALLOW_CPU=1 for the slower CPU path. The older WebGL film recorder and corresponding score and encoding scripts remain for historical reference.

1. 先完成机位检查，按[声景](../sound/README.md)准备 sound/lake.flac 和 sound/summer.flac。[《照水》制作](audio/src/NOTES.md)说明了实录单音与模拟声场。核对署名和许可后再获取音源。将 90 秒混音转为 FLAC，在全园构建前放入 sound 目录。
2. 按[输入清单](../INPUTS.md)准备外部输入和既有分片。执行至 source/build.py 后使用下面的指令准备 .work/m1.blend。每个镜头单独启动 Blender。试拍和正式帧分目录存放。print 模式输出 3840 × 2160。处理彩画、铜狮、槐叶、午马和喷流的源码位于 [dev](dev/) 与 [film](film/)。
3. 串行合成、复检、另存可编辑主工程、导出全园并更新影像志。使用全新工作目录以免覆盖旧的个人成品。运行实机录制前须备齐网站媒体。七套界面验收后再录制。最终版在 90 秒正片后接 96 秒横屏交互，使用同一条 186 秒母带。

First prepare the environmental recordings and review the recording credits. Both fetching and scoring can download sound inputs. Complete the input guide through source/build.py with the new FLAC in place. Work in a fresh copy. Run the remaining steps serially. Render each shot in a separate process. Verify the local site and all seven interfaces with the full set of media before recording the demonstration. The final 4,464-frame programme uses the continuous 186-second master. Nothing here publishes a site or uploads media.

~~~sh
set -eu
python3 -B m2/audio/src/fetch.py
python3 -B m2/audio/src/score.py --check-sources
python3 -B m2/audio/src/score.py
"$FFMPEG" -n -i m2/audio/film90.wav -c:a flac -sample_fmt s32 -bits_per_raw_sample 24 sound/圆明园.flac
python3 -B m2/film/titles.py

# Complete the full-scene build described in INPUTS.md through source/build.py.
"$BLENDER_BIN" -b --factory-startup .work/rebuild.blend --python-exit-code 1 -P m2/dev/prepare.py
bash m2/film/render.sh proof 5 16
bash m2/film/render.sh film 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22
bash m2/film/render.sh print 5 16 18 19
python3 -B m2/film/conform.py film
python3 -B m2/film/verify.py film
mkdir -p project
"$BLENDER_BIN" -b --factory-startup .work/m1.blend --python-exit-code 1 -P m2/film/merge.py
VIEWS=1 "$BLENDER_BIN" -b --factory-startup project/Wanfang.blend --python-exit-code 1 -P m2/film/merge.py -P web/paths.py -P web/export.py
python3 -B m2/film/merge.py --packs
python3 -B web/daylight.py

# Supply all plates. Install the reviewed 4K frames in gallery/ under their Chinese names.
python3 -B source/gallery.py
sh web/build.sh
sh m2/ui/src/run.sh screens
sh m2/ui/src/run.sh proof
sh m2/ui/src/run.sh record
python3 -B m2/film/conform.py full
python3 -B m2/film/verify.py full
# Optional two-part export with English open captions.
python3 -B m2/film/pair.py
~~~

[网页打包](../deploy/README.md)需要完整本地站点。以独立域名部署时请先核对域名绑定、分享链接与媒体分发许可。不要把源码包误作离线站点。

[Packaging](../deploy/README.md) expects the complete local site. Review domain bindings, sharing links and media rights before deployment to a different host.
