#!/usr/bin/env bash
# walkermerge: unit C's gate on the merged tree.  gate.sh BASEDIR NEWDIR OUT
E=/home/pcrec/projects/pcrec/worktrees/walkerc/docs/dev/lanes/walkerc_evidence B=$1 N=$2 O=$3
run() { local name=$1; shift; echo "== $name $(date +%T)"; "$@" > "$O/$name.txt" 2>&1; echo "== $name rc=$?"; }
run movers            python3 $E/movers.py $B $N $O/m0
run movers--engine=dfa python3 $E/movers.py $B $N $O/m1 --engine=dfa
run movers--tune=-2    python3 $E/movers.py $B $N $O/m2 --tune=-2
run arms              python3 $E/arms.py $B $N $O/a0 --check
run arms--tune=-2     python3 $E/arms.py $B $N $O/a1 --check --tune=-2
run hard              python3 $E/hard_new.py $B $N $O/h
run limits            python3 $E/limits.py $B/pcrec $N/pcrec $O/l
run timing-build      python3 $E/arms.py $B $N /var/tmp/pcrec-pcrec/scratch/walkermerge/timing
run timing-dry        python3 $E/time.py /var/tmp/pcrec-pcrec/scratch/walkermerge/timing 3 dry
echo GATE DONE
