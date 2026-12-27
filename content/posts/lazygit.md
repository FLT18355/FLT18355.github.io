---
title: "lazygit 使用指南：终端里把 git 玩明白"
date: 2026-12-27T16:00:00+08:00
draft: false
tags: ["Git", "终端", "工具"]
categories: ["工具"]
summary: "lazygit 是一个键盘驱动的 git TUI：按行暂存、交互变基、解决冲突、cherry-pick，全程不用离开终端，也不用背 git 的长串参数。这篇文章按使用场景组织常用按键，从日常提交到变基、冲突和撤销，覆盖实际开发中最常用的部分。"
---

lazygit 是 jesseduffield 写的开源 git TUI：MIT 协议，Go 单文件，GitHub 上 8.4 万星，最新版 v0.69.0（12 月 25 日发布）。它的价值不在"少敲几个字"，而在于 git 里那些在命令行下很别扭的操作——**挑几行暂存、重排压缩提交、解决冲突**——全部变成了列表加按键，不用打开编辑器改 `git rebase -i` 的 TODO 文件，也不用在 `<<<<<<<` 标记里迷路。

它不替代 git，只是替你敲常规命令：每个操作都会在底部的**命令日志**里原样打出来（按 `@` 随时看），仓库始终是普通 git 仓库，任何时刻都能切回命令行。

## 安装

```sh
# macOS / Linux
brew install lazygit          # 或见 lazygit.dev/download
# Arch 系（含 proot 环境）
pacman -S lazygit
# 或者直接用官方脚本
curl -sSL https://raw.githubusercontent.com/jesseduffield/lazygit/latest/scripts/install.sh | sh
```

进入任意仓库目录敲 `lazygit` 即可。推荐加个别名 `alias lg=lazygit`。

## 界面与通用键

打开后左边竖排 5 个面板，右边主视图显示选中项的内容：

| 键 | 作用 |
| --- | --- |
| `1`–`5` | 跳到 Status / Files / Branches / Commits / Stash 面板 |
| `[` / `]` | 面板内切标签页（如 Commits ↔ Reflog） |
| `j` / `k` | 上下移动选中项 |
| `0` | 聚焦主视图 |
| `Enter` | 打开选中项（文件进 hunk 视图、分支进提交列表） |
| `esc` | 返回上一层 / 取消 |
| `/` | 过滤当前面板（提交列表里就是按提交搜索） |
| `?` | 显示当前面板的按键表，迷了就按它 |
| `z` / `Z` | 撤销 / 重做上一步 |
| `P` / `p` | push / pull |
| `:` | 执行任意 shell 命令 |
| `q` | 退出 |

注意同一个键在不同面板语义不同：`s` 在 Files 里是 stash、在 Commits 里是 squash、在 Stash 里是 apply；`P`（大写）push、`p`（小写）pull。

## 日常：暂存与提交

最常见的回路，四下按键：

1. `2` 进 **Files** 面板；
2. 选到文件按 `<space>` 暂存（`a` 是全选/全取消）；
3. `c` 写提交信息，`Tab` 切到正文区，`Enter` 提交；
4. `P` push，新分支第一次会问 upstream，默认 `origin/分支名` 直接回车。

`c` 之后的变体：

| 键 | 作用 |
| --- | --- |
| `c` | 提交（走 pre-commit hook） |
| `w` | 提交但跳过 pre-commit hook |
| `A` | amend 上一次提交（把暂存内容并进去） |
| `d` | 丢弃选中文件的改动 |
| `D` | 丢弃工作区改动的选项菜单（含 nuke，慎用） |
| `i` | 把文件加进 `.gitignore` 或排除列表 |
| `f` | fetch |

## 按行暂存：最招牌的功能

AI 改完代码、或者一个文件里混了两件事时，不想整个文件进暂存区：

1. Files 里选中文件按 `Enter`，右侧进入 diff；
2. 默认整块 hunk 是选中态，`<space>` 暂存/取消该 hunk，`<left>` / `<right>` 翻 hunk；
3. `a` 切到**逐行模式**，`v` 起范围选择后用 `j`/`k` 拉伸，再 `<space>`；
4. `<tab>` 在 unstaged / staged 两个视图间来回；staged 侧按 `<space>` 是取消暂存；
5. 不用退出 diff 直接 `c` 提交。

## 分支

`3` 进 **Branches** 面板：

