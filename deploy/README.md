# 圆明园网页部署

从项目根目录执行。使用 Node.js 22.17 或更高版本、带 libx264 和 libwebp 的 FFmpeg。项目已有的 .work/runtime 内置 FFmpeg 可直接使用，也可用环境变量 FFMPEG 指定可执行文件。只在 .work/deploy 缺少 Wrangler 时安装。

```sh
npm install --prefix .work/deploy --no-audit --no-fund wrangler@4.173.1
node deploy/build.mjs
node deploy/test.mjs
node .work/deploy/node_modules/wrangler/bin/wrangler.js deploy --dry-run --config deploy/wrangler.jsonc
```

## 本机检查

先启动本地服务。在另一个终端执行两条检查命令。浏览器检查沿用网页工程的 Playwright 和本机 Chrome，可用 CHROME 指定浏览器。

```sh
node .work/deploy/node_modules/wrangler/bin/wrangler.js dev --local --config deploy/wrangler.jsonc --ip 127.0.0.1 --port 18779
```

```sh
node deploy/test.mjs http://127.0.0.1:18779
node deploy/browser.cjs http://127.0.0.1:18779
```

检查期间保持输入文件和打包目录不变，避免热更新中断视频传输。首项检查逐一比对 PNG 原始像素块和色彩块，验证四部影片整片校验值、跨段拖动、无效区间及缓存协商。浏览器检查验证四部影片的实际定位和照片放大。

## 正式发布

以下命令会更新 Cloudflare 上的 yuanmingyuan 与自定义域名 yuanmingyuan.ungetsu.net。Wrangler 使用本机账户，工程内不保存凭证。

```sh
node .work/deploy/node_modules/wrangler/bin/wrangler.js deploy --config deploy/wrangler.jsonc
```

## 更新与边界

- 重新运行构建会复用 .work/online-cache 中未改变的转码结果和图片索引。影片按顺序使用两条编码线程。单独更新可先运行 `node deploy/media.mjs 圆明园`，再执行完整构建和检查。
- .work/public/assets 是唯一静态目录，采用文件清单构建。封面分享图是 /share.jpg。只上传页面运行所需的脚本、分区数据、网页资源和公开游览说明。原工程、构建工具、备份及影片目录清单不对外提供。
- 70 张原图保留 4K PNG 和颜色数据，移除文字、EXIF 等额外信息。普通预览使用 2048 像素宽 WebP，放大及下载使用原图。修改主网页时先重新生成 web/game.js。
- 影片以 1920 像素宽、24 帧每秒、CRF 18 和 8 Mbit/s 峰值目标编码，保留 AAC 音轨。按 8 MiB 拆分为内容寻址文件。Worker 从 .work/public/videos.json 获取清单，为原有 MP4 地址拼接字节区间。网站显示网页版影片规格。
- `node deploy/build.mjs --partial` 仅供本地试装，跳过《入苑》和《圆明园》。正式发布前的检查拒绝这类构建。

相关规则见 [Cloudflare 静态资源绑定](https://developers.cloudflare.com/workers/static-assets/binding/)、[文件和运行限制](https://developers.cloudflare.com/workers/platform/limits/)、[定长流](https://developers.cloudflare.com/workers/runtime-apis/streams/transformstream/)及[自定义域名](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/)。
