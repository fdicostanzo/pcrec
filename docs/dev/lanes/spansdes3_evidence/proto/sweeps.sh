#!/bin/bash
# spansdes3: the U3 prototype's two corpus sweeps (byte base), run from the prototype tree.
S=/var/tmp/pcrec-claude/scratch/spansdes3; export TMPDIR=$S/tmp PCREC_BOXLOCK=0
ES=$S/proto/scripts/emit_sweep.py
( cd $S/proto && timeout 3000 python3 -I $ES --ref-bin $S/base/build/pcrec --bin $S/ev/f47/pcrec-deny \
    --tree $S/proto --no-self-check --jobs 4 --bases byte --out $S/ev/f47/sweep_deny \
    > $S/ev/f47/sweep_deny.log 2>&1 ) &
( cd $S/proto && timeout 3000 python3 -I $ES --ref-bin $S/base/build/pcrec --bin $S/proto/build/pcrec \
    --tree $S/proto --no-self-check --jobs 4 --bases byte --streams c-default,c-vm \
    --movers-out $S/ev/f32/movers_default.txt --out $S/ev/f32/sweep_default \
    > $S/ev/f32/sweep_default.log 2>&1 ) &
wait
echo ALLDONE >> $S/ev/sweeps.done
