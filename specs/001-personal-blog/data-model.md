# Data Model: 个人博客网站（Hugo Stack + GitHub Pages）

**Date**: 2026-12-10 | **Plan**: [plan.md](./plan.md)

本站为静态站点，没有数据库。以下"实体"对应内容文件与配置项。

## Article（文章）

| 字段 | 类型 | 必填 | 说明 | 追踪 |
|---|---|---|---|---|
| title | string | 是 | 文章标题 | FR-004, FR-005 |
| description | string | 否 | 摘要，用于首页卡片与 SEO | FR-003, FR-015 |
| date | datetime | 是 | 发布日期，决定排序 | FR-005 |
| slug | string | 是 | URL 片段，`/p/:slug/` | FR-005 |
| categories | string[] | 否 | 分类（本稿：CTF） | FR-005 |
| tags | string[] | 否 | 标签（本稿：SparkCTF2026 等） | FR-005 |
| image | string | 否 | 封面图相对路径 | FR-003 |
| math | boolean | 否 | 是否启用 KaTeX | FR-008 |
| draft | boolean | 否 | 草稿是否发布 | FR-013 |
| body | markdown | 是 | 正文，含代码块、表格、图片 | FR-004, FR-007 |

**关系**: 一篇 Article 拥有多个 Image Asset；Article 与 Tag 多对多，与 Category 多对一。

## Tag / Category（分类法）

| 字段 | 类型 | 说明 | 追踪 |
|---|---|---|---|
| name | string | 标签或分类名 | FR-003, FR-005 |
| slug | string | URL 片段 | FR-003 |
| count | number | 关联文章数（自动生成） | FR-003 |

## Image Asset（图片资源）

| 字段 | 类型 | 说明 | 追踪 |
|---|---|---|---|
| filename | string | 页面包内的 ASCII 文件名，如 `image-001.png` | FR-006 |
| alt | string | 替代文本，默认使用原文件名或上下文 | FR-006 |
| order | number | 在文中出现的顺序 | FR-004 |
| source | path | 迁移来源路径（`D:/Obsidian/...`） | FR-004, FR-006 |

**校验规则**:
- 文件名必须唯一且只含 `[a-z0-9.-]`；冲突时追加序号。
- 每个原稿 `![[...]]` 引用必须映射到恰好一个文件（实测 76/76）。

## Site Profile（站点配置）

| 字段 | 类型 | 说明 | 追踪 |
|---|---|---|---|
| title | string | 站点名称 | FR-003 |
| baseURL | string | Pages 站点地址（由部署流程注入） | FR-001 |
| language | string | `zh-cn` | FR-014 |
| author | string | 博主昵称 | FR-003 |
| avatar | string | 头像路径 | FR-003 |
| subtitle | string | 简介 | FR-003 |
| menu | array | 导航项（首页/归档/搜索/关于） | FR-003, FR-010, FR-011 |

## Taxonomy Pages

- `/tags/` 与 `/tags/<tag>/`、`/categories/` 与 `/categories/<category>/`
- `/archives/` 按年份归档
- `/search/` 输出 `index.json` 供前端搜索
