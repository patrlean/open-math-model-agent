"""Cost and score for the matched tasks. Run with Python 3.9+ and no network."""
import csv
import math
import sys
from decimal import Decimal as D
from html import escape
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
# USD per million cached, uncached, and output tokens in the pinned audit.
RATES = {
    "flash_opencode": (D(".006"), D(".30"), D("1.2")),
    "flash_opencode_max": (D(".006"), D(".30"), D("1.2")),
    "codex_gpt55_xhigh": (D(".50"), D("5"), D("30")),
}
PROVIDER = {"claude_fable51", "codex_gpt6_astra"}


def table(name):
    with (ROOT / name).open(encoding="utf8", newline="") as src:
        return list(csv.DictReader(src))


# Apply the same exclusions to both axes and every run, including reported baselines.
EXCLUDED = {"mcm-2024-a-lamprey", "mcm-2024-c-tennis-momentum"}


def metrics(adjusted=False):
    published = table("published.csv")
    ids = {r["task"] for r in published}
    assert len(ids) == len(published) == 17
    assert EXCLUDED <= ids
    selected = ids - EXCLUDED if adjusted else ids
    assert len(selected) == (15 if adjusted else 17)

    def task_mean(rows, column):
        matched = [D(r[column]) for r in rows if r["task"] in selected]
        assert len(matched) == len(selected)
        return mean(matched)

    values = {k: [task_mean(published, k), None] for k in (*RATES, *sorted(PROVIDER))}
    local = table("results.csv")
    ref = table("published-usage.csv")
    assert len(ref) == len(ids) * len(RATES)
    for name, rates in RATES.items():
        records = [r for r in ref if r["variant"] == name]
        assert len(records) == 17 and {r["task"] for r in records} == ids
        for row in records:
            counts = [int(row[k]) for k in ("cached_input", "new_input", "output_incl_reasoning")]
            assert min(counts) >= 0
            assert sum(n * rate for n, rate in zip(counts, rates)) == D(row["usd"]) * 1_000_000
        values[name][1] = task_mean(records, "usd")
    # Preserve strict scores separately. Only the 1214 rerun uses filename-only rescoring.
    oc = table("opencode-1214.csv")
    fixes = {"cumcm-2024-c-crop-planting", "mcm-2024-a-lamprey"}
    assert {r["task"] for r in oc} == ids and len(oc) == len(ids)
    for r in oc:
        t = r["task"]
        assert r["variant"] == "OpenCode1214" and D(0) <= D(r["filename_only_multi_o"]) <= 100
        assert int(r["cached_input"]) + int(r["new_input"]) + int(r["output"]) == int(r["total_tokens"])
        assert (r["submitted_filename"] != t + "_result.json") == (t in fixes)
        if t in fixes:
            assert r["valid"] == "0" and D(r["multi_o"]) == 0
        else:
            assert r["valid"] == "1" and r["multi_o"] == r["filename_only_multi_o"]
    local.extend(oc)
    for name in ("D2", "M", "OpenCode", "OpenCode1214", "Astra"):
        records = [r for r in local if r["variant"] == name]
        assert len(records) == 17 and {r["task"] for r in records} == ids
        usd = []
        for row in records:
            # Provider USD list rates, not a foreign exchange conversion.
            if name == "Astra":
                assert row["currency"] == "USD"
                cost = D(row["cost"])
            else:
                assert row["currency"] == "CNY" and not int(row["cache_write"])
                cost = (D(".003") * int(row["cached_input"]) + D(".15") * int(row["new_input"])
                        + D(".60") * int(row["output"])) / 1_000_000
                assert cost == D(row["cost"]) * D(".15")
            if row["task"] in selected:
                usd.append(cost)
        column = "filename_only_multi_o" if name == "OpenCode1214" else "multi_o"
        values[name] = [task_mean(records, column), mean(usd)]
    # Costs are full arm totals. Incremental M calls are included exactly once.
    by_task = {(r["task"], r["variant"]):r for r in local}
    for name, filename in [("AstraM", "astra-m.csv"), ("Flash1214D", "flash-1214-d.csv"),
                           ("Flash1214M", "flash-1214-m.csv")]:
        if not (ROOT/filename).exists():
            continue
        records = table(filename)
        assert len(records) == 17 and {r["task"] for r in records} == ids
        for row in records:
            t = row["task"]
            assert row["variant"] == name
            assert 0 <= D(row["multi_o"]) <= 100 and row["valid"] in ("0","1")
            assert 0 <= int(row["picked"]) <= int(row["ready"]) <= 1
            by_task[t,name] = row
            hit, new, writes, out = (int(row[k]) for k in ("cached_input","new_input","cache_write","output"))
            assert min(hit,new,writes,out) >= 0 and hit+new+writes+out == int(row["total_tokens"])
            if name == "AstraM":
                assert row["currency"] == "USD"
                assert D(row["cost"]) * 10_000_000 == 4*hit + 80*new + 100*writes + 400*out
                d = by_task[t,"Astra"]
                for key, suffix in (("cost","usd"),("total_tokens","tokens"),("calls","calls")):
                    assert D(row[key]) == D(d[key]) + D(row["alt_"+suffix]) + D(row["judge_"+suffix])
            else:
                assert row["currency"] == "CNY" and not writes
                assert D(row["cost"]) * 100_000_000 == 2*hit + 100*new + 400*out
                if name.endswith("D"):
                    continue
                d = by_task[t,"Flash1214D"]
            assert all(D(row[k]) >= D(d[k]) for k in ("cost","total_tokens","calls"))
            if row["picked"] == "0":
                assert abs(D(row["multi_o"]) - D(d["multi_o"])) <= D("0.00000001")
        factor = 1 if name == "AstraM" else D(".15")
        values[name] = [task_mean(records, "multi_o"), factor * task_mean(records, "cost")]
    assert ("Flash1214M" in values) == ("Flash1214D" in values)
    return values


