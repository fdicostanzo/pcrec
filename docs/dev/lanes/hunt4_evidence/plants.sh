#!/bin/bash
# plants.sh TAG FILE PLANT.. : each planted mistake alone (0: none) over FILE, 8 at a time; prints plant, patterns with a wrong answer, and how many of them by default switches
export S=/var/tmp/pcrec-pcrec/scratch/hunt4 TAG=$1 F=$2; shift 2; mkdir -p $S/out/$TAG $S/tmp; export TMPDIR=$S/tmp
one() { mkdir -p $S/p$1; f=$S/out/$TAG/p$1.txt; PLANT=$1 nice -n 19 gnutimeout 3000 $S/hbp $F $S/p$1 0 > $f 2> $f.err
  echo "plant $1 patterns-wrong $(grep -a '^WRONG' $f | cut -f4 | sort -u | wc -l) by-default $(grep -a '^WRONG' $f | awk -F'\t' '$3=="auto"{print $4}' | sort -u | wc -l) crash $(grep -ac '^SIGNAL' $f) other $(grep -acE '^(ERROR|INTERNAL|GIVEUP)' $f) $(grep -a '^DONE' $f | cut -c1-40)"; }
export -f one
compgen -G "/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*" >/dev/null && { echo "REFUSED: a timing job runs or waits"; exit 1; }
printf '%s\n' "$@" | xargs -P 8 -I{} bash -c 'one {}' | sort -k2n
