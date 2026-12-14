# Open Math Model Agent

[English](README.md) | **简体中文** | [产品网站](https://mathemodel.com/)

Open Math Model Agent 是一个本地优先的数学建模工作台。用户提供问题和相关材料后，Agent 可以完成问题分析、模型建立与实验、论文写作、结果验证，并交付最终 PDF。

**TB-MathModel · 修正前 17 题**　**deepseek-1214 · M** 得分最高，为 **64.65/100**，比同题最高的官方对照 Claude Code + Fable 5.1（62.54）高 2.11 分。

<picture>
  <source media="(max-width: 680px)" srcset="docs/tb-mathmodel/model-cost.zh-CN.small.svg">
  <img src="docs/tb-mathmodel/model-cost.zh-CN.svg" alt="修正前 17 题 · D → M · deepseek-1017 62.53 → 64.03 · deepseek-1214 63.63 → 64.65 · GPT-6.3 Astra High 60.43 → 60.85 · OpenCode 1017 60.16 → 1214† 58.42" width="100%">
</picture>

**修正后 15 题**　我们复跑的 **OpenCode + deepseek-1017** 以 **67.58/100** 居首。自研框架中，**GPT-6.3 Astra High · M** 得分最高，为 **67.02/100**，比同题最高的上游对照 Codex + GPT-5.5 xhigh（63.71）高 3.32 分。

<picture>
  <source media="(max-width: 680px)" srcset="docs/tb-mathmodel/model-cost-adjusted.zh-CN.small.svg">
  <img src="docs/tb-mathmodel/model-cost-adjusted.zh-CN.svg" alt="修正后 15 题 · D → M · deepseek-1017 61.95 → 63.64 · deepseek-1214 64.91 → 66.07 · GPT-6.3 Astra High 66.55 → 67.02 · OpenCode 1017 67.58 → 1214† 63.27" width="100%">
</picture>

\* 来源 · [Terminal-Bench Math Modeling](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650#leaderboard) 的[逐题分数](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/multi-oracle-eval.json)用于灰色对照。彩色为我们实测，含 OpenCode 复跑。D 为主解，M 复用主解并与独立解匿名盲选。

† **OpenCode · 1214**　绿色实线连接 OpenCode 在 deepseek-1017 和 deepseek-1214 上的两次实测。1214 采用仅更正文件名后的复评分。原始提交中，作物种植和七鳃鳗因文件名不符均计零。我们只重命名了两份 JSON 副本，未修改内容或重新调用模型。17 题均分从 **52.58** 变为 **58.42**。15 题已排除七鳃鳗，仅种植题影响均分，从 **58.98** 变为 **63.27**。OpenCode · 1017 仍按原始提交计分。

**为什么剔除这两题？**　我们在查看原始成绩后做了这项敏感性分析。所有模型都用相同的 15 题重算均分和每题费用。上游完整榜单仍为 18 题。

- **[七鳃鳗（美赛 2024 A）](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650/oracle-multi/mcm-2024-a-lamprey)**　评分器只看稳定性提升的百分比，提升越大得分越高。参考论文分别用方差、波动幅度或综合指数衡量稳定性，同样的百分比可能代表不同的生态变化。
- **[网球动量（美赛 2024 C）](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650/oracle-multi/mcm-2024-c-tennis-momentum)**　逐分检验和整盘检验可能得出不同结论，评分器只看是否支持动量。11 篇参考论文中有 10 篇支持、1 篇不支持，两种答案分别得 90.91 和 9.09 分，仅这一题就能让 17 题均分相差 4.81 分。

我们按运行日期和 [DeepSeek 更新日志](https://api-docs.deepseek.com/zh-cn/updates/)标注版本。12 月 11–13 日的实测使用 `deepseek-1017`，12 月 14 日官方切换到 1214。API 回执只显示 `deepseek-flash`。

## Motivation

做一道数学建模题，中途常常要改假设、重跑实验。隔几天回到论文，可能还得翻聊天、脚本和数据，才能弄清一张图是哪次跑出来的，改过的假设又影响了哪些结论。

我想把这些东西放在同一个工作区里。写论文时，可以顺着一个结论查回原始数据、代码和当时的决定。交付前再做一轮独立核验，发现证据接不上的地方，还来得及改。

<p align="center">
  <a href="https://mathemodel.com/"><img src="docs/screenshots/mathemodel-landing.jpg" alt="MATHEMODEL 英文首页" width="100%"></a>
</p>

<p align="center">
  <img src="docs/screenshots/mathemodel-benchmark.jpg" alt="Agent Harness Benchmark 与消融实验" width="49%">
  <img src="docs/screenshots/mathemodel-workspace.jpg" alt="MATHEMODEL 建模工作台" width="49%">
</p>

可以访问 **[mathemodel.com](https://mathemodel.com/)** 体验在线版本，也可以按照下方说明在本机运行完整工作区。

## 主要功能

- 集中展示建模任务、材料、关键决策、执行进度和交付物的对话工作区。
- 支持导入 PDF、Word、Excel、CSV、Markdown、文本和图片材料。
- 主 Agent 可以委派 Sub-agent，协作完成建模、代码实验、研究和写作。
- 独立验证 Agent 会在交付前检查候选结果，并提供证据和修订意见。
- 支持中断与继续会话、中英文界面、上下文检查以及 Token 和费用统计。

## 工作流程

```mermaid
flowchart LR
    UI["工作台 :8765"] --> API["Dashboard Server"]
    API --> Lead["统一主 Agent"]
    Lead -->|"直接回复"| Chat["普通对话"]
    Lead -->|"ingest_problem"| Intake["problem.md / data / assets"]
    Lead <--> Subs["Sub-agents"]
    Lead --> Tools["代码 / 文件 / 搜索 / 论文工具"]
    Lead --> Verifier["独立验证 Agent"]
    Verifier -->|"REVISE"| Lead
    Verifier -->|"PASS"| Delivery["LaTeX / PDF 交付"]
    API --> Workspace["workspace/ 会话状态与产物"]
    Lead --> Recorder["Context Recorder"]
    Subs --> Recorder
    Verifier --> Recorder
    Recorder --> Inspector["Context Inspector :8766"]
```

## Agent 核心能力

### 异步 Lead/Sub-agent 协作

`spawn_subagent` 会在后台启动一个边界明确的子任务并立即返回任务句柄。相互独立的建模、编程、检索和仿真任务可以在隔离的 Agent 上下文中并发运行；Sub-agent 只通过 `results/`、`figures/`、`src/` 等持久化文件与 Lead Agent 共享结果。

Lead Agent 不需要等待最慢的 Sub-agent。`collect_subagent_results(mode="first_completed")` 会在第一份新结果完成后立即返回，同时列出其他仍在运行的 Sub-agent 及其任务。Lead Agent 可以先检查结果、更新 Plan 或继续集成，剩余任务则保持后台运行；只有最终汇总与交付前才要求使用 `all_completed` 收齐全部结果。这样既实现异步推进，也不会把各个 Sub-agent 的调试轨迹塞入 Lead Agent 上下文。

### 持久化 Todo Plan 与决策状态

建模 Plan 是保存在 `plan.json` 中的结构化 Todo List，同时生成便于用户查看的 `plan.md`。`plan_write` 用于创建或重构任务列表，`set_task_status` 可以原子地更新单个任务，不需要 Agent 每次重写整个 Plan。重要假设、放弃的方法和关键决策会追加到 `decisions.md`，从而在上下文压缩或会话中断后继续保留。

这里需要区分两种状态：Plan 本身是可以更新的实时任务状态；当 Plan 变化时，系统不会回头修改模型历史消息，而是通过新的 Working Memory 快照传播最新状态。

### Append-only Working Memory 协议

在 `append_only` 模式中，第二条 System Message 是固定不变的 Working Memory Protocol，用于约定后续 Memory 的格式和解释方式。当持久化 Plan、Decision Log、结果索引或图表索引发生变化时，运行时会计算状态摘要，并在对话末尾追加一条带版本号的完整 Working Memory 快照。已经存在的 Protocol 和历史快照永远不会被修改，也不会在尚未闭合的 Tool Call/Tool Result 中间插入 Memory。

每条快照记录 Epoch、Version、SHA-256 摘要及其替代的旧版本；发生上下文压缩时进入新的 Epoch，并重新生成一条完整快照。这套设计一方面让中断恢复只需要读取最高版本快照，另一方面让请求前缀尽量保持稳定，从而提高服务端 Cache Hit。当前 2023 MCM A 实验中，Append-only Memory 的 Cache Hit Rate 为 88.8%，Replace 模式为 79.6%。完整协议见 [`docs/working-memory-protocol.md`](docs/working-memory-protocol.md)。

### 长时间工具的存活检测与异常恢复

模型 API 请求和工具执行都会每 30 秒写入一次持久化 Heartbeat，但 Heartbeat 不会作为消息加入模型上下文。Dashboard 使用 5 分钟的无活动阈值判断失联任务；只要运行线程仍然存在，或者 Heartbeat 仍在更新，即使计算持续数小时，也会保持 `running` 状态。

`run_code` 的单次最长执行时间为 7,200 秒。Docker 容器内部会执行 Wall-clock Timeout，主机侧同时每 0.25 秒检查进程状态和共享停止信号。发生超时或用户停止时，系统会同时终止主机进程组和对应容器，并把 `exit_code`、`timed_out`、执行时间、stdout/stderr 尾部以及完整日志路径作为普通 Tool Result 返回。正常工具超时不会把整轮会话标记为异常，Lead Agent 仍然可以分析失败原因并选择其他方法；未捕获的工具异常也会被转换成明确的错误结果，而不是直接让 Agent Loop 崩溃。

Session 会在每次模型请求之前以及每批 Tool Result 完成后持久化。如果 Dashboard 进程或电脑完全故障，正在执行的 Agent 无法凭空继续运行，但服务重新启动时会识别失去 Worker 的会话，只清理由该会话标签标识的 Docker 容器，并保留最后一个持久化边界供用户继续会话。

### 面向证据的论文交付与独立验证

论文引用的计算结果会写入结构化 `results/` 文件，最终可复现源码保存在 `src/`，图表与 LaTeX 内容继续关联这些产物。交付前可以由独立 Verification Agent 检查原始题目、源码、数值结果、图表和候选论文；验证不通过时，将结构化证据和修改意见返回 Lead Agent 继续修订，而不是直接接受模型的自我评价。

## 环境要求

- Python 3.11 或更高版本
- Docker Desktop，用于隔离执行 Agent 生成的代码
- [Tectonic](https://tectonic-typesetting.github.io/)，用于把 LaTeX 论文编译为 PDF
- Node.js 20+ 与 pnpm，仅在修改前端源码时需要；仓库已经包含编译后的静态页面

## 快速开始

### 1. 克隆与安装

```bash
git clone git@github.com:patrlean/open-math-model-agent.git
cd open-math-model-agent

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

在 `.env` 中至少填写一个模型服务的 API Key。默认配置使用 DeepSeek：

```dotenv
DEEPSEEK_API_KEY=your_api_key
```

### 2. 构建代码执行沙箱

```bash
docker build -t mathmodel-sandbox:latest mathmodel/sandbox
```

沙箱默认禁用网络，并对 Agent 运行的建模代码设置资源限制。

### 3. 启动主工作台

```bash
source .venv/bin/activate
python -m mathmodel.dashboard.server --port 8765
```

打开 [http://127.0.0.1:8765](http://127.0.0.1:8765)。

### 4. 启动上下文检查后台

在另一个终端运行：

```bash
source .venv/bin/activate
python -m mathmodel.context_inspector.server --port 8766
```

打开 [http://127.0.0.1:8766](http://127.0.0.1:8766)。该页面会显示模型实际接收的上下文，并按以下类别整理：

1. System Prompt
2. Working Memory Protocol 与带版本号的快照
3. Available Tool Definitions
4. User Input
5. Assistant Response / Tool Call / Tool Result

上下文日志可能包含完整题目、用户输入、工具参数和模型回复，请把它当作敏感数据，不要公开分享。

默认的 `append_only` Working Memory 模式会保留不可变协议，并只在持久状态变化时追加完整快照。协议详见
[`docs/working-memory-protocol.md`](docs/working-memory-protocol.md)；如需旧机制对照组，可设置
`context.working_memory_mode: replace`。

## 模型服务

可以在网页左下角的“设置”中配置服务商、Base URL 和 API Key；DeepSeek 的 Flash/Pro 模型与 Low/High/Max 思考强度在发送按钮旁切换。密钥写入本机 `.env`，服务商元数据写入 `.provider-settings.json`；这两个本地配置均不会提交到 Git。

| 服务商 | 默认模型 | 默认 Base URL | 环境变量 |
| --- | --- | --- | --- |
| DeepSeek | `deepseek-v4-flash`（默认）/ `deepseek-v4-pro` | `https://api.deepseek.com` | `DEEPSEEK_API_KEY` |
| Kimi | `kimi-k2.6` | `https://api.moonshot.cn/v1` | `KIMI_API_KEY` |
| MiniMax | `MiniMax-M2.7` | `https://api.minimaxi.com/v1` | `MINIMAX_API_KEY` |
| OpenAI-compatible | 自定义 | 自定义 | `OPENAI_COMPATIBLE_API_KEY` |

联网检索默认优先使用 Brave Search；配置 `BRAVE_SEARCH_API_KEY` 后启用。未配置时会回退到 DuckDuckGo HTML 搜索。

图片材料由主 Agent 的 `describe_image` 工具调用 `kimi-k3` 识别。请配置
`MOONSHOT_API_KEY`；Kimi 的缓存命中输入、缓存未命中输入、输出 token 和人民币费用
都会计入会话用量与修改预算。模型及调用上限可在 `config.yaml` 的 `vision` 段配置。

## 输入材料与会话产物

每个建模会话都有独立的工作区：

```text
workspace/<conversation-id>/
├── problem.md
├── data/
├── assets/
├── figures/
├── results/
├── paper/
│   ├── main.tex
│   └── main.pdf
├── events.jsonl
├── context_requests.jsonl
└── session_state.json
```

- PDF 中的文字会被提取，内嵌图片会保存到 `assets/`。
- Excel 工作表会规范化为 CSV，供 Agent 和代码沙箱读取。
- 图片材料目前会原样保存，但文字模型不会自动理解图片内容；需要时应增加 OCR 或视觉处理器。
- `workspace/` 包含本地会话、原始材料和生成产物，已在 `.gitignore` 中排除。

## 配置

全局默认值位于 [`config.yaml`](config.yaml)：

| 配置块 | 用途 |
| --- | --- |
| `provider` / `model` / `base_url` | 默认模型服务 |
| `context` | 上下文压缩阈值与 Token 来源 |
| `pricing` | 缓存输入、非缓存输入和输出的单价 |
| `web_search` | 搜索提供方、结果数量与超时 |
| `verification` | 是否验证、最大验证轮数、验证与修订步数 |
| `paper` | 目标页数、可接受页数、摘要和公式要求 |
| `sandbox` | 代码执行后端 |

默认论文目标为 20 页，可接受范围为 17–20 页。页面设置中的会话级参数会覆盖全局默认值。

## 前端开发

前端源码位于 `mathmodel/dashboard/frontend/`，包含主工作台和 Context Inspector 两个入口：

```bash
corepack enable
pnpm --dir mathmodel/dashboard/frontend install --frozen-lockfile
pnpm --dir mathmodel/dashboard/frontend build
pnpm --dir mathmodel/dashboard/frontend exec vite build --config vite.experiment.config.ts
```

第一条构建命令生成主工作台与 Context Inspector，第二条生成独立的 Experimental Inspector；两者都会把静态资源写入 `mathmodel/dashboard/static/`，再由对应的 Python 服务直接提供。

本地开发服务器：

```bash
pnpm --dir mathmodel/dashboard/frontend dev
```

## 独立 Benchmark 实验

实验入口不需要启动 `localhost:8765`，并且每次提交都会冻结当前后端源码、运行配置和 benchmark 输入。已经开始的实验会继续使用自己的快照；修改 Agent 后可以立即提交下一轮，两轮互不影响。

先检查每道题的 `problem/` 目录都有材料：

```bash
./.venv/bin/python -m mathmodel.experiment cases
```

提交固定 benchmark 中的全部题目（默认同一道题的两次运行并行、主 Agent 200 步、关闭内置验证以便后续交给外部评分器）：

```bash
./.venv/bin/python -m mathmodel.experiment submit --label before-prompt-change
```

修改 Agent 后可以立刻再次提交：

```bash
./.venv/bin/python -m mathmodel.experiment submit --label after-prompt-change
```

提交命令会立即返回实验 ID。查看实验列表、状态和单题实时日志：

```bash
./.venv/bin/python -m mathmodel.experiment list
./.venv/bin/python -m mathmodel.experiment status <experiment-id>
./.venv/bin/python -m mathmodel.experiment logs <experiment-id> --case 2023MCM_A-run-1 --follow
```

默认情况下，每道 benchmark 题目会进行两次完全独立且并行的运行，分别保存在 `<case>-run-1` 和 `<case>-run-2`；两次运行拥有各自的 workspace、进程、日志和产物。默认两个 Worker 会先同时执行第一道题的两遍，再同时执行下一道题的两遍。实验保存在 `experiments/<experiment-id>/`。`manifest.json` 记录 Git 版本、工作区是否有未提交改动、源码哈希、模型配置和各次运行状态；每次运行的 `workspace/` 保存论文、结果、图表、完整 `events.jsonl`、模型请求上下文和最终摘要。若希望把内置验证也纳入实验，可在提交时增加 `--with-verification`。

需要冻结另一份实验配置时使用 `--config path/to/config.yaml`；需要控制运行单元并行数时使用 `--max-workers 1`（串行）或其他正整数。特殊情况下可以用 `--repetitions N` 调整每道题的独立运行次数，默认值为 2。

## TB-MathModel 数值评测

| 我们实测 · High | D 均分 | M 均分 | 增益 | M 胜/平/负 | D → M 总费用 |
|---|---:|---:|---:|---:|---:|
| deepseek-1017 | 62.53 | 64.03 | +1.49 | 1/16/0 | ¥12.39 → ¥17.58 |
| deepseek-1214 | 63.63 | 64.65 | +1.02 | 2/14/1 | ¥8.11 → ¥12.65 |
| GPT-6.3 Astra | 60.43 | 60.85 | +0.42 | 3/13/1 | $40.06 → $76.68 |

从 1017 到 1214，D 的均分变化为 **+1.10**，M 为 **+0.63**。M 的生成次数减少 29.11%，总 token 减少 45.24%，估算费用降低 28.04%。图中 1017 的 D 取自原始记录的第二轮 D2，与对应的 M 共用主解。Astra 的 M 复用了原 17 份 D 提交，得分提高 0.42 分，费用增加 91.43%。

| 12 月 14 日新增 | 均分 | 可评分 | 生成次数 | 总 token | 总费用 |
|---|---:|---:|---:|---:|---:|
| [deepseek-1214 · D](docs/tb-mathmodel/flash-1214-d.csv) | 63.6297 | 17/17 | 842 | 66,256,888 | CNY 8.1118 |
| [deepseek-1214 · M](docs/tb-mathmodel/flash-1214-m.csv) | 64.6528 | 17/17 | 1,288 | 78,241,885 | CNY 12.6509 |
| [GPT-6.3 Astra High · M](docs/tb-mathmodel/astra-m.csv) | 60.8467 | 17/17 | 1,220 | 29,089,540 | USD 76.6830 |

每组模型都用 High。独立解从题面和原始数据起步，最多 26 步。评委最多用 6 步查验两份匿名方案，全程看不到参考答案和得分。缺少第二份合格提交或无法明确选择时保留 D。1214 有 17 份有效独立解，采用 4 份。无创产前检测题在 6 步内没有明确选择，保留了 D。Astra 的 17 份独立解中采用 9 份，只有 4 题改变得分。

与官方公布的 Claude Code + Fable 5.1 相比，1214 的 M 为 **6 胜、6 平、5 负**。每次剔除一道题重算，平均领先幅度在 0.29 到 3.78 分之间。与官方 OpenCode + Flash 比，均分高 7.21 分。

M 已含 D 的用量。费用按成功回执估算，未计无提交的失败尝试。1214 的台阶磨损题在主解第 10 步断流，沿用已保存的有效提交，缺少一笔用量回执。不同模型和预算各采样一次，无法把差异单独归因于模型升级。

### 首批实验与官方对照

**首批 13 组中，完整上下文加独立建模盲选（M）得分最高。** 11 题按时拿到了独立生成的第二份方案。评分前匿名比较，最终有 3 题改用第二份方案，其余保留主解。M 的估算费用为 ¥17.58，约为我们复跑 OpenCode（¥5.60）的 3.14 倍。

<picture>
  <source media="(max-width: 680px)" srcset="docs/tb-mathmodel/task-scores.zh-CN.small.svg">
  <img src="docs/tb-mathmodel/task-scores.zh-CN.svg" alt="我们实测的 M 与 TB-MathModel 官方的 Claude Code 比较，结果为 5 胜、6 平、6 负。七鳃鳗题低 57.05 分，网球题高 81.82 分。" width="100%">
</picture>

M 对 Claude Code + Fable 5.1 的平均优势是 **1.49 分**。网球题贡献最大，去掉它后 M 低 3.53 分。这里采用[官方至少有两篇参考论文的 17 题子集](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/multimodal-multi-oracle-2023-2025.md#aggregation-sensitivity)，模型和计算预算有差异，不能据此推断 18 题总榜名次。

<picture>
  <source media="(max-width: 680px)" srcset="docs/tb-mathmodel/experiments.zh-CN.small.svg">
  <img src="docs/tb-mathmodel/experiments.zh-CN.svg" alt="各组均为我们实测。A 到 D1 的均分从 53.96 提升到 60.11。同轮 D2 与 M 分别为 62.53 和 64.03 分，费用分别为 12.39 和 17.58 元。" width="100%">
</picture>

D1 和 D2 是相同配置的两次运行。M 相对同轮单主解 D2 的提分全部来自奥运奖牌题，费用增加 **41.94%**。

<details>
<summary>两次 OpenCode 逐题对比 · 我们复跑 60.16，官方同题 57.44</summary>

<picture>
  <source media="(max-width: 680px)" srcset="docs/tb-mathmodel/opencode.zh-CN.small.svg">
  <img src="docs/tb-mathmodel/opencode.zh-CN.svg" alt="同一组 17 题，我们复跑的 OpenCode 1.19.6 + deepseek-1017 High 得 60.16 分，TB-MathModel 官方 OpenCode + DeepSeek V4.1 Flash 得 57.44 分。复跑 7 胜、7 平、3 负。" width="100%">
</picture>

我们复跑的 OpenCode 1.19.6 得 **60.16 分**，[TB-MathModel 官方同题结果](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/multimodal-multi-oracle-2023-2025.md#aggregation-sensitivity)为 **57.44 分**。复跑中，七鳃鳗题因文件名有误记 0 分，仍计入 17 题均值。两次运行的环境细节、模型版本和采样过程未逐项对齐，无法把 2.72 分的差距归因于某个单独因素。

</details>

<details>
<summary>同一 D 框架逐题对比 · 我们实测 GPT-6.3 Astra High 60.43，deepseek-1017 High 62.53</summary>

<picture>
  <source media="(max-width: 680px)" srcset="docs/tb-mathmodel/astra.zh-CN.small.svg">
  <img src="docs/tb-mathmodel/astra.zh-CN.svg" alt="我们在同一 D 框架下实测 17 题，GPT-6.3 Astra High 均分 60.43，deepseek-1017 High（D2）均分 62.53。Astra 5 胜、7 平、5 负。" width="100%">
</picture>

我们用 D 框架实测的 **GPT-6.3 Astra High 得 60.43 分**。TB-MathModel 官方的 **Codex + GPT-6 Astra 得 59.20 分**。两组的框架和模型标识都不同，1.23 分的差距不能单独归因于框架。

同用 D 框架，Astra 比 deepseek-1017 High（D2）低 **2.10 分**。两者各赢 5 题，另有 7 题打平。Astra 在网球题落后 81.82 分，在多波束测线题领先 40.95 分。

</details>

<details>
<summary>查看 5 组公开对照、13 组本地实验与费用明细</summary>

<picture>
  <source media="(max-width: 680px)" srcset="docs/tb-mathmodel/comparison.zh-CN.small.svg">
  <img src="docs/tb-mathmodel/comparison.zh-CN.svg" alt="我们实测 M + deepseek-1017 High 64.03 分，D + GPT-6.3 Astra High 60.43 分，OpenCode 1.19.6 + deepseek-1017 High 60.16 分。TB-MathModel 官方同题成绩为 Claude Code 62.54，Codex + GPT-6 Astra 59.20，OpenCode Flash 57.44，Codex GPT-5.5 57.38，OpenCode Flash Max 50.94。" width="100%">
</picture>

| 来源 | 框架与模型 | 同题均分 | M 领先分数 |
|---|---|---:|---:|
| 我们实测 | **Open Math Model Agent · M + deepseek-1017 High** | **64.03** | — |
| TB-MathModel 官方 | Claude Code + Fable 5.1 | 62.54 | +1.49 |
| 我们实测 | Open Math Model Agent · D + GPT-6.3 Astra High | 60.43 | +3.60 |
| 我们实测 | OpenCode 1.19.6 + deepseek-1017 High | 60.16 | +3.86 |
| TB-MathModel 官方 | Codex + GPT-6 Astra | 59.20 | +4.82 |
| TB-MathModel 官方 | OpenCode + DeepSeek V4.1 Flash | 57.44 | +6.58 |
| TB-MathModel 官方 | Codex + GPT-5.5 xhigh | 57.38 | +6.65 |
| TB-MathModel 官方 | OpenCode + DeepSeek V4.1 Flash (max) | 50.94 | +13.09 |

**以下 13 组均为我们实测。** 除 GPT-6.3 Astra High 外，其余 12 组均使用 deepseek-1017 High。上表的三组实测都计入这 13 组。

| 我们实测 | Multi-O | 可评分 | 调用 | 总 token | 估算费用 |
|---|---:|---:|---:|---:|---:|
| A | 53.9612 | 17/17 | 1,258 | 120,013,252 | CNY 11.6467 |
| B | 56.5226 | 17/17 | 1,402 | 128,032,695 | CNY 12.5301 |
| C | 57.1961 | 17/17 | 1,192 | 109,338,085 | CNY 11.1532 |
| D1 | 60.1135 | 17/17 | 1,259 | 120,789,115 | CNY 12.4600 |
| OpenCode | 60.1632 | 16/17 | 705 | 43,927,995 | CNY 5.6029 |
| D1+V | 60.1135 | 17/17 | 1,413 | 123,765,813 | CNY 13.8973 |
| D2 | 62.5321 | 17/17 | 1,321 | 127,426,679 | CNY 12.3858 |
| K | 62.8882 | 17/17 | 1,563 | 105,755,518 | CNY 13.2042 |
| **M** | **64.0259** | 17/17 | 1,817 | 142,875,799 | CNY 17.5801 |
| KM | 63.1829 | 17/17 | 2,059 | 121,235,973 | CNY 18.4732 |
| E | 59.6338 | 17/17 | 1,119 | 95,554,581 | CNY 9.8956 |
| Q | 57.7139 | 17/17 | 1,186 | 106,803,334 | CNY 10.0748 |
| D + GPT-6.3 Astra High | 60.4305 | 17/17 | 719 | 18,602,662 | USD 40.0577 |

部分本地实验复用了相同请求，费用不能相加。[实验记录](docs/tb-mathmodel/README.zh-CN.md)说明了各组改动、失败和计费口径，可用[核算脚本](docs/tb-mathmodel/check.py)从[本地逐题结果](docs/tb-mathmodel/results.csv)和[公开对照分数](docs/tb-mathmodel/published.csv)复算。

</details>

## 实验与消融研究

项目目前包含 11 组已经完成且可由外部 Evaluator 评分的 Agent Harness 实验。主要消融维度包括 Working Memory 组织方式、独立验证、上下文压缩结构、历史推理保留、工具结果外置，以及基于执行 Checkpoint 的分层裁剪。

下表评分**仅包含 2023 MCM A**。这些分数来自项目作者提供的独立 Evaluator 记录，并非由 `manifest.json` 自动生成。每组实验生成两篇独立论文；若同一篇论文接受了多次评分，则先计算该论文的评分均值，再计算两篇论文的实验均值。

| 实验 | 修改或检验的结构 | 结果状态 | 2023 MCM A 得分 |
| --- | --- | --- | ---: |
| 初始 Agent Baseline | 后续 Working Memory 与上下文策略实验之前的初始端到端 Harness | 完成 | 73.75 |
| Append-only Baseline | 更新后的 Lead/Sub-agent Harness；使用 Append-only Working Memory，关闭独立验证 | 完成 | 92.42 |
| Working Memory Replace | 原位置替换可变 Working Memory，而不是追加带版本号的快照 | 完成 | 93.00 |
| With Verification | 在 Append-only Working Memory 基础上启用独立验证与修订闭环 | 完成 | 90.83 |
| Monolithic Summary 256k | 上下文达到 256k 后将较早历史整体总结，并保留最近 10 条消息 | 完成 | 86.50 |
| Split User/Agent Summary 256k | 用户历史保持原文，较早的 Agent 推理与工具活动单独总结 | 完成 | 83.00 |
| Incremental Summary + Preserve Thinking | 增量追加摘要，但仍保留历史推理与工具轨迹 | 完成 | 83.50 |
| Incremental Summary | 只总结本次新增的待压缩轨迹，以增量方式追加摘要并保留最近 10 条消息 | 完成 | 82.75 |
| Externalized Tool Results | 将较大的历史 Tool Result 保存到工作区文件，上下文仅保留引用和短预览 | 完成 | 82.00 |
| Full-context Control | 将压缩阈值提高到 1M Token，作为近似不压缩完整历史的对照 | 完成 | 66.50 |
| Checkpoint + Tool Pruning V2 | 在 166.4k/204.8k 对旧 Tool Result 按可恢复性分级裁剪，在 256k 生成执行 Checkpoint，并保留最近 10 条消息 | 完成 | 88.75 |

<details>
<summary>独立 Evaluator 原始评分记录</summary>

| 实验 | 论文/运行 1 的评分 | 论文/运行 2 的评分 | 实验均分 |
| --- | --- | --- | ---: |
| 初始 Agent Baseline | 77、83 | 63、70.5、69 | 73.75 |
| Append-only Baseline | 88、91.5、95 | 95、92、93 | 92.42 |
| Working Memory Replace | 94 | 92 | 93.00 |
| With Verification | 95、89、88.5 | 93、92.5、87 | 90.83 |
| Monolithic Summary 256k | 86 | 87 | 86.50 |
| Split User/Agent Summary 256k | 84 | 82 | 83.00 |
| Incremental Summary + Preserve Thinking | 84 | 83 | 83.50 |
| Incremental Summary | 82、91.5 | 75、82.5 | 82.75 |
| Externalized Tool Results | 83 | 81 | 82.00 |
| Full-context Control | 57 | 76 | 66.50 |
| Checkpoint + Tool Pruning V2 | 91 | 86.5 | 88.75 |

</details>

### 当前 2023 Benchmark 的主要发现

- Evaluator 对同一篇论文重复评分的合并标准差为 **3.9 分**（相对标准差为 **4.6%**）；11 组实验均分的标准差为 **8.0 分**（相对标准差为 **9.6%**）。Evaluator 噪声不可忽略，但小于当前观察到的 Harness 配置间差异。
- Append-only Working Memory 的 Cache Hit Rate 为 **88.8%**，较 Replace 模式高 9.2 个百分点，同时质量基本持平（92.42 vs. 93.00）。
- Checkpoint + Tool Pruning V2 将两次 2023 运行的累计 API Token 从强 Append-only Baseline 的 63.70M 降至 34.96M，降低 **45.1%**；Evaluator 得分降低 3.67 分，相对下降约 **4.0%**。
- 保留历史推理轨迹会抵消上下文压缩效果：该策略累计消耗 78.26M Token，触发 149 次压缩，Cache Hit Rate 仅为 27.3%。
- 目前不能把独立验证描述为带来确定的因果增益：验证组两篇论文的均分均为 90.83，体现了稳定的 90+ 质量，但实验均分比关闭验证的 Append-only Baseline 低 1.58 分。仍需增加 Benchmark 题目和重复次数，才能可靠估计验证机制的实际效果。

以上比较属于探索性结论，而不是最终排行榜。多数实验仅包含两篇生成论文；部分论文接受过多次评价，另一些只有一次评价；部分历史实验之间还存在源码快照变化。每组本地 `experiments/<experiment-id>/manifest.json` 中冻结的源码哈希和运行配置才是权威的追溯记录。实验工作区与模型日志可能包含 Benchmark 材料，因此不会随仓库公开发布。

### Experimental Inspector

启动独立、只读的实验可视化页面：

```bash
./.venv/bin/python -m mathmodel.experimental_inspector.server --port 8767
```

打开 [http://127.0.0.1:8767](http://127.0.0.1:8767)。页面会实时显示实验与两道题状态、Agent 时间线、工具调用、Token 用量、计划、决策、产物、控制台日志，并把 Main Agent 和各个 Sub-agent 的 Context 请求分别汇总展示。Inspector 只读取 `experiments/`，不会启动、停止或修改实验。

Benchmark 目录约定如下；可在 case 根目录放置可选的 `task.md` 覆盖默认实验指令：

```text
benchmark-v1/
├── first-case/
│   ├── task.md            # optional
│   └── problem/           # PDF / Word / Excel / CSV / text / images
└── second-case/
    └── problem/
```

## 检查与回归测试

项目在 `scripts/` 中保留了可直接运行的回归检查；它们是项目测试的一部分，不应加入 `.gitignore`。

```bash
python -m compileall -q mathmodel scripts
python -m scripts.check_ingest
python -m scripts.check_context
python -m scripts.check_context_inspector
python -m scripts.check_competition_paper_profiles
python -m scripts.check_experiment_runner
python -m scripts.check_experimental_inspector
python -m scripts.check_dashboard_conversations
python -m scripts.check_dashboard_interrupt_resume
python -m scripts.check_edit_paragraph
python -m scripts.check_verification_gate
python -m scripts.check_provider_switching
python -m scripts.check_usage_accounting
python -m scripts.check_latex
python -m scripts.check_sandbox
pnpm --dir mathmodel/dashboard/frontend build
```

部分检查需要 Docker、Tectonic 或有效的模型 API Key。

## 更新日志

### 尚未发布

- 增加中英文界面，并将英文设置为默认语言。
- 增加中英文项目文档和 README 语言切换入口。
- 项目采用 Apache License 2.0 开源许可证。
- 增加可持久化的比赛页数档案：国赛目标 20 页，美赛目标 25 页并验收 24–25 页。
- 补充 11 组已完成 Harness 实验、2023 MCM A 外部评分记录及上下文管理消融结论。
- 将异步 Sub-agent 回收、持久化 Plan、Append-only Working Memory 和长时间工具异常恢复补充为 Harness 核心能力。

### 2026-07-30

- 补充项目文档并优化上下文时间线的展示方式。

### 2026-07-29

- 发布 Open Math Model Agent 工作台的初始版本。

## 安全说明

- `.env`、本地服务商设置、运行工作区、日志、临时文件和前端依赖不会提交到 Git。
- 不要把 API Key 写入 `config.yaml`、源码、README 或测试文件。
- Dashboard 与 Context Inspector 默认只应绑定本机地址；当前项目没有面向公网部署所需的身份认证。
- Docker 沙箱默认禁用网络，但仍应审查资源限制后再用于不受信任的公开输入。
- 费用显示是基于 API 返回的 usage 字段与本地费率配置进行的估算，不等同于服务商账单。

## License

本项目采用 [Apache License 2.0](LICENSE)。在遵守许可证条款的前提下，可以使用、修改和分发本项目，也可以用于商业用途。
