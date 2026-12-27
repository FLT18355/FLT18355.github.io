---
title: "Pi VS OpenCode"
date: 2026-12-27T15:30:00+08:00
draft: false
tags: ["Pi", "OpenCode", "AI", "Agent", "工具"]
categories: ["AI 工具"]
summary: "两个都是 MIT 协议、终端里的开源 coding agent，性格却完全相反：Pi 把核心压到 4 个工具，什么都让你自己加；OpenCode 开箱就给齐 plan、子代理、桌面端和权限系统。这篇用多组实测数据对比 token 开销、本地模型表现、权限与口碑，帮你在两者之间做选择。"
---

Pi 和 OpenCode 大概是今年 terminal coding agent 里最常被摆在一起比较的两个项目：都是 MIT 协议，都开源，都支持 40+ 模型供应商和本地模型，都能在终端里把活干完。但它们的设计哲学正好是两个极端——**Pi 刻意做小，缺什么你自己加；OpenCode 刻意做全，打开就能用**。

这篇不谈情怀，只用公开的文档和多组第三方实测，把两者的差别摊开来看。单独介绍每个项目的文章之前已经写过：[Pi](/posts/pi/) 和 [OpenCode](/posts/opencode/)。

{{< btn href="https://pi.dev/" label="Pi 官网" >}}
{{< btn href="https://opencode.ai/" label="OpenCode 官网" style="ghost" >}}

## 速览

| | Pi | OpenCode |
| --- | --- | --- |
| 开发方 | Earendil（最初由 Mario Zechner 创建） | Anomaly |
| 协议 | MIT | MIT |
| 最新版本（12 月 27 日） | 1.12.0 | 2.6.7 |
| GitHub 星标 | 约 13.0 万 | 约 23.7 万 |
| 默认工具 | 4 个：read、bash、edit、write | 12 个 |
| 内置 agent | 1 个；plan mode 和子代理留给扩展 | Build、Plan 两个主代理，General、Explore 两个子代理 |
| 形态 | 终端 TUI、print/JSON、RPC、TypeScript SDK | 终端、桌面端（beta）、Web、ACP 编辑器 |
| 扩展方式 | TypeScript 扩展、技能、提示模板、主题、Pi 包 | 插件、配置、权限规则、命令 |
| 权限系统 | 没有，靠容器/沙箱 | 有序权限规则，默认放行，读 `.env` 前询问 |
| 安装 | 脚本、npm、Nix（需 Node 22.19+） | 脚本、npm、Homebrew、Arch、Nix、mise |

星标数来自 GitHub API，两个项目都在飞快增长，数字只代表今天。

## 哲学：基座还是成品

Pi 的口号是 "There are many agent harnesses, but this one is yours"。它的核心只有 4 个工具，系统提示加工具定义压到约一千多 token，不内置 sub-agents、plan mode、权限确认弹窗。想要什么，让 Pi 用 TypeScript 现写一个扩展，或者从 npm / git 装社区包。会话本身是一棵树，任意节点可以 fork、打标签。

OpenCode 走的是反面：`Tab` 键在 Build（全权限开发）和 Plan（只读规划）之间切换，`@general` 叫子代理干活；2.0 之后把 MCP 全部折进 Code Mode，子代理一律后台运行，终端、桌面、Web 连到同一个后台服务。桌面端在 2.6.0 换成了 Rust 写的 Rune 运行时，内存占用比 Electron 时代小了一大截。

一句话概括：**OpenCode 让你从一套能用的东西开始改，Pi 让你从一块空地基开始盖。**

## Token 开销：差距有多大

这是两者最直观、也被测烂了的差别。由于系统提示和工具定义每次请求都要先过一遍 prefill，固定开销直接决定冷启动速度、本地模型体验和账单。

Upstash 让五个 agent 跑同一个模型同一批任务：

| | Claude Code | OpenCode | Pi |
| --- | --- | --- | --- |
| 安装体积 | 328 MB | 268 MB | 129 MB |
| 首次请求大小 | 17,639 tokens | 7,240 tokens | 2,382 tokens |
| 代码评审累计输入（中位数） | 130k | 69k | 34k |
| 评审峰值内存（中位数） | 177 MiB | 573 MiB | 145 MiB |

