#!/bin/bash
# plants2.sh TAG OUT PLANT.. : for each planted mistake and each generator's list (2,000 patterns, seed 1), the patterns whose C it changes, and how many of those gave a wrong answer. 8 at a time, the brief's five sets, texts to 8
export S=/var/tmp/pcrec-pcrec/scratch/hunt4 TAG=$1; OUT=$2; shift 2; mkdir -p $S/out/$TAG $S/tmp; export TMPDIR=$S/tmp FIVE=1 ONLYDIFF=1
for g in seq3 nl3 same3 seq4; do shuf -n ${NP:-2000} --random-source=<(yes 1) $S/$g.txt > $S/pp.$g; done; for g in two alt rnd utf long edge; do head -${NP:-2000} $S/$g.1.txt > $S/pp.$g; done
one() { p=$1 g=$2 w=$S/q.$1.$2; mkdir -p $w; f=$S/out/$TAG/$p.$g.txt; l=8; [ $g = long ] && l=7 && export RUNS3=1
  while compgen -G '/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*' >/dev/null; do sleep 10; done
  LEN=$l PLANT=$p nice -n 19 gnutimeout 3000 $S/hbp2 $S/pp.$g $w 0 > $f 2> $f.err
  echo "$p $g changed $(grep -a '^DONE' $f | sed 's/.*planted-C=//') wrong $(grep -a '^WRONG' $f | cut -f4 | sort -u | wc -l) other $(grep -acE '^(SIGNAL|ERROR|INTERNAL|GIVEUP)' $f)"; }
export -f one
for p in "$@"; do for g in ${GENS:-seq3 nl3 same3 seq4 two alt rnd utf long edge}; do echo "$p $g"; done; done | xargs -P 8 -L1 bash -c 'one $0 $1' | sort -k1n -k2 > $OUT
