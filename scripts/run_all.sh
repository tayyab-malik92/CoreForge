#!/bin/bash
# =============================================================================
#  Computer Architecture (BCS-5F, Fall 2026) - SimpleScalar project
#  Group 10  ->  (10 - 1) mod 6 = 3  ->  Benchmark A = compress95, Benchmark B = go
#
#  Runs every configuration with sim-outorder and saves each run's statistics
#  (-redir:sim) as  results/<benchmark>_<part>_<config>.txt
#
#  Usage (from ~/ca_project):
#     ./scripts/run_all.sh              run Parts 2-5
#     ./scripts/run_all.sh p3 p5        run only the parts named
#     ./scripts/run_all.sh p6           run the Part 6 designs (configs/P6_*.cfg)
#  A run whose output file already exists is skipped, so the script can be
#  restarted safely after an interruption.
# =============================================================================

SIM=${SIM:-$HOME/simplesim-3.0/sim-outorder}     # path to the simulator
PROJ=$(cd "$(dirname "$0")/.." && pwd)            # ~/ca_project
RES=../../results                                 # relative to BenchMarks_Little/Input
CFG=../../configs
MAX="-max:inst 100000000"                         # Parts 2-6: at most 100 M instructions

[ -x "$SIM" ] || { echo "sim-outorder not found at $SIM"; exit 1; }
cd "$PROJ/BenchMarks_Little/Input" || exit 1      # benchmarks must run from Input/
mkdir -p $RES

# ---- one run of each benchmark (commands exactly as in the project statement)
run_compress95() {    # run_compress95 <name> [options...]
    local name=$1; shift
    [ -s $RES/compress95_$name.txt ] && return    # already done -> skip
    env -i $SIM "$@" -redir:sim $RES/compress95_$name.txt \
        ../Programs/compress95.ss < compress95.in > compress95.out
}
run_go() {            # run_go <name> [options...]
    local name=$1; shift
    [ -s $RES/go_$name.txt ] && return
    env -i $SIM "$@" -redir:sim $RES/go_$name.txt \
        ../Programs/go.ss 50 9 2stone9.in > go.out
}
run_both() {          # same options on both benchmarks, side by side (2 CPU cores)
    local name=$1; shift
    echo "[$(date +%H:%M:%S)] $name : $*"
    run_compress95 "$name" "$@" &
    run_go         "$name" "$@" &
    wait
}

# =============================================================================
# Part 2 - machine width W = 1, 2, 4, 8 ; out-of-order and in-order issue
#          all runs use -ruu:size 64 -lsq:size 32                (16 runs)
# =============================================================================
part2() {
    local W MP WIDTH
    for W in 1 2 4 8; do
        case $W in 1) MP=1;; 2) MP=1;; 4) MP=2;; 8) MP=4;; esac
        WIDTH="-fetch:ifqsize $W -decode:width $W -issue:width $W -commit:width $W \
               -res:ialu $W -res:memport $MP -ruu:size 64 -lsq:size 32"
        run_both P2_w${W}_ooo     $MAX $WIDTH
        run_both P2_w${W}_inorder $MAX $WIDTH -issue:inorder true
    done
}

# =============================================================================
# Part 3 - RUU size 4..128, LSQ = RUU/2, default width 4          (12 runs)
# =============================================================================
part3() {
    local R
    for R in 4 8 16 32 64 128; do
        run_both P3_ruu$R $MAX -ruu:size $R -lsq:size $((R / 2))
    done
    # extra for question 3(c): W = 8 with a 16-entry RUU
    # (the other option, W = 4 with RUU 64, is P3_ruu64)              (2 runs)
    run_both P3c_w8_ruu16 $MAX -fetch:ifqsize 8 -decode:width 8 -issue:width 8 \
             -commit:width 8 -res:ialu 8 -res:memport 4 -ruu:size 16 -lsq:size 8
}

