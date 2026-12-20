#!/usr/bin/env python3
"""Draw every graph of the report from data/all_runs.csv (+ data/p6_candidates.csv).

Run:  python3 extract_stats.py && python3 make_graphs.py
Writes graphs/*.png and data/p6_results.csv (cost and geometric-mean IPC per design).
"""
import csv
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "graphs")
os.makedirs(OUT, exist_ok=True)

# ---- style: one colour + marker per benchmark, used in every graph -------------------
B = {"compress95": dict(c="#2a78d6", dark="#1c5aa6", m="o"),
     "go":         dict(c="#eb6834", dark="#b5481b", m="s")}
BENCHES = ["compress95", "go"]
INK, MUTED, GRID = "#1a1a19", "#6b6a66", "#e4e3df"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10.5, "axes.titleweight": "bold",
    "axes.labelsize": 9, "axes.edgecolor": MUTED, "axes.linewidth": 0.8, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "text.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.7,
    "axes.axisbelow": True, "legend.frameon": False, "legend.fontsize": 9, "lines.linewidth": 2,
    "lines.markersize": 6.5, "figure.dpi": 100, "savefig.dpi": 220, "savefig.bbox": "tight",
})

# ---- data ---------------------------------------------------------------------------
RUNS = {}
with open(os.path.join(DATA, "all_runs.csv")) as f:
    for r in csv.DictReader(f):
        RUNS[(r["benchmark"], r["part"], r["config"])] = r


def val(bench, part, config, stat):
    return float(RUNS[(bench, part, config)][stat])


def label_points(ax, xs, ys, fmt, color, dy=7):
    """Write the value next to every point.  dy = one offset (points) or one per point;
    'L' / 'R' put the label to the left / right of the marker instead."""
    dys = dy if isinstance(dy, (list, tuple)) else [dy] * len(xs)
    for x, y, d in zip(xs, ys, dys):
        if d is None:
            continue
        if d == "L":
            xy, ha, va = (-8, 0), "right", "center"
        elif d == "R":
            xy, ha, va = (8, 0), "left", "center"
        else:
            xy, ha, va = (0, d), "center", ("bottom" if d >= 0 else "top")
        ax.annotate(fmt % y, (x, y), textcoords="offset points", xytext=xy, ha=ha, va=va,
                    fontsize=7.5, color=color)


def mark_default(ax, x, text="default config", side="right"):
    ax.axvline(x, color=MUTED, lw=0.9, ls=":", zorder=1)
    if text:
        ax.annotate(text, (x, 1.0), xycoords=("data", "axes fraction"),
                    xytext=(3 if side == "right" else -3, -2), textcoords="offset points",
                    fontsize=7, color=MUTED, va="top", ha="left" if side == "right" else "right")


def save(fig, name):
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)
    print("wrote graphs/" + name)


# =====================================================================================
# Part 1 - instruction mix (stacked bars)
# =====================================================================================
def fig1():
    classes = [("loads", "pct_loads", "#1baf7a"), ("stores", "pct_stores", "#eda100"),
               ("branches", "pct_branches", "#6250d6"), ("other", None, "#b9b8b2")]
    fig, ax = plt.subplots(figsize=(6.6, 2.5))
    for i, b in enumerate(BENCHES):
        left, rest = 0.0, 100.0
        for name, key, col in classes:
            v = val(b, "P1", "baseline", key) if key else rest
            rest -= v if key else 0
            ax.barh(i, v, left=left, color=col, edgecolor="white", linewidth=2, height=0.55,
                    label=name if i == 0 else None)
            ax.text(left + v / 2, i, "%.1f%%" % v, ha="center", va="center", fontsize=8.5, color=INK)
            left += v
    ax.set_yticks(range(len(BENCHES)), BENCHES)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of committed instructions (%)")
    ax.set_title("Figure 1: Instruction mix (default configuration, full run)")
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.32))
    save(fig, "fig1_instruction_mix.png")


# =====================================================================================
# Part 2 - width, in-order vs out-of-order
# =====================================================================================
WIDTHS = [1, 2, 4, 8]


