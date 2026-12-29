#!/bin/bash
# run.sh TAG FIRSTSEED SECONDS [N] : N (10) processes, O2 (3) of them at -O2, O3 (0) at -O3; refuses to start while a timing job runs or waits (the generator itself stops when one appears)
S=/var/tmp/pcrec-pcrec/scratch/hunt3; BIN=${BIN:-$S/hs}; N=${4:-10}; mkdir -p $S/out $S/tmp; export TMPDIR=$S/tmp
if compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null; then echo "REFUSED: a timing job runs or waits"; exit 1; fi
for ((i = 0; i < N; i++)); do
  o=0; [ $i -ge $((N - ${O2:-3})) ] && o=2; [ $i -lt ${O3:-0} ] && o=3; mkdir -p $S/w$i
  nice -n 19 gnutimeout 900 $BIN $(($2+i)) $3 $S/w$i $o > $S/out/$1.$i.txt 2> $S/out/$1.$i.err &
done; wait; echo ENDED > $S/out/$1.end
