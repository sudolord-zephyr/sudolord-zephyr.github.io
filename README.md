# SparkCTF Blog

个人 CTF 与安全学习博客，基于 [Hugo](https://gohugo.io/) + [Hugo Theme Stack](https://github.com/CaiJimmy/hugo-theme-stack) 构建，托管在 GitHub Pages。

- 线上地址：https://sudolord-zephyr.github.io/
- GitHub 仓库：https://github.com/sudolord-zephyr/sudolord-zephyr.github.io

当前首篇文章：[SparkCTF 2026 Writeup](content/post/sparkctf2026-writeup/index.md)

## 本地预览

本仓库自带便携工具目录 `.tools/`（不提交到 Git）：

```bash
# Windows Git Bash
export PATH="$PWD/.tools/sass/dart-sass:$PWD/.tools/hugo:$PATH"
hugo server --bind 127.0.0.1 --port 1313
```

打开 http://127.0.0.1:1313/。

> 需要 Hugo extended（主题使用 SCSS/TypeScript）与 Dart Sass。版本见 `config/_default/config.toml` 及 `.github/workflows/deploy.yml`。

## 写新文章

```bash
hugo new content post/my-new-post/index.md
```

- 文章使用 **Page Bundle**：`content/post/my-new-post/` 目录下放 `index.md` 与图片。
- 图片直接放在同目录，Markdown 中用相对路径引用，例如 `![截图](screenshot.png)`。
- front matter 至少填写：`title`、`date`、`slug`、`categories`、`tags`；需要数学公式时加 `math: true`。

## 部署

推送到 `main` 分支后，GitHub Actions（`.github/workflows/deploy.yml`）会自动：

1. 检出仓库与主题子模块；
2. 用 Hugo extended 构建；
3. 上传并部署到 GitHub Pages。

首次部署前，在 GitHub 仓库的 **Settings → Pages → Build and deployment** 中把 **Source** 设为 **GitHub Actions**。

## 目录结构

```text
config/_default/     # 站点配置（标题、菜单、主题参数、Markdown 渲染）
content/
  _index.md          # 首页
  page/              # 归档、搜索、关于等独立页面
  post/              # 文章（Page Bundle）
archetypes/post.md   # 新文章模板
assets/img/          # 头像、favicon
i18n/zh-cn.toml      # 中文界面文案
themes/hugo-theme-stack/  # 主题（git submodule，v4.0.4）
scripts/migrate-writeup.py # SparkCTF writeup 迁移脚本（一次性）
.github/workflows/deploy.yml
```

## 常用命令

```bash
# 构建到 public/
hugo --gc --minify

# 检查死链可安装 htmltest 后运行：
# htmltest public
```

## 自定义

- 站点名称 / 描述：`config/_default/config.toml`
- 头像 / 副标题 / 站点 widgets：`config/_default/params.toml`
- 导航与社交链接：`config/_default/menu.toml`
- 关于页：`content/page/about/index.md`

## License

内容版权归博客作者所有；主题遵循 GPL-3.0。