def fig2():
    xs = range(len(WIDTHS))
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    place = {("compress95", "ooo"): [None, 7, 7, 7], ("compress95", "inorder"): [None, 7, None, "R"],
             ("go", "ooo"): ["L", None, 7, "R"], ("go", "inorder"): [-8, -8, -8, "R"]}
    both = val("compress95", "P2", "w1_ooo", "sim_IPC")
    for b in BENCHES:
        for mode, ls, name in (("ooo", "-", "out-of-order"), ("inorder", "--", "in-order")):
            ys = [val(b, "P2", "w%d_%s" % (w, mode), "sim_IPC") for w in WIDTHS]
            ax.plot(xs, ys, ls=ls, color=B[b]["c"], marker=B[b]["m"],
                    markerfacecolor=B[b]["c"] if mode == "ooo" else "white",
                    markeredgecolor=B[b]["c"], markeredgewidth=1.6, label="%s, %s" % (b, name))
            label_points(ax, xs, ys, "%.2f", B[b]["dark"], dy=place[(b, mode)])
    ax.annotate("%.2f" % val("go", "P2", "w2_ooo", "sim_IPC"), (1, val("go", "P2", "w2_ooo", "sim_IPC")), textcoords="offset points",
                xytext=(6, 10), fontsize=7.5, color=B["go"]["dark"], ha="left", va="bottom")
    ax.annotate("%.2f" % val("compress95", "P2", "w4_inorder", "sim_IPC"),
                (2, val("compress95", "P2", "w4_inorder", "sim_IPC")), textcoords="offset points",
                xytext=(8, 3), fontsize=7.5, color=B["compress95"]["dark"], ha="left", va="bottom")
    ax.annotate("%.2f (both)" % both, (0, both), textcoords="offset points", xytext=(-8, 0), ha="right",
                va="center", fontsize=7.5, color=B["compress95"]["dark"])
    ax.set_xticks(list(xs), ["1", "2", "4 (default)", "8"])
    ax.set_xlim(-0.55, 3.35)
    ax.set_xlabel("Machine width W (instructions per cycle, log2 scale)\n"
                  "[-fetch:ifqsize = -decode:width = -issue:width = -commit:width = -res:ialu = W]")
    ax.set_ylabel("IPC (instructions per cycle)")
    ax.set_ylim(0, 3.5)
    ax.set_title("Figure 2: IPC vs machine width, in-order and out-of-order issue\n(RUU 64, LSQ 32)")
    ax.legend(loc="upper left")
    save(fig, "fig2_ipc_vs_width.png")

    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    for b in BENCHES:
        ys = [val(b, "P2", "w%d_inorder" % w, "sim_cycle") / val(b, "P2", "w%d_ooo" % w, "sim_cycle")
              for w in WIDTHS]
        ax.plot(xs, ys, color=B[b]["c"], marker=B[b]["m"], label=b)
        label_points(ax, xs, ys, "%.2f", B[b]["dark"],
                     dy=[-8, 7, 7, 7] if b == "compress95" else [7, -8, -8, -8])
    ax.axhline(1, color=MUTED, lw=0.9, ls=":")
    ax.set_xticks(list(xs), ["1", "2", "4 (default)", "8"])
    ax.set_xlabel("Machine width W (instructions per cycle, log2 scale)")
    ax.set_ylabel("Speedup (in-order cycles / out-of-order cycles)", fontsize=8.5)
    ax.set_ylim(0.6, 4.0)
    ax.set_title("Figure 3: Speedup of out-of-order over in-order issue vs machine width")
    ax.legend(loc="upper left")
    save(fig, "fig3_ooo_speedup.png")


# =====================================================================================
# Part 3 - RUU size
# =====================================================================================
RUUS = [4, 8, 16, 32, 64, 128]


