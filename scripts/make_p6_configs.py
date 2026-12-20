#!/usr/bin/env python3
"""Part 6 - candidate processor designs for Group 9 (anagram + cc1).

Each candidate is described by seven choices.  This script
  * works out its cost with the cost model of the project statement,
  * writes configs/P6_<name>.cfg  (run with: sim-outorder -config <file>),
  * writes data/p6_candidates.csv (name, parameters, cost, within budget?).

Run:  python3 make_p6_configs.py        (then ./run_all.sh p6)
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_DIR = os.path.join(HERE, "..", "configs")
DATA_DIR = os.path.join(HERE, "..", "data")
BUDGET = 100.0
FINAL = "c18"          # the candidate submitted as our final design

# cache geometry is (nsets, block size in bytes, associativity); None = no L2
#   name    W  RUU  IL1              DL1              L2                bpred       note
CANDIDATES = [
    # ---- round 1: free cache geometry on the default core, then the core budget ----
    ("c01", 4, 16, (512, 32, 1), (128, 32, 4), (1024, 64, 4), "bimod2048", "default configuration"),
    ("c02", 4, 16, (64, 64, 4),  (128, 32, 4), (1024, 64, 4), "bimod2048", "IL1 4-way, 64 B blocks (free)"),
    ("c03", 4, 16, (16, 128, 8), (128, 32, 4), (256, 128, 8), "bimod2048", "IL1 and L2 8-way, 128 B blocks (free)"),
    ("c04", 4, 32, (16, 128, 8), (128, 32, 4), (256, 128, 8), "comb",      "c03 + RUU 32 + combined predictor"),
    ("c05", 8, 32, (8, 128, 8),  (64, 32, 4),  (256, 128, 8), "comb",      "W = 8, RUU 32, IL1 8 KB, DL1 8 KB"),
    ("c06", 8, 64, (8, 128, 8),  (32, 32, 4),  (256, 128, 8), "comb",      "W = 8, RUU 64, IL1 8 KB, DL1 4 KB"),
    ("c07", 8, 64, (8, 128, 8),  (64, 32, 4),  (128, 128, 8), "comb",      "W = 8, RUU 64, DL1 8 KB, L2 halved"),
    ("c08", 8, 64, (16, 128, 8), (128, 32, 4), (64, 128, 8),  "comb",      "W = 8, RUU 64, both L1 16 KB, L2 64 KB"),
    ("c09", 8, 32, (16, 128, 8), (64, 32, 4),  (256, 128, 8), "bimod2048", "W = 8, RUU 32, IL1 16 KB, bimodal"),
    ("c10", 8, 64, (8, 128, 8),  (32, 32, 4),  (256, 128, 8), "bimod4096", "c06 with bimodal 4096"),
    ("c11", 8, 64, (4, 128, 8),  (64, 32, 4),  (256, 128, 8), "comb",      "W = 8, RUU 64, IL1 4 KB, DL1 8 KB"),
    ("c12", 4, 64, (16, 128, 8), (64, 32, 4),  (256, 128, 8), "comb",      "W = 4, RUU 64, IL1 16 KB, DL1 8 KB"),
    # ---- round 2: W = 8, a 256 KB L2 and the combined predictor win; tune the L1 split and geometry ----
    ("c13", 8, 64, (16, 128, 8), (16, 32, 4),  (256, 128, 8), "bimod2048", "W = 8, RUU 64, IL1 16 KB, DL1 2 KB, bimodal"),
    ("c14", 8, 32, (16, 128, 8), (32, 32, 4),  (256, 128, 8), "comb",      "W = 8, RUU 32, IL1 16 KB, DL1 4 KB"),
    ("c15", 8, 32, (16, 128, 8), (64, 32, 4),  (256, 128, 8), "bimod4096", "W = 8, RUU 32, IL1 16 KB, DL1 8 KB, bimodal 4096"),
    ("c16", 8, 64, (8, 128, 8),  (16, 64, 4),  (256, 128, 8), "comb",      "c06 with DL1 64 B blocks"),
    ("c17", 8, 64, (8, 128, 8),  (32, 32, 4),  (128, 256, 8), "comb",      "c06 with L2 256 B blocks"),
    ("c19", 8, 32, (16, 128, 8), (16, 64, 4),  (256, 128, 8), "comb",      "c14 with DL1 64 B blocks"),
    ("c18", 8, 64, (8, 128, 8),  (16, 32, 8),  (256, 128, 8), "comb",      "c06 with DL1 8-way"),
    # ---- round 3: an 8 KB DL1 helps compress95; pay for it with a cheaper predictor ----
    ("c20", 8, 64, (8, 128, 8),  (64, 32, 4),  (256, 128, 8), "bimod2048", "W = 8, RUU 64, IL1 8 KB, DL1 8 KB, bimodal"),
    ("c21", 8, 64, (8, 128, 8),  (64, 32, 4),  (256, 128, 8), "bimod4096", "W = 8, RUU 64, IL1 8 KB, DL1 8 KB, bimodal 4096"),
    ("c22", 8, 64, (8, 128, 8),  (32, 32, 8),  (256, 128, 8), "bimod4096", "c21 with DL1 8-way"),
    ("c23", 8, 32, (16, 128, 8), (32, 32, 8),  (256, 128, 8), "bimod4096", "c15 with DL1 8-way"),
]


def cache_kb(geom):
    nsets, bsize, assoc = geom
    return nsets * bsize * assoc / 1024.0


def bpred_cost(bp):
    if bp in ("nottaken", "taken"):
        return 0.0
    if bp.startswith("bimod"):
        return int(bp[5:]) / 1024.0
    if bp == "2lev":
        return 3.0
    if bp == "comb":
        return 6.0
    raise ValueError(bp)


def bpred_options(bp):
    if bp in ("nottaken", "taken"):
        return ["-bpred %s" % bp]
    if bp.startswith("bimod"):
        return ["-bpred bimod", "-bpred:bimod %d" % int(bp[5:])]
    if bp == "2lev":
        return ["-bpred 2lev", "-bpred:2lev 1 1024 8 0"]
    if bp == "comb":       # default sizes: meta 1024, bimod 2048, 2lev 1 1024 8 0
        return ["-bpred comb"]
    raise ValueError(bp)


def cost_lines(W, ruu, il1, dl1, l2, bp):
    """List of (component, description, cost)."""
    l2kb = cache_kb(l2) if l2 else 0.0
    return [
        ("Width", "W = %d  (4 x W)" % W, 4.0 * W),
        ("RUU", "%d entries, LSQ %d  (0.25 per entry)" % (ruu, ruu // 2), 0.25 * ruu),
        ("L1 I-cache", "il1:%d:%d:%d:l = %g KB  (1 per KB)" % (il1 + (cache_kb(il1),)), cache_kb(il1)),
        ("L1 D-cache", "dl1:%d:%d:%d:l = %g KB  (1 per KB)" % (dl1 + (cache_kb(dl1),)), cache_kb(dl1)),
        ("Unified L2", ("ul2:%d:%d:%d:l = %g KB  (0.125 per KB)" % (l2 + (l2kb,))) if l2 else "none",
         0.125 * l2kb),
        ("Branch predictor", bp, bpred_cost(bp)),
        ("Issue", "out-of-order", 0.0),
    ]


def tag(name, W, ruu, il1, dl1, l2, bp):
    l2s = "L%g" % cache_kb(l2) if l2 else "L0"
    return "%s_W%d_R%d_I%g_D%g_%s_%s" % (name, W, ruu, cache_kb(il1), cache_kb(dl1), l2s, bp)


def main():
    os.makedirs(CFG_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)
    rows = []
    for name, W, ruu, il1, dl1, l2, bp, note in CANDIDATES:
        lines = cost_lines(W, ruu, il1, dl1, l2, bp)
        cost = sum(c for _, _, c in lines)
        t = tag(name, W, ruu, il1, dl1, l2, bp)
        out = ["# Part 6 candidate %s : %s" % (name, note), "# Cost (budget %g units):" % BUDGET]
        out += ["#   %-17s %-44s %6.2f" % l for l in lines]
        out += ["#   %-17s %-44s %6.2f  %s" % ("TOTAL", "", cost,
                                              "(within budget)" if cost <= BUDGET else "(OVER BUDGET)"), ""]
        out += ["-fetch:ifqsize %d" % W, "-decode:width %d" % W, "-issue:width %d" % W,
                "-commit:width %d" % W, "-res:ialu %d" % W, "-res:memport %d" % max(1, W // 2),
                "-ruu:size %d" % ruu, "-lsq:size %d" % (ruu // 2),
                "-cache:il1 il1:%d:%d:%d:l" % il1, "-cache:dl1 dl1:%d:%d:%d:l" % dl1]
        if l2:
            out += ["-cache:dl2 ul2:%d:%d:%d:l" % l2, "-cache:il2 dl2"]
        else:
            out += ["-cache:dl2 none", "-cache:il2 none"]
        out += bpred_options(bp)
        out += ["-issue:inorder false", ""]
        with open(os.path.join(CFG_DIR, "P6_%s.cfg" % t), "w") as f:
            f.write("\n".join(out))
        if name == FINAL:           # same options, saved again under the name asked for in Part 6(a)
            out[0] = "# Group 10 - FINAL DESIGN (candidate %s) : %s" % (name, note)
            with open(os.path.join(CFG_DIR, "final_design.cfg"), "w") as f:
                f.write("\n".join(out))
        rows.append({"candidate": name, "tag": "P6_" + t, "W": W, "ruu": ruu, "lsq": ruu // 2,
                     "il1": "il1:%d:%d:%d:l" % il1, "il1_kb": cache_kb(il1),
                     "dl1": "dl1:%d:%d:%d:l" % dl1, "dl1_kb": cache_kb(dl1),
                     "l2": ("ul2:%d:%d:%d:l" % l2) if l2 else "none",
                     "l2_kb": cache_kb(l2) if l2 else 0, "bpred": bp,
                     "cost": cost, "within_budget": "yes" if cost <= BUDGET else "no", "note": note})
    with open(os.path.join(DATA_DIR, "p6_candidates.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print("%-44s cost %6.2f  %s" % (r["tag"], r["cost"], r["within_budget"]))


if __name__ == "__main__":
    main()
