#!/bin/bash
# acceptance: chunks by seed, one process; stops itself at 00:56
S=/var/tmp/pcrec-pcrec/scratch/ceiling3; W=/home/pcrec/projects/pcrec/worktrees/ceiling
L=$S/w/acc.log; echo "tree lane/ceiling $(git -C $W rev-parse --short=9 HEAD)" >> $L
for s in "$@"; do IFS=: read -r k n seed word past <<< "$s"
 h=$(date +%H%M); [ $h -ge 0052 ] && [ $h -lt 0100 ] && { echo "stopped before $s: box line" >> $L; break; }
 t=$SECONDS; bash $S/g.sh $k lane $n $seed $word $past > $S/w/acc.$k.$seed 2>&1; rc=$?
 echo "$k n=$n seed=$seed rc=$rc $((SECONDS-t))s below=$(grep -c 'GIVES UP BELOW' $S/w/acc.$k.$seed) differ=$(grep -c 'ANSWER DIFFERS' $S/w/acc.$k.$seed) $(grep '^population' $S/w/acc.$k.$seed)" >> $L
done
echo done >> $L
