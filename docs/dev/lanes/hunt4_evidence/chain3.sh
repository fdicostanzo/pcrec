#!/bin/bash
# chain3.sh : after chain 2: the kit switches, long lookarounds, a second seed of each random list, O2
S=/var/tmp/pcrec-pcrec/scratch/hunt4; E=/home/pcrec/projects/pcrec/worktrees/hunt4/docs/dev/lanes/hunt4_evidence
while [ ! -e $S/out/seq4/end ]; do sleep 5; done
$E/runkit.sh kit $S/kit.txt > $S/kit.out 2>&1
LEN=7 RUNS3=1 BIN=$S/hb2 $E/run.sh long1 $S/long.1.txt
for k in two alt rnd; do python3 $E/gen_back.py $k 2 12000 > $S/$k.2.txt; $E/run.sh ${k}2 $S/$k.2.txt $([ $k = alt ] && echo 2); done
