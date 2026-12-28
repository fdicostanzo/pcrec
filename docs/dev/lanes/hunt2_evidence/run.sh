#!/bin/bash
# run.sh TAG FIRSTSEED SECONDS [N] : N (8) processes, three eighths of them at -O2; refuses to start while a timing job runs; O2FROM=0 puts all of them at -O2
S=/var/tmp/pcrec-pcrec/scratch/hunt2; BIN=${BIN:-$S/hc}; N=${4:-8}; mkdir -p $S/out $S/tmp; export TMPDIR=$S/tmp
if compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null; then echo "REFUSED: a timing job runs or waits"; exit 1; fi
for ((i = 0; i < N; i++)); do
  o=0; [ $((i % 8)) -ge ${O2FROM:-5} ] && o=2; mkdir -p $S/w$i
  nice -n 19 gnutimeout 900 $BIN $(($2+i)) $3 $S/w$i $o > $S/out/$1.$i.txt 2> $S/out/$1.$i.err &
done; wait; echo ENDED > $S/out/$1.end
