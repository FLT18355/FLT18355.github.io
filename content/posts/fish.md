---
title: "fish：开箱即用的友好 shell"
date: 2026-12-24T20:50:00+08:00
draft: false
tags: ["fish", "Shell", "终端", "工具"]
categories: ["Shell"]
summary: "fish 是一个刻意放弃 POSIX 兼容、换取极佳交互体验的 shell：语法高亮、自动补全建议、丰富的 Tab 补全都开箱即用，4.0 起核心用 Rust 重写。这篇文章讲它的特性、语法差异，以及和 bash、zsh 的取舍。"
---

shell 里最常用的是 bash，最讨喜的是 zsh，而最"友好"的通常是 **fish**。它的全称是 *Friendly Interactive Shell*（fish 本身是个回文缩写），从 2005 年立项至今一直是同一个主张：**装完就能用，不需要先写半天配置**。这篇文章整理它的特性、语法差异，以及和 bash、zsh 的对比，帮你在"写脚本用什么、日常用什么"上做出选择。

{{< btn href="https://fishshell.com/" label="fish 官网" >}}
{{< btn href="https://github.com/fish-shell/fish-shell" label="GitHub 仓库" >}}

## 开箱即用的部分

fish 和其他 shell 最大的区别不在功能多少，而在默认值。装完不碰任何配置，你会直接得到：

- **语法高亮**：输入时实时着色，拼错的命令名直接变红，引号、路径、参数各有颜色。错误在按回车之前就能看到。
- **自动建议**：根据历史命令、补全结果和文件系统，在光标后面用灰色显示"你可能想打的内容"，按 `→` 或 `Alt+F` 接受。
- **Tab 补全**：不止补文件名。大量命令自带补全规则，比如 `git checkout` 后面补分支和 tag、包管理器补子命令，选项旁边还带说明文字。补全有多个候选时会弹出可筛选的选择列表，不用盲选。
- **abbr（缩写）**：`abbr -a ll ls -l` 之后，你打 `ll` 时它在你还在输入的过程中就展开成 `ls -l`，比 bash 的 alias 更直观，而且可以带补全。
- **网页配置**：`fish_config` 直接在浏览器里改提示符主题、配色、键位、函数，所见即所得，省掉手改 `config.fish` 的大部分内容。
- **历史搜索**：`Ctrl+R` 按输入实时过滤历史，而不是逐个翻。

bash 和 zsh 要达到类似效果，分别需要 `.bashrc` 里接一整套补全脚本，或者 zsh 装 `zsh-autosuggestions`、`zsh-syntax-highlighting` 这些插件。fish 把这些做成了内核功能。

## 语法：和 bash 差在哪

fish 刻意不兼容 POSIX，换来一套更规整的语法。变量、赋值、命令替换都不同：

| 用途 | bash | fish |
| --- | --- | --- |
| 赋值 | `VAR=value` | `set VAR value` |
| 导出环境变量 | `export VAR=value` | `set -gx VAR value` |
| 上次退出码 | `$?` | `$status` |
| 命令替换 | `$(cmd)` | `(cmd)`（也支持 `$(cmd)`） |
| 条件 | `if [ -f x ]; then …; fi` | `if test -f x; …; end` |
| 循环 | `for f in *; do …; done` | `for f in *; …; end` |
| 函数 | `func() { …; }` | `function func; …; end` |
| 位置参数 | `$1`、`$@` | `$argv[1]`、`$argv` |

几条值得注意的规则：

- **没有 `esac`**：多分支用 `switch … case … end`，和其他结构统一，都以 `end` 收尾。
- **变量都是列表**：`set files *.txt` 把一组值放进一个变量，`echo $files` 逐个输出。变量永远不会被空白字面拆分，bash 里"忘加引号导致分词"的整类问题在 fish 里不存在。
- **命令替换两种写法**：`(cmd)` 是 fish 风格，`$(cmd)` 是从 3.4 起兼容 bash 的写法，反引号不支持。
- **通配符克制**：只支持 `*` 和 `**`。匹配不到任何文件时命令直接失败（类似 bash 的 `failglob`），避免把字面量 `*` 传进程序。
- **内置 `string` 和 `math` 命令**：字符串操作（截取、匹配、正则）和算术都是命令而不是各种元字符，`string match -r '…'`、`math "1+2*3"`。

