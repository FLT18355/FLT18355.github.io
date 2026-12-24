---
title: "Hugo：单二进制的静态站点生成器"
date: 2026-12-24T20:55:00+08:00
draft: false
tags: ["Hugo", "静态站点", "工具"]
categories: ["工具"]
summary: "Hugo 是一个用 Go 写的静态站点生成器：一个二进制文件搞定构建，没有运行时依赖，万级页面秒级完成。这篇文章讲它的核心概念、资源管线，以及和 Jekyll、Eleventy、Astro、Next.js 的取舍。"
---

内容站、博客、文档站，很多场景下用不着数据库和服务端渲染——把 Markdown 和模板在构建时合成静态 HTML 就够了，这就是静态站点生成器（SSG）的领域。这个领域里最常被提起的名字是 **Hugo**：用 Go 写成，整个构建器就是一个二进制文件，把整站渲染出来通常只要几秒，大型站点也维持在这个量级。本站就是用 Hugo 构建的。

{{< btn href="https://gohugo.io/" label="Hugo 官网" >}}
{{< btn href="https://github.com/gohugoio/hugo" label="GitHub 仓库" >}}

## 单二进制意味着什么

Hugo 的构建过程不依赖任何运行时环境：不需要 Node.js、不需要 Ruby 工具链，下载对应平台的二进制就能跑。这带来几个实际好处：

- **部署简单**：CI 里装一个二进制就能构建，GitHub Actions、GitLab CI 的构建步骤极其干净。
- **机器无关**：本地和 CI 用同一个二进制输出完全一致，没有"在我机器上是好的"。
- **快**：Go 直接编译、并行渲染，没有启动整个 JS 引擎的开销。1000 篇文章的站点首次构建大约半秒到几秒，重复构建更快。作为参照，同规模的 Jekyll 站点要慢一到两个数量级。

代价也很直接：模板语言是 Go templates，表达力比 Liquid、JSX 都弱；不能动态跑任意逻辑，构建完就是一堆静态文件。

## 核心概念

一个 Hugo 项目大致是这样组织的：

```
├── hugo.yaml        站点配置：菜单、语言、输出格式
├── content/         内容（Markdown 为主）
├── layouts/         模板（覆盖主题的地方）
├── assets/          经过资源管线的输入（CSS、JS、图片）
├── data/            结构化数据，模板按 key 读取
├── static/          原样拷进产物的文件
└── themes/          主题（通常是 git submodule）
```

关键机制：

- **内容模型**：`content/` 里的目录结构对应页面的层级，frontmatter 里的 `tags`、`categories` 等自动生成分类和标签页（taxonomy），不用手写归档逻辑。
- **模板覆盖**：主题提供默认模板，`layouts/` 下同名文件直接覆盖，这是定制站点的标准姿势。新版 Hugo 把目录约定改成了 `layouts/_partials`、`layouts/_shortcodes` 这类下划线前缀，老项目要注意。
- **输出格式**：每个页面可以输出多种格式——HTML 之外还能生成 JSON、RSS、甚至 CSV，等于自带一个 API。
- **多语言**：i18n 是一等公民，同一套内容源可以输出多种语言的站点，翻译文案放在 `i18n/` 的翻译表里。
- **内容格式**：默认 CommonMark / GFM，也支持 HTML、AsciiDoc、Org Mode、Pandoc、reStructuredText 混用。

## 内置资源管线

Hugo 把常见的构建工具链内化了，不需要另接 webpack 或 vite：

- **图片**：构建时转换、缩放、裁剪、套滤镜，`{{ with .Image }}` 之类的模板函数就能按尺寸出图。
- **CSS / Sass**：打包、转译、压缩、生成 source map，支持 PostCSS。
- **JavaScript**：打包、压缩 TypeScript/JSX，带 SRI 哈希。
- **Tailwind**：直接编译 utility class。

压缩和分段（segments）也内置：可以把站点拆成多段，不同段用不同的构建频率——首页每小时，整站每周，控制构建成本。

## 0.172 起内置客户端搜索

