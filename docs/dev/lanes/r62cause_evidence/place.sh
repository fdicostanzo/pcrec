#!/usr/bin/env bash
# r62cause: K, K2 (K's file again), R, RC, RT of one program over 12 code placements (0..11 x 16 bytes of padding in front of
# the program's code), LAUNCHES processes each (each a fresh load address), interleaved. One line a launch, bundle driver's fields.
#   bash place.sh PROGRAM.c CC DRV_WITH_LM_PERF OUTDIR RESULT.tsv TEXT..      ARMS="K R" LAUNCHES=20 CPU=6 PADS="0 16 .."
set -u
C="$1" CC="$2" D="$3" O="$4" RES="$5"; shift 5
A="${ARMS:-K K2 R RC RT}" L="${LAUNCHES:-20}" P="${PADS:-0 16 32 48 64 80 96 112 128 144 160 176}"
mkdir -p "$O"; : > "$RES"
for p in $P; do printf '__asm__(".text\\n.fill %d,1,0x90\\n");\n#include "%s"\n' "$p" "$C" > "$O/pad$p.c"
  for a in $A; do [ "$a" = K2 ] && continue; f="-DLM_$a"; [ "$a" = R ] && f="-DLM_ROW"; [ "$a" = K ] && f=""
    "$CC" -O2 -w -shared -fPIC $f -o "$O/p$p.$a.so" "$O/pad$p.c" || exit 1; done; done
i=0; n=$(set -- $A; echo $#)
while [ $i -lt "$L" ]; do for p in $P; do
    set -- "$@"; r=$(( (i + p / 16) % n )); order=$(echo $A $A | cut -d' ' -f$((r + 1))-$((r + n)))
    for a in $order; do taskset -c "${CPU:-6}" "$D" "$O/p$p.${a%2}.so" 5 1000000 "$@" | while IFS= read -r l; do printf '%s\t%s\t%s\t%s\n' "$p" "$i" "$a" "$l"; done >> "$RES"; done
  done; i=$((i + 1)); done
echo "place.sh COMPLETE lines $(wc -l < "$RES") $(uptime | sed 's/.*load/load/')"
