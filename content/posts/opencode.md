---
title: "OpenCode：开源、模型无关的 coding agent"
date: 2026-12-25T21:25:00+08:00
draft: false
tags: ["OpenCode", "AI", "Agent", "工具"]
categories: ["AI 工具"]
summary: "OpenCode 是 Anomaly 出品的开源 coding agent：75+ 模型供应商随便选，内置免费模型和 $10 的 Go 套餐，终端、桌面、Web 三种形态。2.0 版本围绕共享后台服务重建，把 MCP 全部折进 Code Mode，子代理全部后台化。这篇文章讲它的 2.0 架构、原生桌面端、基准表现与口碑。"
---

coding agent 这个赛道里，OpenCode 的定位是"功能齐全的开源选手"：MIT 协议、模型无关、终端 TUI / 桌面 / Web 三种形态全给，还内置免费模型。开发方是 Anomaly（同一家团队今年 12 月还开源了系统编程语言 [Blood](/posts/blood/)），项目最初出自 SST，现在主仓在 [anomalyco/opencode](https://github.com/anomalyco/opencode)。

{{< btn href="https://opencode.ai/" label="OpenCode 官网" >}}

## 2.0：围绕一个后台服务重建

OpenCode 一直是 client/server 架构，但 1.x 时代服务端基本只有高阶用户会碰。2.0（10 月 12 日发布）把这个设计变成了默认：机器上自动跑**一个共享后台服务**，终端 TUI、Web 界面、桌面应用全部连到同一个进程；`opencode pair` 还能让别的设备接进来。会话、配置、权限、工具执行都由这个服务统一持有。

同一次发布带来的几个大改动：

- **Code Mode**：内置一个极简 JavaScript 解释器（`@opencode/codemode`），把 MCP 服务器和 OpenAPI 端点"吃"进去，变成模型可以在一段脚本里直接调用的函数。agent 可以"调一个工具、对结果做 map、再调另一个工具"一轮完成，而不是一步一轮地塞回上下文。所有 MCP 服务器默认进 Code Mode，意味着挂一千个 server 的上下文膨胀也有限。
- **后台子代理**：从 2.3.0 起子代理一律后台运行，立即返回 session ID，干完活再向父会话汇报；`Ctrl+B` 可以把正在跑的工作推成后台。内置 agent 收拢为四个：Build（默认全权限）、Plan（只读）两个主代理，General 和 Explore 两个子代理，1.x 的 Scout 被拿掉了。
- **新插件 API**：80 多个内部功能被重写成热重载插件；1.0 的插件不兼容，要自己移植。
- **可编程性**：新 server API + `@opencode/client`，还有可嵌入的 `@opencode/sdk`——同一个引擎，库的形式。

迁移的坑也很实在：`bash` 改叫 `shell`、`task` 改叫 `subagent`、`write`/`patch` 合并成 `edit`；权限从"按工具分组"变成一条有序列表；`tui.json` 换成全局 `cli.json`；v2 默认**允许**打开项目外的文件（要管住得自己加一条 `external_directory: ask` 规则）。

## 桌面端：告别 Electron

v2.6.0（12 月 17 日）把桌面应用从 Electron 换成了 Rust 写的 **Rune** 运行时：官方称最多快 100 倍，Windows 任务管理器里 CPU 40MB / GPU 90MB 的占用，安装器小 40%，而且同一套应用在浏览器里也能开。对"桌面 agent 吃内存"这个老抱怨算是正面回应。

近期（v2.6.7，12 月 22 日）的更新还有：Responses API 模型的 Persistent 模式、会话导出 Markdown/JSON、桌面端内嵌 HTML 预览、屏幕阅读器模式。

## 基准与成本

OpenCode 主打"什么模型都能跑"，75+ 供应商，还能直接用免费模型（如 Big Pickle）或 $10/月的 Go 套餐。几个第三方测试：

Upstash 让五个 agent 跑同一个模型：

| | Claude Code | OpenCode | Pi |
| --- | --- | --- | --- |
| 安装体积 | 328 MB | 268 MB | 129 MB |
| 首次请求大小 | 17,639 tokens | 7,240 tokens | 2,382 tokens |
| 代码评审累计输入（中位数） | 130k | 69k | 34k |
| 评审峰值内存（中位数） | 177 MiB | 573 MiB | 145 MiB |

任务完成质量上差距很小（"埋雷 bug"测试里各家都 40/40 全抓），成本结构才是主要差别。另外两组测试的结论类似：7 项编码测试 OpenCode 用免费模型 $0 全部通过，但耗时（60~75 秒/任务）约为 Claude Code + Sonnet（30 秒）的两倍；修真实 bug 的测试里免费模型也能让维护者的测试通过，但"验证"是公认短板——agent 自查得比想象中少。

## 口碑

- devconsensus 聚合 780 条意见：总体认可率 **66%**，但近 90 天跌到 **55%**。点赞最多的是**价格**（113 条对 24 条），骂得最多的是**可靠性**（83 条抱怨对 39 条）——长会话掉上下文、吃内存、更新破坏兼容是高频词。
- usefulai 的 212 条独立评论里 48% 正面、32% 中性、20% 负面；不少人说"从 Claude Code 转过来留下来了"，也有一批嫌它重、转去了更轻的 Pi。
- 官方没有 OS 级沙箱（Linux 上 Claude Code/Codex 有 bubblewrap），全靠权限规则管着，无人值守的老建议还是进容器跑。

## 小结

三个 agent 的性格其实很清晰：**Claude Code** 是模型厂商的完整产品，绑定 Claude 订阅最划算；**Pi** 是把核心做到极限的基座，适合动手型用户；**OpenCode** 是"开箱功能最全的开源款"——plan/subagent/Web 界面/权限系统都有，模型随便换，免费额度还能白嫖。代价是体积、内存和更新节奏，可靠性口碑这两年一直在拉锯。

安装（官方脚本或 npm 都行）：

```sh
curl -fsSL https://opencode.ai/v2/install | bash
npm install -g @opencode/cli
```
