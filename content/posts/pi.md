---
title: "Pi：一个刻意做小、由你塑形的 coding agent"
date: 2026-12-25T21:20:00+08:00
draft: false
tags: ["Pi", "AI", "Agent", "工具"]
categories: ["AI 工具"]
summary: "Pi 是 Earendil 开发的极简 coding agent：核心只有 4 个工具，系统提示约一千 token，换来的是彻底的开放——扩展、技能、包、任意模型，缺什么让 Pi 自己写给你。这篇文章讲它的设计哲学、从 Mario Zechner 到 Earendil 的来历、基准表现与社区口碑。"
---

coding agent 现在大体分两派：一派是"功能齐全"的完整产品——子代理、计划模式、权限系统、桌面端，开箱即用；另一派是 **Pi**，刻意反过来做：核心只给 4 个工具，系统提示加工具定义总共约 1000 token，把剩下的空间全部留给用户。官方口号很直白："There are many agent harnesses, but this one is yours"——harness 很多，但这个是**你的**。

项目由 Earendil 维护，MIT 协议，仓库在 [earendil-works/pi](https://github.com/earendil-works/pi)，官网在 [pi.dev](https://pi.dev/)。

{{< btn href="https://pi.dev/" label="Pi 官网" >}}

## 为什么做小

Pi 的核心设计逻辑是：系统提示每多一个 token，都在和用户的真实任务抢上下文。冷启动时，Pi 发给模型的第一次请求只有 1300 到 2400 token 左右（不同测试口径略有差异），而 OpenCode 是 5000 上下，Claude Code 超过 11000。

省下来的不只是费用。Pi 明确不内置 sub-agents、plan mode、权限确认弹窗这些功能——想要哪个，就让 Pi 用 TypeScript 扩展写一个，或者装社区包里现成的。官方甚至把这个思路写进了首页："Pi 不是封闭产品，缺什么命令、工具、provider、UI，直接让它现写，`/reload` 之后继续干活"。

## 定制体系

- **Extensions**：用 TypeScript 给 Pi 加工具、命令和 UI，支持热重载，改完 `/reload` 立即生效。
- **Skills**：按需加载的知识库，任务需要时才进上下文。
- **Pi 包**：把扩展、技能、提示模板、主题打包，通过 npm 或 git 分享。
- **会话树**：消息和事件组成一棵树，任意节点可以 fork、打标签、分享，多路分叉不互相污染。
- **四种用法**：交互式 TUI、print/JSON 模式、RPC，以及 TypeScript SDK，同一个核心四种姿势。
- **模型自由**：40+ 供应商，会话中途可切换；本地模型（llama.cpp 等推理服务）通过 `models.json` 接入。
- **项目说明**：同时读 `AGENTS.md` 和 `CLAUDE.md`（但不读 `.claude/skills`），两个生态的文件都认。

## 来历：从 Mario Zechner 到 Earendil

Pi 的最初作者是 **Mario Zechner**（libGDX、RoboVM 的作者），2025 年 8 月立项。2026 年 4 月他发了一篇标题很冲的博客《I've sold out》，交代把项目交给 Earendil 开发维护的决定，HN 上三百来赞，社区基本接受。

2026 年 10 月 1 日发布 **Pi 1.0**，主打"硬化"：Codemode（原生 MCP 支持、非 LLM 模型）、延迟工具加载、Anthropic 缓存预热、会话中途更换系统提示与工具、全屏模式。12 月 21 日 Earendil 又放出 **Pi Roam**——一个开源的"agentic 操作系统"，让多个用户构建、共享和运行 agent；配套的付费服务叫 Radius。

## 多小，多快

多方独立测试的结论一致：同样准确率，成本差一个量级。

Upstash 让五个 agent 跑同一个模型同一批任务：

| | Claude Code | OpenCode | Pi |
| --- | --- | --- | --- |
| 安装体积 | 328 MB | 268 MB | 129 MB |
| 首次请求大小 | 17,639 tokens | 7,240 tokens | 2,382 tokens |
| 代码评审累计输入（中位数） | 130k | 69k | 34k |

另一组"同一 bug 修复"对比（Sonnet 5.5）：Pi 以 $0.039 通过全部 8 个隐藏测试，是 Claude Code（$0.116）的三分之一、OpenCode（$0.078）的一半，模型请求次数也最少（4 次对 7 到 8 次）。本地模型场景差距更明显：跑 Qwen 35B 时 Pi 首个输出 2.5 秒，OpenCode 要 7.9 秒——冷启动省下的 1000 多个 token 在本地推理上就是实打实的秒数。

社区 fork **Oh My Pi** 也常年在同类基准里名列前茅：没有沙箱、提示词极小、几乎没护栏，但就是能拿到前列成绩。

## 社区口碑

- 近 90 天 423 条开发者评论，认可率 **84%**；Hacker News 累计 990 条评论，707 条推荐、124 条中立、159 条批评，正面占比 82%。
- 好评集中在：token 流向完全可见、多供应商支持、基础框架 bug 少、"对上下文有完全控制权"。
- 批评集中在：启动速度对"极简"而言偏慢；不遵循 XDG 规范、污染 `$HOME`；"极简"背后立场很硬，部分标准兼容性请求被 WONTFIX；设计上没有权限系统，无人值守必须自己配容器。
- 一条典型评价说中了它的性格：*"这是个 build-what-you-need 的 agent，愿意折腾的人觉得它无可替代，对不折腾的人我不会推荐。"*

## 小结

Pi 的定位不是"又一个 agent"，而是**一块可以自己塑形的基座**：把系统提示压到极限，把定制权交给用户，用 4 个工具加 TypeScript 扩展覆盖掉所有"缺失"的功能。适合它的人群很明确——在意每个 token 的去向、常用本地或低价模型、愿意自己动手。

反过来，想要 plan mode、sub-agents、桌面 Web 界面开箱即用，OpenCode 更合适；深度绑定 Claude 订阅，Claude Code 最省心。三家都不自带沙箱，无人值守都建议丢进容器里跑。

安装：

```sh
curl -fsSL https://pi.dev/install.sh | sh
# 或者走 npm（需 Node.js 22.19+）
npm install -g @earendil-works/pi-coding-agent
```
