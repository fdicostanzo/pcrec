#!/bin/bash
# r64u2: emit_sweep, BASE (794c3c778, a clean git-archive build) against a
# subject binary, five arms (default, utf8, x86-64-v3, armv8-a, x86-64) over
# the c-default, c-vm and composition streams, movers listed per arm.
# Usage: sweep.sh LABEL BIN   (BIN: the tip pcrec, or the pcrec-deny wrapper
# `exec TIP --memfn=no-walk-vector "$@"`). Honours the lane PAUSE file.
export PCREC_TMPDIR=/var/tmp/pcrec-claude TMPDIR=/var/tmp/pcrec-claude/scratch/r64u2/tmp PCREC_BOXLOCK=0
R=/var/tmp/pcrec-claude/scratch/r64u2
L=$1; BIN=$2; B=$R/base; O=$R/sweep_$L; mkdir -p $O
for arm in default utf8 x86-64-v3 armv8-a x86-64; do
  if [ -e $R/PAUSE ]; then echo "$arm PAUSE-WAIT $(date +%H:%M)" >> $O/STATUS; while [ -e $R/PAUSE ]; do sleep 30; done; fi
  case $arm in default) ex=();; utf8) ex=(--extra=-e\ utf8 --no-differ-floor);; *) ex=(--extra=-fmemfn-simd=$arm --no-differ-floor);; esac
  nice python3 -I $B/scripts/emit_sweep.py --ref-bin $B/build/pcrec --bin $BIN --tree $B --out $O/$arm --jobs 4 \
    --streams c-default,c-vm,composition --movers-out $O/$arm.movers "${ex[@]}" > $O/$arm.log 2>&1
  echo "$arm rc=$? $(date +%H:%M) last: $(tail -1 $O/$arm.log)" >> $O/STATUS
done
echo DONE >> $O/STATUS
