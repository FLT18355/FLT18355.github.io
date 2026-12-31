# AGENTS.md

给在本仓库工作的 agent 的说明。项目是 FLT18355 的个人主页，Hugo 静态站，部署到 GitHub Pages。

## 项目概览

- 生成器：Hugo（CI 固定 `0.173.0`，`layouts/baseof.html` 低于 `0.158.0` 会直接 `errorf`）
- 主题：PaperMod，作为 git submodule 放在 `themes/PaperMod`；首次本地运行需 `git submodule update --init --recursive`
- 语言：`zh-cn`，`hasCJKLanguage: true`
- 部署：`.github/workflows/hugo.yml`，push 到 `main` 自动构建并发布
- 站点地址：https://flt18355.github.io/

模板目录使用 Hugo 新版结构（`layouts/_partials`、`layouts/_markup`、`layouts/_shortcodes`），不是旧的 `layouts/partials`。新增模板请放对应目录，否则不会被加载。

## 常用命令

```sh
hugo server -D                 # 本地预览，含草稿
hugo --gc --minify             # 生产构建，与 CI 一致
hugo --destination /tmp/check  # 只验证能否构建，不污染 public/
```

构建产物 `public/`、`resources/_gen/`、`hugo_stats.json`、`.hugo_build.lock` 已在 `.gitignore`，不要提交。

## 目录结构

```text
content/posts/                  文章（唯一的内容来源，mainSections: posts）
content/about.md                关于页（依赖 frontmatter facts 与 toolchain shortcode）
content/github.md               GitHub 页面（正文只放 {{< github >}}）
content/archives.md             归档页
content/colors.md               配色页（layout: colors，读 data/catppuccin.yaml）
content/tools.md                工具页（layout: tools，读 data/tools.yaml）
content/now.md                  现在页（layout: now，读 data/now.yaml）
layouts/index.html              首页，自行组装 hero / 假终端 / 近况 / 项目 / 最新文章
layouts/baseof.html             覆盖主题骨架，按页面类型挂 body class
layouts/github.html 等          自定义页面模板：github、about、archives、colors、now、tools 等
layouts/single.html list.html taxonomy.html 404.html
layouts/_partials/              extend_footer、extend_head、extend_post_content、avatar、header、palette-preview
layouts/_markup/                render-table（圆角滚动容器）、render-image、render-link、render-blockquote、render-codeblock-mermaid
layouts/_shortcodes/            btn、github、toolchain
assets/css/extended/catppuccin.css   配色变量与全站样式（主要改动点）
assets/css/extended/chroma-mocha.css 代码高亮，由 Hugo 生成
assets/images/  assets/badge/   头像、系统/Shell/Agent 图标、页脚徽章 SVG
data/                           github、contributions、stack、now、tools、badges、catppuccin 等 YAML 数据
data/manual/github.toml         GitHub 页的手工字段（中文简介、置顶、语言颜色）
hugo.yaml                       站点、菜单、PaperMod 参数
scripts/sync-github.py          抓取 GitHub 数据生成 data/github.yaml、data/contributions.yaml
```

特殊页面的 body class 在 `baseof.html` 里按 `ContentBaseName`（`about`、`now`、`tools`、`colors`）判断，改页面文件名会丢样式；自定义页面需要 frontmatter 里设 `layout:` 并加 `hideMeta: true` 等字段（照现有文件抄）。

## 写文章

`content/posts/<kebab-case>.md`，frontmatter 参考现有文章：

```yaml
---
title: "标题"
date: 2026-12-23T20:55:00+08:00
draft: false
tags: ["Catppuccin", "配色", "终端"]
categories: ["配色"]
summary: "一两句话，会显示在文章列表和 RSS 里。"
---
```

注意：

- **日期不要写成未来时间**，Hugo 默认不构建未来文章，会静默地少一篇。
- 正文用二级、三级标题组织，`ShowToc: true` 会自动生成目录。
- 标签沿用已有词表（`Hugo`、`Catppuccin`、`Rust`、`配色`、`终端`、`工具`、`AI`、`Agent` 等），新增前先看 `content/posts/` 里怎么用。

## 可用 shortcode

```markdown
{{< btn href="https://example.com" label="按钮文字" style="primary" >}}
{{< github >}}   {{< toolchain >}}
```

