#!/bin/bash
# r136: the pool runs, serial, nice 19 (the box lock is held by another run), in this directory.
T=/var/tmp/pcrec-pcrec/scratch/crit-gfdesign-pred4/run
export PTREE=/home/pcrec/projects/pcrec
pushd "$T" >/dev/null || exit 1
R="nice -n 19 timeout 3000 python3 -I -B"
for s in 125 7; do SEED=$s $R run_f4_rev3.py > run_f4_rev3_s$s.out 2>&1; done
SEED=125 PEEK_MODE=member PEEK_LIFE=drop $R run_f4_rev3.py > run_f4_rev3_s125_memberdrop.out 2>&1
for r in rev1 rev2; do NORMFRESH=0 RES_MODE=$r $R run_spancount3.py > run_spancount3_$r.out 2>&1; done
NORMFRESH=0 RES_MODE=rev2 $R run_spancount3w.py > run_spancount3w.out 2>&1
$R min_whole3.py > min_whole3.out 2>&1
$R run_f8_rev3.py > run_f8_rev3.out 2>&1
echo ALLDONE > pools.done
