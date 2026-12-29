#!/bin/bash
# plants.sh TAG FIRST LAST SECONDS : each planted mistake alone, 8 at a time, one process each; prints plant, patterns with a wrong answer, wrong answers
S=/var/tmp/pcrec-pcrec/scratch/hunt2; mkdir -p $S/out $S/tmp; export TMPDIR=$S/tmp S TAG=$1 SEC=$4
one() { mkdir -p $S/p$1; PLANT=$1 nice -n 19 gnutimeout 900 $S/hcp $((5000+$1)) $SEC $S/p$1 0 > $S/out/$TAG.p$1.txt 2>/dev/null
  f=$S/out/$TAG.p$1.txt; echo "plant $1 patterns-wrong $(grep -a '^WRONG' $f | cut -f4 | sort -u | wc -l) lines $(grep -ac '^WRONG' $f) other $(grep -acE '^(ERROR|SIGNAL|INTERNAL|COMPILER)' $f) giveup $(grep -ac '^GIVEUP' $f) $(grep -a '^DONE\|^STOPPED' $f | cut -c1-90 | tr '\n' ' ')"; }
export -f one
compgen -G "/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*" >/dev/null && { echo "REFUSED: a timing job runs or waits"; exit 1; }
seq $2 $3 | xargs -P 8 -I{} bash -c 'one {}' | sort -k2n
