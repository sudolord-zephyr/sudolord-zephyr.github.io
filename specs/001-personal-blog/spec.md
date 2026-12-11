# Feature Specification: 个人博客网站（Hugo Stack + GitHub Pages）

**Feature Branch**: `001-personal-blog`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "用 Hugo Stack 主题搭建 GitHub Pages 个人博客，并发布 SparkCTF2026 writeup（含大量代码块与图片）"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - 访客阅读 SparkCTF2026 Writeup (Priority: P1)

访客通过公开网址打开博客，在首页看到文章列表，进入 SparkCTF2026 的 writeup 页面，顺畅阅读完整的题目解析，包括所有章节、图片、代码块与表格。

**Why this priority**: 核心价值是把已有的 SparkCTF2026 writeup 发布成可公开访问、排版良好的网页；没有这篇文章，博客就没有内容。

**Independent Test**: 部署后打开线上文章 URL，逐项核对原 `wp.md` 中的章节标题、76 张图片、代码块与表格是否完整且排版正常。

**Acceptance Scenarios**:

1. **Given** 博客已部署到 GitHub Pages，**When** 访客打开首页，**Then** 能看到 SparkCTF2026 writeup 的入口卡片（标题、日期、摘要）。
2. **Given** 访客进入该 writeup 文章页，**When** 滚动阅读，**Then** 所有章节标题、代码块（含语法高亮）和图片均正常显示，无破图、无乱码。
3. **Given** 访客使用手机浏览，**When** 打开同一篇文章，**Then** 内容自适应屏幕宽度，可正常阅读。

---

### User Story 2 - 博主持续发布新文章 (Priority: P2)

博主把新的 Markdown 笔记（例如其他 CTF writeup）放进内容目录，补充标题、日期、标签等元信息，提交后网站自动更新，无需手动构建或上传页面。

**Why this priority**: 博客不是一次性交付物，需要低成本地持续更新；这是"个人博客"长期可用的前提。

**Independent Test**: 新增一篇测试 Markdown 文章并提交，等待自动部署完成，确认文章出现在首页、归档和标签页中。

**Acceptance Scenarios**:

1. **Given** 博主在内容目录新增一篇带标题、日期和标签的 Markdown 文章，**When** 推送到主分支，**Then** 网站自动重新构建并在数分钟内上线新文章。
2. **Given** 新文章包含代码块和图片，**When** 访客打开文章，**Then** 代码高亮、复制按钮和图片均正常工作。

---

### User Story 3 - 站点基础浏览体验 (Priority: P3)

访客可以通过导航浏览站点结构：按标签/分类筛选文章、查看归档、搜索关键字、切换深色模式、订阅 RSS，并了解博主基本信息。

**Why this priority**: 这些能力让博客从"单篇文章页"升级为可长期使用的个人站点，但不影响首篇文章的发布。

**Independent Test**: 依次打开首页导航中的标签、分类、归档、搜索、关于页面，验证均可用；切换深浅色模式并刷新，主题偏好保持。

**Acceptance Scenarios**:

1. **Given** 博客有多篇文章，**When** 访客点击某个标签，**Then** 只显示包含该标签的文章列表。
2. **Given** 访客在搜索框输入关键词，**When** 提交搜索，**Then** 返回匹配的文章结果。
3. **Given** 访客点击深色模式切换，**When** 刷新页面，**Then** 主题保持上次选择。

### Edge Cases

- 原稿中的 Obsidian 图片引用（`![[Pasted image ....png]]`）含空格和中文文件名，需转换为浏览器可访问的路径；若个别图片文件缺失，文章仍应正常渲染并在验收中列出。
- 代码块中包含 `#`、反引号、HTML 标签或类似 Markdown 的文本，不能被误渲染。
- 原稿中混用全角/半角标点、表格和数学公式，需保持显示正确。
- 同一图片文件名在不同目录重复出现时，不能相互覆盖。
- 访客在慢速网络下打开含大量图片的文章，图片应懒加载，页面布局不能错乱。

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: 站点 MUST 通过 GitHub Pages 以公开网址访问，无需访客安装任何软件。
- **FR-002**: 站点 MUST 使用 Hugo Stack 主题的卡片式布局与视觉风格。
- **FR-003**: 首页 MUST 展示博主头像/简介、文章卡片列表，以及标签、分类、归档、搜索等导航入口。
- **FR-004**: 站点 MUST 将 `SparkCTF2026` writeup 发布为一篇完整文章，保留原稿的全部章节结构、代码块、表格和 76 处图片。
- **FR-005**: 文章 MUST 支持 Markdown 写作，并通过标题、日期、标签、分类等元信息组织。
- **FR-006**: 图片 MUST 随站点仓库一起托管，文章页中以标准相对路径引用，任何设备访问均可加载。
- **FR-007**: 代码块 MUST 提供语法高亮和一键复制能力。
- **FR-008**: 长文章 MUST 提供目录（TOC），可跳转到各章节。
- **FR-009**: 站点 MUST 支持深色/浅色模式切换，并记住访客偏好。
- **FR-010**: 站点 MUST 提供站内搜索。
- **FR-011**: 站点 MUST 提供 RSS 订阅与关于页面。
- **FR-012**: 页面 MUST 在桌面与移动端自适应显示。
- **FR-013**: 内容更新 MUST 通过推送到代码仓库自动触发构建与发布，无需人工上传构建产物。
- **FR-014**: 站点 MUST 正确显示中文内容与 UTF-8 特殊字符。
- **FR-015**: 站点 MUST 生成基本的 SEO 信息（页面标题、描述、站点地图）。

### Key Entities *(include if feature involves data)*

- **文章（Article）**: 一篇可阅读的内容单元，包含标题、发布日期、正文、标签、分类、封面图与配图集合。
- **标签/分类（Taxonomy）**: 用于组织与筛选文章的维度，一篇文章可关联多个标签和一个分类。
- **图片资源（Image Asset）**: 文章引用的静态图片文件，与文章一一关联，需保证唯一路径。
- **站点配置（Site Profile）**: 博客名称、博主昵称、头像、简介、社交链接、语言等全局信息。

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 访客可在 3 秒内打开博客首页（正常宽带网络）。
- **SC-002**: SparkCTF2026 writeup 的章节完整率为 100%，76 处图片引用的可访问率为 100%（无破图）。
- **SC-003**: 博主推送新文章后，5 分钟内可在线上看到更新。
- **SC-004**: 桌面（≥1280px）与手机（375px）两种视口下均无横向滚动或内容溢出。
- **SC-005**: 站点内部链接与图片资源的 404 数量为 0。

## Assumptions

- 博主已有 GitHub 账号，并同意站点内容公开（仓库与 Pages 均公开）。
- 站点初期使用 GitHub Pages 默认域名，不购买自定义域名。
- 博客内容以中文为主，界面文案默认中文。
- 使用 Hugo Stack 主题作为最终视觉方案（已在候选中确认）。
- 原稿中的 76 张图片全部可从本地 Obsidian 库找到（已核验 76/76）；缺失图片按验收结果单独说明。
- 原稿中的数学公式以 KaTeX 兼容语法展示。
- 不迁移 `wp匠心版.pdf` 等非 Markdown 附件，除非后续明确要求。
