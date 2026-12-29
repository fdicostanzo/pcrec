#!/bin/bash
# chain6.sh [OUT] : lane hunt4b, the plant round after the reboot: only the cells still open, in one pool of 10. The job is plants2.sh's `one`;
# the aimed cells ask 12,000 patterns a list (lists pp12000.*), the per-generator table of the other plants 1,500 (pp1500.*). Writes OUT (default $S/pr2.txt).
export S=/var/tmp/pcrec-pcrec/scratch/hunt4 TAG=pr2; OUT=${1:-$S/pr2.txt}; mkdir -p $S/out/$TAG $S/tmp; export TMPDIR=$S/tmp FIVE=1 ONLYDIFF=1
all="seq3 nl3 same3 seq4 two alt rnd utf long edge"
for n in 12000 1500; do for g in seq3 nl3 same3 seq4; do shuf -n $n --random-source=<(yes 1) $S/$g.txt > $S/pp$n.$g; done; for g in two alt rnd utf long edge; do head -$n $S/$g.1.txt > $S/pp$n.$g; done; done
one() { n=$1 p=$2 g=$3 w=$S/q.$2.$3; mkdir -p $w; f=$S/out/$TAG/$p.$g.txt; l=8; [ $g = long ] && l=7 && export RUNS3=1
  while compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null; do sleep 10; done
  LEN=$l PLANT=$p nice -n 19 gnutimeout 3000 $S/hbp2 $S/pp$n.$g $w 0 > $f 2> $f.err
  echo "$p $g np $n changed $(grep -a '^DONE' $f | sed 's/.*planted-C=//') wrong $(grep -a '^WRONG' $f | cut -f4 | sort -u | wc -l) other $(grep -acE '^(SIGNAL|ERROR|INTERNAL|GIVEUP)' $f) $(grep -aq '^DONE' $f || echo NOTDONE)"; }
export -f one
jobs() { echo 12000 9 alt
  for g in two alt edge same3 seq3; do echo 12000 18 $g; done
  for p in 1 2 9 18; do for g in nl3 seq4 rnd utf long; do echo 12000 $p $g; done; done
  for g in $all; do echo 12000 6 $g; done
  for p in 3 4 5 7 8 10 11 12 13 14 15 16 17; do for g in $all; do echo 1500 $p $g; done; done; }
jobs | xargs -P 10 -L1 bash -c 'one $0 $1 $2' > $OUT
echo END
