#!/bin/bash
# render.sh TREE OUT -- render every grid cell's artifacts with TREE/build/pcrec and splice
# the versions in (NON-BINDING study; docs/design/memfn/classscan.md §Versions).
#   dflt_CELL.c  today, default flags (whatever form pcrec picks)
#   a_CELL.c     the COVER site's byte skip + verify (A): --window-search-width=4095 lets the
#                cover take K > 32 (C15 width-limit); --memfn=no-window-skip denies D-hors
#   hors_CELL.c  the cover site at width 4095 with D-hors allowed (B0 where it fires)
#   b0t/b/c/c2/ref_CELL.c  splice.py
#   nv_neon2.c   neon_v's REFERENCE arm at \d{32} (neon_v/splice.py over dig_neon.c)
set -eu
TREE=$1; OUT=$2; C=$(cd "$(dirname "$0")" && pwd); P=$TREE/build/pcrec; mkdir -p "$OUT"
cp "$C/classscan.h" "$OUT/"
while read -r cell K cls pat; do
  "$P" -p rx -o "$OUT/dflt_$cell.c" --pattern "$pat"
  "$P" -p rx --window-search-width=4095 --memfn=no-window-skip -o "$OUT/a_$cell.c" --pattern "$pat"
  "$P" -p rx --window-search-width=4095 -o "$OUT/hors_$cell.c" --pattern "$pat"
  python3 -I "$C/splice.py" "$OUT" "$cell" "$K" "$cls"
  printf '%s dflt=%s a=%s hors_fires=%s\n' "$cell" \
    "$(grep -o '#define RX_DFA_SCAN "[a-z]*"' "$OUT/dflt_$cell.c" | cut -d'"' -f2)" \
    "$(grep -o '#define RX_DFA_SCAN "[a-z]*"' "$OUT/a_$cell.c" | cut -d'"' -f2)" \
    "$(grep -c 'rx_mf1_sh\[rx_mf1_b\]' "$OUT/hors_$cell.c" || true)"
done <<'CELLS'
d16 16 d \d{16}
d20 20 d \d{20}
d32 32 d \d{32}
d64 64 d \d{64}
d1000 1000 d \d{1000}
h32 32 h [0-9a-f]{32}
w40 40 w \w{40}
CELLS
E=$C/../neon_v
cp "$E/dig_neon.c" "$E/dig_on.h" "$OUT/"; python3 -I "$E/splice.py" "$OUT" >/dev/null
cp "$OUT/dig_neon2.c" "$OUT/nv_neon2.c"; cp "$E/dig_on.c" "$OUT/nv_on.c"
