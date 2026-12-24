---
title: "magpie：把所有 AI 订阅汇成一个模型池"
date: 2026-12-24T21:30:00+08:00
draft: false
tags: ["AI", "Agent", "LLM 网关", "工具"]
categories: ["AI 工具"]
summary: "每个 Agent 只认自己那套 API，每个订阅只能喂一个 Agent。magpie 在本机跑一个网关，把所有供应商的模型汇成一个池子，任意 Agent 任意选，额度用完自动切换下一个。"
---

用几个 AI 编程工具之后，会发现两个别扭的地方：

- **Agent 各说各话**。Claude Code 只认 Anthropic Messages API，Codex 只认 OpenAI Responses API，Gemini CLI 只认 Gemini API。想给 Claude Code 配上 GPT 模型，或者给 Codex 配 DeepSeek，官方渠道都不支持。
- **订阅锁死了使用方**。花钱买的 Claude、ChatGPT、Copilot 订阅，只能在它对应的工具里用。订阅里的额度用不完，别的工具又得单独再买一套 key。

**magpie** 就是来解决这两件事的：它在本机跑一个小型 LLM 网关，把所有供应商的模型汇成一个池子，任意 Agent 都能从中选模型；某个账号额度用完时，自动切到下一个账号，Agent 侧完全无感。

项目由 yetone 开发，MIT 协议，开源在 [GitHub](https://github.com/yetone/magpie)，官网在 [usemagpie.ai](https://usemagpie.ai/)。

{{< btn href="https://github.com/yetone/magpie" label="magpie 官方仓库" >}}

## 它怎么工作

magpie 的核心是一个监听在 `127.0.0.1:3425` 的本地网关，同时支持四种 API：

| 端点 | 协议 |
| --- | --- |
| `/v1/chat/completions` | OpenAI Chat Completions |
| `/v1/responses` | OpenAI Responses |
| `/v1/messages` | Anthropic Messages |
| `/v1beta/models/…:generateContent` | Google Gemini |

Agent 把请求发给网关，网关判断目标供应商"说"的是什么协议：一致就直通，不一致就翻译过去。翻译是双向的，流式输出、工具调用、推理过程都能正常透传。对 Agent 来说，它面对的只是"一个填了 base URL 的 provider"，背后的供应商和账号数量它完全不知道。

任何带 base URL 配置的工具都能直接接进来：

```sh
export OPENAI_BASE_URL=http://127.0.0.1:3425/v1     OPENAI_API_KEY=magpie
export ANTHROPIC_BASE_URL=http://127.0.0.1:3425      ANTHROPIC_API_KEY=magpie
export GOOGLE_GEMINI_BASE_URL=http://127.0.0.1:3425  GEMINI_API_KEY=magpie
```

## 订阅汇成一个池子

magpie 把三类来源统一成一个模型目录，每个模型用 `provider/model` 命名：

- **订阅登录**：Claude、ChatGPT、GitHub Copilot、Gemini、Grok 等，在 magpie 里登录一次，订阅里的模型就出现在所有 Agent 的可选列表里，不需要额外的 API key。
- **按 key 售卖的 Coding Plan**：GLM、Kimi Code、火山方舟、百炼、阶跃星辰等，粘贴 key 即可，内置了大量供应商预设，大多只需填 key 一个字段。
- **按量付费 key 与本地模型**：Ollama、LM Studio 以及任意自建端点。

每个 Agent 想用什么模型，在 magpie 的一张表里点一下就行。magpie 只改写该 Agent 配置文件里"该改的那一个键"，注释、顺序、缩进都原样保留，写入是原子操作。

## 额度用完，自动切下一个

单个订阅的额度有限，多个账号同时订阅同一个供应商的情况也很常见。magpie 的**路由组**（routing group）可以把多个模型、多个账号、甚至多个供应商组合成一个 `group/<id>` 供 Agent 选择：

- 同一供应商的多个账号按轮询或故障转移方式接管，额度用完自动切到下一个。
- 路由组可以跨供应商回退，比如主账号用 Claude Max，用尽后自动落到 GLM Coding Plan，Agent 看不到任何报错。
- `magpie quota` 可以直接查看每个套餐还剩多少额度。

当然，只有一个账号又没建路由组时，没有可切的目标，报错会原样返回给 Agent。

## 方案与终端操作

除了图形界面，magpie 全程可以在终端里完成，还有一个 TUI 把所有功能收进终端：

```sh
magpie provider add deepseek sk-…            # 预设供应商，只填 key
magpie claude deepseek/deepseek-v4-pro       # 让 Claude Code 用 DeepSeek
magpie codex moonshot/kimi-k2.5              # 让 Codex 用 Kimi
magpie group add "Opus anywhere" models=… routing=smart
magpie save work && magpie use work          # 方案：一键切换一组配置
magpie quota                                 # 各套餐剩余额度
```

**方案**（Profile）把所有 Agent 的当前模型配置存成一个名字，比如"省钱""专注"，一键切回整套配置。每个 Agent 还能维护自己的常用模型短名单。

## 部署与集成

- **桌面版**：macOS 12+，下载约 50 MB，基于系统 WebView，没有 Electron、没有额外运行时。也支持 Linux。
- **Docker**：官方镜像 `ghcr.io/yetone/magpie`（amd64 / arm64），可以在服务器或 NAS 上跑，网关为其他电脑上的 Agent 提供服务，供应商配置和订阅登录走网页完成。容器外访问需要配置网关 key。
- **用量统计**：每个 Agent、每个模型的 token 数、缓存命中和成本，按网关流量记录。
- **集成**：自带从 Claude Code 的 `settings.json` 和 Codex 的 `config.toml` 导入已有 provider 的功能，读而不改。

两点细节值得留意：magpie 从不从 shell 环境变量里读取 API key，"你加了什么就用什么"；另外它按 Agent 逐个改写配置，而不是把 Agent 重定向到某个中心配置，所以每个 Agent 的配置文件始终可以脱离 magpie 独立工作。

## 小结

magpie 的定位不是再造一个 Agent，也不是又一层代理转发，而是把"订阅和账号"这一层抽出来统一管理：模型池、路由切换、配置写入、额度与成本，全收在一个应用里。用多个 AI 工具、手上又有多个订阅或 Coding Plan 的话，它能把这些资源真正用起来。

> 名称与 Apache Magpie（一款 Java 项目配置工具）无关，官网有明确声明。
