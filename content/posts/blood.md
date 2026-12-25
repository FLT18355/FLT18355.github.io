---
title: "Blood：OpenCode 开发方推出的新系统语言"
date: 2026-12-25T21:10:00+08:00
draft: false
tags: ["Blood", "编程语言", "Anomaly", "AI 工具"]
categories: ["编程语言"]
summary: "Blood 是 OpenCode 的开发方 Anomaly 于 2026 年 12 月 22 日开源的系统编程语言：编译期所有权检查、无垃圾回收、无生命周期标注，函数在签名里直接声明用到的服务和可能抛出的错误。编译器自托管、支持毫秒级增量检查。这篇文章整理它的来历、核心特性、性能与社区反响。"
---

2026 年，"为 AI agent 设计"的开发工具已经不是新鲜词，但 **Blood** 有点特别：它出自 Anomaly——也就是 OpenCode AI 编程代理的开发方。一门语言和它的"目标用户"（coding agent）来自同一家公司，设计前提从第一天起就是"大多数代码由 agent 写、人来把关"。它于 12 月 22 日以 MIT 协议开源，可编译到原生代码和 WebAssembly，无垃圾回收，编译器本身也用 Blood 编写。目前仍处于早期 pre-alpha 阶段。

官网：<https://blood-lang.org/>，仓库在 [GitHub](https://github.com/anomalyco/blood)，还有一份中文 README。

{{< btn href="https://blood-lang.org/" label="Blood 官网" >}}
{{< btn href="https://github.com/anomalyco/blood" label="GitHub 仓库" >}}

## 为什么是 OpenCode 开发方做的语言

关键人物是 Kit Langton，OpenCode 的作者。他 11 月初在 X 上宣布"我在做一门叫 blood 的编程语言"，目标清单相当激进：比 Rust 快、强大的类型系统、effect 系统、元编程、零成本 worktree，还放话要在半年内把 Anomaly 的大部分软件重写成 Blood。

第一版编译器是用 Rust 写的，在 agent 群的协助下 12 小时从零走到能跑。但几周后，agent 群反而"压垮"了它：Langton 用"ground to a halt"（锈住、停转）来形容 Rust 版编译器在持续堆叠代码后的构建测试循环，称其变成了"一锅几乎无法穿透的汤"。团队的解法是把编译器本身用 Blood 重写，语言由此实现自托管，Langton 说"飞轮开始转起来了"。他也坦承，很难把新语言带来的提速和模型能力本身的进步分开。

背后还有一条设计逻辑：agent 写代码很快，但检查、测试、编译的等待时间是瓶颈——等得越短，能尝试的迭代就越多。所以"类型检查要快"在 Blood 里是核心目标，而不是边角料。

## 语言特性

### 没有生命周期标注的内存安全

和 Rust 一样，靠编译期的所有权与借用检查管理内存，没有 GC。区别在于不需要手动写生命周期标注：编译器直接追踪值的引用去向，移动之后再使用会报 `use_after_move`，并建议显式 `.clone()`。复制永远是显式的。

### 类型化 effect：函数写清楚"它碰了什么"

这是 Blood 最有辨识度的特性。函数签名里可以带两段子句：`needs` 列出它用到的服务（文件系统、时钟、标准输出……），`fails` 列出可能抛出的错误类型。编译器在编译期解析服务调用，默认没有运行时开销；测试里则用 `provide` 把真实服务换成替身。官方示例：

```blood
fn page_size() -> u64 needs { std.sys.Fs } {
    let text = std.sys.Fs.read_text("page_size.txt") ?? ""
    std.num.parse_u64(text.trim()) ?? 25
}

test "read the page size from a file" {
    provide { std.sys.MemFs } {
        std.sys.write_text("page_size.txt", "50\n")?
        assert page_size() == 50
    }
}
```

错误处理上，`?` 把失败向上传播，`??` 给失败兜底一个默认值，`try { ... } catch { E => ... }` 要求对每个已声明的错误变体做穷尽处理。官方另一个示例同时依赖两个服务：

```blood
fn save_note(path: str, body: [u8]) -> u64
    needs { std.sys.Fs, std.sys.Clock }
    fails { std.sys.IoError } {
    let ts = std.sys.Clock.now()
    std.sys.Fs.write_atomic(path, body)?
    ts
}
```

### 没有 import

Blood 没有导入机制：命名空间是点分路径（如 `std.sys.Fs`），用到什么就写全路径；标准库里标了 `@prelude` 的可以直接裸名引用。测试就写在代码同一个文件里，不需要单独的测试目录或测试框架。

