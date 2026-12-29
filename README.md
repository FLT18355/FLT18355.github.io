# FLT18355

[![Works with OpenCode](./assets/badge/opencode-works-with-c-dark-20.svg)](https://opencode.ai)

[![Deploy](https://github.com/FLT18355/FLT18355.github.io/actions/workflows/hugo.yml/badge.svg)](https://github.com/FLT18355/FLT18355.github.io/actions/workflows/hugo.yml)
![Hugo](https://img.shields.io/badge/Hugo-0.173.0-9d5ae0)
![Catppuccin](https://img.shields.io/badge/Catppuccin-Mocha%20%2F%20Latte-cba6f7)

个人主页，用 [Hugo](https://gohugo.io/) 和 [PaperMod](https://github.com/adityatelange/hugo-PaperMod/) 搭建，配色取自 [Catppuccin](https://catppuccin.com/)，部署在 GitHub Pages。

站点地址：<https://flt18355.github.io/>

## 内容

- **首页**：自我介绍、近况、项目卡片、GitHub 概览和最新文章
- **文章**：Rust、终端工具、配色折腾等实现笔记
- **GitHub**：账号统计、贡献热力图、语言分布、公开动态与仓库列表
- **关于 / 归档 / 搜索**：PaperMod 原生功能，样式做了统一

## 技术栈

| 用途 | 选择 |
| --- | --- |
| 生成器 | Hugo（CI 固定 `0.173.0`） |
| 主题 | PaperMod（git submodule） |
| 样式 | 手写 CSS + Catppuccin 变量 |
| 高亮 | Chroma，`catppuccin-mocha` |
| 部署 | GitHub Actions → GitHub Pages |

## 目录结构

```text
content/              页面与文章
  posts/              文章（mainSections）
  about.md            关于
  github.md           GitHub 页面
layouts/              覆盖主题的模板（新版 Hugo 目录结构）
  _partials/          追加页脚与文章尾部内容
  _markup/            表格渲染钩子
  _shortcodes/        btn、github、os、agents
assets/css/extended/  Catppuccin 变量与全站样式
data/                 GitHub、贡献、工具栈等 YAML 数据
hugo.yaml             站点、菜单与主题参数
```

## 本地运行

需要 Hugo `>= 0.158.0`，并初始化主题子模块：

```sh
git submodule update --init --recursive
hugo server -D
```

打开 <http://localhost:1313/> 预览。生产构建与 CI 保持一致：

```sh
hugo --gc --minify
```

## 写文章

新建 `content/posts/<kebab-case>.md`：

```yaml
---
title: "标题"
date: 2026-12-23T20:55:00+08:00
draft: false
tags: ["Catppuccin", "配色", "终端"]
categories: ["配色"]
summary: "一句话摘要，显示在列表与 RSS 里。"
---
```

日期不要写成未来时间，Hugo 默认不构建未来文章。

正文里可以用这几个 shortcode：

```markdown
{{< btn href="https://example.com" label="按钮文字" style="primary" >}}
{{< github >}}  {{< os >}}  {{< agents >}}
```

## 配色

深色默认 **Catppuccin Mocha**，浅色为 **Latte**，强调色用 Mauve 与 Lavender。所有色值集中在 `assets/css/extended/catppuccin.css` 的 `--ctp-*` 变量里，切换主题只换一组变量。

代码块在两种模式下都保持 Mocha 深底。需要调整高亮时重新导出 Chroma 样式：

```sh
hugo gen chromastyles --style=catppuccin-mocha > assets/css/extended/chroma-mocha.css
```

## 部署

推送到 `main` 后由 `.github/workflows/hugo.yml` 自动构建并发布到 GitHub Pages，也可以在 Actions 页面手动触发。

workflow 另有一条每日定时（UTC 19:00）触发：构建前重新抓取 GitHub 数据，有变化就以 `chore(data): sync GitHub stats` 提交回 `main`，站点上的星数、动态与贡献热力图因此会自己保持新鲜。

## 说明

仓库里的 `.agents/`、`.pi/`、`bugs/` 属于本地工具与草稿，不会提交。协作与风格约定见 [AGENTS.md](./AGENTS.md)。
