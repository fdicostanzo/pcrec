#!/usr/bin/env bash
# lane u2cause: emit_sweep default and deny, reference 6ca3c31b9 (built by emit_sweep's own --ref), working side the lane tip's build
export CC=gcc-16 PCREC_BOXLOCK=0 PCREC_TMPDIR=/var/tmp/pcrec-claude TMPDIR=/var/tmp/pcrec-claude/scratch/u2cause/tmp
for arm in default deny; do
  x=""; [ $arm = deny ] && x="--extra=--memfn=no-walk-vector"
  python3 -I /Users/claude/pcrec/worktrees/r64u2/scripts/emit_sweep.py --ref 6ca3c31b9 --bin /Users/claude/pcrec/worktrees/r64u2/build/pcrec --tree /Users/claude/pcrec/worktrees/r64u2 --streams c-default,c-vm --jobs 3 $x --out /var/tmp/pcrec-claude/scratch/u2cause/sw-$arm > /var/tmp/pcrec-claude/scratch/u2cause/sweep-$arm.log 2>&1
  echo "arm $arm rc $?"; tail -4 /var/tmp/pcrec-claude/scratch/u2cause/sweep-$arm.log
done
