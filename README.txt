Computer Architecture (BCS-5F, Fall 2026) - SimpleScalar project - Group 10
Members: Abdullah Khan (24L-0772), Muhammad Tayyab (24L-0634)
Benchmarks: (10 - 1) mod 6 = 3  ->  A = compress95, B = go

CONTENTS
  Report_G10.pdf         the report (Parts 1-6: tables, graphs, discussion)
  scripts/               run_all.sh (batch script), make_p6_configs.py, extract_stats.py,
                         make_graphs.py, make_report_tables.py
  configs/               default.cfg (-dumpconfig), P6_*.cfg (23 candidate designs),
                         final_design.cfg (our Part 6 design, candidate c18)
  results/               136 unedited -redir:sim output files + P1_diff_log.txt
                         named <benchmark>_<part>_<config>.txt
  data/                  all_runs.csv (one row per run), p6_candidates.csv, p6_results.csv
  graphs/                the 11 figures of the report (PNG)
  report_source/         report.tex and the generated tables (LaTeX source)

HOW TO REPRODUCE
  1. Build the simulator (Ubuntu / WSL):
         git clone https://github.com/toddmaustin/simplesim-3.0 ~/simplesim-3.0
         cd ~/simplesim-3.0 && make config-pisa
         sed -i 's/#include <termio.h>/#include <termios.h>/' target-pisa/syscall.c   # needed on new glibc
         make sim-outorder
  2. Put the BenchMarks_Little folder (Programs/, Input/, Expected_Output/) from
     https://github.com/priyankarroychowdhury3/Simplescalar next to scripts/.
  3. From this folder:
         ./scripts/run_all.sh               # Parts 2-5 (Part 1 commands are in the report)
         ./scripts/run_all.sh p6            # Part 6 designs (configs/P6_*.cfg)
         cd scripts && python3 extract_stats.py && python3 make_graphs.py && python3 make_report_tables.py

  Final design alone (from BenchMarks_Little/Input):
         env -i $SIM -max:inst 100000000 -config ../../configs/final_design.cfg \
             -redir:sim compress95_final.txt ../Programs/compress95.ss < compress95.in > compress95.out
         env -i $SIM -max:inst 100000000 -config ../../configs/final_design.cfg \
             -redir:sim go_final.txt ../Programs/go.ss 50 9 2stone9.in > go.out
     Expected: sim_IPC 2.2830 (compress95), 1.4350 (go), geometric mean 1.8100, cost 98 units.
