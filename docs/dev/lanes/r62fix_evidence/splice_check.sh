#!/bin/bash
# r62fix: the traced window pass kept, base and tip; count lines where an MFTRACE record does not start the line.
S=/var/tmp/pcrec-claude/scratch/r62fix
W=/Users/claude/pcrec/worktrees/r62fix
export PCREC_TMPDIR=/var/tmp/pcrec-claude CC=gcc-16
for side in base tip; do
  d=$S/base; [ $side = tip ] && d=$W
  wk=$S/splice_$side; mkdir -p $wk
  (cd "$d" && TMPDIR=$wk LIB="$d/build/libpcrec_mftrace.a" G2W_TRACE=1 G2W_NOASAN=1 timeout 3000 bash memfn/tests/run_g2_win_keep.sh > $S/splice_$side.log 2>&1; echo "rc=$?" >> $S/splice_$side.log)
  for f in $(find $wk -name '*.gen.log'); do
    echo "$side $f mid-line MFTRACE: $(grep -c '.MFTRACE ' "$f") lines: $(wc -l < "$f") loops-line: $(grep -c '^g2_win_gen: loops' "$f")"
  done
done
echo "== SPLICE DONE"