2026 年 12 月的 0.172 引入了**内置静态搜索**（受 Pagefind 启发）：构建时生成一份静态搜索索引和轻量 JS 客户端，不依赖任何外部服务或后处理步骤。索引按语言分建，支持 34 种语言的词干提取，外加 CJK 和泰文，大索引还会切块按需加载。0.173（当前版本）进一步给搜索加了元数据（缩略图、日期之类可以随结果带出）并换上了更快的 minifier。对于想给文档站加"搜索"但又不想引一堆 JS 的场景，这是近几年 Hugo 最大的功能补齐。

## 和别的 SSG 怎么比

| | 语言 / 模板 | 特点 | 适合 |
| --- | --- | --- | --- |
| **Hugo** | Go / Go templates | 单二进制，构建最快，零依赖 | 大站点、博客、文档、速度敏感 |
| **Jekyll** | Ruby / Liquid | GitHub Pages 原生支持，博客约定成熟 | 简单博客、已经跑在 GH Pages 上的老站 |
| **Eleventy** | Node.js / 多种模板语言 | 极简、可插的模板语言、管线自由 | 想要自定义构建逻辑的小站点 |
| **Astro** | JS/TS + 多框架 islands | 默认零 JS，需要交互时按岛引入 React/Vue/Svelte 组件 | 内容为主、局部交互的网站 |
| **Next.js（静态导出）** | JS/TS / React | 框架级功能，静态导出是受限模式 | 将来可能要 SSR 或 API 的项目 |
| **Zola** | Rust | 单二进制，Hugo 的 Rust 替代 | 喜欢 Rust 的 Hugo 用户 |
| **Gatsby** | JS / React | 2023 年 Netlify 收购后进入维护模式 | 存量项目，新项目不建议 |

选型可以压缩成几句话：

- **页面量大、构建要快、不想维护 JS 工具链**：Hugo（或 Zola）。
- **内容为主，但页面里有交互组件（图表、计算器、登录框）**：Astro，让 island 只把必要的 JS 带进浏览器。
- **团队已经在 React 上、站点可能长成应用**：Next.js 静态导出。
- **纯博客、图省事**：Jekyll + GitHub Pages 仍是最低门槛。
- **想要 JS 生态里的"极简主义"**：Eleventy。

Hugo 常被拿来和 Zola 对比（同为单二进制、同为极简），但生态差距明显：Hugo 的主题市场和插件（短代码、模块）积累得多得多，文档也更完善。

## 局限，说在前面

- **Go templates 表达力有限**：复杂的数据转换要在 frontmatter 或 build hooks 里绕，写惯了 JSX 的人会不适应。
- **MDX 支持有限**：想在文章里嵌交互组件，Hugo 生态里的做法不如 Astro/Next.js 顺手。
- **社区规模小于 JS 系**：遇到生僻问题，Stack Overflow 上的答案密度比 Next.js 低一截。
- **功能更新快，小版本有 breaking change**：CI 里锁定版本号（本站锁 `0.173.0`）是好习惯。

## 本站的实践

这个站点是 Hugo 的一个典型小规模用法：

- 主题 [PaperMod](https://github.com/adityatelange/hugo-PaperMod) 作为 git submodule，定制全部放在 `layouts/` 覆盖，不动主题本身。
- 配色、文章列表、首页区块都读 `data/*.yaml`，模板只负责结构。
- 构建用 `hugo --gc --minify`，和 CI 完全一致；CI 版本锁定 `0.173.0`。
- 部署到 GitHub Pages，push 到 main 自动构建发布。

日常开发一条 `hugo server -D` 带 LiveReload，改完内容立刻看到。

## 小结

Hugo 的核心卖点就两个字：快和省。一个二进制、零依赖、秒级构建，把博客、文档、营销站这类"内容为主"的站点从头管到尾。它的边界也很清楚：要交互就上 Astro 或 Next.js，要纯 Rust 就试 Zola。只要站点本质是"把内容排成 HTML"，Hugo 到今天仍是默认答案之一。
