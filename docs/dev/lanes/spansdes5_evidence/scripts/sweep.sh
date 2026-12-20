#!/bin/bash
# sweep.sh NAME REF BIN BASES [STREAMS] [EXTRA...]: emit_sweep over the scratch base tree's corpus
S=/var/tmp/pcrec-claude/scratch/spansdes5; export TMPDIR=$S/tmp PCREC_BOXLOCK=0
N=$1 REF=$2 BIN=$3 B=$4 ST=$5; shift 5; extra=("$@")
[ -n "$ST" ] && extra+=(--streams "$ST")
( cd $S/base && timeout 5400 nice python3 -I scripts/emit_sweep.py --ref-bin "$REF" --bin "$BIN" --tree $S/base \
   --no-self-check --jobs 4 --bases "$B" "${extra[@]}" --movers-out $S/sw/$N.movers --out $S/sw/$N > $S/sw/$N.log 2>&1; echo "EXIT rc=$?" >> $S/sw/$N.log )
echo "$(date '+%H:%M') DONE $N: $(grep -E 'movers=' $S/sw/$N.log | tr '\n' ' ')" >> $S/sw/STATUS