# =============================================================================
# Part 4 - memory hierarchy                                        (32 runs)
# =============================================================================
part4() {
    local L
    # (a) L1 data-cache capacity (4-way, 32-byte blocks, LRU)
    run_both P4a_dl1_1KB   $MAX -cache:dl1 dl1:8:32:4:l
    run_both P4a_dl1_4KB   $MAX -cache:dl1 dl1:32:32:4:l
    run_both P4a_dl1_16KB  $MAX -cache:dl1 dl1:128:32:4:l
    run_both P4a_dl1_64KB  $MAX -cache:dl1 dl1:512:32:4:l
    # (b) L1 data-cache block size (16 KB, 4-way, LRU)
    run_both P4b_bsize8    $MAX -cache:dl1 dl1:512:8:4:l
    run_both P4b_bsize16   $MAX -cache:dl1 dl1:256:16:4:l
    run_both P4b_bsize32   $MAX -cache:dl1 dl1:128:32:4:l
    run_both P4b_bsize64   $MAX -cache:dl1 dl1:64:64:4:l
    # (c) main-memory latency, with the default L2 and with the L2 removed
    for L in 25 50 100 200; do
        run_both P4c_memlat${L}_L2   $MAX -mem:lat $L 2
        run_both P4c_memlat${L}_noL2 $MAX -mem:lat $L 2 -cache:dl2 none -cache:il2 none
    done
    # extra for question 4(a), the 3C classification:                (10 runs)
    #   fully-associative DL1 of each capacity  -> no conflict misses
    #   a 16 MB DL1 that never evicts           -> only compulsory misses
    run_both P4d_fa_1KB    $MAX -cache:dl1 dl1:1:32:32:l
    run_both P4d_fa_4KB    $MAX -cache:dl1 dl1:1:32:128:l
    run_both P4d_fa_16KB   $MAX -cache:dl1 dl1:1:32:512:l
    run_both P4d_fa_64KB   $MAX -cache:dl1 dl1:1:32:2048:l
    run_both P4d_huge_16MB $MAX -cache:dl1 dl1:131072:32:4:l
}

# =============================================================================
# Part 5 - branch predictors                                       (12 runs)
# =============================================================================
part5() {
    run_both P5_perfect   $MAX -bpred perfect
    run_both P5_nottaken  $MAX -bpred nottaken
    run_both P5_bimod512  $MAX -bpred bimod -bpred:bimod 512
    run_both P5_bimod2048 $MAX -bpred bimod -bpred:bimod 2048
    run_both P5_2lev      $MAX -bpred 2lev -bpred:2lev 1 1024 8 0
    run_both P5_comb      $MAX -bpred comb -bpred:comb 1024
    # extra for question 5(d): perfect prediction on the narrowest and widest
    # machines of Part 2 (compare with P2_w1_ooo and P2_w8_ooo)       (4 runs)
    run_both P5d_w1_perfect $MAX -bpred perfect -fetch:ifqsize 1 -decode:width 1 \
             -issue:width 1 -commit:width 1 -res:ialu 1 -res:memport 1 -ruu:size 64 -lsq:size 32
    run_both P5d_w8_perfect $MAX -bpred perfect -fetch:ifqsize 8 -decode:width 8 \
             -issue:width 8 -commit:width 8 -res:ialu 8 -res:memport 4 -ruu:size 64 -lsq:size 32
}

# =============================================================================
# Part 6 - candidate designs: every configs/P6_*.cfg is run with -config
# =============================================================================
part6() {
    local f
    for f in $CFG/P6_*.cfg; do
        [ -e "$f" ] || { echo "no configs/P6_*.cfg files yet"; return; }
        run_both "$(basename "$f" .cfg)" $MAX -config "$f"
    done
}

[ $# -eq 0 ] && set -- p2 p3 p4 p5
for p in "$@"; do
    case $p in
        p2) part2;; p3) part3;; p4) part4;; p5) part5;; p6) part6;;
        *)  echo "unknown part: $p";;
    esac
done
echo "[$(date +%H:%M:%S)] done: $*"
