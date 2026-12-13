#!/bin/bash
# usage: cg.sh NAME PATTERNFILE SUBJECT [extra pcrec flags]
set -e
S=/var/tmp/pcrec-pcrec/scratch/lossread; W=/home/pcrec/projects/pcrec/worktrees/lossread
name=$1; pf=$2; subj=$3; shift 3
d=$S/cg/$name; mkdir -p $d
timeout 120 $W/build/pcrec -p rx --features all "$@" -o $d/art.c --pattern "$(cat $pf)"
cp $S/drv.c $d/drv.c
gcc -O2 -g -I$d -o $d/run $d/drv.c $d/art.c
T=/home/pcrec/projects/pcrec-bench/bench/capability/throughput/$subj.bin
timeout 300 valgrind --tool=cachegrind --cache-sim=no --cachegrind-out-file=$d/cg.$subj.out $d/run $T 2>$d/vg.$subj.err
grep -E "I *refs" $d/vg.$subj.err
cg_annotate $d/cg.$subj.out 2>/dev/null | grep -E "^ *[0-9,]+ \([ 0-9.]+%\) +[a-z_/.]" | head -8
