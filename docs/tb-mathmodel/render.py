"""Draw TB-MathModel charts from the two public CSVs using the Python standard library."""

import csv
import sys
from decimal import Decimal as D
from html import escape
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
TASKS = [
    f"{org}-{year}-{letter}"
    for org in ("cumcm", "mcm")
    for year in (2023, 2024, 2025)
    for letter in "abc"
    if (org, year, letter) != ("cumcm", 2025, "a")
]
RUNS = [
    ("M", "Open Math Model Agent · M", "deepseek-1014 High"),
    ("claude_fable51", "Claude Code", "Fable 5.1"),
    ("Astra", "Open Math Model Agent · D", "GPT-6.3 Astra High"),
    ("OpenCode", "OpenCode 1.19.6", "deepseek-1014 High"),
    ("codex_gpt6_astra", "Codex", "GPT-6 Astra"),
    ("flash_opencode", "OpenCode", "DeepSeek V4.1 Flash"),
    ("codex_gpt55_xhigh", "Codex", "GPT-5.5 xhigh"),
    ("flash_opencode_max", "OpenCode", "DeepSeek V4.1 Flash (max)"),
]
OUR_ROWS = {"M", "Astra", "OpenCode"}
FABLE = "claude_fable51"
STEPS = ("A", "B", "C", "D1", "D2", "M")
THEME = """
svg{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,'PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}
.bg{fill:#fff}.border{stroke:#d6dee7}.rule{stroke:#dfe5ec}.mid{stroke:#e7ecf0}
.band{fill:#e7f7f2}.wash{fill:#f5f8fb}.ink{color:#16283d}.muted{color:#51657b}
.a{color:#00755d}.b{color:#6358bb}.other{color:#667f98}.cost{color:#a04b14}
@media(prefers-color-scheme:dark){
.bg{fill:#0d1117}.border{stroke:#313e4c}.rule{stroke:#2c3743}.mid{stroke:#263340}
.band{fill:#123830}.wash{fill:#151e29}.ink{color:#eef4fb}.muted{color:#adbed1}
.a{color:#51d9b6}.b{color:#b7afff}.other{color:#8fa8c2}.cost{color:#ffb67c}
}
""".strip()


def read_data():
    with (ROOT / "results.csv").open(newline="", encoding="utf8") as f:
        local = list(csv.DictReader(f))
    with (ROOT / "published.csv").open(newline="", encoding="utf8") as f:
        ref = list(csv.DictReader(f))
    lookup = {"-".join(r["task"].split("-")[:3]): r["task"] for r in ref}
    ids = [lookup[t] for t in TASKS]
    if len(set(ids)) != len(ref) or len(ref) != 17 or set(ids) != {r["task"] for r in local}:
        raise ValueError("Mismatched task set")
    by_task = {r["task"]: r for r in ref}
    data = {k: [D(by_task[t][k]) for t in ids] for k, _, _ in RUNS if k not in OUR_ROWS}
    cost = {}
    for k in {r["variant"] for r in local}:
        subset = [r for r in local if r["variant"] == k]
        rows = {r["task"]: r for r in subset}
        if len(rows) != len(subset) or set(rows) != set(ids):
            raise ValueError(k)
        if k in data:
            raise ValueError("Local and published run IDs must be distinct")
        data[k] = [D(rows[t]["multi_o"]) for t in ids]
        if k in STEPS:
            if {r["currency"] for r in subset} != {"CNY"}:
                raise ValueError("Cost unit changed")
            cost[k] = sum(D(r["cost"]) for r in subset)
    if max({r["variant"] for r in local}, key=lambda k: mean(data[k])) != "M":
        raise ValueError("Revisit the highlighted run")
    return data, cost


S, COST = read_data()
AVG = {k: mean(v) for k, v in S.items()}


