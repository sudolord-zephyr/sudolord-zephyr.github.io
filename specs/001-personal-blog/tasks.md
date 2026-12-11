# Tasks: 个人博客网站（Hugo Stack + GitHub Pages）

**Input**: Design documents from `/specs/001-personal-blog/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/site-routes.md, quickstart.md

**Tests**: 未要求自动化测试；验收采用 Hugo 构建 + 浏览器手工/脚本验证（见 quickstart.md）。

**Organization**: 按用户故事分组；US1 为 MVP。

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 项目骨架、工具链与基础配置

- [x] T001 创建 Hugo 站点目录骨架（`config/_default/`、`content/post/`、`content/page/`、`assets/img/`、`archetypes/`、`scripts/`）
- [x] T002 [P] 下载 Hugo extended v0.172.0 Windows amd64 到 `.tools/hugo/hugo.exe`
- [x] T003 [P] 下载 Dart Sass 1.108.2 到 `.tools/sass/`（若 Hugo 构建提示缺少 Sass）
- [x] T004 初始化 git 仓库并把 `https://github.com/CaiJimmy/hugo-theme-stack` v4.0.4 添加为 `themes/hugo-theme-stack` 子模块
- [x] T005 编写 `config/_default/config.toml`（baseURL、title、`defaultContentLanguage = "zh-cn"`、`hasCJKLanguage = true`、分页）
- [x] T006 [P] 编写 `config/_default/params.toml`（sidebar、article.math、widgets、colorScheme、关闭 comments）
- [x] T007 [P] 编写 `config/_default/menu.toml`、`config/_default/permalinks.toml`、`config/_default/related.toml`
- [x] T008 [P] 编写 `config/_default/markup.toml`（Goldmark、KaTeX passthrough、代码高亮行号）
- [x] T009 [P] 编写 `.gitignore`（忽略 `public/`、`.tools/`、`.tmp/`、`resources/`）与 `README.md` 初稿

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 所有用户故事共享的站点页面与部署基础

**⚠️ CRITICAL**: 此阶段完成前不开始文章迁移

- [x] T010 编写 `content/_index.md` 首页（标题、简介）
- [x] T011 [P] 创建 `content/page/archives/index.md`（layout: archives，菜单）
- [x] T012 [P] 创建 `content/page/search/index.md`（layout: search，outputs: html+json，菜单）
- [x] T013 [P] 创建 `content/page/about/index.md`（关于页）
- [x] T014 [P] 生成站点头像与 favicon：`assets/img/avatar.png`、`assets/img/favicon.png`
- [x] T015 编写 `.github/workflows/deploy.yml`（Hugo 0.172.0 extended 构建 + GitHub Pages 部署）
- [x] T016 本地运行 `hugo server` 冒烟测试，确认空站点可构建且主题加载

**Checkpoint**: 站点骨架可构建，进入用户故事实现。

---

## Phase 3: User Story 1 - 访客阅读 SparkCTF2026 Writeup (Priority: P1) 🎯 MVP

**Goal**: 将原稿完整迁移为线上文章，所有章节、76 张图片、代码块与表格正常显示。

**Independent Test**: 打开 `/p/sparkctf2026-writeup/`，核对章节、图片、代码块、表格完整且无破图。

- [x] T017 [US1] 编写 `scripts/migrate-writeup.py`：解析 `D:/Obsidian/CTF/spark/wp.md`，生成 front matter、转换 `![[...]]` 图片引用、重命名图片为 `image-NNN.<ext>`、修复约 86–89 行围栏错位
- [x] T018 [US1] 运行迁移脚本生成 `content/post/sparkctf2026-writeup/index.md` 与 76 张图片到同目录
- [x] T019 [US1] 生成文章封面 `content/post/sparkctf2026-writeup/cover.png`（标题 + 渐变背景，1200×630）
- [x] T020 [US1] 为文章 front matter 设置 `title`、`description`、`date`、`slug`、`categories = ["CTF"]`、`tags = ["SparkCTF2026", "Writeup"]`、`math: true`、`image: cover.png`
- [x] T021 [US1] 本地构建并逐项验证：章节标题数量、76 张图片全部 200、代码块高亮与复制按钮、表格渲染
- [x] T022 [US1] 修正迁移后发现的所有渲染问题（围栏、图片、转义字符）

