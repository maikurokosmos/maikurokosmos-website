# maikurokosmos.com

站主的个人网站（www.maikurokosmos.com），三个板块：技术、语言学、音乐。结构与用法见 `README.md`。
旧的 Astro 站在 `old-astro-site` 分支，那里的 `CLAUDE.md` 与 `design_guideline.md` 只适用于旧站。

## 必须遵守
- 文字在 `content/`（MDX），首页在 `src/home.html`，样式和脚本在 `src/`。`site/` 由构建生成，不提交、不手改。改完运行 `npm run build` 检查。
- 列表、文件夹、最新内容和首页都从 MDX 头部信息自动生成，不要手写列表。
- 演出来自站主的 Google Sheet，只在构建时读取，浏览器不直接访问 Google（国内打不开）。
- Vercel 构建并发布 `site/`。地址不带 `.html`，不带结尾斜杠；旧的 `/zh/...` 由 `vercel.json` 转到 `?lang=zh`。改动时不要让已有地址失效。
- 中英文成对：`<page>.en.mdx` 与 `<page>.zh.mdx`，日期保持一致。

## 站主的内容习惯
- 不用感叹号（中英文都不要）。
- 英文标题小写；板块写作 te(k)h / linguisti(k)s / musi(k)，地址用正确拼写。
- 不放虚构内容，不自动编写简介。

## 站主的设计习惯
- 不要擅自缩放或移动各板块的像素画。
- 窗口标题栏保留流动渐变，按钮是圆圈里的符号；滚动条只在内容放不下时出现。
- 首页上，板块、文件夹和文章都以窗口打开。文件夹里的日期要对齐。
- 桌面、笔记本和手机都要检查。
