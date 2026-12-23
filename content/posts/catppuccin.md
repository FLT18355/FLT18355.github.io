---
title: "Catppuccin：给终端和编辑器的一杯柔光"
date: 2026-12-23T20:55:00+08:00
draft: false
tags: ["Catppuccin", "配色", "终端", "Hugo"]
categories: ["配色"]
summary: "Catppuccin 是一套柔和、低刺激的配色方案，四种风味各有深浅，26 种颜色覆盖从背景到强调色。这篇文章介绍它的来历、调色板结构，以及如何在终端、编辑器和 Hugo 站点里用起来。"
---

用久了刺眼的纯白和纯黑，总会想要一套更软一点的配色：对比度够用，但看一整天眼睛不累。**Catppuccin** 就是为此而生的——它的名字来自意式咖啡，四种"风味"就是四杯不同浓度的咖啡。

{{< btn href="https://github.com/catppuccin/catppuccin" label="Catppuccin 官方仓库" >}}

## 它是什么

Catppuccin 不是某一个主题，而是一套**调色板规范**。它规定了 26 种颜色的名字和色值，然后由社区把它们移植到几百个应用上：终端模拟器、编辑器、浏览器、聊天软件、状态栏……只要应用支持换色，大概率已经有人做好了 Catppuccin 版本。

它的设计原则很克制：

- **低饱和**：所有颜色都往灰里压过一点，不会像霓虹那样扎眼。
- **对比度适中**：文字和背景保持可读，但避开纯黑底纯白字的硬切。
- **一套色名，多处复用**：在 CSS 里叫 `--ctp-mauve`，在 Neovim 里叫 `mauve`，在终端里也是 `mauve`，改配色时只改风味名。

## 四种风味

每种风味就是一套完整的 26 色，深浅不同，名字都带着咖啡味：

| 风味 | 类型 | 背景色 | 适合 |
| --- | --- | --- | --- |
| Latte | 浅色 | `#eff1f5` | 白天、亮光环境 |
| Frappé | 深色 | `#303446` | 偏冷的深色，长时间阅读 |
| Macchiato | 深色 | `#24273a` | 介于 Frappé 和 Mocha 之间 |
| Mocha | 深色 | `#1e1e2e` | 最受欢迎，深底柔光 |

大多数人会选 **Mocha**，因为它的底色偏紫、亮度压得刚好，既不黑得像洞，也不会在暗环境里发灰。这个站点用的也是 Mocha，浅色模式切到 Latte。

## 调色板结构

26 种颜色可以按用途分成三组，这个分组比死记色名有用得多：

### 1. 强调色（14 种）

从暖到冷排开，名字都是花、水果和天气：

`rosewater` `flamingo` `pink` `mauve` `red` `maroon` `peach` `yellow` `green` `teal` `sky` `sapphire` `blue` `lavender`

**Mauve 和 Lavender** 是紫色系里的主力，也是这套配色最出名的两个颜色。Red、Maroon、Peach 常用于错误和警告，Green 和 Teal 用于成功状态。

### 2. 文字层（5 + 1 种）

从亮到暗依次是：

`text` `subtext1` `subtext0` `overlay2` `overlay1` `overlay0`

标题用 `text`，正文用 `subtext1` 或 `subtext0`，说明文字和占位符用 `overlay1`。**overlay 系列不要用来写正文**，它的作用是"明显弱于正文但仍可读"。

### 3. 表面层（5 种）

`surface2` `surface1` `surface0` `base` `mantle` `crust`

从最浅的卡片边缘到最深的底色，形成一组层次。常见的用法是：

- `base`：页面主背景
- `mantle`：卡片、侧栏等需要区分出来的区域
- `crust`：最深的区域，比如代码块或页脚

### Mocha 完整色表