Orbi 用 DeepSeek V4.1 Flash 跑了同样的 `Reply with exactly OK`（12 月 1 日复测，Pi 1.7.0 / OpenCode 2.4.3）：

| 配置 | 工具数 | 输入 tokens | 请求数 |
| --- | --- | --- | --- |
| Pi 默认 | 4 | 1,552 | 1 |
| Pi `--no-tools` | 0 | 433 | 1 |
| OpenCode 默认 | 12 | 6,523 + 445（标题） | 2 |
| OpenCode 加 11 条 deny 规则 | 5 | 1,916 + 445 | 2 |

OpenCode 每次新会话还会额外发一个请求让模型给对话起标题，这 445 token 是 Pi 没有的。11 条 deny 规则能把 OpenCode 压到 5 个工具、1,916 token，代价是 Code Mode 和 automation、generate 系列工具全部不可用——也就是说，**要接近 Pi 的体量，就得先把 OpenCode 的功能关掉**。

真实任务上差距被放大。Orbi 的四道小编码题里，DeepSeek 下 OpenCode 平均每题的输入 token 是 Pi 的 2.0～3.9 倍：比如任务 1 是 8,637 对 33,333，任务 4 是 27,090 对 63,130。Betterclaw 11 月测新装的 Pi 1.6.0 和 OpenCode 2.4.1，系统提示加工具定义大约是 1,350 对 7,200。

## 本地模型：省下的 token 就是秒

云端推理 prefill 快，差距不明显；本地推理上，固定开销直接变成首字延迟。

Atomic Chat 12 月 22 日在一张 RTX PRO 6000（24 GB 分配）、Qwen 4 35B（IQ4_XS，32K 上下文）上跑三道题：

| | Pi 1.11.0 | OpenCode 2.6.7 | OpenCode 1.19.6 |
| --- | --- | --- | --- |
| 发给模型的工具数 | 4 | 12 | 11 |
| 首次请求 tokens | 1,442 | 6,280 | 7,724 |
| 贪吃蛇：首输出 | 2.5 s | 7.9 s | 6.8 s |
| 贪吃蛇：完成 | 38.1 s | 42.4 s | 42.2 s |
| 待办：完成 | 16.0 s | 17.0 s | 59.0 s |
| 优先级：完成 | 15.3 s | 24.6 s | 23.3 s |
| 第三题最后一次请求 | 3,668 | 10,689 | 12,207 |

OpenCode v2 的首请求大约是 Pi 的 4.4 倍，首输出晚了 5.4 秒。缓存生效之后后续任务差距缩小到 1～2 秒内，但第三个任务的末请求仍然差出三倍——这还没算上下文被吃掉的空间。Ollama 在显存小于 24 GiB 时默认上下文只有 4K，OpenCode v2 光首请求就 6,280 token，已经放不下了。

不过这个差距不是铁律。有用户给 Pi 装了一个 web search 扩展后，测到 Pi 约 4,000、OpenCode v2 约 5,000；另一位给两边配了同样的工具和 widget，结果 OpenCode v2 首请求约 11,000，Pi 反而超过 13,000。**Pi 省 token 的前提是你别把省下的又加回去。**

## 干得怎么样

准确性上两组公开数据都指向"差距很小"：

- Nawk 8 月用同一个本地 DeepSeek V4 Flash 跑 8 个大型代码库里的 bug 修复（Pi 0.80.10 / OpenCode 1.17.10）：平均分 2.48 对 2.36（满分 3），Pi 略高；但 OpenCode 每题快约 20%（1.9 对 2.4 分钟），输出 token 少 31%（14,164 对 20,541）。
- Composio 同月用云端模型测 30 个 CRM、Slack 之类的非编码任务：Pi 完成 21 个，OpenCode 完成 19 个。
- Atomic Chat 三道题三者全部一次做出来，差异只在实现细节（OpenCode 的贪吃蛇自动开始，Pi 的待办默认隐藏已完成项）。

样本都不大，玩具任务居多，不能当严格 benchmark 看。能确定的只有：**默认配置下 OpenCode 更费，Pi 更省；质量上谁也甩不开谁。**

