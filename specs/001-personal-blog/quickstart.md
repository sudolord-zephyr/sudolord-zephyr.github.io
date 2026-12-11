# Quickstart: 本地构建与验证

**Date**: 2026-12-10 | **Plan**: [plan.md](./plan.md)

## Prerequisites

- Windows 10/11（本机）或任意 CI Linux 环境
- Git 2.40+
- Hugo extended 0.172.0（仓库内 `.tools/hugo/hugo.exe`，或全局安装）
- （如构建提示缺失）Dart Sass 1.108.x

## Setup

```bash
# 1. 克隆仓库（含主题子模块）
git clone --recurse-submodules <repo-url> personal-blog
cd personal-blog

# 2. 本地预览
.tools/hugo/hugo.exe server --bind 127.0.0.1 --port 1313 --buildDrafts
```

浏览器打开 http://127.0.0.1:1313/。

## Build

```bash
.tools/hugo/hugo.exe --gc --minify --destination public
```

## Validation scenarios

1. **首页**: 打开 `/`，应看到站点简介、SparkCTF2026 文章卡片、搜索/归档/分类/标签 widgets。
2. **文章完整性**: 打开 `/p/sparkctf2026-writeup/`，核对：
   - 章节：Crypto、Re、Misc、Web、Pwn 全部存在；
   - 76 张图片全部加载（浏览器 Network 面板无 404）；
   - 代码块有高亮和复制按钮；
   - 目录可跳转。
3. **响应式**: DevTools 切到 375px 宽，无横向滚动。
4. **搜索**: 打开 `/search/`，输入 `RSA`，应返回该文章。
5. **深色模式**: 点击切换后刷新，主题保持。
6. **RSS/站点地图**: `/index.xml`、`/sitemap.xml` 返回有效 XML。

## Expected outcome

- `public/index.html` 生成；
- 全部内部链接与图片无 404；
- 构建日志无 ERROR。