def n(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def points(xs, ys):
    return " ".join(f"{n(x)},{n(y)}" for x, y in zip(xs, ys))


class SVG:
    def __init__(self, w, h, title, desc):
        self.w = w
        self.h = h
        self.items = [
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
            ),
            f'<title id="t">{escape(title)}</title>',
            f'<desc id="d">{escape(desc)}</desc>',
            f"<style>{THEME}</style>",
        ]
        self.box(0, 0, w, h, "bg", 14)

    def add(self, line):
        self.items.append(line)

    def label(self, x, y, text, size=19, style="ink", anchor="start", weight=500):
        self.add(
            f'<text x="{n(x)}" y="{n(y)}" class="{style}" fill="currentColor" '
            f'font-weight="{weight}" font-size="{size}" text-anchor="{anchor}">{escape(text)}</text>'
        )

    def box(self, x, y, w, h, style, r=0):
        self.add(
            f'<rect class="{style}" fill="currentColor" x="{n(x)}" y="{n(y)}" width="{n(w)}" '
            f'height="{n(h)}" rx="{r}"/>'
        )

    def rule(self, x1, y1, x2, y2, style="rule", dash=""):
        opts = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<path d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" class="{style}" '
            f'fill="none" stroke-width="1.25"{opts}/>'
        )

    def line(self, xs, ys, style, width, dash=""):
        opts = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<polyline points="{points(xs, ys)}" class="{style}" stroke="currentColor" '
            f'fill="none" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{opts}/>'
        )

    def dot(self, x, y, style, r, outline=False):
        if outline:
            self.add(
                f'<rect x="{n(x - r)}" y="{n(y - r)}" width="{2 * r}" height="{2 * r}" rx="1" '
                f'transform="rotate(45 {n(x)} {n(y)})" class="bg {style}" stroke="currentColor" stroke-width="2.5"/>'
            )
        else:
            self.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" class="{style}" fill="currentColor"/>')

    def finish(self):
        self.add(
            f'<rect class="border" x="0.75" y="0.75" rx="14" width="{self.w - 1.5}" '
            f'height="{self.h - 1.5}" fill="none" stroke-width="1.5"/>'
        )
        return "\n".join(self.items + ["</svg>", ""])


def axis(top, bottom, low=0, high=100):
    def y(value):
        return bottom - (bottom - top) * (float(value) - low) / (high - low)

    return y


def spread(a, b, count):
    return [a + (b - a) * i / (count - 1) for i in range(count)]


def origin(zh, ours):
    if ours:
        return "我们实测" if zh else "Our run"
    return "TB-MathModel 官方" if zh else "TB-MathModel"


def ranking(zh, small):
    w, header, row, foot = (436, 40, 84, 42) if small else (1060, 54, 70, 43)
    height = header + len(RUNS) * row + foot
    title = "TB-MathModel 同题均分" if zh else "TB-MathModel on 17 matched tasks"
    desc = (
        "我们实测了 M 和 OpenCode 1.19.6 搭配 deepseek-1014 High，以及 D 搭配 GPT-6.3 Astra High。另五组由 TB-MathModel 官方发布。"
        if zh
        else "We ran M and OpenCode 1.19.6 with deepseek-1014 High and D with GPT-6.3 Astra High. TB-MathModel published the other five runs."
    )
    g = SVG(w, height, title, desc)
    left, score_x, gap_x = (16, 318, 416) if small else (25, 883, 1029)
    sy = 26 if small else 34
    g.label(left, sy, "框架与模型" if zh else "Harness and model", 16 if small else 19, "muted", weight=600)
    if not small:
        g.label(385, sy, "来源" if zh else "Source", 19, "muted", "middle", 600)
        g.label(541, sy, "CUMCM · 8", 18, "muted", "middle", 600)
        g.label(704, sy, "MCM · 9", 18, "muted", "middle", 600)
    g.label(score_x, sy, "均分" if zh else "Mean", 16 if small else 19, "muted", "end", 600)
    g.label(gap_x, sy, "M 领先" if zh else "M’s lead", 16 if small else 19, "muted", "end", 600)
    g.box(1, header, w - 2, row, "band")
    g.box(1, header, 5, row, "a")
    for i, (k, name, model) in enumerate(RUNS):
        top = header + i * row
        g.rule(17, top, w - 17, top)
        hue = "a" if k in OUR_ROWS else "b" if k == FABLE else "other"
        face = "a" if not i else "ink"
        g.label(left, top + (22 if small else 29), name, 16 if small else 21, face, weight=700)
        g.label(left, top + (42 if small else 54), model, 15 if small else 18, "muted")
        owner = origin(zh, k in OUR_ROWS)
        source_color = "a" if k in OUR_ROWS else "muted"
        if small:
            source = ("来源 · " if zh else "Source · ") + owner
            g.label(gap_x, top + 44, source, 13, source_color, "end", 600)
        else:
            g.label(385, top + 41, owner, 16 if zh else 17, source_color, "middle", 600)
        ynum = top + (23 if small else 45)
        g.label(score_x, ynum, f"{AVG[k]:.2f}", 24 if small else 29, face, "end", 700)
        gap = f"{AVG['M'] - AVG[k]:+.2f}" if i else "—"
        g.label(gap_x, ynum, gap, 18 if small else 21, "muted", "end", 600)
        bottom = top + (75 if small else 54)
        amp = 23 if small else 37
        group_x = [(18, 191), (220, 416)] if small else [(475, 607), (629, 779)]
        for (x1, x2), vals in zip(group_x, (S[k][:8], S[k][8:])):
            xs = spread(x1, x2, len(vals))
            ys = [bottom - amp * float(v) / 100 for v in vals]
            g.rule(x1, bottom - amp / 2, x2, bottom - amp / 2, "border", "3 4")
            g.line(xs, ys, hue, 2.5 if not i else 2.0)
            for x, y in zip(xs, ys):
                g.dot(x, y, hue, 3.0 if not i else 2.5)
    g.rule(17, height - foot, w - 17, height - foot)
    if zh:
        cap = (
            "左侧国赛 8 题，右侧美赛 9 题。每条折线均为 0–100 分。"
            if small
            else "每个点代表一题，纵轴统一为 0–100 分，虚线为 50 分。分差按未舍入的均分计算。"
        )
    else:
        cap = (
            "0–100 per task · 8 CUMCM (left), 9 MCM (right)"
            if small
            else "Each dot is one task on a 0–100 scale. Dashed lines mark 50. Differences use unrounded means."
        )
    g.label(left, height - 15, cap, 13 if small else 17, "muted")
    return g.finish()


