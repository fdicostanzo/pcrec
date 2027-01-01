#!/bin/bash
# r64u3rb2: identity sweeps vs BASE af99e4aae@abi122 (refabi). Phase 1 default all streams; 2 deny_identity; 3 deny + vector-on emit_sweep per target.
W=/Users/claude/pcrec/worktrees/r64u3
S=/var/tmp/pcrec-claude/scratch/r64u3rb2
export TMPDIR=$S/tmp PCREC_BOXLOCK=0
L=$S/logs
( cd "$W" && timeout 5400 python3 -I scripts/emit_sweep.py --tree $S/refabi --ref-bin $S/refabi/build/pcrec \
    --bin $W/build/pcrec --out $S/sweep_default --jobs 4 --comp-timeout 90 --comp-jobs 4 \
    --dumps-declared-new=--list-axes:walk-vector-w32,--list-axes:walk-vector-w16,--list-axes:walk-vector-q16 \
    --movers-out $S/movers_default.txt ) > $L/emit_sweep_default.log 2>&1
echo "default rc=$?" >> $L/phases.txt
( cd "$W" && timeout 3600 python3 -I docs/dev/lanes/r64u3_evidence/deny_identity.py $W $S/refabi/build/pcrec $W/build/pcrec --jobs 4 ) > $L/deny_identity.log 2>&1
echo "denyid rc=$?" >> $L/phases.txt
for T in armv8-a x86-64 x86-64-v3; do
  ( cd "$W" && timeout 3600 python3 -I scripts/emit_sweep.py --tree $S/refabi --ref-bin $S/refabi/build/pcrec \
      --bin $W/build/pcrec --out $S/sweep_deny_$T --jobs 4 --comp-timeout 90 --comp-jobs 4 \
      --streams c-default,c-vm --no-differ-floor --no-self-check \
      --extra="-fmemfn-simd=$T --memfn=no-walk-vector" ) > $L/emit_sweep_deny_$T.log 2>&1
  echo "deny $T rc=$?" >> $L/phases.txt
  ( cd "$W" && timeout 3600 python3 -I scripts/emit_sweep.py --tree $S/refabi --ref-bin $S/refabi/build/pcrec \
      --bin $W/build/pcrec --out $S/sweep_von_$T --jobs 4 --comp-timeout 90 --comp-jobs 4 \
      --streams c-default,c-vm --no-differ-floor --no-self-check --movers-out $S/movers_von_$T.txt \
      --extra="-fmemfn-simd=$T" ) > $L/emit_sweep_von_$T.log 2>&1
  echo "von $T rc=$?" >> $L/phases.txt
done
echo SWEEPS DONE >> $L/phases.txt
