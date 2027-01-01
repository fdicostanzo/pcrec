#!/usr/bin/env bash
# pieces_proof.sh REPO LIST PO PN OUT: main's R-12 R2 proof as R-13 rules it, BEFORE the rule of R-69's second population is frozen
# (lane r69zero). NOT a timing: it keeps BRANCH MISSES a call (the perf counter) and nothing else; the driver's cycle, instruction,
# taken-branch and ns fields are DROPPED before anything is written or printed (R-13's disclosure: the proof must drop them).
# Question: how many pieces does the `short` text need so the processor cannot learn it? Texts: `texts69z.py --pieces K` at
# K = 4096, 8192, 16384, 32768, 65536 (each cut and shuffled by the same generator; the same file for every arm).
# Rows: THREE of LIST, picked by rule: the first c1 row (file order), the first c4 row, the first c2 row whose wt is `test` (else the
# first c3 one); arms O and N (their texts built by PO and PN, gcc -O2 -shared, the rule's flags).
# THE NUMBER (R-13): the smallest K of 4096, 8192, 16384, 32768 such that, on every (row, arm), misses a call at K are within 5 % of
# those at 2K, or both are under the floor 0.01 (such a row passes by the floor, not by a ratio). None: `R69Z PIECES NONE` (the rise
# has not stopped by 65536; a finding to main). The short file's size at K is printed beside it (the 1 MB L2 question, R-13).
# Runs on the Linux box (counters: the driver r69z_drv.c built -DLM_PERF, as the timing builds it), one core (taskset -c 6), the
# driver's 9 repetitions (median). Writes only under OUT. Last line: `R69Z PIECES K=<K> bytes <size> (<under|over> 1 MB)` or
# `R69Z PIECES NONE ...` or `R69Z PIECES VOID why`. Wall: a minute or two.
set -u -o pipefail
[ $# = 5 ] || { echo "usage: pieces_proof.sh REPO LIST PO PN OUT" >&2; exit 2; }
R=$1 LIST=$2 PO=$3 PN=$4 OUT=$5 H=$(cd "$(dirname "$0")" && pwd)
KS="4096 8192 16384 32768 65536"
export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR" || exit 1
CC=${CC:-gcc} TS=; command -v taskset >/dev/null 2>&1 && TS="taskset -c 6"
[ "$(uname -s)" = Linux ] || { echo "R69Z PIECES VOID not the Linux box (no counters)"; exit 1; }
$CC -O2 -w -DLM_PERF -o "$OUT/drv" "$H/r69z_drv.c" -ldl || { echo "R69Z PIECES VOID the driver did not build"; exit 1; }
for K in $KS; do python3 -I -B "$H/texts69z.py" --check --pieces $K "$R" "$OUT/t$K" > "$OUT/t$K.check" || { tail -3 "$OUT/t$K.check"; echo "R69Z PIECES VOID texts $K"; exit 1; }; done
ids=$(awk -F'\t' '$6=="c1" && !a++ {print $1} ' "$LIST"; awk -F'\t' '$6=="c4" && !a++ {print $1}' "$LIST"
      awk -F'\t' '$6=="c2" && $12=="test" && !a++ {print $1}' "$LIST" | grep . || awk -F'\t' '$6=="c3" && $12=="test" && !a++ {print $1}' "$LIST")
[ "$(echo $ids | wc -w | tr -d " ")" = 3 ] || { echo "R69Z PIECES VOID the three rows are not all in the list: $ids"; exit 1; }
echo "rows: $ids"
printf 'id\tarm\tK\tcalls\tmatches\thash\tflags\tmisses_a_call\n' > "$OUT/misses.tsv"
for i in $ids; do
  IFS=$'\t' read -r _ _ _ pe args _ < <(awk -F'\t' -v i="$i" '$1==i' "$LIST")
  pat=$(python3 -I -c 'import sys; sys.stdout.buffer.write(sys.argv[1].encode("latin-1").decode("unicode_escape").encode("latin-1"))' "$pe")
  for a in O N; do
    pc=$PO; [ $a = N ] && pc=$PN
    "$pc" -p rx --features all $( [ "$args" = - ] || echo "$args") -o "$OUT/$i.$a.c" --pattern "$pat" || { echo "R69Z PIECES VOID pcrec $i $a"; exit 1; }
    $CC -O2 -w -shared -fPIC -I "$OUT" -o "$OUT/$i.$a.so" "$OUT/$i.$a.c" || { echo "R69Z PIECES VOID cc $i $a"; exit 1; }
    for K in $KS; do
      # the driver's line: text units matches hash repeats flags cy ins jumps misses ns; ONLY units matches hash flags misses are kept
      $TS "$OUT/drv" "$OUT/$i.$a.so" 9 300000 "$OUT/t$K/short" | awk -F'\t' -v i="$i" -v a="$a" -v K="$K" 'BEGIN { OFS = "\t" } { print i, a, K, $2, $3, $4, $6, $10 }' >> "$OUT/misses.tsv" ||
        { echo "R69Z PIECES VOID drv $i $a $K"; exit 1; }
    done
  done
done
sz() { wc -c < "$OUT/t$1/short" | tr -d ' '; }
awk -F'\t' -v s4096="$(sz 4096)" -v s8192="$(sz 8192)" -v s16384="$(sz 16384)" -v s32768="$(sz 32768)" -v s65536="$(sz 65536)" '
  NR == 1 { next }
  { m[$1 FS $2 FS $3] = $8; p[$1 FS $2] = 1; if ($7 != 0) sh = 1; if ($8 == "") z = 1 }
  END {
    if (sh) { print "R69Z PIECES VOID a counter was shared"; exit }
    if (z) { print "R69Z PIECES VOID a misses figure is missing"; exit }
    size[4096] = s4096; size[8192] = s8192; size[16384] = s16384; size[32768] = s32768; size[65536] = s65536
    best = 0
    for (K = 4096; K <= 32768; K *= 2) { ok = 1
      for (x in p) { a = m[x FS K] + 0; b = m[x FS (2 * K)] + 0
        if (a < 0.01 && b < 0.01) { how = "floor"; r = 0 } else { r = (b > 0) ? a / b : 9; how = (r >= 0.95 && r <= 1.05) ? "within 5 %" : "NOT within 5 %" }
        printf "%s K %d vs %d: misses a call %.4f vs %.4f, ratio %s, %s\n", x, K, 2 * K, a, b, (how == "floor") ? "-" : sprintf("%.3f", r), how
        if (how == "NOT within 5 %") ok = 0 }
      if (ok && !best) best = K }
    if (best) printf "R69Z PIECES K=%d bytes %d (%s 1 MB)\n", best, size[best], (size[best] < 1048576) ? "under" : "over"
    else print "R69Z PIECES NONE (no K up to 32768 is within 5 % of 2K on every row and arm: the rise has not stopped by 65536; a finding to main)" }' "$OUT/misses.tsv" | tee "$OUT/proof.txt"
tail -1 "$OUT/proof.txt" | grep -q '^R69Z PIECES K='
