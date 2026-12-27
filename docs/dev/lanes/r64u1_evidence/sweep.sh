#!/bin/bash
# r64u1: emit_sweep identity sweep, BASE pcrec vs a candidate binary, 4 arms; honours PAUSE.
# Usage: sweep.sh LABEL BIN [BASE]  (BASE default $R/base)
export PCREC_TMPDIR=/var/tmp/pcrec-claude TMPDIR=/var/tmp/pcrec-claude/scratch/r64u1/tmp PCREC_BOXLOCK=0
R=/var/tmp/pcrec-claude/scratch/r64u1
LK=/Users/claude/pcrec/worktrees/.mac-suite.lock
while [ -e $LK ] && ! grep -q "^owner r64u1$" $LK; do sleep 30; done
echo "owner r64u1" > $LK
L=$1; BIN=$2; B=${3:-$R/base}; O=$R/sweep_$L; mkdir -p $O
for arm in default x86-64-v3 armv8-a x86-64; do
  if [ -e $R/PAUSE ]; then echo "$arm PAUSE-WAIT $(date +%H:%M)" >> $O/STATUS; while [ -e $R/PAUSE ]; do sleep 30; done; fi
  ex=(); [ $arm = default ] || ex=(--extra=-fmemfn-simd=$arm --no-differ-floor)
  nice python3 -I $B/scripts/emit_sweep.py --ref-bin $B/build/pcrec --bin $BIN --tree $B --out $O/$arm --jobs 4 --streams c-default,c-vm,composition "${ex[@]}" > $O/$arm.log 2>&1
  echo "$arm rc=$? $(date +%H:%M) last: $(tail -1 $O/$arm.log)" >> $O/STATUS
done
echo DONE >> $O/STATUS
rm -f /Users/claude/pcrec/worktrees/.mac-suite.lock