def chart(data, zh, small, adjusted=False):
    def tr(cn, en):
        return cn if zh else en

    w, h = (464, 762) if small else (1200, 844)
    left, right, top, bottom = (62, 438, 194, 504) if small else (112, 951, 180, 630)
    low, high = 48, 70
    xmin, xmax = .039, 8

    def fx(x):
        return left + math.log(float(x) / xmin) / math.log(xmax / xmin) * (right - left)

    def fy(y):
        return bottom - (float(y) - low) / (high - low) * (bottom - top)

    def point(k):
        score, price = data[k]
        assert low <= score <= high and xmin <= price <= xmax
        return fx(price), fy(score)

    if adjusted:
        title = tr("TB-MathModel · 修正后 15 题", "TB-MathModel · Adjusted · 15 tasks")
    else:
        title = tr("TB-MathModel · 修正前 17 题", "TB-MathModel · Original · 17 tasks")
    desc = tr("横轴为每题平均估算费用，纵轴为 Multi-O 均分。实测与官方分开标注。",
              "Estimated mean cost per task and mean Multi-O score. Local and reported results are labeled.")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-labelledby="title desc">',
           f'<title id="title">{title}</title><desc id="desc">{desc}</desc>',
           '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,"PingFang SC",sans-serif;'
           'font-variant-numeric:tabular-nums}</style>',
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="23" fill="#ffffff" stroke="#d7dfe9" stroke-width="2"/>']
    ink, soft, axis, gray = "#142339", "#455770", "#354860", "#687688"
    blue, cyan, purple = "#1362ce", "#008272", "#7145bc"

    def label(x, y, s, size=20, fill=ink, anchor="start", weight=450):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-weight="{weight}" '
                   f'font-size="{size}" fill="{fill}">{escape(s)}</text>')

    def line(x, y, u, v, color=axis, width=1.5, dash=""):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" '
                   f'stroke="{color}" stroke-width="{width}"{pattern}/>')

    def mark(x, y, kind, color, r):
        if kind == "plus":
            line(x-r, y, x+r, y, color, r*.60)
            line(x, y-r, x, y+r, color, r*.60)
            return
        if kind == "ring":
            out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="white" stroke="{color}" stroke-width="{r*.42}"/>')
            return
        if kind == "dot":
            out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}"/>')
            return
        if kind == "star":
            angles = [-math.pi / 2 + i * math.pi / 5 for i in range(10)]
            pts = [(math.cos(a) * (.43 if i % 2 else 1), math.sin(a) * (.43 if i % 2 else 1))
                   for i, a in enumerate(angles)]
        else:
            pts = {"square": [(-1, -1), (1, -1), (1, 1), (-1, 1)],
                   "diamond": [(0, -1), (1, 0), (0, 1), (-1, 0)],
                   "triangle": [(0, -1), (1, .85), (-1, .85)]}[kind]
        coords = " ".join(f"{x+r*a:.2f},{y+r*b:.2f}" for a, b in pts)
        out.append(f'<polygon fill="{color}" points="{coords}"/>')

    def legend(x, y, style, color, name):
        mark(x, y, style, color, (10 if small else 13) if style == "star" else (6 if small else 8))
        label(x + (14 if small else 20), y + (5 if small else 7), name, 15 if small else 19)

    label(22 if small else 40, 38 if small else 54, title, 22 if small else 33, weight=700)
    ours = tr("我们实测", "Our runs")
    pub = tr("TB-MathModel 官方", "TB-MathModel")
    newer = "Flash1214M" in data
    orange = "#bc480b"
    teal = "#00596a"
    if small:
        label(22, 70, ours, 15, soft, weight=600)
        legend(105, 65, "star", blue, "deepseek-1017")
        legend(260, 65, "diamond", purple, "GPT-6.3 Astra High")
        if newer:
            legend(105, 94, "star", orange, "deepseek-1214")
            legend(260, 94, "dot", cyan, "OpenCode · 1017")
        else:
            legend(105, 94, "dot", cyan, "OpenCode · deepseek-1017")
        legend(260, 123, "ring", teal, "OpenCode · 1214†")
        label(22, 157, tr("官方对照*", "Reported*"), 14, soft, weight=600)
        legend(105, 152, "square", gray, "Flash")
        legend(191, 152, "triangle", gray, "Flash (max)")
        legend(325, 152, "plus", gray, "GPT-5.5 xhigh")
    else:
        label(42, 99, ours, 20, soft, weight=600)
        if newer:
            legend(176, 92, "star", blue, "deepseek-1017")
            legend(368, 92, "star", orange, "deepseek-1214")
            legend(558, 92, "dot", cyan, "OpenCode · 1017")
            legend(967, 92, "diamond", purple, "GPT-6.3 Astra High")
        else:
            legend(176, 92, "star", blue, "deepseek-1017 · D → M")
            legend(518, 92, "dot", cyan, "OpenCode · deepseek-1017")
            legend(967, 92, "diamond", purple, "GPT-6.3 Astra High · D" + (" → M" if "AstraM" in data else ""))
        legend(760, 92, "ring", teal, "OpenCode · 1214†")
        label(42, 139, tr("官方对照*", "Reported*"), 20, soft, weight=600)
        legend(196, 132, "square", gray, "OpenCode · V4.1 Flash")
        legend(518, 132, "triangle", gray, "OpenCode · V4.1 Flash (max)")
        legend(881, 132, "plus", gray, "Codex · GPT-5.5 xhigh")

    # The two endpoints are two configurations of one paired experiment.
    line(left, top, left, bottom)
    line(left, bottom, right, bottom)
    for v in (50, 55, 60, 65, 70):
        y = fy(v)
        line(left-7, y, left, y)
        label(left-12, y+(5 if small else 7), f"{v}%", 15 if small else 21, anchor="end")
    for v in (.05, .1, .2, .5, 1, 2, 5):
        x = fx(v)
        line(x, bottom, x, bottom+7)
        label(x, bottom+(25 if small else 33), f"${v:.2f}" if v < 1 and not small else "$" + str(v), 14 if small else 20, anchor="middle")
    if not small:
        out.append(f'<g transform="translate(40 {(top+bottom)/2}) rotate(-90)">')
        label(0, 0, tr("Multi-O 均分", "Multi-O score"), 22, axis, "middle")
        out.append("</g>")
    caption = tr("平均每题费用（美元估算，对数轴）", "Estimated cost per task (USD, log scale)")
    label((left+right)/2, bottom+(55 if small else 86), caption, 16 if small else 23, axis, "middle")

    def series(key, marker, color, name, dx, dy, anchor="start"):
        x, y = point(key)
        score, cost = data[key]
        source = pub if color == gray else ours + " · " + {"D2":"deepseek-1017", "M":"deepseek-1017", "Flash1214D":"deepseek-1214", "Flash1214M":"deepseek-1214", "Astra":"GPT-6.3 Astra High", "AstraM":"GPT-6.3 Astra High", "OpenCode":"deepseek-1017", "OpenCode1214":"deepseek-1214"}[key]
        out.append(f'<g id="{key}"><title>{source} · {name} · {score:.2f}% · ${cost:.4f}</title>')
        rad = (11 if small else 15) if marker == "star" else (6 if small else 9)
        mark(x, y, marker, color, rad)
        label(x+dx, y+dy, f"{name}  {score:.2f}", 14 if small else 19,
              soft if color == gray else color, anchor, 550 if color == gray else 620)
        out.append("</g>")

    line(*point("D2"), *point("M"), blue, 2.8 if small else 3.6)
    d_offset = (16, 5) if small else (24, 6)
    if not adjusted:
        d_offset = (13, 11) if small else (19, 12)
    series("D2", "star", blue, "D", *d_offset)
    series("M", "star", blue, "M", 14 if small else 19, 5 if small else 7)
    if newer:
        line(*point("Flash1214D"), *point("Flash1214M"), orange, 2.8 if small else 3.6, "5 4")
        if adjusted:
            if small:
                x, y = point("Flash1214D")
                line(x, y-11, x, y-26, orange, 1.25)
            series("Flash1214D", "star", orange, "D", 10 if small else 0, -32 if small else -22, "middle")
            series("Flash1214M", "star", orange, "M", 14 if small else 20, 6)
        else:
            x, y = point("Flash1214D")
            line(x, y-11, x-(5 if small else 6), y-(22 if small else 19), orange, 1.25)
            x, y = point("Flash1214M")
            line(x+4, y-9, x+11, y-(17 if small else 24), orange, 1.25)
            series("Flash1214D", "star", orange, "D", -6 if small else -8, -27 if small else -24, "middle")
            series("Flash1214M", "star", orange, "M", 13 if small else 9, -22 if small else -30)
    line(*point("OpenCode"), *point("OpenCode1214"), cyan, 2.8 if small else 3.6)
    if adjusted:
        x, y = point("OpenCode")
        line(x, y-10, x, y-25, cyan, 1.25)
        series("OpenCode", "dot", cyan, "1017", -6, -31)
        x, y = point("OpenCode1214")
        line(x, y+10, x, y+47, teal, 1.4)
        series("OpenCode1214", "ring", teal, "1214†", -8, 66 if small else 69)
    else:
        series("OpenCode", "dot", cyan, "1017", 11 if small else 16, 5)
        x, y = point("OpenCode1214")
        line(x, y+10, x, y+24, teal, 1.4)
        series("OpenCode1214", "ring", teal, "1214†", -6, 40 if small else 44)
    if "AstraM" in data:
        line(*point("Astra"), *point("AstraM"), purple, 2.8 if small else 3.6, "7 5")
        series("AstraM", "diamond", purple, "M", 6, -17 if small else -22, "end")
    series("Astra", "diamond", purple, "D", -13, 5, "end")
    series("flash_opencode", "square", gray, "OpenCode" if small else "OpenCode · Flash", 12 if small else 19, 6)
    series("flash_opencode_max", "triangle", gray, "Flash (max)" if small else "OpenCode · Flash (max)", 12 if small else 19, 6)
    series("codex_gpt55_xhigh", "plus", gray, "GPT-5.5" if small else "Codex · GPT-5.5 xhigh", 4, 26 if small else 34, "end")

    # No x coordinate is assigned to the two runs lacking a matched cost.
    unknown = tr("官方对照 · 费用未知", "Reported · cost unavailable")
    if small:
        line(21, 580, w-21, 580, "#d7dfe9")
        label(22, 608, unknown, 15, soft)
    else:
        line(977, top-6, 977, bottom, "#d7dfe9")
        label(998, top+7, tr("官方 · 费用未知", "Cost unavailable"), 18, soft)
    for i, (key, name, model) in enumerate([("claude_fable51","Claude Code","Fable 5.1"),
                                            ("codex_gpt6_astra","Codex","GPT-6 Astra")]):
        score, cost = data[key]
        assert cost is None
        out.append(f'<g id="{key}"><title>{pub} · {name} · {model} · {score:.2f}%</title>')
        if small:
            x = 29 + 221*i
            mark(x, 632, "square", gray, 6)
            label(x+14, 637, name, 15, soft)
            label(x+14, 660, f"{model}  {score:.2f}", 16, weight=600)
        else:
            y=fy(score)
            mark(1002, y, "square", gray, 7)
            label(1020, y-18, name, 16, soft)
            label(1020, y+6, f"{model}  {score:.2f}", 18, weight=600)
        out.append("</g>")
    line(22 if small else 40, h-83 if small else h-92, w-(22 if small else 40),
         h-83 if small else h-92, "#d7dfe9")
    source = tr("* 数据来源 · Terminal-Bench Math Modeling", "* Source · Terminal-Bench Math Modeling")
    note = (tr("均分与每题费用均剔除七鳃鳗和网球动量", "Both means exclude Lamprey and Tennis Momentum")
            if adjusted else tr("取相同的 17 道题，按题等权平均", "Equal weight for the same 17 tasks"))
    correction = tr("† OpenCode 1214 仅更正提交文件名后复评", "† OpenCode 1214 rescored after filename fixes only")
    if small:
        label(22, h-60, source, 14, soft)
        label(22, h-39, note, 14, soft)
        label(22, h-18, correction, 14, soft)
    else:
        label(40, h-54, source, 18, soft)
        label(w-40, h-54, note, 18, soft, "end")
        label(40, h-24, correction, 18, soft)
    return "\n".join(out + ["</svg>", ""])


def main():
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("Usage: model_cost.py [--check]")
    for adjusted in (False, True):
        data = metrics(adjusted)
        stem = "model-cost-adjusted" if adjusted else "model-cost"
        for zh in (False, True):
            for small in (False, True):
                name = stem + (".zh-CN" if zh else "") + (".small" if small else "") + ".svg"
                doc = chart(data, zh, small, adjusted)
                if "--check" in sys.argv:
                    if (ROOT/name).read_text(encoding="utf8") != doc:
                        raise SystemExit("Chart mismatch: " + name)
                else:
                    (ROOT/name).write_text(doc, encoding="utf8")


if __name__ == "__main__":
    main()