def fig3():
    xs = range(len(RUUS))
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    for b in BENCHES:
        ys = [val(b, "P3", "ruu%d" % r, "sim_IPC") for r in RUUS]
        ax.plot(xs, ys, color=B[b]["c"], marker=B[b]["m"], label=b)
        label_points(ax, xs, ys, "%.2f", B[b]["dark"], dy=7 if b == "compress95" else -8)
    ax.set_xticks(list(xs), [str(r) for r in RUUS])
    ax.set_xlabel("RUU size (entries, log2 scale)  [-ruu:size, with -lsq:size = RUU/2]")
    ax.set_ylabel("IPC (instructions per cycle)")
    ax.set_ylim(0, 2.6)
    ax.set_title("Figure 4: IPC vs RUU (instruction window) size, W = 4")
    mark_default(ax, 2)
    ax.legend(loc="lower right")
    save(fig, "fig4_ipc_vs_ruu.png")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.6))
    for b in BENCHES:
        occ = [val(b, "P3", "ruu%d" % r, "ruu_occupancy") for r in RUUS]
        full = [100 * val(b, "P3", "ruu%d" % r, "ruu_full") for r in RUUS]
        a1.plot(xs, occ, color=B[b]["c"], marker=B[b]["m"], label=b)
        label_points(a1, xs, occ, "%.1f", B[b]["dark"],
                     dy=[7, 7, 7, 7, 7, 7] if b == "compress95" else [-8, -8, -8, -8, -8, -8])
        a2.plot(xs, full, color=B[b]["c"], marker=B[b]["m"], label=b)
        label_points(a2, xs, full, "%.1f%%", B[b]["dark"], dy=7 if b == "compress95" else -8)
    a1.set_ylim(-3, 40)
    a1.set_yticks(range(0, 41, 10))
    a1.set_ylabel("Average RUU occupancy (entries)")
    a1.set_title("(a) Average occupancy  [ruu_occupancy]", fontsize=9.5)
    a2.set_ylim(-8, 85)
    a2.set_yticks(range(0, 81, 20))
    a2.set_ylabel("Cycles with the RUU full (%)")
    a2.set_title("(b) Fraction of cycles full  [ruu_full]", fontsize=9.5)
    for a in (a1, a2):
        a.set_xticks(list(xs), [str(r) for r in RUUS])
        a.set_xlabel("RUU size (entries, log2 scale)  [-ruu:size]")
    mark_default(a1, 2, side="left")
    mark_default(a2, 2)
    a1.legend(loc="upper left", bbox_to_anchor=(0.0, 0.9))
    a2.legend(loc="upper right")
    fig.suptitle("Figure 5: RUU occupancy and RUU-full cycles vs RUU size, W = 4",
                 fontsize=10.5, fontweight="bold", y=1.0)
    fig.tight_layout()
    save(fig, "fig5_ruu_occupancy.png")


# =====================================================================================
# Part 4 - memory hierarchy
# =====================================================================================
def two_panel(part, configs, ticks, xlabel, title, name, default_idx, mr_dy):
    xs = range(len(configs))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.6))
    for b in BENCHES:
        # miss rate from the raw counters (dl1.miss_rate is printed with only 4 decimals)
        mr = [100 * val(b, part, c, "dl1.misses") / val(b, part, c, "dl1.accesses") for c in configs]
        ipc = [val(b, part, c, "sim_IPC") for c in configs]
        a1.plot(xs, mr, color=B[b]["c"], marker=B[b]["m"], label=b)
        label_points(a1, xs, mr, "%.2f%%", B[b]["dark"], dy=mr_dy[b])
        a2.plot(xs, ipc, color=B[b]["c"], marker=B[b]["m"], label=b)
        label_points(a2, xs, ipc, "%.3f", B[b]["dark"], dy=7 if b == "compress95" else -8)
    top = a1.get_ylim()[1]
    a1.set_ylim(-0.09 * top, top * 1.12)
    a1.set_yticks([t for t in a1.get_yticks() if 0 <= t <= top * 1.12])
    a1.set_ylabel("L1 data-cache miss rate (%)")
    a1.set_title("(a) Miss rate  [dl1.misses / dl1.accesses]", fontsize=9.5)
    a2.set_ylabel("IPC (instructions per cycle)")
    a2.set_title("(b) IPC  [sim_IPC]", fontsize=9.5)
    a2.set_ylim(0, 2.5)
    for a in (a1, a2):
        a.set_xticks(list(xs), ticks)
        a.set_xlim(-0.3, len(configs) - 0.7)
        a.set_xlabel(xlabel)
    mark_default(a1, default_idx, side="left")
    mark_default(a2, default_idx, side="left")
    a1.legend(loc="upper right")
    a2.legend(loc="lower left", bbox_to_anchor=(0.0, 0.05))
    fig.suptitle(title, fontsize=10.5, fontweight="bold", y=1.0)
    fig.tight_layout()
    save(fig, name)


