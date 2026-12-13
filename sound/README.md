# 三园声景

## 《听泉》与实时行游

《听泉》全长 32 秒。八个镜头共用下列两条环境录音，另有原创拨弦、木轮相啮和喷水声。木轮声依 48 齿、每秒 0.24 弧度的轮速设置接触间隔，加三路逐次减弱的反射。喷雾声以带通噪声模拟。以 [score.py](../source/score.py) 的 --springs --audio 参数重建双声道混音。

打开网页右上角的声音开关，按步速、岸距、方位及水法状态播放环境声和[现场合成音效](../web/acoustics.js)。均为场景配音。

## 《入苑》

《入苑》的底声复用下表的两段现代录音。临水增加水声，室内收低蝉鸣。原创拨弦动机用衰减分音、细小移调和短延迟合成。两声道，48 kHz，时长 62.5 秒。通过 [score.py](../source/score.py) 的 --audio 选项生成 .work/itinerary/mix.wav，主工程重建时将其打包在“入苑  三园游线”。

## 《水殿》声音

片中两层声音来自现代实地录音，按镜头远近重新编排。水声沿廊偏右，进入南明间后减弱，靠近荷塘时恢复。蝉声入暮转轻。录音用于表现夏日气氛，不能用来认定历史园内的声压、蝉种与栖息位置。

| 文件 | 来源、时间及授权 | 剪辑 |
|---|---|---|
| lake.flac | Dsw4，[Waves.ogg](https://commons.wikimedia.org/wiki/File:Waves.ogg)，2008 年秋，纽约州韦伯斯特的安大略湖岸。作者发布为公有领域 | 约 29–48 秒，保留双声道，滤除近地低频和过尖的水声 |
| summer.flac | Ngguls，[蝉鸣.ogg](https://commons.wikimedia.org/wiki/File:蝉鸣.ogg)，2018 年 7 月 7 日，青峰山。[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 解码后的 3.6–22.6 秒，按样本重建时间戳，混音时衰减高频 |

两段节选保留为 48 kHz、16 位双声道 FLAC。运行 [ambience.py](../source/ambience.py) 可按时间曲线重混 19 秒立体声，输出到项目下的 `.work/mix.wav`。需要 Python 3、NumPy 以及 FFmpeg 或 imageio-ffmpeg。[encode.py](../source/encode.py) 会自动混音，校验画面帧数和音轨长度后更新短片。主工程已将混音内嵌在“水殿  全片”第 2 通道，与两条三维场景共用 1–456 帧。从源码重建时先运行混音程序，构建脚本即会打包新声音，日常打开无需外部音频文件。

原始文件 SHA-256，按上表顺序记录。

```
8015cbcf2e8016ccdcaab103342cc53c105f2592e29c0fa754285c9b54bfaaba
1dad0233d8ef729a489386857c938fabd7645f5ffc0e33e58cca7d940b1ff73f
```