写 fish 脚本的直觉是"把命令当函数拼"，而不是 bash 里那套 `[[ ]]`、`${var:-default}`、`$(( ))` 的符号系统。

## 4.0：从 C++ 到 Rust

fish 早年用 C 写，后来移植到 C++。2025 年 2 月发布的 4.0 把核心彻底重写为 Rust（社区文章戏称为"忒修斯之鱼"），对使用者基本无感，但带来了几项实打实的变化：

- **键位绑定新记法**：`bind ctrl-right` 这类直观写法，替换过去一堆不可读的控制序列转义。
- **支持 kitty 键盘协议和 XTerm modifyOtherKeys**：能区分以前看起来一样的按键组合。
- **自动使用 OSC 133 shell 集成**：很多终端的"跳转到上条命令"以前要装 shell 集成脚本，fish 直接发对应序列。
- **可自安装单文件**：官方发布静态二进制，拷到没有包管理器的机器上解压即用。

当前 4.x 系列（截至 2026 年底稳定版为 4.9.3）继续在这个基础上迭代。

## 和 bash、zsh 的对比

三个 shell 的定位其实不重叠：

| | bash | zsh | fish |
| --- | --- | --- | --- |
| 定位 | 脚本与服务器默认 | 可深度定制的交互 shell | 开箱即用的交互 shell |
| POSIX 兼容 | 是 | 大致兼容 | 刻意不兼容 |
| 高亮 / 建议 | 需要配置 / 插件 | 需要插件 | 内置 |
| Tab 补全 | 基础 | 插件生态强 | 内置，规则丰富 |
| 默认出现的地方 | 几乎所有 Linux、容器、CI | macOS 默认 | 需手动安装 |
| 插件生态 | 少 | Oh My Zsh、zinit 等 | fisher 等 |
| 实现语言 | C | C | Rust（4.0 起） |

展开说几句：

- **bash** 的价值在于可移植：所有服务器、容器镜像、CI 环境都有它。脚本要写就写 bash 或 POSIX `sh`，这是团队协作的默认分母。另外注意 macOS 自带的是 bash 3.2（ GPLv2 许可原因没升级），`declare -A` 这类 bash 4 特性在上面不可用。
- **zsh** 是 macOS 自 Catalina 起的默认 shell。语法基本兼容 bash，交互层（补全、glob、提示符）非常强大，但要拿到好体验得花时间配 `.zshrc` 和插件框架。
- **fish** 交互体验的起点最高，代价是它的脚本语言和其他 shell 不通。fish 脚本放到服务器上基本必然跑不了，bash 习惯也带不过去。

所以实际用法往往是**分工**：登录服务器、写 CI 脚本用 bash；本机日常交互用 fish（或 zsh）；已有的 bash 脚本不用改，`#!/usr/bin/env bash` 一样能跑。shell 的选择和脚本语言的选择是两件事。

## 局限，说在前面

- **不能替代 POSIX 写共享脚本**。团队仓库里的 `Makefile`、CI 脚本、cron 任务，还是 bash。
- **社区和文档体量小于 bash/zsh**，遇到生僻问题能搜到的材料更少。
- **作为登录 shell 的行为和 OS 有关**：部分发行包管理器和登录流程对 fish 的处理不同，切换前值得确认一下。
- **变量语义和 bash 完全不同**：bash 里没有"列表变量"，fish 里每个变量都是列表，思维要转过来。

## 安装

各平台都有现成渠道：Debian/Ubuntu 直接 `sudo apt install fish`，Fedora 为 `dnf install fish`，Arch 为 `pacman -S fish`，macOS 自带或在 12+ 的 App Store 之外用 Homebrew。没有包管理器的环境可以下官方静态二进制（x86_64、aarch64 都有）放到 `PATH` 里运行 `fish --init-config` 生成初始配置。

切换默认 shell：

```sh
chsh -s /usr/bin/fish   # 路径因系统而异，fish --print-base-dir 可辅助定位
```

装完直接登录就是完整体验，想再调什么，一个 `fish_config` 在浏览器里全搞定。

## 小结

fish 解决的是"shell 体验"这一端：不装任何东西就有高亮、建议、筛选补全和网页配置，语法上也砍掉了 `esac` 和引号地狱。它的代价很明确——不是 POSIX 的一部分，脚本可移植性交给 bash。多数人最省心的组合是：日常交互用 fish，脚本和服务器一律 `#!/usr/bin/env bash`，两边各干各的。
