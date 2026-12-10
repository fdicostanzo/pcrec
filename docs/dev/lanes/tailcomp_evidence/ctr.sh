#!/bin/bash
# tailcomp counters: one artifact driver x one subject, pinned to one core,
# nice 19, under scripts/watchdog; prints the driver's line + perf per-call counts.
# Usage: ctr.sh DRV SUBJECT_ID ITER [CORE]
set -u
drv=$1; sid=$2; it=$3; core=${4:-15}
subj=/home/pcrec/projects/pcrec-bench/bench/capability/throughput/$sid.bin
out=$(/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 2g -c 120 -S tailcomp-ctr -- \
  nice -n 19 taskset -c $core perf stat -x, -e instructions:u,cycles:u,branch-misses:u,L1-dcache-load-misses "$drv" "$subj" "$it" 2>&1)
line=$(echo "$out" | grep "^nmatch=")
n=$(stat -c %s "$subj")
echo "$out" | awk -F, -v it="$it" -v n="$n" -v line="$line" -v d="$(basename $drv)" -v s="$sid" '
  /instructions|cycles|branch-misses|L1-dcache/ {v[$3]=$1}
  END { printf "%s %s | %s | instr/call=%.0f instr/B=%.3f cyc/B=%.3f brmiss/call=%.1f L1miss/call=%.1f\n", d, s, line,
        v["instructions:u"]/it, v["instructions:u"]/it/n, v["cycles:u"]/it/n, v["branch-misses:u"]/it, v["L1-dcache-load-misses"]/it }'
