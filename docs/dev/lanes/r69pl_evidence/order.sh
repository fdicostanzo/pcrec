#!/usr/bin/env bash
# r69pl order.sh OUT: gcc-16 -O2 -S (arm64, DIRECTIONAL: the function ORDER is gcc's middle end, not the target's) of every
# O and N text in r69why_evidence/c (R-67's texts) and r69zwhy_evidence/c (R-69/R-69z rows), plus N with the hint removed
# (-D'__builtin_expect(a,b)=(a)'): the first three functions gcc writes. mkso's pad reaches only what comes before the
# first unskipped .p2align 6 (x86 gcc 15.2's tight-loop alignment), so the order decides whether the walk moves.
set -u; L=$(cd "$(dirname "$0")/.." && pwd); OUT=$1; mkdir -p "$OUT"
for E in r69why_evidence r69zwhy_evidence; do for c in "$L/$E"/c/O/*.c; do i=$(basename "$c" .c)
  for v in O N Nnoexp; do a=${v%noexp}; x=(); [ "$v" = Nnoexp ] && x=('-D__builtin_expect(a,b)=(a)')
    gcc-16 -O2 -w -fPIC -S "${x[@]}" -I "$L/$E/c/$a" -o "$OUT/$i.$v.s" "$L/$E/c/$a/$i.c"
    printf '%s\t%s\t%s\t%s\n' "$E" "$i" "$v" "$(grep -E '^_rx_[_a-z]+:' "$OUT/$i.$v.s" | head -3 | tr -d '_:' | tr '\n' ' ')"
  done; done; done
