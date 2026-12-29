#!/bin/bash
# r64u2fix: identity sweeps. LABEL REFTREE BIN : emit_sweep REFTREE's pcrec vs BIN,
# 8 arms (byte, utf8) x (default, x86-64-v3, armv8-a, x86-64), c-default/c-vm/composition.
export PCREC_TMPDIR=/var/tmp/pcrec-claude TMPDIR=/var/tmp/pcrec-claude/scratch/r64u2fix/tmp PCREC_BOXLOCK=0
R=/var/tmp/pcrec-claude/scratch/r64u2fix
L=$1; B=$2; BIN=$3; O=$R/sweep_$L; mkdir -p $O
for en in byte utf8; do for tg in default x86-64-v3 armv8-a x86-64; do
  arm=${en}_$tg; ex=()
  [ $en = utf8 ] && ex+=("--extra=-e utf8")
  [ $tg != default ] && ex+=("--extra=-fmemfn-simd=$tg")
  [ "$en$tg" != bytedefault ] && ex+=(--no-differ-floor)
  st=c-default,c-vm; [ $tg = default ] && st=c-default,c-vm,composition
  nice python3 -I $B/scripts/emit_sweep.py --ref-bin $B/build/pcrec --bin $BIN --tree $B --out $O/$arm --jobs 3 \
    --streams $st --movers-out $O/$arm.movers "${ex[@]}" > $O/$arm.log 2>&1
  echo "$arm rc=$? $(date +%H:%M) last: $(tail -1 $O/$arm.log)" >> $O/STATUS
done; done
echo DONE >> $O/STATUS
