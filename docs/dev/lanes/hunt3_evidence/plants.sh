#!/bin/bash
# plants.sh TAG SECONDS PLANT.. : each planted mistake alone (0: none, the control), 10 at a time, one process each; prints plant, patterns with a wrong answer, wrong answers. Other settings (STYLE, PROF, NEED) pass through.
export S=/var/tmp/pcrec-pcrec/scratch/hunt3 TAG=$1 SEC=$2; shift 2; mkdir -p $S/out $S/tmp; export TMPDIR=$S/tmp
one() { mkdir -p $S/p$1; f=$S/out/$TAG.p$1.txt; PLANT=$1 nice -n 19 gnutimeout 900 $S/hsp $((5000+$1)) $SEC $S/p$1 0 > $f 2>/dev/null
  echo "plant $1 patterns-wrong $(grep -a '^WRONG' $f | cut -f4 | sort -u | wc -l) lines $(grep -ac '^WRONG' $f) other $(grep -acE '^(ERROR|SIGNAL|INTERNAL|COMPILER)' $f) giveup $(grep -ac '^GIVEUP' $f) $(grep -a '^DONE\|^STOPPED' $f | cut -c1-90 | tr '\n' ' ')"; }
export -f one
compgen -G "/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*" >/dev/null && { echo "REFUSED: a timing job runs or waits"; exit 1; }
printf '%s\n' "$@" | xargs -P 10 -I{} bash -c 'one {}' | sort -k2n
echo ENDED > $S/out/$TAG.end
