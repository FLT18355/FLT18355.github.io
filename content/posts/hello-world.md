---
title: "测试文章：站点说明与折腾记录"
date: 2026-12-23T18:30:00+08:00
draft: false
tags: ["Hugo", "Catppuccin", "Rust"]
categories: ["记录"]
summary: "一篇用于测试排版的合并文章，包含站点说明、Catppuccin Mocha 配色记录，以及 Rust 终端小工具的开发笔记。"
---

这篇文章把站点说明、配色记录和 Rust 终端笔记合在了一起，用来测试标题、列表、表格、引用和代码块等排版效果。

## 关于这个站点

这个主页使用 [Hugo](https://gohugo.io/) 生成，主题是 [PaperMod](https://github.com/adityatelange/hugo-PaperMod/)。首页和 GitHub 页面都做了自定义，其余部分沿用 PaperMod 的文章、归档、标签和搜索功能。

内容方面目前只有这一篇文章，方便测试整体排版；之后有了正式内容再逐步替换。

## 配色思路

整体配色使用 **Catppuccin Mocha**，以 Mauve 和 Lavender 两种紫色为主，其余颜色只作为小面积辅助：

- **底色**：Base `#1e1e2e` 作为页面背景，Mantle `#181825` 作为需要区分的表面，Crust `#11111b` 用于深色区域。
- **主强调色**：Mauve `#cba6f7` 用于链接、标题强调和主按钮；悬停时过渡到 Lavender `#b4befe` 或 Pink `#f5c2e7`。
- **辅助色**：Peach、Maroon、Teal、Green、Yellow 等只在行内代码、语法高亮、语言分布条和标记等小地方出现。

浅色模式对应 **Catppuccin Latte**。代码块在两种模式下都保持 Mocha 的深色底，避免阅读节奏被打断。

| 角色 | 颜色名 | 色值 |
| --- | --- | --- |
| 主强调色 | Mauve | `#cba6f7` |
| 次强调色 | Lavender | `#b4befe` |
| 页面底色 | Base | `#1e1e2e` |
| 卡片底色 | Mantle | `#181825` |
| 正文文字 | Text | `#cdd6f4` |

## 排版与页面

之前用了较多圆角卡片、渐变和光晕，后来把这些装饰都去掉了，改成更接近编辑排版的样式：

- 标题使用衬线字体，正文使用无衬线字体，层级通过字号和留白区分。
- 首页左侧是介绍和操作，右侧是头像与简短说明。
- 首页的 GitHub 预览使用横向排布，展示账号统计和最近更新的仓库。
- 文章列表使用横线分隔，左侧显示日期，右侧是标题和摘要。
- 标签从胶囊形状改成普通的 `#标签` 文本链接。
- GitHub 页面包含年度贡献热力图、语言分布、最近公开动态、主要仓库，以及可按原创 / Fork 和语言筛选的全部仓库列表。

> 这里是一段引用，用来检查引用块的左边线和行距是否正常。

## 代码高亮

PaperMod 默认把高亮样式直接写在行内，扩展 CSS 很难覆盖。可以在 `hugo.yaml` 里关闭行内样式：

```yaml
markup:
  highlight:
    noClasses: false
    style: catppuccin-mocha
```

然后导出 Catppuccin Mocha 的样式表：

```sh
hugo gen chromastyles --style=catppuccin-mocha > assets/css/extended/chroma-mocha.css
```

Hugo 会输出以 `.chroma` 为前缀的类名，正好和 PaperMod 的样式结构对应。

## Rust 终端开发笔记

最近一直在用 Rust 写终端工具，积累了一些经验，正好放在这里一起记录。

### 基本结构

```toml
[dependencies]
ratatui = "0.29"
crossterm = "0.28"
```

`ratatui` 负责布局与组件，`crossterm` 负责事件和终端控制。一个最小循环通常长这样：

```rust
use crossterm::event::{self, Event, KeyCode};
use ratatui::Frame;

fn draw(frame: &mut Frame) {
    // 在这里绘制布局与组件
}

fn main() -> std::io::Result<()> {
    loop {
        if let Event::Key(key) = event::read()? {
            if key.code == KeyCode::Char('q') {
                break;
            }
        }
    }
    Ok(())
}
```

实际项目里会把状态、事件和渲染拆开，这样每个部分都更容易测试。

### 几点经验

1. **先定布局，再填内容**：用 `Layout` 提前切好区域，后面加组件时不用反复改坐标。
2. **颜色集中管理**：把所有颜色放进一个 `Theme` 结构体，切换配色时只改一处。现在的项目大多使用 Catppuccin Mocha。
3. **图标要有降级方案**：Nerd Font 图标显示效果很好，但要考虑没有安装字体的终端，可以准备一套纯字符备用。
4. **键盘优先，鼠标可选**：先保证所有功能都能用键盘完成，再补充鼠标操作。
5. **尽早拆分模块**：TUI 的状态流很容易变复杂，提前拆开状态和视图会轻松很多。

## 主要文件

```text
assets/css/extended/catppuccin.css      配色变量与页面样式
assets/css/extended/chroma-mocha.css    代码高亮
layouts/index.html                      首页结构
layouts/_shortcodes/github.html         GitHub 页面
data/github.yaml                        GitHub 数据
data/contributions.yaml                 年度贡献数据
data/stack.yaml                         工具栈数据
hugo.yaml                               站点与导航配置
```

## 接下来

会慢慢补充正式内容，也打算把手头几个小工具的配置方式和主题统一一下。项目的完整列表和公开动态都放在 [GitHub](/github/) 页面。
