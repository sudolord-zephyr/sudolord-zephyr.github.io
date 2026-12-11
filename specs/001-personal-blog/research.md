# Research: 个人博客网站（Hugo Stack + GitHub Pages）

**Date**: 2026-12-10 | **Plan**: [plan.md](./plan.md)

## R1. 静态站点生成器

- **Decision**: Hugo extended v0.172.0（Windows amd64 便携版），构建时固定该版本。
- **Rationale**: 单二进制、无 Node/Ruby 运行时依赖，构建速度快；Hugo Stack 主题要求 extended 版本（SCSS/TypeScript 处理）。当前最新稳定版为 v0.172.0（2026-12-08 发布），主题最低要求 0.157.0。
- **Alternatives considered**: Hexo（Node + npm 依赖、构建慢）；Jekyll（Windows 需 Ruby 环境）；Astro（Node 依赖，模板生态更新频繁）。

## R2. 主题安装方式

- **Decision**: 以 git submodule 将 `CaiJimmy/hugo-theme-stack` v4.0.4 固定在 `themes/hugo-theme-stack/`。
- **Rationale**: 不需要 Go 环境（Hugo Modules 方案需要 Go）；版本可复现；GitHub Actions checkout 时加 `submodules: recursive` 即可。
- **Alternatives considered**: Hugo Modules（starter 模板方案，需 Go）；直接复制主题源码（升级麻烦）；手动下载（作者不推荐）。

## R3. 部署方式

- **Decision**: GitHub Actions 官方 Pages 工作流：`actions/configure-pages` → Hugo 构建 → `actions/upload-pages-artifact` → `actions/deploy-pages`。
- **Rationale**: 无需维护 `gh-pages` 分支或本地构建产物；`configure-pages` 自动提供正确的 `base_url`，同时兼容 `<username>.github.io` 用户站和项目子路径站。
- **Alternatives considered**: `gh-pages` 分支手动推送（易漂移）；Netlify/Vercel（用户明确要求 GitHub Pages）。

## R4. 内容与图片组织

- **Decision**: 使用 Hugo Page Bundle：`content/post/sparkctf2026-writeup/index.md` + 同目录图片；所有图片重命名为 ASCII 文件名（`image-001.png` 等）并批量替换引用。
- **Rationale**: Page Bundle 使图片相对引用稳定；ASCII 文件名避免空格/中文在 URL 中的编码问题。实测原稿共 **76 处** `![[...]]` 图片引用（76 个唯一文件，全部存在于 `D:/Obsidian`，无同名冲突）。
- **Alternatives considered**: 保留原名（URL 编码复杂、跨平台风险）；使用图床（违背"随仓库托管"）。

## R5. 搜索

- **Decision**: 使用 Stack 内置搜索页：`content/page/search/index.md`（`layout: search`、`outputs: [html, json]`），首页 widget 增加 `{ type = "search" }`。
- **Rationale**: 主题自带 Fuse.js 搜索，无需额外服务。

## R6. 数学公式

- **Decision**: Goldmark `passthrough` 扩展启用 `$$...$$` 与 `\(...\)` 分隔符；文章 front matter 设 `math: true`；主题使用 KaTeX 渲染。
- **Rationale**: Stack 官方支持方式，按文章开启，避免全站加载。

## R7. 中文与本地化

- **Decision**: `defaultContentLanguage = "zh-cn"`、`hasCJKLanguage = true`，界面文案使用主题自带 `zh-cn` i18n。
- **Rationale**: 中文摘要/字数统计正确，日期与导航显示中文。

## R8. 代码高亮

- **Decision**: Goldmark `highlight` 开启行号、语法猜测与表格行号；Stack 自带复制按钮与代码块样式。
- **Rationale**: CTF writeup 代码量大，复制与语言识别是核心体验。

## R9. 原稿结构修复

- **Decision**: 迁移时修复 `wp.md` 中 1 处明显未闭合/fence 位置错误的代码块（约第 86–89 行，数据流示意图），并在本地构建后人工检查章节层级与代码块边界。
- **Rationale**: 原稿由 Obsidian 手写，代码围栏存在 1 处错位；不修复会导致大段正文被吞进代码块。
- **Alternatives considered**: 原样发布（渲染错误不可接受）。

## R10. 评论、统计与 Cookie

- **Decision**: 首版关闭评论、统计与 Cookie 同意组件。
- **Rationale**: 无后端依赖，降低复杂度和隐私面；后续可按需启用 Giscus/Waline。
