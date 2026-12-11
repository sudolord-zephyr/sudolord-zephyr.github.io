# Site Contract: 公开路由与内容

**Date**: 2026-12-10 | **Plan**: [plan.md](../plan.md)

本站对外接口为公开 HTTP 站点（GitHub Pages）。以下路由必须可访问且返回 200。

## Routes

| 路由 | 内容 | 追踪 |
|---|---|---|
| `/` | 首页：站点简介、文章卡片列表、首页 widgets（搜索/归档/分类/标签） | FR-003 |
| `/p/sparkctf2026-writeup/` | SparkCTF2026 完整 writeup | FR-004 |
| `/archives/` | 按年份分组的文章归档 | FR-003 |
| `/search/` | 站内搜索页（含搜索 UI） | FR-010 |
| `/search/index.json` | 搜索索引 JSON | FR-010 |
| `/about/` | 关于页 | FR-011 |
| `/categories/` | 分类列表 | FR-003 |
| `/tags/` | 标签列表 | FR-003 |
| `/index.xml` | RSS 订阅 | FR-011 |
| `/sitemap.xml` | SEO 站点地图 | FR-015 |

## Article Page Contract

文章页必须包含：

1. `<h1>` 文章标题与发布日期、阅读时长。
2. 目录（TOC）侧栏，桌面端可见。
3. 所有 `##`/`###`/`####` 章节按原稿顺序渲染。
4. 代码块带语法高亮与复制按钮。
5. 所有图片可见且使用延迟加载。
6. 深浅色切换按钮。

## HTTP 约束

- 全站 HTTPS。
- 中文内容 UTF-8 编码，无乱码。
- 静态资源（CSS/JS/图片）返回 200，无 404。