def fig4():
    two_panel("P4a", ["dl1_1KB", "dl1_4KB", "dl1_16KB", "dl1_64KB"], ["1", "4", "16", "64"],
              "L1 data-cache capacity (KB, log scale)  [-cache:dl1]",
              "Figure 6: L1 data-cache miss rate and IPC vs capacity (4-way, 32 B blocks)",
              "fig6_dl1_capacity.png", 2,
              {"compress95": [-8, -8, 7, 7], "go": [7, "R", -8, -8]})
    two_panel("P4b", ["bsize8", "bsize16", "bsize32", "bsize64"], ["8", "16", "32", "64"],
              "L1 data-cache block size (bytes, log scale)  [-cache:dl1]",
              "Figure 7: L1 data-cache miss rate and IPC vs block size (16 KB, 4-way)",
              "fig7_dl1_blocksize.png", 2,
              {"compress95": [-8, -8, -8, -8], "go": [7, 7, 7, 7]})

    # CPI vs memory latency: one panel per benchmark (their CPI ranges differ by 16x)
    lats = [25, 50, 100, 200]
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.9))
    for ax, b, top in zip(axes, BENCHES, (2.6, 19.5)):
        for l2, ls, name in (("noL2", "--", "without L2"), ("L2", "-", "with L2")):
            ys = [val(b, "P4c", "memlat%d_%s" % (l, l2), "sim_CPI") for l in lats]
            ax.plot(lats, ys, ls=ls, color=B[b]["c"], marker=B[b]["m"],
                    markerfacecolor=B[b]["c"] if l2 == "L2" else "white",
                    markeredgecolor=B[b]["c"], markeredgewidth=1.6, label="%s, %s" % (b, name))
            label_points(ax, lats, ys, "%.2f", B[b]["dark"], dy=7 if l2 == "noL2" else -8)
        ax.set_xticks(lats)
        ax.set_xlim(5, 220)
        ax.set_ylim(-0.085 * top, top)
        ax.set_yticks([t for t in ax.get_yticks() if 0 <= t <= top])
        ax.set_xlabel("Main-memory latency, first chunk (cycles)\n[-mem:lat <first> 2]")
        ax.set_ylabel("CPI (cycles per instruction)")
        ax.set_title("(%s) %s" % ("a" if b == "compress95" else "b", b), fontsize=9.5)
        ax.legend(loc="upper left")
    fig.suptitle("Figure 8: CPI vs main-memory latency, with and without the L2 cache\n"
                 "(note the different CPI scales of the two panels)",
                 fontsize=10.5, fontweight="bold", y=1.03)
    fig.tight_layout()
    save(fig, "fig8_cpi_vs_memlat.png")


# =====================================================================================
# Part 5 - branch predictors
# =====================================================================================
PREDS = [("perfect", "Perfect"), ("nottaken", "Not-taken"), ("bimod512", "Bimodal\n512"),
         ("bimod2048", "Bimodal\n2048 (default)"), ("2lev", "2-level\n(GAg)"), ("comb", "Combined")]


def grouped_bars(ax, series, fmt, ylim):
    w = 0.38
    for i, b in enumerate(BENCHES):
        xs = [k + (i - 0.5) * (w + 0.03) for k in range(len(PREDS))]
        ax.bar(xs, series[b], width=w, color=B[b]["c"], label=b)
        for x, y in zip(xs, series[b]):
            ax.text(x, y + (ylim[1] - ylim[0]) * 0.012, fmt % y, ha="center", va="bottom",
                    fontsize=7.5, color=INK)
    ax.set_xticks(range(len(PREDS)), [p[1] for p in PREDS])
    ax.set_ylim(*ylim)
    ax.grid(axis="x", visible=False)


def fig5():
    acc, norm = {}, {}
    for b in BENCHES:
        acc[b] = [100.0 if p == "perfect" else 100 * val(b, "P5", p, "bpred.bpred_dir_rate")
                  for p, _ in PREDS]
        perfect = val(b, "P5", "perfect", "sim_IPC")
        norm[b] = [val(b, "P5", p, "sim_IPC") / perfect for p, _ in PREDS]
    fig, ax = plt.subplots(figsize=(6.8, 3.7))
    grouped_bars(ax, acc, "%.1f", (0, 112))
    ax.set_ylabel("Direction-prediction accuracy (%)")
    ax.set_xlabel("Branch predictor  [-bpred]")
    ax.set_title("Figure 9: Branch-direction prediction accuracy per predictor  [bpred_dir_rate]")
    ax.set_yticks(range(0, 101, 20))
    ax.legend(loc="upper right", ncol=2)
    save(fig, "fig9_bpred_accuracy.png")

    fig, ax = plt.subplots(figsize=(6.8, 3.7))
    grouped_bars(ax, norm, "%.2f", (0, 1.15))
    ax.set_ylabel("IPC normalised to the perfect predictor")
    ax.set_xlabel("Branch predictor  [-bpred]")
    ax.set_title("Figure 10: IPC per predictor, normalised to perfect prediction")
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.legend(loc="upper right", ncol=2)
    save(fig, "fig10_bpred_ipc.png")


# =====================================================================================
# Part 6 - cost vs geometric-mean IPC
# =====================================================================================
FINAL = None          # candidate id of the final design, set below from the data