def head_to_head(zh, small, *, pair="task-scores"):
    ours, other_run = {
        "task-scores": ("M", FABLE),
        "opencode": ("OpenCode", "flash_opencode"),
        "astra": ("Astra", "D2"),
    }[pair]
    local_pair = pair == "astra"
    secondary = "other" if local_pair else "b"
    w, h = (436, 666) if small else (1060, 493)
    diff = [x - y for x, y in zip(S[ours], S[other_run])]
    wins = sum(v >= D("0.005") for v in diff)
    losses = sum(v <= D("-0.005") for v in diff)
    ties = len(diff) - wins - losses
    hi, lo = diff.index(max(diff)), diff.index(min(diff))
    callouts = {
        "mcm-2024-a": "MCM 24A · 七鳃鳗" if zh else "MCM 24A · Lamprey",
        "mcm-2024-c": "MCM 24C · 网球" if zh else "MCM 24C · Tennis",
        "mcm-2025-c": "MCM 25C · 奥运奖牌" if zh else "MCM 25C · Olympics",
        "cumcm-2023-b": "CUMCM 23B · 测线" if zh else "CUMCM 23B · Sonar",
    }
    tally = f"{wins} 胜 · {ties} 平 · {losses} 负" if zh else f"{wins} wins · {ties} ties · {losses} losses"
    title = "逐题得分" if zh else "Scores by task"
    desc = (
        "同题对比我们实测的 M 和 TB-MathModel 官方发布的 Claude Code。满分 100。"
        if zh
        else "Our M run against the Claude Code run published by TB-MathModel on the same 17 tasks."
    )
    if local_pair:
        title = ("D 框架" if zh else "D harness") if small else (
            "同一 D 框架下的两种模型" if zh else "Two models in the D harness"
        )
        tally = "Astra " + tally
        desc = (
            "我们实测 GPT-6.3 Astra High 与 deepseek-1014 High（D2），两组均为 D 框架、相同 17 题。"
            if zh
            else "Our D harness on the same 17 tasks with GPT-6.3 Astra High and deepseek-1014 High (D2)."
        )
    elif pair == "opencode":
        title = "两次 OpenCode" if zh else ("OpenCode" if small else "OpenCode on the same 17 tasks")
        desc = (
            "我们复跑 OpenCode 1.19.6 对比 TB-MathModel 官方发布的 OpenCode 成绩。"
            if zh
            else "Our OpenCode 1.19.6 rerun versus the OpenCode result from TB-MathModel."
        )
    g = SVG(w, h, title, desc + " " + tally)
    pad = 18 if small else 28
    g.label(pad, 36 if small else 42, title, 21 if small else 27, weight=700)
    g.label(w - pad, 35 if small else 41, tally, 15 if small else 20, "muted", "end", 600)
    Y = 68 if small else 81

    def key(x, color, txt):
        other = color != "a"
        g.line([x, x + 31], [Y] * 2, color, 3, "6 5" if other else "")
        g.dot(x + 15, Y, color, 4.3 if small else 5.0, other)
        g.label(x + 40, Y + 6, txt, 14 if small else 18, weight=600)

        source = origin(zh, local_pair or not other)
        if local_pair and small:
            source += (" · D2" if other else "") + f" · {AVG[other_run if other else ours]:.2f}"
        g.label(
            x + 40, Y + (25 if small else 29), source, 13 if small else 16,
            "a" if local_pair else color, weight=600
        )

    if local_pair:
        key(pad, "a", "GPT-6.3 Astra High" if small else f"GPT-6.3 Astra High · {AVG[ours]:.2f}")
        key(
            204 if small else 524,
            secondary,
            "deepseek-1014 High" if small else f"deepseek-1014 High (D2) · {AVG[other_run]:.2f}",
        )
    elif pair == "opencode":
        key(
            pad,
            "a",
            f"{'deepseek-1014' if small else 'OpenCode 1.19.6 · deepseek-1014 High'} · {AVG[ours]:.2f}",
        )
        key(
            195 if small else 538,
            "b",
            f"{'V4.1 Flash' if small else 'OpenCode · DeepSeek V4.1 Flash'} · {AVG[other_run]:.2f}",
        )
    else:
        key(pad, "a", "M · deepseek-1014" if small else "M · deepseek-1014 High")
        key(190 if small else 413, "b", "Claude Code · Fable 5.1")
    if not small and pair == "task-scores":
        g.label(w - pad, Y + 6, "Multi-O  /  100", 18, "muted", "end")
    g.add('<g transform="translate(0,24)">')
    for j, (org, indices) in enumerate([("CUMCM", range(8)), ("MCM", range(8, 17))]):
        if small:
            left, right, top, bottom = 48, 411, 122 + 232 * j, 275 + 232 * j
        else:
            left, right = (76, 484) if j == 0 else (568, 1030)
            top, bottom = 148, 351
        xs = spread(left, right, len(indices))
        g.label(left, top - 22, org, 16 if small else 19, "muted", weight=650)
        for tick in (0, 25, 50, 75, 100):
            y = bottom - (bottom - top) * tick / 100
            g.rule(left - 5, y, right + 5, y, "border" if tick == 0 else "rule")
            g.label(left - 12, y + 5, str(tick), 13 if small else 16, "muted", "end")
        for x, i in zip(xs, indices):
            _, year, letter = TASKS[i].split("-")
            g.label(
                x,
                bottom + 26,
                year[-2:] + letter.upper(),
                14 if small else 17,
                "ink" if i in (lo, hi) else "muted",
                "middle",
                700 if i in (lo, hi) else 500,
            )
        y_of = axis(top, bottom)
        for i in (lo, hi):
            if i in indices:
                x = xs[i - indices.start]
                y, y2 = y_of(S[ours][i]), y_of(S[other_run][i])
                g.rule(x, y, x, y2, "border", "3 3")
        for k, style in [(other_run, secondary), (ours, "a")]:
            ys = [y_of(S[k][i]) for i in indices]
            g.line(xs, ys, style, 2.7 if k == other_run else 3.6, "6 6" if k == other_run else "")
        for k, style in [(other_run, secondary), (ours, "a")]:
            for x, i in zip(xs, indices):
                tied = abs(diff[i]) < D(".005")
                r = (5.3 if small else 6.2) if k == other_run else (3.3 if tied else 4.8 if small else 5.7)
                g.dot(x, y_of(S[k][i]), style, r, k == other_run)
    for j, i in enumerate((lo, hi)):
        name = callouts[TASKS[i]]
        x = pad if small else (28 if not j else 554)
        y = (574 + 37 * j) if small else 428
        length = (w - 2 * pad) if small else 478
        g.rule(x, y - 24 if small else y - 29, x + length, y - 24 if small else y - 29)
        g.label(x, y, name, 15 if small else 18, weight=600)
        v = f"{S[ours][i]:.2f} vs {S[other_run][i]:.2f}"
        g.label(x + (169 if small else 208), y, v, 14 if small else 18, "muted")
        g.label(
            x + length,
            y,
            f"{diff[i]:+.2f}".replace("-", "−"),
            17 if small else 21,
            "a" if j else ("muted" if local_pair else secondary),
            "end",
            700,
        )
    g.add("</g>")
    return g.finish()


