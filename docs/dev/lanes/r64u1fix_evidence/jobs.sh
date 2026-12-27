#!/bin/bash
# r64u1fix heavy jobs: render diff (+ vacuous-pass control), identity sweep x4, suites base vs tip, mech anomaly rows
S=/var/tmp/pcrec-claude/scratch/r64u1fix
W=/Users/claude/pcrec/worktrees/r64u1fix
B=$S/base
export PCREC_TMPDIR=/var/tmp/pcrec-claude TMPDIR=$S/tmp PCREC_BOXLOCK=0 CC=gcc-16
LK=/Users/claude/pcrec/worktrees/.mac-suite.lock
ST=$S/STATUS
st(){ echo "$(date +%H:%M) $*" >> $ST; }
pause(){ while [ -e $S/PAUSE ]; do sleep 30; done; }
take(){ pause; while [ -e $LK ] && ! grep -q "^owner r64u1fix$" $LK; do sleep 30; done; echo "owner r64u1fix" > $LK; }
give(){ grep -q "^owner r64u1fix$" $LK 2>/dev/null && rm -f $LK; }
take
st "render: RUNNING"
RENDER_OUT=$S/jobs/render timeout 1800 bash $W/memfn/tests/run_g2_render.sh $B $W > $S/jobs/render.log 2>&1
st "render: $(tail -1 $S/jobs/render.log) ($(grep 'file(s) differ' $S/jobs/render.log | cut -c1-60))"
RENDER_OUT=$S/jobs/render CC=/usr/bin/false timeout 600 bash $W/memfn/tests/run_g2_render.sh $B $W > $S/jobs/render_vacuous.log 2>&1
st "render vacuous control (CC=false): $(tail -1 $S/jobs/render_vacuous.log)"
for arm in default x86-64-v3 armv8-a x86-64; do
  pause
  ex=(); [ $arm = default ] || ex=(--extra=-fmemfn-simd=$arm --no-differ-floor)
  st "sweep $arm: RUNNING"
  nice timeout 3600 python3 -I $B/scripts/emit_sweep.py --ref-bin $B/build/pcrec --bin $W/build/pcrec --tree $B --out $S/jobs/sweep/$arm --jobs 3 --streams c-default,c-vm,composition "${ex[@]}" > $S/jobs/sweep_$arm.log 2>&1
  st "sweep $arm: rc=$? last: $(tail -1 $S/jobs/sweep_$arm.log)"
done
for t in test-codegen test-registry test-rxtsource test-memfn-g2; do
  for side in base tip; do
    pause
    T=$B; [ $side = tip ] && T=$W
    st "$t $side: RUNNING"
    (cd $T && nice timeout 3600 make -s $t CC=gcc-16 > $S/jobs/${t}_$side.log 2>&1); st "$t $side: rc=$?"
  done
done
pause
st "mech rows: RUNNING"
mkdir -p $S/jobs/mech
(cd $W && MECH_SAB_DIR=$S/sabdir MECH_SCRATCH=$S/jobs/mech JOBS=2 PROCS=3 nice timeout 5400 bash tests/mech/run_sabotage_matrix.sh > $S/jobs/mech.log 2>&1); st "mech rows: rc=$? last: $(tail -1 $S/jobs/mech.log | cut -c1-200)"
give
st "ALL JOBS DONE"
