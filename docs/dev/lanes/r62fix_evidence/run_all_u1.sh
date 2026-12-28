#!/bin/bash
# r62fix identity census: BASE (origin/main 6a337a2e9 export) vs TIP, 4 levels, and the deny.
S=/var/tmp/pcrec-claude/scratch/r62fix
W=/Users/claude/pcrec/worktrees/r62fix
export TMPDIR=$S/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude
B=$S/base2/build/pcrec; T=$W/build/pcrec
LM=$W/docs/dev/lanes/loopmend_evidence
CC_=$W/docs/dev/lanes/r62build_evidence/corpus_census.py
for lv in default x86-64-v3 x86-64 armv8-a; do
  X=""; [ "$lv" = default ] || X="-fmemfn-simd=$lv"
  echo "== census $lv"; nice -n 19 timeout 5400 python3 -I "$CC_" "$W" "$LM" "$B" "$T" 6 "$S/census/census2_$lv.tsv" $X
  echo "== deny $lv"; nice -n 19 timeout 5400 python3 -I "$S/census/deny_census.py" "$W" "$B" "$T" "$S/census/deny2_$lv.tsv" $X
done
echo "== ALL DONE"