| 键 | 作用 |
| --- | --- |
| `<space>` | checkout 选中分支 |
| `-` | 切回上一个分支 |
| `n` | 新建分支 |
| `N` | 把当前未推送的提交挪到新分支 |
| `M` | 把选中分支合并进当前分支 |
| `r` | 把当前分支 rebase 到选中分支上 |
| `f` | 从 upstream 快进（被跟踪分支分叉时也能用） |
| `u` | 设置 / 取消 / 重置 upstream |
| `R` | 改分支名 |
| `d` | 删除分支（本地 / 远端选项） |
| `w` | 基于选中分支建 **worktree** |

worktree 是很多人忽略的功能：不用 stash、不用开 WIP 提交，多个分支同时挂着各占一个目录，切来切去不丢现场。

## 交互变基：整理提交历史

`4` 进 **Commits** 面板。整理历史的核心动作全在这里：

| 键 | 作用 |
| --- | --- |
| `i` | 对整条分支开始交互变基 |
| `e` | 从选中提交开始变基（在这里停下编辑） |
| `s` | squash 进下面那个提交（追加信息） |
| `f` | fixup（合并但丢弃自己的信息） |
| `S` | 一次性应用所有 fixup（autosquash） |
| `r` | 改提交信息 |
| `d` | 删掉这个提交 |
| `Ctrl+j` / `Ctrl+k` | 提交下移 / 上移 |
| `t` | revert 这个提交 |
| `B` | 标记为下次变基的基点 |

典型场景：开了 PR 之前想把 `Fix typo`、`fix: 又修了个字` 并进去。选中它们按 `f`（或 `s`），`Ctrl+k`/`Ctrl+j` 排好顺序，然后按 `m` 打开变基菜单选 **continue**。在 `e` 模式停在某个提交改代码时，改完同样是 `m` → continue；想反悔选 **abort**。

cherry-pick 也一样简单化：`C` 标记要挑的提交，`V` 粘贴应用（`Ctrl+R` 清空标记），可以连续挑一串。

## 解决冲突

merge / rebase / stash pop 撞车时，Files 面板里冲突文件标着红色 `UU`。选中按 `Enter` 进冲突视图：

- 每一处冲突并排显示**当前分支**和**传入分支**两块；
- 上下键（`j`/`k`）逐个冲突块移动，`[` / `]` 跳转；
- 选中要保留的一方按 `<space>` 敲定；两边都要就 `b`；
- 手痒想直接改文件就 `e` 打开编辑器；反悔了 `z` 撤销上一次敲定；
- 全部敲定后该文件自动暂存；rebase 中按 `m` 选 continue，merge 中按 `c` 完成合并提交。

v0.69.0 起还能对冲突的 ours/theirs 两侧直接 blame，搞清楚这两坨代码各是谁写进来的。

## Stash

`5` 进 **Stash** 面板：

| 键 | 作用 |
| --- | --- |
| Files 里 `s` / `S` | 暂存所有 / 选项（只暂存 staged、加 untracked 等） |
| `<space>` | apply（保留这条 stash） |
| `g` | pop（apply 并从列表删掉） |
| `d` | 删除这条 stash |

## 撤销：`z` 的边界

`z` / `Z` 靠 reflog 反推上一条 git 命令的逆操作。

- **能撤**：提交、squash、drop、切分支这类改历史的操作；
- **撤不了**：工作区未提交的改动、stash 操作、已经 push 出去的东西。

真正"删错了"的防线还是 `D` 菜单和 `git reflog`（Commits 面板按 `[` 能切到 Reflog 标签页，从里面直接把 HEAD 拉回去）。

## 两个值得养成的习惯

**命令日志**。按 `@` 看 lazygit 刚才替你跑了哪些 git 命令——它其实是最好的 git 速查：每次操作都看得见真实语法，用着用着那些"隐蔽参数"就不隐蔽了。

**自定义命令**。`config.yml` 里可以给任意 key 绑 shell 命令，命令能拿到选中的分支、文件、提交哈希作为上下文。比如绑个 `t` 跑项目测试、绑个 `l` 跑 `git log --oneline`，工作流就长在自己的手指上。

## 收尾

lazygit 的定位很清楚：**把 git 里"列表 + 选择"的部分从命令行里解放出来**。一行式的 `git status` 它帮不上忙，但挑行暂存、变基整理、冲突三选一这些活儿，它是命令行最顺手的替代。

安装命令在前面了，打开任意仓库敲 `lazygit`，`?` 键就是你的随身说明书。
