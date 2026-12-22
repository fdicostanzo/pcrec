#!/usr/bin/env bash
# sweep.sh trace|count|short WALK MDIR [JOBS] -- every machine x subject kind (forms x orders), the synthetic series, lockstep.
# Deterministic for `trace`; `count`'s instructions are deterministic, its cycles are ROUGH unless the box is quiet.
set -u; mode=$1 WALK=$2 M=$3 J=${4:-4}
{ awk -F'\t' 'NR>1 && $2!="row" && $3!="FAILED"{print $1,$2}' "$M/machines.tsv" | while read -r n f; do
    for k in hot typical adversarial; do echo "$WALK $mode $M/$n.dfa $M/$f.$k.test.sub $M/$f.typical.train.sub"; done; done
  [ "$mode" = short ] && exit 0
  for K in 64 128 256 512 1024 2048 4096 8192 16384 32768 65536 131072; do                 # footprint = table
    for F in P32A P32; do echo "$WALK syn $mode $K $K $F"; done; done
  for K in 128 4096; do for N in 128 256 512 1024 2048 4096 8192 16384 32768 65536 131072; do   # table grows, touched fixed
    [ "$N" -gt "$K" ] && echo "$WALK syn $mode $K $N P32A"; done; done
  for K in 128 512 2048 8192 32768; do echo "$WALK syn $mode $K 131072 P32A"; done           # table fixed, touched grows
  for k in 1 2 3 4 5 6 7 8; do r=""; for i in $(seq "$k"); do r="$r $M/row$i.dfa"; done
    for s in hot typical adversarial; do echo "$WALK lock $mode $k$r $M/json.$s.test.sub"; done; done
} | xargs -P "$J" -I{} timeout 600 sh -c '{}'
