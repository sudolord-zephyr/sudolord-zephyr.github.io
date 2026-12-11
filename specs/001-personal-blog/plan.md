# Implementation Plan: 个人博客网站（Hugo Stack + GitHub Pages）

**Branch**: `001-personal-blog` | **Date**: 2026-12-10 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-personal-blog/spec.md`

## Summary

用 Hugo extended + Stack v4 主题搭建个人博客，部署到 GitHub Pages；将 `D:/Obsidian/CTF/spark/wp.md`（76 处图片、131+ 个代码围栏）迁移为 Hugo Page Bundle 文章，保留全部章节、代码、表格和图片；通过 GitHub Actions 在每次 push 后自动构建发布。

## Technical Context

**Language/Version**: Hugo extended v0.172.0（Go 模板 / SCSS / TypeScript 由 Hugo 内置处理）

**Primary Dependencies**: Hugo Theme Stack v4.0.4（git submodule）；GitHub Actions `actions/checkout@v4`、`actions/configure-pages@v5`、`peaceiris/actions-hugo@v3`、`actions/upload-pages-artifact@v3`、`actions/deploy-pages@v4`

**Storage**: 文件系统（Markdown 内容 + 图片页面包 + Git 仓库）

**Testing**: Hugo 本地构建（`hugo --gc --minify`）+ 浏览器验收（首页、文章、搜索、移动端）

**Target Platform**: GitHub Pages（静态托管，HTTPS）

**Project Type**: 静态网站 / 个人博客

**Performance Goals**: 首页 3 秒内加载（普通宽带）；构建 < 60 秒（76 张图片的博客规模）

**Constraints**: 站点公开；初期使用 `*.github.io` 默认域名；不引入 Node/Ruby/Go 本地运行时；中文内容 UTF-8

**Scale/Scope**: 1 个站点、1 篇长文（约 84 KB Markdown、76 张图片）、后续持续增加文章

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

项目未提供 constitution 文件（`.specify/memory/constitution.md` 不存在），无附加门槛。通用检查：

- [x] 技术方案与 spec 的 FR/SC 可追踪
- [x] 无安全/隐私风险（纯静态公开内容）
- [x] 无过度设计（单站、单主题、无后端）

## Project Structure

### Documentation (this feature)

```text
specs/001-personal-blog/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── site-routes.md   # 公开路由契约
└── tasks.md             # Phase 2 output (/speckit tasks command)
```

### Source Code (repository root)

```text
config/_default/
├── config.toml          # baseURL、title、语言、分页
├── params.toml          # Stack 主题参数（sidebar/article/widgets/colorScheme）
├── menu.toml            # 导航与社交链接
├── markup.toml          # Goldmark、KaTeX passthrough、代码高亮
├── permalinks.toml      # /p/:slug/
└── related.toml

content/
├── _index.md            # 首页
├── page/
│   ├── about/index.md
│   ├── archives/index.md
│   └── search/index.md
└── post/
    └── sparkctf2026-writeup/
        ├── index.md     # 迁移后的 writeup
        ├── image-001.png ... image-076.png
        └── cover.png

assets/img/
├── avatar.png           # 站点头像
└── favicon.png

i18n/
└── zh-cn.toml           # 中文界面文案（复制主题 zh.toml）

archetypes/
└── post.md              # 新文章模板

scripts/
└── migrate-writeup.py   # 一次性迁移脚本（Obsidian → Hugo Page Bundle）

themes/
└── hugo-theme-stack/    # git submodule, v4.0.4

.github/workflows/
└── deploy.yml           # GitHub Pages 自动部署

.tools/                  # 本地工具（gitignored）
├── hugo/hugo.exe
└── sass/dart-sass/

.gitignore
.gitmodules
README.md
```

**Structure Decision**: 采用 Hugo 单项目结构（不是前后端分离）。内容、配置、主题、部署工作流同仓库管理；主题通过 git submodule 固定版本，构建产物 `public/` 不提交。

## Phase 0: Research Summary

详见 [research.md](./research.md)。关键决策：

1. Hugo extended 0.172.0（满足 Stack 最低 0.157.0 与 SCSS/TS 要求）。
2. Stack v4.0.4 以 git submodule 安装（避免 Go 依赖）。
3. GitHub Actions 官方 Pages 工作流构建部署。
4. 文章用 Page Bundle；76 张图片重命名为 ASCII 文件名。
5. 搜索用主题内置 search 页；数学公式按文章启用 KaTeX；中文 `zh-cn`。

## Phase 1: Design Summary

- 数据模型见 [data-model.md](./data-model.md)：Article、Tag/Category、Image Asset、Site Profile。
- 路由契约见 [contracts/site-routes.md](./contracts/site-routes.md)。
- 验证步骤见 [quickstart.md](./quickstart.md)。
- 原稿修复：`wp.md` 约 86–89 行的数据流示意图围栏错位，迁移时修正为独立代码块。
- 图片统计修正：实测 76 处引用（非 71），全部存在且无重名。

## Complexity Tracking

无宪法违规项，无需复杂度豁免。
