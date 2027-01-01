#!/usr/bin/env bash
# pieces_proof.sh REPO LIST PO PN OUT: main's R-12 R2 proof, BEFORE the rule of R-69's second population is frozen (lane r69zero).
# NOT a timing: it reads BRANCH MISSES a call (the perf counter), never a time, on the `short` text of texts69z.py at three piece
# counts, K = 4096 (the proposed number), 8192 and 16384, each cut and shuffled by the same generator (`texts69z.py --pieces K`).
# Question: is 4,096 pieces enough that the processor cannot learn the short cell? Pass: on each of THREE patterns of the list,
#   one compare  = the first c1 row of LIST (file order),
#   four compares = the first c4 row,
#   a `test` row = the first c2 row whose wt is `test` (else the first c3 one),
# and in BOTH arms O and N (their texts built by PO and PN, gcc -O2 -shared, the rule's flags; the same short file for every arm),
# misses a call at 4096 are within 5 % of those at 16384. If not, the smallest K of (8192, 16384) within 5 % of 16384's on every
# (pattern, arm) is the number (16384 itself when 8192 fails: then the rise may not have stopped, a finding to main).
# Runs on the Linux box (counters: the driver r69z_drv.c built -DLM_PERF, as the timing builds it), one core (taskset -c 6), the
# driver's 3 programs x 9 repetitions (median). Writes only under OUT. Last line: `R69Z PIECES PASS K=4096` or
# `R69Z PIECES MOVE K=8192|16384 ...` or `R69Z PIECES VOID why`. Wall: well under a minute.
set -u
[ $# = 5 ] || { echo "usage: pieces_proof.sh REPO LIST PO PN OUT" >&2; exit 2; }
R=$1 LIST=$2 PO=$3 PN=$4 OUT=$5 H=$(cd "$(dirname "$0")" && pwd)
export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR" || exit 1
CC=${CC:-gcc} TS=; command -v taskset >/dev/null 2>&1 && TS="taskset -c 6"
[ "$(uname -s)" = Linux ] || { echo "R69Z PIECES VOID not the Linux box (no counters)"; exit 1; }
$CC -O2 -w -DLM_PERF -o "$OUT/drv" "$H/r69z_drv.c" -ldl || { echo "R69Z PIECES VOID the driver did not build"; exit 1; }
for K in 4096 8192 16384; do python3 -I -B "$H/texts69z.py" --check --pieces $K "$R" "$OUT/t$K" > "$OUT/t$K.check" || { tail -3 "$OUT/t$K.check"; echo "R69Z PIECES VOID texts $K"; exit 1; }; done
ids=$(awk -F'\t' '$6=="c1" && !a++ {print $1} ' "$LIST"; awk -F'\t' '$6=="c4" && !a++ {print $1}' "$LIST"
      awk -F'\t' '$6=="c2" && $12=="test" && !a++ {print $1}' "$LIST" | grep . || awk -F'\t' '$6=="c3" && $12=="test" && !a++ {print $1}' "$LIST")
[ "$(echo $ids | wc -w | tr -d " ")" = 3 ] || { echo "R69Z PIECES VOID the three rows are not all in the list: $ids"; exit 1; }
echo "rows: $ids"
: > "$OUT/misses.tsv"
for i in $ids; do
  IFS=$'\t' read -r _ _ _ pe args _ < <(awk -F'\t' -v i="$i" '$1==i' "$LIST")
  pat=$(python3 -I -c 'import sys; sys.stdout.buffer.write(sys.argv[1].encode("latin-1").decode("unicode_escape").encode("latin-1"))' "$pe")
  for a in O N; do
    pc=$PO; [ $a = N ] && pc=$PN
    "$pc" -p rx --features all $( [ "$args" = - ] || echo "$args") -o "$OUT/$i.$a.c" --pattern "$pat" || { echo "R69Z PIECES VOID pcrec $i $a"; exit 1; }
    $CC -O2 -w -shared -fPIC -I "$OUT" -o "$OUT/$i.$a.so" "$OUT/$i.$a.c" || { echo "R69Z PIECES VOID cc $i $a"; exit 1; }
    for K in 4096 8192 16384; do
      l=$($TS "$OUT/drv" "$OUT/$i.$a.so" 9 300000 "$OUT/t$K/short") || { echo "R69Z PIECES VOID drv $i $a $K"; exit 1; }
      printf '%s\t%s\t%s\t%s\n' "$i" "$a" "$K" "$l" >> "$OUT/misses.tsv"
    done
  done
done
# fields after id arm K: text units matches hash repeats flags cy ins jumps misses ns (a call); misses = the 13th
awk -F'\t' '{ m[$1 FS $2 FS $3] = $13; if ($9 != 0) sh = 1; if ($13 + 0 <= 0) z = 1; p[$1 FS $2] = 1 }
  END {
    if (sh) { print "R69Z PIECES VOID a counter was shared"; exit }
    if (z) { print "R69Z PIECES VOID a misses figure is 0 (no counters?)"; exit }
    for (K = 4096; K <= 8192; K *= 2) { ok[K] = 1
      for (x in p) { r = m[x FS K] / m[x FS 16384]; printf "%s K %d misses a call %.4f, at 16384 %.4f, ratio %.3f\n", x, K, m[x FS K], m[x FS 16384], r
                     if (r < 0.95 || r > 1.05) ok[K] = 0 } }
    if (ok[4096]) print "R69Z PIECES PASS K=4096"
    else if (ok[8192]) print "R69Z PIECES MOVE K=8192 (4096 is not within 5 % of 16384 on every row and arm)"
    else print "R69Z PIECES MOVE K=16384 (8192 is not within 5 % either: the rise may not have stopped; a finding to main)" }' "$OUT/misses.tsv" | tee "$OUT/proof.txt"
tail -1 "$OUT/proof.txt" | grep -q '^R69Z PIECES \(PASS\|MOVE\)'