def experiments(zh, small):
    w, h = (436, 516) if small else (1060, 548)
    title = "各方案的均分与费用" if zh else "Score and cost by experiment"
    desc = (
        "全部为我们实测。前四组逐步调整主解，后两组比较新一轮主解与盲选。"
        if zh
        else "All results are our runs. A to D1 shows successive changes. D2 and M compare full history and blind selection."
    )
    g = SVG(w, h, title, desc)
    p = 17 if small else 28
    g.label(p, 34 if small else 42, title, 21 if small else 27, weight=700)
    source = "我们实测" if zh else "Our runs"
    if small:
        g.label(w - p, 34, source + " · 1014", 14, "a", "end", 650)
    else:
        g.label(w - p, 41, source + " · deepseek-1014 High", 19, "muted", "end", 600)
    xs = [68, 125, 182, 239, 326, 389] if small else [130, 286, 450, 612, 811, 957]
    split = (xs[3] + xs[4]) / 2
    g.box(split + 1, 59 if small else 67, w - p - split - 1, 410 if small else 464, "band", 10)
    cap = ["逐步调整", "同轮配对"] if zh else ["Successive changes", "Paired run"]
    for part, x in enumerate([(xs[0] + xs[3]) / 2, (xs[4] + xs[5]) / 2]):
        g.label(
            x, 82 if small else 99, cap[part], 15 if small else 20, "a" if part else "muted", "middle", 650
        )
    g.rule(split, 62 if small else 74, split, h - 47, "border", "4 5")
    for i in range(2):
        text = (["均分", "费用 ¥"] if zh else ["Score", "CNY"])[i]
        if not small:
            text = (
                ["Multi-O 均分", "17 题费用 · 人民币"] if zh else ["Mean Multi-O", "Cost in CNY · 17 tasks"]
            )[i]
        color = "a" if i == 0 else "cost"
        if small:
            top, btm = (130, 249) if i == 0 else (314, 433)
        else:
            top, btm = (140, 262) if i == 0 else (338, 460)
        g.label(p, top - 23 if small else top - 22, text, 15 if small else 18, color, weight=650)
        ticks = [50, 55, 60, 65] if i == 0 else [8, 12, 16, 20]

        ordinate = axis(top, btm, ticks[0], ticks[-1])

        for tick in ticks:
            y = ordinate(tick)
            g.rule(41 if small else 72, y, w - p - 5, y, "rule")
            g.label(32 if small else 56, y + 5, str(tick), 13 if small else 16, "muted", "end")
        values = [(AVG if i == 0 else COST)[k] for k in STEPS]
        ys = [ordinate(v) for v in values]
        for sel in [slice(4), slice(4, 6)]:
            g.line(xs[sel], ys[sel], color, 3.3 if small else 4)
        for j, (x, y, v) in enumerate(zip(xs, ys, values)):
            g.dot(x, y, color, 4.7 if small else 6)
            dy = (22 if small else 29) if (i == 1 and j == 4) else (-11 if small else -14)
            g.label(x, y + dy, f"{v:.2f}", 14 if small else 20, "ink", "middle", 700)
    titles = (
        ["原版", "精简状态", "按需看图", "批量实验", "主解重跑", "盲选"]
        if zh
        else [
            "Baseline",
            "Fewer status tools",
            "On-demand vision",
            "Batched code",
            "Fresh D run",
            "Blind selection",
        ]
    )
    for x, k, v in zip(xs, STEPS, titles):
        g.label(x, 462 if small else 493, k, 16 if small else 20, "ink", "middle", 700)
        if not small:
            g.label(x, 519, v, 17, "muted", "middle", 550)
    if small:
        text = (
            "两组间断开。D1 与 D2 使用同一配置，分别运行。"
            if zh
            else "D1 and D2 repeat the same setup in separate runs."
        )
        g.label(w / 2, 496, text, 13, "muted", "middle")
    return g.finish()


def render():
    pictures = {
        "comparison": ranking,
        "task-scores": head_to_head,
        "experiments": experiments,
        "opencode": lambda zh, small: head_to_head(zh, small, pair="opencode"),
        "astra": lambda zh, small: head_to_head(zh, small, pair="astra"),
    }
    for label, draw in pictures.items():
        for zh in (False, True):
            for small in (False, True):
                stem = label + (".zh-CN" if zh else "") + (".small" if small else "")
                yield ROOT / (stem + ".svg"), draw(zh, small)


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("Usage: python3 render.py [--check]")
    for filename, content in render():
        if "--check" in sys.argv:
            if not filename.is_file() or filename.read_text(encoding="utf8") != content:
                raise SystemExit(f"Chart mismatch: {filename.name}")
        else:
            filename.write_text(content, encoding="utf8")