- `btn`：`style` 支持 `primary` / `ghost`，外链自动加 `target="_blank"`。
- `github`：无参数，内容来自 `data/github.yaml` 与 `data/contributions.yaml`。
- `toolchain`：无参数，关于页的三列工具链，图标来自 `assets/images/`。

## 设计与配色约定

全站使用 **Catppuccin**：

- 深色默认 **Mocha**，浅色 **Latte**，色值都定义在 `assets/css/extended/catppuccin.css` 的 `--ctp-*` 变量里。
- 主强调色是 **Mauve**，悬停到 **Lavender**；Peach、Maroon、Teal 等只在小面积出现。
- 改颜色只改变量，不要在模板里硬编码色值。
- 代码块在两种模式下都保持 Mocha 深底（`--code-block-bg`），不要跟着切浅色。
- 行内代码写成十六进制色值（如 `` `#cba6f7` ``）时会自动在前面加一个小色块，由 `layouts/_partials/extend_footer.html` 的脚本和 `.hex-chip` 样式实现。
- 页脚徽章内联自 `assets/badge/*.svg`，颜色由 CSS 变量替换，清单在 `data/badges.yaml`，加徽章不用改模板。

排版风格是**编辑排版**，不是卡片堆砌：

- 标题衬线、正文无衬线，靠字号和留白分层。
- 不要加回圆角大卡片、渐变、光晕、阴影之类的装饰。
- 文章列表用横线分隔，标签是普通 `#标签` 文本链接，不是胶囊。

修改高亮样式后重新生成 chroma 表：

```sh
hugo gen chromastyles --style=catppuccin-mocha > assets/css/extended/chroma-mocha.css
```

## 数据驱动页面

首页、GitHub 页、工具页、配色页、现在页都读 `data/*.yaml`，模板里用 `hugo.Data.github` 这类方式访问。改展示内容时先看 `data/` 里的字段，不要直接在模板里写死数值：

- `data/tools.yaml`：工具卡片，`accent` 决定悬停染色，`featured: true` 横跨整行。
- `data/now.yaml`：首页「现在」与 `/now/` 共用同一份数据。
- `data/catppuccin.yaml`：配色页的四套 flavor、104 个色号与对比度。
- `data/stack.yaml`、`data/badges.yaml`：关于页/页脚用到的静态清单。

GitHub 相关的数据是**抓下来的，不要手写**：

```sh
python3 scripts/sync-github.py   # 用本地 gh 的登录态抓一遍
```

- `data/github.yaml`、`data/contributions.yaml` 由脚本生成，星星数、更新时间、动态、贡献日历都在里面；脚本只写这两个文件。
- 中文简介、「主要仓库」标记、语言颜色写在 `data/manual/github.toml`，脚本会原样带过去。改介绍文字改这个文件。
- 只统计公开仓库，私有仓库不会出现在列表里。
- CI 在 `hugo --gc --minify` 之前会跑一次脚本（`.github/workflows/hugo.yml`），抓不到就沿用仓库里的旧数据，不会阻断部署。
- 想让线上数据是最新的，本地改完数据文件要一并提交；否则部署时 CI 虽然会重新抓，但仓库里的快照还是旧的。
- workflow 还有一条 `schedule`（每天 UTC 19:00，即北京 03:00）。定时构建抓到新数据时会以 `chore(data): sync GitHub stats` 自动提交回 `main`，所以仓库快照会自己更新。
- 自动提交靠 build job 里显式声明的 `contents: write`；仓库的默认 workflow 权限是 read，若哪天 push 被拒，检查 Settings → Actions → General 的 Workflow permissions。

## 提交与协作

- 提交信息用 Conventional Commits，例如 `feat(theme): ...`、`docs(posts): ...`、`ci: ...`、`chore(data): sync GitHub stats`，描述中英文都有。
- 一次提交只做一件事，不要把无关的格式化混进来。
- 提交前跑一次 `hugo --gc --minify` 确认能构建。
- 不要提交 `public/`、`.agents/`、`.pi/`、`skills-lock.json`、`bugs/`、`tmp/`（均已在 `.gitignore`）。
- 主题是 submodule，不要直接改 `themes/PaperMod` 里的文件，要改就在 `layouts/` 里覆盖。
