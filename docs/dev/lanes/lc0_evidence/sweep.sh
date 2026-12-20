#!/bin/bash
# LC-0 byte identity: emit_sweep T (ref) vs lane/lc0, both bases, plain and -fcomments (+ simd -fcomments)
S=/var/tmp/pcrec-claude/scratch/lc0
W=/Users/claude/pcrec/worktrees/lc0
NB=${NB:-$W/build/pcrec}; TAG=${TAG:-lc0}
export PCREC_BOXLOCK=0 PCREC_TMPDIR=$S/sweeptmp TMPDIR=$S/sweeptmp
mkdir -p $PCREC_TMPDIR $S/sweep
run() { name=$1; shift
  timeout 3000 python3 -I $W/scripts/emit_sweep.py --tree $W --ref-bin $S/T/build/pcrec --bin $NB --jobs 8 \
     --out $S/sweep/$TAG.$name "$@" > $S/sweep/$TAG.$name.log 2>&1
  echo "$TAG.$name rc=$?" >> $S/sweep/STATUS; }
for a in ${ARMS:-plain_byte plain_utf8 cmt_byte cmt_utf8 simd_cmt}; do case $a in
 plain_byte) run $a --streams c-default,c-vm,emit-ir,composition ;;
 plain_utf8) run $a --streams c-default,c-vm,emit-ir,composition --extra-base='-e utf8' ;;
 cmt_byte)   run $a --streams c-default,c-vm,composition --extra=-fcomments --no-differ-floor ;;
 cmt_utf8)   run $a --streams c-default,c-vm,composition --extra=-fcomments --extra-base='-e utf8' --no-differ-floor ;;
 simd_cmt)   run $a --streams c-default,c-vm --extra='-fcomments -fmemfn-simd=x86-64' --no-differ-floor ;;
 plant_cmt)  run $a --streams c-default,c-vm --extra=-fcomments --no-differ-floor --movers-out $S/sweep/$TAG.movers.tsv ;;
 plant_plain) run $a --streams c-default,c-vm --movers-out $S/sweep/$TAG.movers.tsv ;;
esac; done
echo "$TAG ALLDONE" >> $S/sweep/STATUS
