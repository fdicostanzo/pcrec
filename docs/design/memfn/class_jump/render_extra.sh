#!/bin/bash
# render_extra.sh TREE RDIR -- class_jump.md rev 2's extra K cells d128 and d256 ([r216 F8]: a K cell between 64 and
# 1000 for the composition question) and h64 ([r216 F7]: a dense-class cell past K 40, where §2.5's regime split lies), rendered exactly as classscan/render.sh renders its cells (the same three pcrec
# calls, then classscan/splice.py and this directory's splice.py), into the same RDIR. classscan/render.sh is reused
# unchanged for its own cells; this script only adds rows its cell list does not carry. Run splice.sh after it.
# DIRECTIONAL evidence; never built or run by make.
set -eu
TREE=$1; OUT=$2; D=$(cd "$(dirname "$0")" && pwd); C=$D/../classscan; P=$TREE/build/pcrec; mkdir -p "$OUT"
cp "$C/classscan.h" "$OUT/"
while read -r cell K cls pat; do
  "$P" -p rx -o "$OUT/dflt_$cell.c" --pattern "$pat"
  "$P" -p rx --window-search-width=4095 --memfn=no-window-skip -o "$OUT/a_$cell.c" --pattern "$pat"
  "$P" -p rx --window-search-width=4095 -o "$OUT/hors_$cell.c" --pattern "$pat"
  python3 -I "$C/splice.py" "$OUT" "$cell" "$K" "$cls"
  python3 -I "$D/splice.py" "$OUT" "$cell" "$K" "$cls"
done <<'CELLS'
d128 128 d \d{128}
d256 256 d \d{256}
h64 64 h [0-9a-f]{64}
CELLS
