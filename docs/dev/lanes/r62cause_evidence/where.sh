#!/usr/bin/env bash
# r62cause: which jump the misses sit on, from Zen 4's branch stacks (each entry: from, to, M = mispredicted), last text only.
# drv is rebuilt with one line that prints the clock when each text starts. bash where.sh DRV.c PROGRAM.so OUTDIR LAUNCHES TEXT..
set -u
D="$1" SO="$2" O="$3" N="$4"; shift 4; mkdir -p "$O"
sed 's/^ GO();long m0=M;/ fprintf(stderr,"T %.9f\\n",now()\/1e9);GO();long m0=M;/' "$D" > "$O/drvt.c"; grep -c 'fprintf(stderr,"T ' "$O/drvt.c" >/dev/null || exit 1
"${CC:-clang}" -O2 -w -DLM_PERF -o "$O/drvt" "$O/drvt.c" || exit 1
for i in $(seq "$N"); do
  perf record -q -k CLOCK_MONOTONIC -e "${EV:-branch-misses:u}" -j any,u -c "${PER:-499}" -o "$O/w.perf" taskset -c "${CPU:-6}" "$O/drvt" "$SO" 5 1000000 "$@" > "$O/w.out" 2> "$O/w.err" || { cat "$O/w.err"; exit 1; }
  perf script -i "$O/w.perf" -F time,brstacksym 2>/dev/null > "$O/w.txt"
  python3 -I "$(dirname "$0")/where.py" "$O/w.txt" "$(grep '^T' "$O/w.err" | tail -1 | cut -d' ' -f2)" "$(tail -1 "$O/w.out" | cut -f1,10,11 | tr '\t' ' ')"
done