def fig6():
    rows = []
    with open(os.path.join(DATA, "p6_candidates.csv")) as f:
        for c in csv.DictReader(f):
            cfg = c["tag"][3:]
            if ("compress95", "P6", cfg) not in RUNS or ("go", "P6", cfg) not in RUNS:
                continue
            a, g = val("compress95", "P6", cfg, "sim_IPC"), val("go", "P6", cfg, "sim_IPC")
            c.update(ipc_compress95="%.4f" % a, ipc_go="%.4f" % g, geomean_ipc="%.4f" % math.sqrt(a * g))
            rows.append(c)
    with open(os.path.join(DATA, "p6_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("wrote data/p6_results.csv : %d designs" % len(rows))

    valid = [r for r in rows if float(r["cost"]) <= 100]
    best = max(valid, key=lambda r: float(r["geomean_ipc"]))
    final = next((r for r in rows if r["candidate"] == FINAL), best)
    default = next(r for r in rows if r["candidate"] == "c01")
    others = [r for r in rows if r is not final and r is not default]
    X = lambda rs: [float(r["cost"]) for r in rs]
    Y = lambda rs: [float(r["geomean_ipc"]) for r in rs]

    def grouped_labels(ax, pts, thr, final_row):
        """Label the points; points with the same cost and nearly the same IPC share one label."""
        by_cost = {}
        for r in sorted(pts, key=lambda r: float(r["geomean_ipc"])):
            groups = by_cost.setdefault(float(r["cost"]), [])
            if groups and float(r["geomean_ipc"]) - float(groups[-1][-1]["geomean_ipc"]) < thr:
                groups[-1].append(r)
            else:
                groups.append([r])
        for cost, groups in by_cost.items():
            for g in groups:
                names = [r["candidate"] for r in g if r is not final_row]
                if not names:
                    continue
                text = "\n".join(", ".join(names[i:i + 4]) for i in range(0, len(names), 4))
                y = sum(float(r["geomean_ipc"]) for r in g) / len(g)
                ax.annotate(text, (cost, y), textcoords="offset points", xytext=(6, 0), fontsize=6.5,
                            color=MUTED, va="center", ha="left", linespacing=1.15)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 4.3), gridspec_kw={"width_ratios": [1.2, 1]})
    for ax in (a1, a2):
        ax.scatter(X(others), Y(others), s=34, color="#2a78d6", edgecolor="white", linewidth=1,
                   label="candidate design", zorder=3)
        ax.scatter(X([default]), Y([default]), s=58, marker="D", color="#6b6a66", edgecolor="white",
                   linewidth=1, label="default configuration (c01)", zorder=4)
        ax.scatter(X([final]), Y([final]), s=200, marker="*", color="#eb6834", edgecolor="white",
                   linewidth=1, label="final design (%s)" % final["candidate"], zorder=5)
        ax.axvline(100, color="#b5481b", lw=1, ls="--", label="budget (100 units)")
        ax.set_xlabel("Cost (units of the Part 6 cost model)")
    # (a) every candidate; the crowded top-right corner is labelled in panel (b)
    zx, zy = (97.2, 102.2), (1.74, 1.825)
    grouped_labels(a1, [r for r in rows if float(r["geomean_ipc"]) < zy[0] or float(r["cost"]) < zx[0]], 0.012, final)
    a1.set_xlim(84, 103.5)
    a1.set_ylim(1.15, 1.88)
    a1.set_ylabel("Geometric-mean IPC of compress95 and go")
    a1.set_title("(a) All candidate designs", fontsize=9.5)
    a1.legend(loc="upper left", fontsize=8)
    a1.add_patch(plt.Rectangle((zx[0], zy[0]), 100.8 - zx[0], zy[1] - zy[0], fill=False,
                               edgecolor=MUTED, lw=0.8, ls=":"))
    # (b) zoom on the designs near the budget line
    grouped_labels(a2, [r for r in rows if float(r["geomean_ipc"]) >= zy[0] and float(r["cost"]) >= zx[0]], 0.002, final)
    a2.annotate(final["candidate"] + " (final)", (float(final["cost"]), float(final["geomean_ipc"])),
                textcoords="offset points", xytext=(-9, 0), fontsize=7.5, color=INK, va="center", ha="right")
    a2.set_xlim(96.6, zx[1])
    a2.set_ylim(*zy)
    a2.set_xticks([98, 99, 100])
    a2.set_title("(b) Zoom on the dotted box", fontsize=9.5)
    fig.suptitle("Figure 11: Geometric-mean IPC vs cost for all candidate designs",
                 fontsize=10.5, fontweight="bold", y=1.0)
    fig.tight_layout()
    save(fig, "fig11_cost_vs_ipc.png")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
