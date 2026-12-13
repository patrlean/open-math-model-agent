"""Check the public TB-MathModel metrics and print the report tables offline."""
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path


DATA = Path(__file__).with_name("results.csv")
RUNS = ("A", "B", "C", "D1", "OpenCode", "D1+V", "D2", "K", "M", "KM", "E", "Q", "Astra")
PAIRS = (
    ("A", "B"), ("B", "C"), ("C", "D1"), ("A", "D1"), ("D1", "OpenCode"),
    ("D1", "D1+V"), ("D1", "D2"), ("D2", "K"), ("D2", "M"), ("K", "KM"),
    ("D2", "KM"), ("D2", "E"), ("D2", "Q"), ("D2", "Astra"),
)
TOKENS = ("cached_input", "new_input", "cache_write", "output")
COUNTS = ("valid", "calls", *TOKENS, "total_tokens")
RATES = {
    "CNY": (D("0.02"), 1, 0, 4),
    "USD": (D("0.40"), 8, 10, 40),
}


def require(ok, label):
    if not ok:
        raise ValueError(f"Inconsistent data: {label}")


def read_metrics(filename):
    runs = {name: {} for name in RUNS}
    with filename.open(encoding="utf-8", newline="") as src:
        for r in csv.DictReader(src):
            task, name = r["task"], r["variant"]
            key = (task, name)
            require(name in runs and task and task not in runs[name], key)
            for field in COUNTS:
                r[field] = int(r[field])
                require(r[field] >= 0, (key, field))
            r["multi_o"], r["cost"] = D(r["multi_o"]), D(r["cost"])
            require(r["valid"] in (0, 1) and 0 <= r["multi_o"] <= 100, key)
            require(r["valid"] or r["multi_o"] == 0, (key, "missing result"))
            require(r["calls"] > 0 and sum(r[f] for f in TOKENS) == r["total_tokens"], key)
            unit = "USD" if name == "Astra" else "CNY"
            require(r["currency"] == unit and (unit == "USD" or r["cache_write"] == 0), key)
            bill = sum(r[f] * rate for f, rate in zip(TOKENS, RATES[unit])) / 1_000_000
            require(bill == r["cost"], (key, "cost"))
            for field, applicable in (("handoff", ("K", "KM")), ("candidate_ready", ("M", "KM"))):
                require(r[field] in (("0", "1") if name in applicable else ("",)), (key, field))
            runs[name][task] = r

    tasks = set(runs["A"])
    require(len(tasks) == 17 and all(set(run) == tasks for run in runs.values()), "task set")
    for task in tasks:
        rows = {name: run[task] for name, run in runs.items()}
        require(rows["K"]["handoff"] == rows["KM"]["handoff"], task)
        require(rows["M"]["candidate_ready"] == rows["KM"]["candidate_ready"], task)
        require(rows["D1"]["multi_o"] == rows["D1+V"]["multi_o"], task)
        if rows["K"]["handoff"] == "0":
            for base, alt in (("D2", "K"), ("M", "KM")):
                require(all(rows[base][f] == rows[alt][f] for f in (*COUNTS, "multi_o", "cost")), task)
        if rows["M"]["candidate_ready"] == "0":
            for base, alt in (("D2", "M"), ("K", "KM")):
                require(rows[base]["multi_o"] == rows[alt]["multi_o"], task)
    return runs


def aggregate(run):
    sums = {f: sum(r[f] for r in run.values()) for f in (*COUNTS, "cost", "multi_o")}
    sums["multi_o"] /= len(run)
    sums["currency"] = next(iter(run.values()))["currency"]
    return sums


def comparison(base, alt):
    diffs = [alt[t]["multi_o"] - base[t]["multi_o"] for t in base]
    rounded = [d.quantize(D(".01"), rounding=ROUND_HALF_UP) for d in diffs]
    wins = sum(d > 0 for d in rounded)
    ties = rounded.count(0)
    losses = len(rounded) - wins - ties
    total = sum(diffs)
    leave_one_out = [(total - d) / (len(diffs) - 1) for d in diffs]
    return total / len(diffs), f"{wins}/{ties}/{losses}", min(leave_one_out), max(leave_one_out)


def change(a, b):
    return f"{100 * (D(b) / a - 1):+.2f}%"


def report(runs):
    sums = {name: aggregate(run) for name, run in runs.items()}
    print("| Run | Multi-O | Valid | Calls | Tokens | Cost |")
    print("|---|---:|---:|---:|---:|---:|")
    for name, s in sums.items():
        print(f"| {name} | {s['multi_o']:.4f} | {s['valid']}/{len(runs[name])} | "
              f"{s['calls']:,} | {s['total_tokens']:,} | {s['currency']} {s['cost']:.4f} |")
    print("\n| Base → Run | Δ pp | W/T/L | Δ calls | Δ tokens | Δ cost | Omit one task (pp) |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for x, y in PAIRS:
        a, b = sums[x], sums[y]
        delta, counts, low, high = comparison(runs[x], runs[y])
        cost = change(a["cost"], b["cost"]) if a["currency"] == b["currency"] else "—"
        print(f"| {x} → {y} | {delta:+.4f} | {counts} | {b['calls'] - a['calls']:+,} | "
              f"{change(a['total_tokens'], b['total_tokens'])} | {cost} | {low:+.2f} to {high:+.2f} |")


if __name__ == "__main__":
    report(read_metrics(DATA))
