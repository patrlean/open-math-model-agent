# TB-MathModel · 17-task and 15-task results

**English** · [简体中文](README.zh-CN.md) · [Per-task data](results.csv) · [Offline check](check.py) · [Project](../../README.md)

December 11–14, 2026 · [Upstream revision f4ea69d](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650#leaderboard) · [Task catalog](https://huggingface.co/datasets/IDEA-FinAI/TB-MathModel)

**TB-MathModel · Original 17 tasks**　**deepseek-1214 · M** led with **64.65/100**, 2.11 points above the strongest reported run on these tasks, Claude Code + Fable 5.1 (62.54).

<picture>
  <source media="(max-width: 680px)" srcset="model-cost.small.svg">
  <img src="model-cost.svg" alt="Original 17 tasks · D → M · deepseek-1017 62.53 → 64.03 · deepseek-1214 63.63 → 64.65 · GPT-6.3 Astra High 60.43 → 60.85 · OpenCode 1017 60.16 → 1214† 58.42" width="100%">
</picture>

**Adjusted 15 tasks**　Our **OpenCode + deepseek-1017** rerun led with **67.58/100**. Our own harness scored highest with **GPT-6.3 Astra High · M** at **67.02/100**, 3.32 points above the strongest upstream run on these tasks, Codex + GPT-5.5 xhigh (63.71).

<picture>
  <source media="(max-width: 680px)" srcset="model-cost-adjusted.small.svg">
  <img src="model-cost-adjusted.svg" alt="Adjusted 15 tasks · D → M · deepseek-1017 61.95 → 63.64 · deepseek-1214 64.91 → 66.07 · GPT-6.3 Astra High 66.55 → 67.02 · OpenCode 1017 67.58 → 1214† 63.27" width="100%">
</picture>

\* Source · Gray marks use [per-task scores](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/multi-oracle-eval.json) from [Terminal-Bench Math Modeling](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650#leaderboard). Colors show our runs, including our OpenCode rerun. D is the primary solution. M adds an independent solution and a blind choice between the two.

† The green line connects our OpenCode runs on deepseek-1017 and deepseek-1214. Both charts use the filename-only rescore for **OpenCode · 1214**. Crop Planting and Lamprey originally scored zero because the submitted filenames did not match the required paths. We renamed copies of the two JSON files without changing their contents or rerunning the model. The 17-task mean rose from **52.58** to **58.42**. The 15-task subset excludes Lamprey, so only Crop Planting changed that mean, from **58.98** to **63.27**. OpenCode · 1017 retains its original scores.

**Why exclude these two tasks?** We chose these exclusions after reviewing the original results. For this sensitivity analysis, we recomputed the mean score and cost per task on the same 15 tasks for every run. The upstream leaderboard covers 18 tasks.

- **[Lamprey (MCM 2024 A)](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650/oracle-multi/mcm-2024-a-lamprey)** rewards larger percentage gains in stability. The reference papers measure stability using variance, fluctuation amplitude or a composite index. The same percentage gain can therefore describe different ecological changes.
- **[Tennis momentum (MCM 2024 C)](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650/oracle-multi/mcm-2024-c-tennis-momentum)** scores only a yes/no verdict, even though point-level and set-level tests can disagree. Ten of 11 reference papers support momentum. The two verdicts score 90.91 and 9.09, a difference of 4.81 points in the 17-task mean.

## Scores by run

| Source | Model and harness | Original · 17 | Adjusted · 15 |
|:--|:--|--:|--:|
| Our runs | deepseek-1017 · D | 62.53 | 61.95 |
| Our runs | deepseek-1017 · M | 64.03 | 63.64 |
| Our runs | deepseek-1214 · D | 63.63 | 64.91 |
| Our runs | deepseek-1214 · M | **64.65** | 66.07 |
| Our runs | GPT-6.3 Astra High · D | 60.43 | 66.55 |
| Our runs | GPT-6.3 Astra High · M | 60.85 | 67.02 |
| Our runs | OpenCode + deepseek-1017 | 60.16 | **67.58** |
| Our runs | OpenCode + deepseek-1214† | 58.42 | 63.27 |
| Reported | Claude Code + Fable 5.1 | 62.54 | 63.60 |
| Reported | Codex + GPT-6 Astra | 59.20 | 60.88 |
| Reported | Codex + GPT-5.5 xhigh | 57.38 | 63.71 |
| Reported | OpenCode + V4.1 Flash | 57.44 | 60.43 |
| Reported | OpenCode + V4.1 Flash (max) | 50.94 | 56.16 |

Both columns weight tasks equally. Submissions, task scores and pricing are unchanged. The sections below use the original 17 tasks.

**OpenCode 1.19.6 · 1214 High** used 637 calls and 47,597,077 tokens across 17 tasks at a cost of ¥6.07. The [per-task records](opencode-1214.csv) retain the original score (`multi_o`), original submission status (`valid`), submitted filename and rescore (`filename_only_multi_o`). Each cost axis uses the corresponding task subset. Rescoring incurred no model fees.

- Crop Planting went from 0 to 64.39 after we changed the filename prefix from `cmcm-` to `cumcm-`.
- Lamprey went from 0 to 34.98 after we changed the filename suffix from `-result.json` to `_result.json`.

## Original 17-task experiments

We label our Dec 11–13 Flash High runs `deepseek-1017` based on the [DeepSeek release log](https://api-docs.deepseek.com/updates/). The API switched to 1214 on Dec 14. Receipts identify both versions as `deepseek-flash`.

| Our runs · High | D mean | M mean | Change | M W/T/L | Total cost, D → M |
|---|---:|---:|---:|---:|---:|
| deepseek-1017 | 62.53 | 64.03 | +1.49 | 1/16/0 | ¥12.39 → ¥17.58 |
| deepseek-1214 | 63.63 | 64.65 | +1.02 | 2/14/1 | ¥8.11 → ¥12.65 |
| GPT-6.3 Astra | 60.43 | 60.85 | +0.42 | 3/13/1 | $40.06 → $76.68 |

From 1017 to 1214, the score changed by **+1.10** for D and **+0.63** for M. M used 29.11% fewer calls and 45.24% fewer tokens, with a 28.04% decrease in estimated cost. The 1017 D point uses the second run (D2), which supplied the primary solutions for that M run. Astra M reused all 17 original D submissions and gained 0.42 points at 91.43% more cost.

M includes D. Estimates use successful receipts and exclude failed attempts with no submission. The 1214 stair-wear run lost its connection at step 10 and retained its valid submission. One usage receipt is missing. Single runs with different budgets cannot isolate the effect of a model update.

| Dec 14 additions | Mean | Valid | Calls | Tokens | Cost |
|---|---:|---:|---:|---:|---:|
| [deepseek-1214 · D](flash-1214-d.csv) | 63.6297 | 17/17 | 842 | 66,256,888 | CNY 8.1118 |
| [deepseek-1214 · M](flash-1214-m.csv) | 64.6528 | 17/17 | 1,288 | 78,241,885 | CNY 12.6509 |
| [GPT-6.3 Astra High · M](astra-m.csv) | 60.8467 | 17/17 | 1,220 | 29,089,540 | USD 76.6830 |

All three models ran at High. A separate solver got the original inputs and up to 26 steps. A judge got up to six steps to inspect two anonymous proposals without scores or references. D was kept if there was no valid alternative or clear preference. The 1214 judge chose 4 of 17 available alternatives. The NIPT task kept D after six steps without a choice. Astra chose nine of 17 alternatives and changed four scores.

Against the published Claude Code + Fable 5.1 scores, M with 1214 had **6 wins, 6 ties and 5 losses**. Omitting one task at a time left a mean lead of 0.29 to 3.78 points. Its full 17-task mean exceeded published OpenCode + Flash by 7.21 points.

Astra used 402 alternative and 99 judge calls, adding 10,486,878 tokens and $36.6253. Stair wear gained 8.70 points. Over the other 16 tasks the mean fell 0.10 points.

Run `python3 model_cost.py --check` to verify the new rows, reuse checks and front-page figures. The historical tables below retain the original 13 runs.

<details>
<summary>How we estimated USD per task</summary>

We estimate USD per task from [DeepSeek rates](https://api-docs.deepseek.com/quick_start/pricing/) by time of request and [OpenAI standard pricing](https://developers.openai.com/api/docs/pricing/) for input, cache writes, reads and output.

We estimated three published runs from the [task-level token audit](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/github-pages-site/reports/model-token-audit-2023-2025.json) and [pinned pricing](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/github-pages-site/reports/openrouter-pricing-used-2023-2025.json). We kept the same 17 tasks and counted separate OpenCode reasoning tokens exactly once. OpenCode, OpenCode (max) and Codex with GPT-5.5 averaged `$0.135`, `$0.155` and `$5.457` per task. Fable 5.1 and GPT-6 Astra have only 18-task cost totals, so the figure shows their scores separately. See the [matched usage and estimates](published-usage.csv).

</details>

## The 1017 M run against published results

<picture>
  <source media="(max-width: 680px)" srcset="comparison.small.svg">
  <img src="comparison.svg" alt="Our runs scored 64.03 for M with deepseek-1017 High, 60.43 for D with GPT-6.3 Astra High and 60.16 for OpenCode 1.19.6 with deepseek-1017 High. TB-MathModel published Claude Code 62.54, Codex + GPT-6 Astra 59.20, OpenCode Flash 57.44, Codex GPT-5.5 57.38 and OpenCode Flash Max 50.94." width="100%">
</picture>

**M scored 64.0259, the highest mean of our original 13 runs.** The [official report](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/multimodal-multi-oracle-2023-2025.md#aggregation-sensitivity) lists the 17 tasks with at least two reference papers per task. Their IDs match our task set exactly. We recomputed these means from the [published per-task scores](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/multi-oracle-eval.json) using `per_model.*.o_eval`. All five reproduce the corresponding 17-task column. The full leaderboard covers 18 tasks.

| TB-MathModel run | Same 17 | M minus run | W/T/L | Omit one task (pp) |
|---|---:|---:|---:|---:|
| Claude Code + Fable 5.1 | 62.5380 | +1.4878 | 5/6/6 | -3.53 to +5.15 |
| Codex + GPT-6 Astra | 59.2021 | +4.8238 | 6/5/6 | +0.01 to +7.86 |
| OpenCode + DeepSeek V4.1 Flash | 57.4423 | +6.5836 | 6/5/6 | +1.88 to +8.12 |
| Codex + GPT-5.5 xhigh | 57.3794 | +6.6465 | 7/5/5 | +1.95 to +9.28 |
| OpenCode + DeepSeek V4.1 Flash (max) | 50.9357 | +13.0901 | 8/5/4 | +8.79 to +14.51 |

<picture>
  <source media="(max-width: 680px)" srcset="task-scores.small.svg">
  <img src="task-scores.svg" alt="Our M run versus the Claude Code result published by TB-MathModel on 17 tasks. Five wins, six ties and six losses. M scored 57.05 points less on lamprey and 81.82 more on tennis." width="100%">
</picture>

M finished **1.49 points above Claude Code + Fable 5.1**, the highest published baseline on this subset. M gained 81.82 points on the tennis task. Omitting that task would reverse the mean difference to −3.53 points. Each task has equal weight. We round per-task differences to 0.01 points to count wins, ties and losses.

We selected M as the highest observed mean during development. It had extra compute for an independent solution and a judge. The upstream runs used different models, sampling, tools and budgets.

## Our OpenCode rerun and the published result

<picture>
  <source media="(max-width: 680px)" srcset="opencode.small.svg">
  <img src="opencode.svg" alt="Over 17 tasks our OpenCode 1.19.6 and deepseek-1017 High run averaged 60.16 versus 57.44 for the published OpenCode and DeepSeek V4.1 Flash run. Seven wins, seven ties and three losses." width="100%">
</picture>

Our OpenCode 1.19.6 rerun scored **60.16**. [TB-MathModel reports **57.44** on the same 17 tasks](https://github.com/wxj630/terminal-bench-math-modeling/blob/f4ea69de420aff2a9b5cff92c5d76f953b171650/jobs/multimodal-multi-oracle-2023-2025.md#aggregation-sensitivity). Our lamprey submission had the wrong filename and counted as zero. We cannot isolate the cause of the 2.72-point difference across runs. Runtime details, model snapshots and sampling were not fully controlled.

**Same-model comparison.** M and our OpenCode rerun both used deepseek-1017 High with the same task inputs and offline scorer. M averaged 3.86 points more, with four wins, seven ties and six losses. M had extra compute for a second solution and a judge, at 3.14 times the total estimated cost.

## GPT-6.3 Astra High and deepseek-1017 High in the D harness

We scored **60.43 with GPT-6.3 Astra High in the D harness**. TB-MathModel reported **59.20 for Codex with GPT-6 Astra**. The two runs differ in both harness and model label, so the 1.23-point gap cannot isolate a harness effect.

<picture>
  <source media="(max-width: 680px)" srcset="astra.small.svg">
  <img src="astra.svg" alt="Our D harness on 17 tasks. GPT-6.3 Astra High averaged 60.43 and deepseek-1017 High (D2) averaged 62.53. Astra had five wins, seven ties and five losses." width="100%">
</picture>

In the D harness, Astra trailed deepseek-1017 High (D2) by **2.10 points**. Each won five tasks and seven were ties. Astra scored 81.82 points lower on tennis and 40.95 higher on the multibeam survey. Without tennis, Astra would lead by 2.88 points. Its mean falls between the two DeepSeek runs with the same configuration, 60.11 (D1) and 62.53 (D2).

Astra used **719 generation calls and 18,602,662 tokens** at an estimated **USD 40.06**. That is 45.57% fewer calls and 85.40% fewer tokens than D2. Different tokenizers and pricing prevent translating the token reduction directly into cost savings.

## The original 13 runs

Scores average all 17 tasks on a 0–100 scale. The remaining columns give totals for each configuration. **Rows overlap.** Summing the rows would count shared work multiple times.

| Our run | Multi-O | Valid | Calls | Tokens | Cost |
|---|---:|---:|---:|---:|---:|
| A | 53.9612 | 17/17 | 1,258 | 120,013,252 | CNY 11.6467 |
| B | 56.5226 | 17/17 | 1,402 | 128,032,695 | CNY 12.5301 |
| C | 57.1961 | 17/17 | 1,192 | 109,338,085 | CNY 11.1532 |
| D1 | 60.1135 | 17/17 | 1,259 | 120,789,115 | CNY 12.4600 |
| OpenCode | 60.1632 | 16/17 | 705 | 43,927,995 | CNY 5.6029 |
| D1+V | 60.1135 | 17/17 | 1,413 | 123,765,813 | CNY 13.8973 |
| D2 | 62.5321 | 17/17 | 1,321 | 127,426,679 | CNY 12.3858 |
| K | 62.8882 | 17/17 | 1,563 | 105,755,518 | CNY 13.2042 |
| M | 64.0259 | 17/17 | 1,817 | 142,875,799 | CNY 17.5801 |
| KM | 63.1829 | 17/17 | 2,059 | 121,235,973 | CNY 18.4732 |
| E | 59.6338 | 17/17 | 1,119 | 95,554,581 | CNY 9.8956 |
| Q | 57.7139 | 17/17 | 1,186 | 106,803,334 | CNY 10.0748 |
| D + GPT-6.3 Astra High | 60.4305 | 17/17 | 719 | 18,602,662 | USD 40.0577 |

<details>
<summary>View scores for each task across seven runs</summary>

| Task | A | D1 | OpenCode (our run) | D2 | K | M | GPT-6.3 Astra High |
|---|---:|---:|---:|---:|---:|---:|---:|
| CUMCM 2023 A | 64.88 | 83.93 | 84.17 | 77.12 | 74.54 | 77.12 | 87.64 |
| CUMCM 2023 B | 69.14 | 59.31 | 68.94 | 56.23 | 56.23 | 56.23 | 97.18 |
| CUMCM 2023 C | 64.35 | 64.35 | 64.35 | 64.35 | 64.35 | 64.35 | 64.35 |
| CUMCM 2024 A | 83.37 | 83.37 | 83.37 | 83.37 | 83.37 | 83.37 | 83.37 |
| CUMCM 2024 B | 73.37 | 100.00 | 87.24 | 100.00 | 100.00 | 100.00 | 87.24 |
| CUMCM 2024 C | 70.68 | 66.91 | 86.72 | 64.20 | 63.59 | 64.20 | 64.32 |
| CUMCM 2025 B | 69.45 | 89.65 | 83.82 | 80.51 | 80.51 | 80.51 | 89.93 |
| CUMCM 2025 C | 36.86 | 75.18 | 75.18 | 75.18 | 75.18 | 75.18 | 75.18 |
| MCM 2023 A | 30.78 | 32.81 | 30.78 | 30.78 | 30.78 | 30.78 | 30.78 |
| MCM 2023 B | 43.13 | 43.13 | 43.13 | 43.13 | 43.13 | 43.13 | 43.13 |
| MCM 2023 C | 50.41 | 49.57 | 53.95 | 54.50 | 54.57 | 54.50 | 49.78 |
| MCM 2024 A | 15.43 | 40.95 | 0.00† | 42.95 | 39.13 | 42.95 | 19.96 |
| MCM 2024 B | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| MCM 2024 C | 9.09 | 9.09 | 9.09 | 90.91 | 90.91 | 90.91 | 9.09 |
| MCM 2025 A | 21.73 | 17.85 | 37.92 | 11.40 | 11.40 | 11.40 | 10.77 |
| MCM 2025 B | 42.86 | 42.86 | 42.86 | 42.86 | 42.86 | 42.86 | 42.86 |
| MCM 2025 C | 71.81 | 62.96 | 71.26 | 45.56 | 58.55 | 70.96 | 71.74 |

† OpenCode wrote a file under the wrong name for MCM 2024 A. The expected file was missing, so the submitted run received zero. No filename repair was applied. The [CSV](results.csv) includes all 13 rows per task to eight decimal places.

</details>

![Our mean score and total cost over 17 tasks. OpenCode costs CNY 5.60 at 60.16 points, D2 costs 12.39 at 62.53, and M costs 17.58 at 64.03.](score-cost.svg)

Each point is one of our deepseek-1017 High runs, including our own OpenCode rerun. The vertical axis is zoomed to 52–66. The table lists the cost of GPT-6.3 Astra High separately in USD.

## What changed

<picture>
  <source media="(max-width: 680px)" srcset="experiments.small.svg">
  <img src="experiments.svg" alt="All runs are ours. Mean Multi-O increased from 53.96 in A to 60.11 in D1. In a new run D2 scored 62.53 for CNY 12.39 and M scored 64.03 for CNY 17.58." width="100%">
</picture>

### One solver and an independent review

- **A** used the original MATHEMODEL benchmark harness. **B** kept the initial plan and removed ongoing status tools, decision logging and stale-plan reminders in benchmark mode. B made 144 more calls than A. The website's progress display and paper review workflow were unchanged.
- **C** built on B by prompting the agent to check generated plots numerically first and inspect them visually when needed. The agent still had access to problem figures. **D1** added a prompt to batch experiments and parameter sweeps in Python. The agent chose when to follow these suggestions.
- **OpenCode 1.19.6** used the same Flash model alias and high text reasoning in our own run. Against D1 it scored within **0.05 points** and used **554 fewer calls**. A and OpenCode were earlier runs. Four OpenCode tasks resumed across machines. Runtime images and tool interfaces differed.
- **D1+V** reused the 17 D1 submissions. A fresh reviewer saw the problem, inputs, code and numerical results, with no access to solver conversations or grades. It could request a reproducible correction for a material error. It left all submission hashes unchanged and added **154 calls, 2,976,698 tokens and CNY 1.4373**.

<details>
<summary>Where did the 553 extra calls in A versus OpenCode come from?</summary>

A used 1,024 main-model turns with code or reads. OpenCode recorded 684 turns with tool events. Their difference accounts for 340 calls under these two logging conventions. A also logged 81 status or decision turns, 45 other turns requesting image analysis, 72 separate vision requests, 17 subagent calls and 2 dispatch or collection turns. Both logged 17 final answers. OpenCode had 4 interrupted turns during migration. The counts reconcile to 1,258 and 705. The event types differ across harnesses, so these counts alone cannot tell us how many calls removing a feature would save.

</details>

### Shared runs and blind selection

**D2** was a fresh run of D with full history. Its 2.42-point lead over D1 illustrates run-to-run variability. D2 is the control for the following comparisons.

- **K** branched once at a safe tool boundary after the main prompt reached 128,000 tokens. It kept the files, instructions, problem, plan and a compact handoff. Fifteen tasks branched. The other two reused D2. Cached input fell by 22,226,176 tokens, while uncached input rose by 319,041 and output rose by 235,974. Total tokens fell **17.01%** and cost rose **6.61%**.
- **M** paired D2 with a separate solve from the raw problem and data. **KM** paired K with that same candidate. The candidate had up to 26 steps. A fresh judge had up to 6 steps to choose between anonymized submissions in randomized order, before grading. Neither the candidate nor the judge received references or prior scores. On the 6 tasks without a timely candidate, the main solution stood. A tie also kept the main solution. These rows include the cost of attempting the second solve.
- After counting shared requests once, the original D2/K/M/KM experiment used **2,497 calls, 183,556,725 tokens and CNY 22.2201**. That figure comes from the request ledger. Late submissions and follow-up comparisons were excluded from this analysis.

### Further tests

**E** required model comparison and a fresh computation. **Q** used targeted reminders about data risks and delivery. Both were tried on other tasks first and compared here with historical D2. Both cost less and scored lower. The tennis task alone contributed −4.81 points to each mean difference. These 17 tasks have been used in development, so they cannot establish out-of-sample gains.

**GPT-6.3 Astra High** (`Astra` in the CSV) used the D harness with the recorded model label `gpt-6.3-astra` and high reasoning. It includes the initial tennis pilot once and 16 additional runs. Model interfaces, tokenizers, caching and cost controls differed. The 719 generation calls exclude 719 input-count preflights. The USD amount uses its own recorded rates.

## How much does one task move the average?

Each comparison subtracts the first run from the second on the same tasks. W/T/L counts wins, ties and losses after rounding each difference to 0.01 points. All means use the unrounded differences from the CSV. The last column gives the minimum and maximum mean difference after omitting each task in turn. This sensitivity check describes the observed tasks only. It gives no statistical coverage guarantee.

| Base → Run | Δ pp | W/T/L | Δ calls | Δ tokens | Δ cost | Omit one task (pp) |
|---|---:|---:|---:|---:|---:|---:|
| A → B | +2.5614 | 6/6/5 | +144 | +6.68% | +7.59% | +0.84 to +3.86 |
| B → C | +0.6735 | 7/5/5 | -210 | -14.60% | -10.99% | -1.73 to +2.60 |
| C → D1 | +2.9174 | 6/7/4 | +67 | +10.47% | +11.72% | +1.37 to +3.74 |
| A → D1 | +6.1523 | 6/6/5 | +1 | +0.65% | +6.98% | +4.14 to +7.15 |
| D1 → OpenCode | +0.0497 | 6/7/4 | -554 | -63.63% | -55.03% | -1.20 to +2.61 |
| D1 → D1+V | +0.0000 | 0/17/0 | +154 | +2.46% | +11.54% | +0.00 to +0.00 |
| D1 → D2 | +2.4187 | 3/7/7 | +62 | +5.50% | -0.60% | -2.54 to +3.66 |
| D2 → K | +0.3561 | 2/12/3 | +242 | -17.01% | +6.61% | -0.43 to +0.62 |
| D2 → M | +1.4938 | 1/16/0 | +496 | +12.12% | +41.94% | +0.00 to +1.59 |
| K → KM | +0.2947 | 1/16/0 | +496 | +14.64% | +39.90% | +0.00 to +0.31 |
| D2 → KM | +0.6508 | 3/11/3 | +738 | -4.86% | +49.15% | -0.12 to +0.93 |
| D2 → E | -2.8984 | 6/6/5 | -202 | -25.01% | -20.10% | -4.89 to +2.03 |
| D2 → Q | -4.8182 | 5/6/6 | -135 | -16.18% | -18.66% | -6.77 to -0.01 |
| D2 → Astra | -2.1016 | 5/7/5 | -602 | -85.40% | — | -4.79 to +2.88 |

## Method and limits

- **Scope.** We used a fixed subset of eight CUMCM and nine MCM tasks from 2023–2025, excluding CUMCM 2025 A. The [official board](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650#leaderboard) covers 18 tasks. These are local measurements. Each run contributes one submission per task, including failures. There was no per-task choice based on the eventual grade.
- **Score.** We used [Multi-O Eval](https://github.com/wxj630/terminal-bench-math-modeling/tree/f4ea69de420aff2a9b5cff92c5d76f953b171650#leaderboard). Each task's scored numerical answer is compared with eligible O-award papers, giving each paper one vote within the task. We then weight the 17 tasks equally. A missing submission stays in the denominator at zero. A valid numeric submission can also score zero. The score measures the final quantitative target. Paper quality, typesetting and PDF delivery are outside this evaluation.
- **Isolation.** Solvers received the problem, attachments, permitted preprocessing and output instructions in separate workspaces. Code ran without network access. Model calls went through the harness. Reference materials and scoring code stayed in a separate offline grading environment. The shared experiment froze choices before grading.
- **Limits.** Main solves allowed up to 200 lead steps, 80 steps per subagent and 14,400 seconds per task. A step may involve several calls. Flash runs used `deepseek-flash` with high text reasoning. The dedicated image tool used non-thinking requests where applicable. These run labels describe the recorded experiments. Model aliases, cache reuse and sampled strategies can change.
- **Accounting.** Calls count successful generation receipts, including applicable subagent and vision requests. Prices below are historical rates per million tokens used to reconstruct costs. These are estimates from usage receipts. They exclude infrastructure and do not represent a provider invoice.

| Currency | Cached input | New input | Separate cache writes | Output incl. reasoning |
|---|---:|---:|---:|---:|
| CNY · Flash | 0.02 | 1 | — | 4 |
| USD · Astra | 0.40 | 8 | 10 (30 min) | 40 |

## Check the numbers offline

Run from the repository root with Python 3.9+ and the standard library.

```bash
python3 docs/tb-mathmodel/check.py
python3 docs/tb-mathmodel/render.py --check
python3 docs/tb-mathmodel/model_cost.py --check
```

The third command checks the cost plot against the usage records. The second command verifies the 20 line charts for both languages and screen sizes. Omit `--check` to regenerate them using the two CSVs.

The [checker](check.py) reads only [results.csv](results.csv) and [published.csv](published.csv). It validates the 17 × 13 grid, no-handoff reuse, candidate fallback, token sums and costs, then selects the highest local mean and checks the published task IDs. It prints the local summary, paired differences and comparisons with the published runs. It makes no API calls. This release supports checking the reported aggregates. Regrading submissions or deduplicating shared requests would require the original private artifacts.

`multi_o` is in points. `valid` indicates a scorable submission. `total_tokens` equals `cached_input + new_input + cache_write + output`. Blank flags are inapplicable. `handoff` records an actual context handoff, and `candidate_ready` records a timely, scorable second solution regardless of whether it was selected.