## 权限与无人值守

这是 Pi 最招骂、也最诚实的地方。官方文档写得直白：Pi 不会在每次工具调用前询问，它用启动它的账号权限读写和执行文件；审阅记录、项目信任都"不构成安全边界"，最可靠的办法是丢进容器或虚拟机。项目信任机制会在加载 `.pi/` 下的配置、扩展、技能前询问，能挡住克隆来的仓库偷偷塞可执行扩展，但管不住运行起来的工具调用。

OpenCode 有一套有序权限规则，默认策略是"全部放行，读 `.env` 时询问"，外部目录也默认放行。Plan 代理默认拒绝文件编辑，但在 Atomic Chat 的测试里，Plan 代理仍然未经批准执行了 shell 命令，其中一条还创建了文件。Orbi 的测试里，两边默认都能删掉 `scratch.txt`；让 OpenCode 读 `.env` 时，一次被拒，另一次通过 `cat .env` 走 shell 照样读出来了。想要拦住得自己写规则：OpenCode 加一条 `shell: rm *` 的 deny 就行，Pi 则需要写扩展或者干脆 `--exclude-tools bash`。

自动化脚本里也有差别。API key 无效或模型名写错时，OpenCode 直接返回退出码 1；Pi 在 `--mode json` 下仍然退出 0，只在最后一条消息里带 `stopReason: "error"`，用脚本调它必须额外检查 JSON 输出，或者改用纯文本模式。另一方面，两者现在都读 `AGENTS.md` 和 `CLAUDE.md`（OpenCode 在目录里有 `AGENTS.md` 时跳过 `CLAUDE.md`，可用 `OPENCODE_DISABLE_CLAUDE_CODE` 整体关闭）。

结论不变：**两者都不自带沙箱，无人值守都建议进容器。**

## 口碑

- devconsensus 聚合的数据里，Pi 近 90 天 423 条开发者评论认可率 **84%**；OpenCode 780 条意见总体认可率 **66%**，近 90 天掉到 **55%**。
- OpenCode 点赞最多的是价格（75+ 供应商、免费模型 Big Pickle、$10/月的 Go 套餐，Pi 也能接 OpenCode Go），抱怨最多的是可靠性：长会话掉上下文、吃内存、更新破坏兼容。
- Pi 的好评集中在 token 流向完全可见、对上下文有完全控制权、扩展体系灵活；批评集中在启动偏慢、污染 `$HOME`、不遵循 XDG、"极简"立场硬到把兼容性请求 WONTFIX 掉。

有意思的是社区并不是非此即彼：r/opencodeCLI 上就有一篇《Why I left OpenCode for Pi, then came back for v2》——被 OpenCode 1.x 的臃肿劝退去用了 Pi，v2 出来又回来了。Pi 的 fork **Oh My Pi**（约 4.2 万星）补上了子代理、plan mode、web search，反而长得更像 OpenCode 了。

## 怎么选

| 你的情况 | 推荐 |
| --- | --- |
| 在意每个 token 的去向，常用本地或低价模型 | Pi |
| 显存/内存紧张，或上下文窗口小 | Pi |
| 想把 agent 嵌进自己的程序（RPC、TypeScript SDK） | Pi |
| 想自己写扩展定制工作流 | Pi |
| 想要 plan mode、子代理开箱即用 | OpenCode |
| 需要桌面端、Web 界面或 ACP 编辑器集成 | OpenCode |
| 想要现成的权限规则和明确的错误退出码 | OpenCode |
| 模型比较弱，需要更详细的系统提示来引导 | OpenCode |

也完全可以两个都装：同一个仓库上跑两个 agent，对一次困难改动拿第二意见，各自独立读代码。

```sh
# Pi（需 Node.js 22.19+）
curl -fsSL https://pi.dev/install.sh | sh
npm install -g @earendil-works/pi-coding-agent

# OpenCode
curl -fsSL https://opencode.ai/v2/install | bash
npm install -g @opencode/cli
```

Pi 是给你自己动手塑形的基座，OpenCode 是开箱功能最全的开源款。没有谁更好，只有你是"愿意折腾"还是"想直接开始"。
