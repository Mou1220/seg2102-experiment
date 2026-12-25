"""results/*.csv -> results/tables.md and results/fig_*.png"""
import csv, os, statistics as st
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import RESULTS

def load(name):
    p = os.path.join(RESULTS, name)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []

def group(rows, keys):
    g = defaultdict(list)
    for r in rows:
        g[tuple(r[k] for k in keys)].append(r)
    return g

def table(title, head, rows):
    return f"\n## {title}\n\n|{'|'.join(head)}|\n|{'---|'*len(head)}\n" + \
        "".join("|" + "|".join(map(str, r)) + "|\n" for r in rows)

bench = load("benchmark.csv")
g = group(bench, ["config", "nodes", "dataset", "workload", "clients"])
mean = lambda rs, k: st.fmean(float(r[k]) for r in rs)
sd = lambda rs, k: st.stdev([float(r[k]) for r in rs]) if len(rs) > 1 else 0.0
out = table("Benchmark (mean of repeats; ± is standard deviation)",
    ["config", "nodes", "orders", "workload", "clients", "ops/s", "p95 ms", "p99 ms", "errors"],
    [[*k, f"{mean(v,'throughput'):.0f} ± {sd(v,'throughput'):.0f}", f"{mean(v,'p95_ms'):.2f}",
      f"{mean(v,'p99_ms'):.2f}", sum(int(r["errors"]) for r in v)] for k, v in g.items()])

W = ["read", "write", "mixed_80_20", "txn"]
def bars(fname, title, ylabel, series, xlabels, metric):
    plt.figure(figsize=(3.5, 2.6))
    width = 0.8 / len(series)
    for i, (label, keys) in enumerate(series.items()):
        xs = [j + i * width for j, k in enumerate(keys) if k in g]
        have = [g[k] for k in keys if k in g]
        plt.bar(xs, [mean(v, metric) for v in have], width, label=label,
                yerr=[sd(v, metric) for v in have], capsize=2)
    plt.xticks([j + 0.4 - width / 2 for j in range(len(xlabels))], xlabels, fontsize=7)
    plt.ylabel(ylabel, fontsize=8); plt.yticks(fontsize=7); plt.title(title, fontsize=8)
    plt.legend(fontsize=6); plt.tight_layout()
    plt.savefig(os.path.join(RESULTS, fname), dpi=300); plt.close()

if bench:
    big = str(max(int(r["dataset"]) for r in bench))
    top = str(max(int(r["clients"]) for r in bench))
    configs = sorted({r["config"] for r in bench})
    for metric, ylabel, f in [("throughput", "Throughput (ops/s)", "fig_throughput.png"),
                              ("p95_ms", "p95 latency (ms)", "fig_p95.png"),
                              ("p99_ms", "p99 latency (ms)", "fig_p99.png")]:
        bars(f, f"3 nodes, {big} orders, {top} clients", ylabel,
             {c: [(c, "3", big, w, top) for w in W] for c in configs}, W, metric)
    for w in W:
        cl = sorted({r["clients"] for r in bench}, key=int)
        bars(f"fig_clients_{w}.png", f"{w}: concurrency (3 nodes)", "ops/s",
             {c: [(c, "3", big, w, x) for x in cl] for c in configs}, cl, "throughput")
        sizes = sorted({r["dataset"] for r in bench}, key=int)
        bars(f"fig_size_{w}.png", f"{w}: dataset size (3 nodes)", "ops/s",
             {c: [(c, "3", s, w, top) for s in sizes] for c in configs}, sizes, "throughput")
    bars("fig_nodes.png", f"1 vs 3 nodes, write, {top} clients", "ops/s",
         {f"{n} node": [(c, n, big, "write", top) for c in configs] for n in ["1", "3"]},
         configs, "throughput")

ig = group(load("integrity.csv"), ["config", "mode"])
if ig:
    cols = ["confirmed_sales", "final_stock", "oversold", "lost_updates", "retries", "errors"]
    out += table("Integrity: 500 buyers, 100 items (mean of repeats)", ["config", "mode", *cols],
                 [[*k, *[f"{mean(v,c):.1f}" for c in cols]] for k, v in ig.items()])
for fname, title in [("constraints.csv", "Atomicity and constraints"), ("rbac.csv", "Access control"),
                     ("environment.csv", "Environment")]:
    rows = load(fname)
    if rows:
        head = [h for h in rows[0] if h != "timestamp"]
        out += table(title, head, [[r[h] for h in head] for r in rows])
open(os.path.join(RESULTS, "tables.md"), "w").write(out)
print("written", RESULTS)