| 组 | 名称 | 色值 |
| --- | --- | --- |
| 强调 | Mauve | `#cba6f7` |
| 强调 | Lavender | `#b4befe` |
| 强调 | Pink | `#f5c2e7` |
| 强调 | Peach | `#fab387` |
| 强调 | Red | `#f38ba8` |
| 强调 | Green | `#a6e3a1` |
| 强调 | Teal | `#94e2d5` |
| 强调 | Yellow | `#f9e2af` |
| 文字 | Text | `#cdd6f4` |
| 文字 | Subtext1 | `#bac2de` |
| 文字 | Subtext0 | `#a6adc8` |
| 文字 | Overlay1 | `#7f849c` |
| 表面 | Surface0 | `#313244` |
| 表面 | Surface1 | `#45475a` |
| 表面 | Base | `#1e1e2e` |
| 表面 | Mantle | `#181825` |
| 表面 | Crust | `#11111b` |

## 在终端里用

大部分终端工具已经有人移植好了，直接装就行：

```sh
# Neovim
# 用 lazy.nvim 之类的插件管理器加载 catppuccin/nvim，flavour = "mocha"

# 终端里设置 16 色（以 foot 为例）
[colors]
background=1e1e2e
foreground=cdd6f4
regular0=45475a
regular5=cba6f7
```

如果是自己写 TUI，最省事的做法是把颜色集中成一张表，别把色值散落在各个界面里：

```rust
#[derive(Clone, Copy)]
struct Theme {
    base: Rgb,
    mantle: Rgb,
    text: Rgb,
    accent: Rgb,
    muted: Rgb,
}

const MOCHA: Theme = Theme {
    base: Rgb(0x1e, 0x1e, 0x2e),
    mantle: Rgb(0x18, 0x18, 0x25),
    text: Rgb(0xcd, 0xd6, 0xf4),
    accent: Rgb(0xcb, 0xa6, 0xf7),
    muted: Rgb(0x6c, 0x70, 0x86),
};
```

换风味的时候只改这张表，界面代码一行都不用动。

## 在网站里用

Hugo 站点有两种接入方式。

**第一种是代码高亮**，Catppuccin 已经被内置进 Chroma，一行配置就够：

```yaml
markup:
  highlight:
    noClasses: false
    style: catppuccin-mocha
```

`noClasses: false` 会输出带类名的 HTML，方便之后用 CSS 覆盖。可选的值还有 `catppuccin-latte`、`catppuccin-frappe`、`catppuccin-macchiato`。

**第二种是页面样式**，把色值写成 CSS 变量，深色和浅色各一套：

```css
:root {
    --ctp-base: #eff1f5;   /* Latte */
    --ctp-mauve: #8839ef;
    --ctp-text: #4c4f69;
}

:root[data-theme="dark"] {
    --ctp-base: #1e1e2e;   /* Mocha */
    --ctp-mauve: #cba6f7;
    --ctp-text: #cdd6f4;
}

body {
    background: var(--ctp-base);
    color: var(--ctp-text);
}
```

这样切换主题只是换一组变量，所有用到颜色的地方都会跟着变。

写文章时直接把色值写进行内代码，页面上会自动多出一个小色块：`#cba6f7`、`#1e1e2e`、`#b4befe`。色卡不用手动排版，表格里的色值也一样生效。

## 几点小经验

1. **强调色要少量用**：紫色很好看，但满屏 Mauve 就失去重点了。标题、链接、主按钮各用一个色就够，其余交给灰阶。
2. **别用纯黑做底**：`crust` 已经够深了，再往黑里压会让文字边缘发硬。
3. **浅色模式要单独调**：Latte 的 Mauve 是 `#8839ef`，比 Mocha 的 `#cba6f7` 深得多。直接把深色模式的色值搬到浅底上会糊成一片。
4. **代码块可以保持一致**：本站两种模式下代码块都用 Mocha 的深底，阅读时视线不会因为明暗跳变而中断。
5. **检查一下对比度**：Catppuccin 是给长时间阅读设计的，但 `overlay0` 这种颜色放在小字号上还是偏弱，正文别用。

## 写在最后

Catppuccin 最让人舒服的地方不是颜色本身，而是它把"配色"变成了一件有统一语言的事：无论你在终端、编辑器还是网页里，用的都是同一组名字和同一套层次。换一个风味，整个环境跟着换季，却不用重新习惯。
