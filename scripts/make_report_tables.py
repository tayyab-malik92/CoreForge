#!/usr/bin/env python3
"""Write the LaTeX tables of the report straight from the CSV files, so that every
number in a table is copied by program from the raw outputs (no hand typing).

Run:  python3 make_report_tables.py     -> report_source/tables/*.tex
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "report_source", "tables")
os.makedirs(OUT, exist_ok=True)

RUNS = {}
with open(os.path.join(DATA, "all_runs.csv")) as f:
    for r in csv.DictReader(f):
        RUNS[(r["benchmark"], r["part"], r["config"])] = r
BENCHES = ["compress95", "go"]


def s(b, p, c, k):                      # raw string from the output file
    return RUNS[(b, p, c)][k]


def v(b, p, c, k):
    return float(RUNS[(b, p, c)][k])


def commas(x):
    return "{:,}".format(int(float(x))).replace(",", "{,}")


def write(name, lines):
    with open(os.path.join(OUT, name), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote report_source/tables/" + name)


def pct(x, d=2):
    return ("%." + str(d) + "f") % (100 * x) + r"\%"


# ---- Part 1 -------------------------------------------------------------------------
def p1():
    rows = [("Instructions committed (\\texttt{sim\\_num\\_insn})", lambda b: commas(s(b, "P1", "baseline", "sim_num_insn"))),
            ("Cycles (\\texttt{sim\\_cycle})", lambda b: commas(s(b, "P1", "baseline", "sim_cycle"))),
            ("IPC (\\texttt{sim\\_IPC})", lambda b: s(b, "P1", "baseline", "sim_IPC")),
            ("CPI (\\texttt{sim\\_CPI})", lambda b: s(b, "P1", "baseline", "sim_CPI")),
            ("Loads (\\texttt{sim\\_num\\_loads} / insn)", lambda b: s(b, "P1", "baseline", "pct_loads") + "\\%"),
            ("Stores (\\texttt{sim\\_num\\_stores} / insn)", lambda b: s(b, "P1", "baseline", "pct_stores") + "\\%"),
            ("Branches (\\texttt{sim\\_num\\_branches} / insn)", lambda b: s(b, "P1", "baseline", "pct_branches") + "\\%"),
            ("\\texttt{il1.miss\\_rate}", lambda b: s(b, "P1", "baseline", "il1.miss_rate")),
            ("\\texttt{dl1.miss\\_rate}", lambda b: s(b, "P1", "baseline", "dl1.miss_rate")),
            ("\\texttt{ul2.miss\\_rate}", lambda b: s(b, "P1", "baseline", "ul2.miss_rate")),
            ("\\texttt{bpred\\_bimod.bpred\\_dir\\_rate}", lambda b: s(b, "P1", "baseline", "bpred.bpred_dir_rate"))]
    out = [r"\begin{tabular}{lrr}", r"\toprule", r"Statistic & compress95 & go \\", r"\midrule"]
    for name, fn in rows:
        out.append("%s & %s & %s \\\\" % (name, fn("compress95"), fn("go")))
        if name.startswith("CPI") or name.startswith("Branches"):
            out.append(r"\midrule")
    out += [r"\bottomrule", r"\end{tabular}"]
    write("p1_baseline.tex", out)


# ---- Part 2 -------------------------------------------------------------------------
def p2():
    out = [r"\begin{tabular}{c rrr rrr}", r"\toprule",
           r" & \multicolumn{3}{c}{compress95} & \multicolumn{3}{c}{go} \\",
           r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
           r"$W$ & in-order IPC & OoO IPC & speedup & in-order IPC & OoO IPC & speedup \\", r"\midrule"]
    for w in (1, 2, 4, 8):
        cells = []
        for b in BENCHES:
            sp = v(b, "P2", "w%d_inorder" % w, "sim_cycle") / v(b, "P2", "w%d_ooo" % w, "sim_cycle")
            cells += [s(b, "P2", "w%d_inorder" % w, "sim_IPC"), s(b, "P2", "w%d_ooo" % w, "sim_IPC"), "%.3f" % sp]
        out.append("%d & " % w + " & ".join(cells) + r" \\")
    out += [r"\bottomrule", r"\end{tabular}"]
    write("p2_width.tex", out)


# ---- Part 3 -------------------------------------------------------------------------
def p3():
    out = [r"\begin{tabular}{cc rrr rrr}", r"\toprule",
           r" & & \multicolumn{3}{c}{compress95} & \multicolumn{3}{c}{go} \\",
           r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}",
           r"RUU & LSQ & IPC & occupancy & RUU full & IPC & occupancy & RUU full \\", r"\midrule"]
    for r_ in (4, 8, 16, 32, 64, 128):
        cells = []
        for b in BENCHES:
            c = "ruu%d" % r_
            cells += [s(b, "P3", c, "sim_IPC"), "%.2f" % v(b, "P3", c, "ruu_occupancy"),
                      pct(v(b, "P3", c, "ruu_full"), 1)]
        out.append("%d & %d & " % (r_, r_ // 2) + " & ".join(cells) + r" \\")
    out += [r"\bottomrule", r"\end{tabular}"]
    write("p3_ruu.tex", out)

    out = [r"\begin{tabular}{l rr r rr}", r"\toprule",
           r"Design & compress95 IPC & go IPC & geo.\ mean & RUU full (compress95) & RUU full (go) \\", r"\midrule"]
    for name, part, c in (("$W=8$, RUU 16, LSQ 8", "P3c", "w8_ruu16"), ("$W=4$, RUU 64, LSQ 32", "P3", "ruu64")):
        a, g = v("compress95", part, c, "sim_IPC"), v("go", part, c, "sim_IPC")
        out.append("%s & %s & %s & %.4f & %s & %s \\\\" % (
            name, s("compress95", part, c, "sim_IPC"), s("go", part, c, "sim_IPC"), math.sqrt(a * g),
            pct(v("compress95", part, c, "ruu_full"), 1), pct(v("go", part, c, "ruu_full"), 1)))
    out += [r"\bottomrule", r"\end{tabular}"]
    write("p3c_choice.tex", out)


# ---- Part 4 -------------------------------------------------------------------------
def mr(b, p, c):
    return v(b, p, c, "dl1.misses") / v(b, p, c, "dl1.accesses")


def p4():
    def simple(name, part, configs, labels, head):
        out = [r"\begin{tabular}{ll rrr rrr}", r"\toprule",
               r" & & \multicolumn{3}{c}{compress95} & \multicolumn{3}{c}{go} \\",
               r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}",
               head + r" & \texttt{-cache:dl1} & miss rate & IPC & CPI & miss rate & IPC & CPI \\", r"\midrule"]
        for c, lab in zip(configs, labels):
            cells = []
            for b in BENCHES:
                cells += [pct(mr(b, part, c)), s(b, part, c, "sim_IPC"), s(b, part, c, "sim_CPI")]
            out.append("%s & \\texttt{%s} & " % (lab, s("compress95", part, c, "-cache:dl1")) + " & ".join(cells) + r" \\")
        out += [r"\bottomrule", r"\end{tabular}"]
        write(name, out)

    simple("p4a_capacity.tex", "P4a", ["dl1_1KB", "dl1_4KB", "dl1_16KB", "dl1_64KB"],
           ["1 KB", "4 KB", "16 KB", "64 KB"], "Capacity")
    simple("p4b_blocksize.tex", "P4b", ["bsize8", "bsize16", "bsize32", "bsize64"],
           ["8 B", "16 B", "32 B", "64 B"], "Block")

    # 3C classification (needs the extra P4d runs)
    if ("compress95", "P4d", "huge_16MB") in RUNS:
        out = [r"\begin{tabular}{l r rrr rrr}", r"\toprule",
               r" & & \multicolumn{3}{c}{misses (thousands)} & \multicolumn{3}{c}{share of all misses} \\",
               r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}",
               r"Benchmark, capacity & total (thousands) & compulsory & capacity & conflict & compulsory & capacity & conflict \\",
               r"\midrule"]
        for b in BENCHES:
            comp = v(b, "P4d", "huge_16MB", "dl1.misses")
            for kb in (1, 4, 16, 64):
                tot = v(b, "P4a", "dl1_%dKB" % kb, "dl1.misses")
                fa = v(b, "P4d", "fa_%dKB" % kb, "dl1.misses")
                cap, conf = fa - comp, tot - fa
                mark = r"\textsuperscript{\dag}" if conf < 0 else ""
                out.append("%s, %d KB & %.1f & %.1f & %.1f & %.1f%s & %s & %s & %s%s \\\\" % (
                    b, kb, tot / 1e3, comp / 1e3, cap / 1e3, conf / 1e3, mark,
                    pct(comp / tot, 1), pct(cap / tot, 1), pct(conf / tot, 1), mark))
            if b == "compress95":
                out.append(r"\midrule")
        out += [r"\bottomrule", r"\end{tabular}"]
        write("p4a_3c.tex", out)

    out = [r"\begin{tabular}{l rrrr r}", r"\toprule",
           r" & \multicolumn{4}{c}{CPI at memory latency (cycles)} & slope \\", r"\cmidrule(lr){2-5}",
           r"Benchmark, hierarchy & 25 & 50 & 100 & 200 & (CPI per 100 cycles) \\", r"\midrule"]
    for b in BENCHES:
        for l2, lab in (("L2", "with L2"), ("noL2", "without L2")):
            cpis = [s(b, "P4c", "memlat%d_%s" % (l, l2), "sim_CPI") for l in (25, 50, 100, 200)]
            slope = (float(cpis[3]) - float(cpis[0])) / 175 * 100
            out.append("%s, %s & " % (b, lab) + " & ".join(cpis) + " & %.3f \\\\" % slope)
    out += [r"\bottomrule", r"\end{tabular}"]
    write("p4c_memlat.tex", out)


# ---- Part 5 -------------------------------------------------------------------------
PREDS = [("perfect", "Perfect"), ("nottaken", "Not-taken"), ("bimod512", "Bimodal 512"),
         ("bimod2048", "Bimodal 2048"), ("2lev", "2-level (GAg)"), ("comb", "Combined")]


def p5():
    out = [r"\begin{tabular}{l rrrr rrrr}", r"\toprule",
           r" & \multicolumn{4}{c}{compress95} & \multicolumn{4}{c}{go} \\",
           r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}",
           r"Predictor & dir.\ rate & MPKI & IPC & IPC/perf. & dir.\ rate & MPKI & IPC & IPC/perf. \\", r"\midrule"]
    for p, lab in PREDS:
        cells = []
        for b in BENCHES:
            perf = v(b, "P5", "perfect", "sim_IPC")
            if p == "perfect":
                cells += ["100\\%", "0", s(b, "P5", p, "sim_IPC"), "1.000"]
            else:
                cells += [pct(v(b, "P5", p, "bpred.bpred_dir_rate")), "%.2f" % v(b, "P5", p, "bpred_MPKI"),
                          s(b, "P5", p, "sim_IPC"), "%.3f" % (v(b, "P5", p, "sim_IPC") / perf)]
        out.append(lab + " & " + " & ".join(cells) + r" \\")
    out += [r"\bottomrule", r"\end{tabular}"]
    write("p5_bpred.tex", out)

    if ("compress95", "P5d", "w8_perfect") in RUNS:
        out = [r"\begin{tabular}{l rrr rrr}", r"\toprule",
               r" & \multicolumn{3}{c}{compress95} & \multicolumn{3}{c}{go} \\",
               r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
               r"Machine (RUU 64) & bimodal & perfect & IPC lost & bimodal & perfect & IPC lost \\", r"\midrule"]
        for w in (1, 8):
            cells = []
            for b in BENCHES:
                bi, pe = v(b, "P2", "w%d_ooo" % w, "sim_IPC"), v(b, "P5d", "w%d_perfect" % w, "sim_IPC")
                cells += [s(b, "P2", "w%d_ooo" % w, "sim_IPC"), s(b, "P5d", "w%d_perfect" % w, "sim_IPC"),
                          pct(1 - bi / pe, 1)]
            out.append("$W=%d$ & " % w + " & ".join(cells) + r" \\")
        out += [r"\bottomrule", r"\end{tabular}"]
        write("p5d_width.tex", out)


# ---- Part 6 -------------------------------------------------------------------------
def p6():
    rows = list(csv.DictReader(open(os.path.join(DATA, "p6_results.csv"))))
    best = max((r for r in rows if float(r["cost"]) <= 100), key=lambda r: float(r["geomean_ipc"]))
    out = [r"\begin{longtable}{l c r l l l l r rrr}", r"\toprule",
           r"ID & $W$ & RUU & IL1 & DL1 & L2 & predictor & cost & compress95 & go & geo.\ mean \\", r"\midrule",
           r"\endhead", r"\bottomrule", r"\endfoot"]
    for r in rows:
        geom = lambda g: g.split(":", 1)[1].rsplit(":", 1)[0] if g != "none" else "none"
        bold = (lambda x: r"\textbf{%s}" % x) if r is best else (lambda x: x)
        out.append(" & ".join(bold(x) for x in [
            r["candidate"], r["W"], r["ruu"],
            "%g KB (%s)" % (float(r["il1_kb"]), geom(r["il1"])), "%g KB (%s)" % (float(r["dl1_kb"]), geom(r["dl1"])),
            ("%g KB (%s)" % (float(r["l2_kb"]), geom(r["l2"]))) if r["l2"] != "none" else "none",
            r["bpred"], "%g" % float(r["cost"]), r["ipc_compress95"], r["ipc_go"], r["geomean_ipc"]]) + r" \\")
        if r["candidate"] in ("c12", "c19"):
            out.append(r"\midrule")
    out += [r"\end{longtable}"]
    write("p6_candidates.tex", out)
    print("best valid design:", best["candidate"], best["geomean_ipc"], "cost", best["cost"])


if __name__ == "__main__":
    p1(); p2(); p3(); p4(); p5(); p6()