**Checkpoint**: MVP 完成——单篇文章博客可独立验收。

---

## Phase 4: User Story 2 - 博主持续发布新文章 (Priority: P2)

**Goal**: 新 Markdown 文章放入目录并 push 后自动上线。

**Independent Test**: 新增一篇测试文章并 push，5 分钟内线上可见。

- [x] T023 [P] [US2] 创建 `archetypes/post.md` 新文章模板（title/date/tags/categories/image）
- [x] T024 [US2] 在 `README.md` 写明写作与发布流程（新建 page bundle、图片放同目录、push 自动部署）
- [x] T025 [US2] 创建一篇短示例文章验证首页卡片、标签、归档自动生成（验证后删除或保留）

**Checkpoint**: 写作流程可复现，US1 不受影响。

---

## Phase 5: User Story 3 - 站点基础浏览体验 (Priority: P3)

**Goal**: 搜索、归档、标签/分类、深色模式、RSS、关于页可用。

**Independent Test**: 依次访问 `/search/`、`/archives/`、`/tags/`、`/about/`、`/index.xml` 并验证功能。

- [x] T026 [US3] 配置首页 widgets（搜索、归档、分类、标签云）并验证渲染
- [x] T027 [US3] 验证搜索页：`/search/index.json` 生成、搜索 `RSA` 返回文章
- [x] T028 [US3] 验证深浅色切换持久化、RSS、`/sitemap.xml`、响应式 375px 布局
- [x] T029 [US3] 补全 `content/page/about/index.md` 博主信息与站点说明

**Checkpoint**: 站点基础体验完整。

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 部署、文档与最终验收

- [x] T030 [P] 按 `quickstart.md` 执行全站验收，记录 404/断链清单并清零
- [x] T031 [P] 完善 `README.md`（本地预览、目录结构、换主题/换域名说明）
- [ ] T032 创建 GitHub 仓库（`<username>.github.io` 或项目仓库），推送 `main` 分支
- [ ] T033 在仓库 Settings → Pages 选择 GitHub Actions，确认首次部署成功
- [ ] T034 线上验收：首页、文章页、搜索、RSS、移动端全部通过

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 无依赖，可立即开始
- **Foundational (Phase 2)**: 依赖 Setup；阻塞所有用户故事
- **User Story 1 (P1)**: 依赖 Phase 2；MVP
- **User Story 2 (P2)**: 依赖 Phase 2；可与 US1 并行（写作模板/文档不依赖文章内容）
- **User Story 3 (P3)**: 依赖 Phase 2；可与 US1 并行（页面配置），但搜索验证需 US1 文章存在
- **Polish**: 依赖所有目标故事完成；T032–T034 需要用户提供 GitHub 账号信息

### User Story Dependencies

- **US1**: 无其他故事依赖
- **US2**: 独立，可并行
- **US3**: 搜索验收依赖 US1 文章；其余独立

### Parallel Opportunities

- T002/T003（工具下载）与 T004（git init）可并行
- T005–T009（配置文件）可并行编写
- T010–T014（页面与资源）可并行
- T017（迁移脚本）与 T023/T024（写作模板与文档）可并行
- T030/T031（验收与文档）可并行

## Parallel Example: User Story 1

```bash
# 迁移脚本编写与封面/头像资源可以并行：
Task: "编写 scripts/migrate-writeup.py"
Task: "生成 assets/img/avatar.png 与 favicon.png"

# 迁移完成后验证可并行：
Task: "统计 index.md 章节数与图片引用数"
Task: "运行 hugo build 并检查日志"
```

## Implementation Strategy

### MVP First (User Story 1 Only)

1. 完成 Phase 1 Setup
2. 完成 Phase 2 Foundational
3. 完成 Phase 3 US1
4. **停点验证**：本地浏览文章，确认 76 张图片与全部章节
5. 部署后即为可用 MVP

### Incremental Delivery

1. Setup + Foundational → 可构建骨架
2. US1 → 首篇文章上线（MVP）
3. US2 → 写作流程文档化
4. US3 → 搜索/归档/主题体验完善
5. Polish → 线上验收

## Notes

- 任务中的文件路径与 plan.md 的 Source Code 树一致。
- 图片重命名映射必须写入迁移脚本输出，便于追溯原稿。
- 部署任务（T032–T034）需要用户提供 GitHub 用户名与仓库名。
