#!/bin/bash
# r70 unrotate: run pcrec, then write every rotated walk line `if (C) do X++; while (C);` back as the plain
# `while (C) X++;` in its output (the -o file, or stdout for `-o -`/no -o). Used as emit_sweep's --ref-bin
# against the real pcrec with --memfn=no-walk-rotated: 0 movers proves the default differs from the deny
# in that one line and in nothing else (the movers of the raw arm are then exactly the rotated lines).
#   UNROT_PCREC=build/pcrec unrotate.sh ARGS...
P=${UNROT_PCREC:?UNROT_PCREC}
PL='s/^( *)if \((.*)\) do ([A-Za-z_]\w*)\+\+; while \(\2\);$/$1while ($2) $3++;/'   # perl: BSD sed -E has no back-reference in a pattern
out=-; prev=
for a in "$@"; do [ "$prev" = -o ] && out=$a; prev=$a; done
case "$out" in
  -) "$P" "$@" | perl -pe "$PL"; exit "${PIPESTATUS[0]}" ;;
  *) "$P" "$@"; rc=$?
     if [ $rc -eq 0 ] && [ -f "$out" ]; then
       perl -pe "$PL" "$out" > "$out.unrot" && mv "$out.unrot" "$out"
     fi
     exit $rc ;;
esac
