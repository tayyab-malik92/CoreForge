#!/usr/bin/env python3
"""Collect the statistics of every raw sim-outorder output file into one CSV.

Reads   results/<benchmark>_<part>_<config>.txt   (unedited -redir:sim outputs)
Writes  data/all_runs.csv                         (one row per run)

Run:  python3 extract_stats.py
"""
import csv
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RES_DIR = os.path.join(HERE, "..", "results")
DATA_DIR = os.path.join(HERE, "..", "data")

# statistics copied straight from the output files
STATS = ["sim_num_insn", "sim_total_insn", "sim_cycle", "sim_IPC", "sim_CPI",
         "sim_num_loads", "sim_num_stores", "sim_num_branches",
         "ruu_occupancy", "ruu_full", "lsq_occupancy", "lsq_full",
         "il1.accesses", "il1.misses", "il1.miss_rate",
         "dl1.accesses", "dl1.misses", "dl1.miss_rate",
         "ul2.accesses", "ul2.misses", "ul2.miss_rate"]
# branch-predictor statistics are named after the predictor (bpred_bimod.misses, ...)
BPRED = ["lookups", "misses", "bpred_dir_rate", "bpred_addr_rate"]

STAT_RE = re.compile(r"^(\S+)\s+(-?[0-9.]+(?:e[+-]?\d+)?)\s+#")
OPT_RE = re.compile(r"^(-\S+)\s+(.*?)\s*(?:#.*)?$")
OPTIONS = ["-max:inst", "-fetch:ifqsize", "-decode:width", "-issue:width", "-commit:width",
           "-issue:inorder", "-ruu:size", "-lsq:size", "-res:ialu", "-res:memport",
           "-cache:il1", "-cache:dl1", "-cache:dl2", "-cache:il2", "-mem:lat",
           "-bpred", "-bpred:bimod", "-bpred:2lev", "-bpred:comb"]


def parse(path):
    stats, opts, cmd = {}, {}, ""
    in_stats = False
    with open(path, errors="replace") as f:
        for line in f:
            if line.startswith("sim: command line:"):
                cmd = line.split(":", 2)[2].strip()
            if line.startswith("sim: ** simulation statistics **"):
                in_stats = True
                continue
            if in_stats:
                m = STAT_RE.match(line)
                if m:
                    stats[m.group(1)] = m.group(2)
            else:
                m = OPT_RE.match(line)
                if m and m.group(1) in OPTIONS:
                    opts[m.group(1)] = " ".join(m.group(2).split())
    return stats, opts, cmd


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    rows = []
    for path in sorted(glob.glob(os.path.join(RES_DIR, "*.txt"))):
        base = os.path.basename(path)[:-4]
        m = re.match(r"^(compress95|go)_(P\d[a-d]?)_(.+)$", base)
        if not m:
            continue                                  # e.g. P1_diff_log.txt
        bench, part, config = m.groups()
        stats, opts, cmd = parse(path)
        if "sim_num_insn" not in stats:
            print("skipping %s (run not finished)" % base)
            continue
        row = {"file": base + ".txt", "benchmark": bench, "part": part, "config": config}
        for o in OPTIONS:
            row[o] = opts.get(o, "")
        for s in STATS:
            row[s] = stats.get(s, "")
        pred = next((k.split(".")[0] for k in stats if k.startswith("bpred_") and k.endswith(".lookups")), "")
        row["bpred_stat_prefix"] = pred
        for b in BPRED:
            row["bpred." + b] = stats.get("%s.%s" % (pred, b), "") if pred else ""
        # derived values used in the report
        n = num(row["sim_num_insn"])
        row["pct_loads"] = "%.2f" % (100 * num(row["sim_num_loads"]) / n)
        row["pct_stores"] = "%.2f" % (100 * num(row["sim_num_stores"]) / n)
        row["pct_branches"] = "%.2f" % (100 * num(row["sim_num_branches"]) / n)
        mis = num(row["bpred.misses"])
        row["bpred_MPKI"] = "%.3f" % (1000 * mis / n) if mis is not None else ""
        for c in ("il1", "dl1", "ul2"):
            v = num(row[c + ".misses"])
            row[c + "_MPKI"] = "%.3f" % (1000 * v / n) if v is not None else ""
        row["command_line"] = cmd
        rows.append(row)

    os.makedirs(DATA_DIR, exist_ok=True)
    out = os.path.join(DATA_DIR, "all_runs.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("wrote %s : %d runs" % (out, len(rows)))


if __name__ == "__main__":
    main()
