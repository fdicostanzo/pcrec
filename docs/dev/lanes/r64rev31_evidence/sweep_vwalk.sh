#!/bin/bash
# r64rev31 AGG-1: emit_sweep identity sweep, parent pcrec vs the V-under-kit_walk
# prototype, 4 arms (r396's .coord/sweep_r6.sh method), honouring the lane PAUSE file.
export PCREC_TMPDIR=/var/tmp/pcrec-claude TMPDIR=/var/tmp/pcrec-claude/scratch/r64rev31/tmp PCREC_BOXLOCK=0
R=/var/tmp/pcrec-claude/scratch/r64rev31
S=$R/sweep_vwalk; mkdir -p $S
for arm in default x86-64-v3 armv8-a x86-64; do
  if [ -e $R/PAUSE ]; then echo "$arm PAUSE-WAIT $(date +%H:%M)" >> $S/STATUS; while [ -e $R/PAUSE ]; do sleep 30; done; fi
  ex=(); [ $arm = default ] || ex=(--extra=-fmemfn-simd=$arm --no-differ-floor)
  nice python3 -I $R/parent/scripts/emit_sweep.py --ref-bin $R/parent/build/pcrec --bin $R/vwalk/build/pcrec --tree $R/parent --out $S/$arm --jobs 2 --streams c-default,c-vm,composition "${ex[@]}" > $S/$arm.log 2>&1
  echo "$arm rc=$? $(date +%H:%M) last: $(tail -1 $S/$arm.log)" >> $S/STATUS
done
echo DONE >> $S/STATUS
