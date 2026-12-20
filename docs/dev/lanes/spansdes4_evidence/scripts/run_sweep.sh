#!/bin/bash
# spansdes4: emit_sweep REF vs BIN. args: NAME REFBIN BIN BASES [STREAMS]
N=$1; REF=$2; BIN=$3; BASES=$4; ST=$5
export TMPDIR=/var/tmp/pcrec-claude/scratch/spansdes4/tmp PCREC_BOXLOCK=0
extra=(); [ -n "$ST" ] && extra=(--streams "$ST")
( cd /var/tmp/pcrec-claude/scratch/spansdes4/p3 && timeout 3600 python3 -I scripts/emit_sweep.py --ref-bin "$REF" --bin "$BIN" --tree /var/tmp/pcrec-claude/scratch/spansdes4/p3 --no-self-check --jobs 3 --bases $BASES "${extra[@]}" --movers-out /var/tmp/pcrec-claude/scratch/spansdes4/sw/$N.movers --out /var/tmp/pcrec-claude/scratch/spansdes4/sw/$N > /var/tmp/pcrec-claude/scratch/spansdes4/sw/$N.log 2>&1; echo "EXIT rc=$?" >> /var/tmp/pcrec-claude/scratch/spansdes4/sw/$N.log )
