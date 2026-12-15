# 圆明三园网页部署

以下命令均在工程根目录执行，需 Node.js 22.17 或更高版本。转码使用带 libx264 和 libwebp 的 FFmpeg，可通过 FFMPEG 指定。只有缺少 Wrangler 时才需运行安装命令。部署脚本不会读取本机账户凭据。

## 发布前

主场景、图册和影片均应先完成更新。将正片与两份字幕放到 `gallery/圆明园.mp4`、`gallery/圆明园.zh.srt`、`gallery/圆明园.en.srt`。同步 `web/game.js` 后再更新网页索引，防止引用旧分区。

```sh
node deploy/edition.mjs
node deploy/build.mjs
node deploy/test.mjs
```

- 本机直开与本地预览读取 `web/edition.js`。它包括场景分区的字节数、SHA-256 和字幕时码。正片按 C 在中文、英文和关闭之间切换。片名字标已在画面中，中文第二条仅在播放器内跳过。原始 SRT 保持完整。
- 正片必须是 1920×1080、24 fps、2160 帧、90 秒。旧宽银幕正片在转码前会被拦截。H.264 正片小于 94 MiB 时保留视频流，否则用 CRF 16 转码。另三部短片的宽高比沿用各自源片。所有影片保留 AAC 音频。
- 仅 `.work/public/assets` 的清单内文件允许上站。Worker 提供 4K PNG 原图（保留原始位深）、2048×1152 WebP 预览、双语 SRT、定制控件和入口。影片和超过单文件上限的原图、场景分区按 8 MiB 分片，由 Worker 通过原 URL 流式返回。分区应与 Blender 导出的字节完全一致。
- `node deploy/build.mjs --partial` 跳过《入苑》和《圆明园》，只供本地调试。正式发布校验拒绝此状态。
- `node deploy/pages.mjs --test` 生成 GitHub Pages 备用包，在本地子路径复核四部影片、照片与入园。备用包使用 WebP 图册。该命令启动无头 Chromium，务必和 Blender、音频制作、另一个浏览器或视频编码串行运行。

## Worker 预检

```sh
npm install --prefix .work/deploy --no-audit --no-fund wrangler@4.173.1
node .work/deploy/node_modules/wrangler/bin/wrangler.js deploy --dry-run --config deploy/wrangler.jsonc
node .work/deploy/node_modules/wrangler/bin/wrangler.js dev --local --config deploy/wrangler.jsonc --ip 127.0.0.1 --port 18779
```

保持服务运行，在另一终端串行执行检查。检查包括影片整片校验、跨段定位与缓存、字幕开关、照片放大、分区哈希及公开文件范围。

```sh
node deploy/test.mjs http://127.0.0.1:18779
node deploy/browser.cjs http://127.0.0.1:18779
```

确认发布版本后，停止本地进程。以下命令会更新 `yuanmingyuan.ungetsu.net` 的线上内容。

```sh
node .work/deploy/node_modules/wrangler/bin/wrangler.js deploy --config deploy/wrangler.jsonc
```

## 备用站与配乐

GitHub Pages 保留三维漫游、70 张 WebP 照片与三部短片。90 秒正片从主站按需播放，使用与主站一致的版本参数。请先部署主站，再在空的构建目录中生成并测试备用站。旧目录如含带配乐的影片，应先移至仓库外留存。源码分支及网页分支均不收录 Suno 原曲、混音和带该配乐的正片。