### 精炼类型与内建模型检查

类型可以携带"允许值的范围"，由编译器在编译期证明，比如把"月份"定义成 1 到 12 的无符号整数。它还内建模型检查（model checking）：描述系统行为和应当成立的不变量后，检查器会枚举有限模型的所有可达状态；条件不成立时，给出导致失败的最短操作序列。性质测试（`verify.property`）支持 shrinking，失败时自动缩放到最小复现用例。

### 毫秒级的增量检查

编译器是"定义寻址"的：类型检查、所有权验证和相关测试只在受影响的定义变化时重新运行，结果直接复用。在自身 360 万行的代码库里，检查一处编译器函数的单行改动约 0.2 秒。测试机制也借鉴了 Unison：只有"结果可能发生变化"的测试才会重跑。有评测者实测：不改什么就不重跑什么，加注释零成本，撤销编辑也全部命中缓存；唯一差异是函数改名时，Blood 会重跑用到它的测试，而 Unison 因为名字不参与指纹，一条都不用跑。

## 工具链、性能与发布节奏

一个 `blood` 命令收齐所有功能：new、check、test、build、run、lint、bench、包管理，还内建语言服务器；编辑器支持 VS Code、Zed、Neovim、Sublime Text。目标平台包括 macOS 15+（arm64）、Linux x86-64 / arm64、Windows（实验性）、WebAssembly、iOS 和 Android，原生目标走 Clang/LLVM。

官方仓库里已经用 Blood 写好了五个命令行工具：`bgrep`（对标 ripgrep 的搜索）、`bfd`、`bdu`、`bjq`、`bawk`。基准测试称 `bgrep` 单线程跑在每一项搜索上都快过 ripgrep 14.1——不过这是项目自测数据，社区对基准口径有保留，见下文。

| 日期 | 事件 |
| --- | --- |
| 11 月 7 日 | Langton 在 X 上宣布做这门语言 |
| 12 月 11 日 | 第一个公开程序 `bgrep` 释出 |
| 12 月 22 日 | v0.0.19 开源，编译器与标准库同步放出（MIT） |
| 12 月 23 日 | v0.0.20 / v0.0.21（加入实验性 Windows 构建） |
| 12 月 24 日 | v0.0.22，仓库 12 天收获 8000+ stars |

发布当天就有社区成员把 Doom 第一集移植成了 34KB 的 WebAssembly 引擎；还有人发布了 52KB 的游戏、一个在多数操作上快过 Rust 原版的 B-tree，以及把 1997 年的游戏《Blood》用 Blood 重写（撞名了）。

## 社区反响

开源当天就上了 Hacker News 头条，三百多条评论，情绪大约四成正面、两成半保留、三成半怀疑。

赞的点：

- 语法可读，被形容为"低配版 Kotlin / Swift 的味道"；
- effect 系统把依赖关系显式化，测试替换服务的方式很干净；
- 毫秒级类型检查对 agent 的"改—查—试"循环是实打实的体验改善，这条获得了不少认同。

质疑的点：

- 360 万行代码基本由 agent 产出，"没有人完整读过、更别想审计"，质量和安全性存疑；
- 自托管意味着第一次构建要信任一个 49MB 的引导二进制，官方没有提供从 C 重新引导的路径；Windows 工具链还要下载好几个 GB；
- 性能宣传缺少技术解释，基准工作负载容易被"作弊"放大——ripgrep 的作者 burntsushi 本人就在评论区指出：把线程数固定为 1，谁都能做出"比 ripgrep 快"的测量；
- 名字"Blood"本身劝退了一部分人，而名字由来至今没有官方说法。

贡献方式上，目前只欢迎 bug 报告，不接受外部 PR。

## 小结

Blood 的自我定位是一句很口语化的标语："a stupidly fast language for building anything"。它的 agent 优先设计贯彻得很彻底：工具链自带 200 多行的 `SKILL.md` 和标准库的机器可读签名文件，`blood new` 生成的项目里连 `AGENTS.md` 都替你写好——提示 coding agent 先跑 `blood guide`、每次改完都要 check 和 test；诊断信息也直接点名"该怎么修"。它可能是第一批"为 agent 时代系统设计"的语言里，完成度最高的一个。

但也要记住它自己挂着的警告：早期 pre-alpha，1.0 之前随时破坏兼容；所有权检查器仍有已知缺口，加密与 TLS 未审计，别用于生产环境。现在的正确姿势是去玩、去写小项目，把真东西等它长大。
