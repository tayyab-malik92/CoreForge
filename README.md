# ⚡ CoreForge — SimpleScalar Processor Design-Space Exploration

<p align="center">
  <strong>Computer Architecture | BCS-5F | Fall 2026</strong><br>
  <strong>FAST-NUCES Lahore · Group 10</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Simulator-SimpleScalar%203.0-blue" />
  <img src="https://img.shields.io/badge/Benchmarks-SPEC95-orange" />
  <img src="https://img.shields.io/badge/Experiments-136-purple" />
  <img src="https://img.shields.io/badge/Final%20Cost-98%2F100-success" />
</p>

## 📌 Project Overview

CoreForge explores processor architecture optimization using **SimpleScalar 3.0 (`sim-outorder`)**. The project investigates how different architectural configurations influence processor performance, execution efficiency, and instruction throughput under a fixed hardware cost budget.

Our experiments use two SPEC95 benchmarks:

- **compress95:** LZW-based data compression.
- **go:** Go board game simulation.

We systematically evaluate processor width, execution models, reorder-unit capacity, cache hierarchy, and branch prediction to identify an optimized processor configuration.

## 👥 Team Members

| Name | Registration No. |
|---|---|
| Abdullah Khan | 24L-0772 |
| Muhammad Tayyab | 24L-0634 |

**Benchmark Assignment:**

\[
(10-1)\bmod 6=3
\]

- Benchmark A: `compress95`
- Benchmark B: `go`

## 🏗️ Repository Structure

```text
CoreForge/
│
├── Report_G10.pdf
│
├── scripts/
│   ├── run_all.sh
│   ├── make_p6_configs.py
│   ├── extract_stats.py
│   ├── make_graphs.py
│   └── make_report_tables.py
│
├── configs/
│   ├── default.cfg
│   ├── P6_*.cfg
│   └── final_design.cfg
│
├── results/
│   ├── 136 simulation output files
│   └── P1_diff_log.txt
│
├── data/
│   ├── all_runs.csv
│   ├── p6_candidates.csv
│   └── p6_results.csv
│
├── graphs/
│   └── 11 report figures (.png)
│
└── report_source/
    ├── report.tex
    └── generated LaTeX tables
```

## 🔬 Experimental Analysis

The project covers six major experimental areas:

1. **Baseline Performance:** Establishing the initial processor performance.
2. **Processor Width:** Evaluating different superscalar widths.
3. **Execution Models:** Comparing in-order and out-of-order execution.
4. **RUU Capacity:** Investigating the impact of instruction window size.
5. **Memory Hierarchy:** Exploring cache sizes, associativity, and block sizes.
6. **Branch Prediction:** Comparing prediction strategies and their performance.

The project includes **136 simulation outputs** and **23 candidate processor configurations** evaluated during design optimization.

## 🏆 Final Optimized Configuration

Our selected configuration is **Candidate c18**, achieving the following results within the 100-unit hardware cost budget.

| Parameter | Final Configuration |
|---|---|
| Processor Width | 8-wide |
| RUU Size | 64 entries |
| LSQ Size | 32 entries |
| Instruction L1 Cache | 8 KB, 8-way |
| Data L1 Cache | 4 KB, 8-way |
| Unified L2 Cache | 256 KB, 8-way |
| Branch Predictor | Combined |
| Total Cost | **98 units** |

### 📊 Final Performance

| Benchmark | Final IPC |
|---|---:|
| compress95 | **2.2830** |
| go | **1.4350** |
| Geometric Mean | **1.8100** |

The final design achieved a geometric mean IPC of **1.8100**, demonstrating the impact of architectural optimization across both benchmarks.

## ⚙️ Reproducing the Experiments

### 1. Build SimpleScalar

The project uses Ubuntu / WSL.

```bash
git clone https://github.com/toddmaustin/simplesim-3.0 ~/simplesim-3.0

cd ~/simplesim-3.0

make config-pisa
```

For compatibility with newer glibc versions, update the terminal header:

```bash
sed -i 's/#include <termio.h>/#include <termios.h>/' target-pisa/syscall.c
```

Build the out-of-order simulator:

```bash
make sim-outorder
```

### 2. Prepare the Benchmarks

Download the benchmark repository:

[SimpleScalar Benchmarks — GitHub](https://github.com/priyankarroychowdhury3/Simplescalar)

Place the `BenchMarks_Little` directory in the project root, alongside `scripts/`.

Ensure it contains:

```text
BenchMarks_Little/
├── Programs/
├── Input/
└── Expected_Output/
```

### 3. Run the Experiments

From the CoreForge project root:

**Parts 2–5:**

```bash
./scripts/run_all.sh
```

**Part 6:**

```bash
./scripts/run_all.sh p6
```

### 4. Generate Analysis and Visualizations

Navigate to the scripts directory:

```bash
cd scripts

python3 extract_stats.py
python3 make_graphs.py
python3 make_report_tables.py
```

These scripts generate the consolidated datasets, performance graphs, and report tables.

### 5. Run the Final Design Independently

From `BenchMarks_Little/Input`, set the simulator path:

```bash
export SIM=~/simplesim-3.0/sim-outorder
```

Run `compress95`:

```bash
env -i "$SIM" -max:inst 100000000 \
-config ../../configs/final_design.cfg \
-redir:sim compress95_final.txt \
../Programs/compress95.ss \
< compress95.in > compress95.out
```

Run `go`:

```bash
env -i "$SIM" -max:inst 100000000 \
-config ../../configs/final_design.cfg \
-redir:sim go_final.txt \
../Programs/go.ss 50 9 2stone9.in > go.out
```

**Expected IPC:**

- compress95: `2.2830`
- go: `1.4350`
- Geometric Mean: `1.8100`
- Hardware Cost: `98 units`

## 📁 Project Documentation

The repository provides:

- `Report_G10.pdf` — Complete project report covering Parts 1–6, experimental results, graphs, and technical discussion.
- `results/` — Raw simulation outputs for reproducibility.
- `data/` — Consolidated experimental datasets.
- `graphs/` — Visual performance comparisons.
- `report_source/` — LaTeX report source and generated tables.
- `configs/` — Baseline, candidate, and final processor configurations.

---

<p align="center">
  <strong>CORE FORGE</strong><br>
  Exploring Processor Architecture. Measuring Performance. Optimizing Design.
  <br><br>
  <sub>FAST-NUCES Lahore · Computer Architecture · Fall 2026 · Group 10</sub>
</p>
