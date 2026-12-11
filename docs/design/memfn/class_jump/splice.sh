#!/bin/bash
# splice.sh RDIR -- arm 4's timed arms from classscan's own spliced B arms (classscan/render.sh's
# RDIR): b4/b4b/b4f/b4h2/b4h4_CELL.c from b_CELL.c, the same with a `t` suffix from bt_CELL.c (h, w: the
# 256-byte membership table), changing ONLY the include (cj.h over classscan.h) and the
# called version. DIRECTIONAL evidence (class_jump.md §8).
set -eu
R=$1; D=$(cd "$(dirname "$0")" && pwd); cp "$D/cj.h" "$D/cj_comp.h" "$R/"
for f in "$R"/b_*.c "$R"/bt_*.c; do
  base=$(basename "$f" .c); pre=${base%%_*}; cell=${base#*_}
  suf=""; [ "$pre" = bt ] && suf=t
  for v in 4 4b 4f; do
    out="$R/b${v}${suf}_$cell.c"
    sed -e 's/#include "classscan.h"/#include "cj.h"/' -e "s/scan_position = cs_B(subject/scan_position = cs_B$v(subject/" "$f" > "$out"
    grep -q "cs_B$v(subject" "$out" || { echo "splice.sh: no swap in $out"; exit 2; }
  done
  for h in 2 4 8 22; do   # cs_B4h at CJ_HEAD 2, 4, 8 and 22 (R-5's derived cut-over, class_jump.md §2.5): b4hH (b4hHt over bt_)
    out="$R/b4h${h}${suf}_$cell.c"
    sed -e "s/#include \"classscan.h\"/#define CJ_HEAD $h\\n#include \"cj.h\"/" -e "s/scan_position = cs_B(subject/scan_position = cs_B4h(subject/" "$f" > "$out"
    grep -q "cs_B4h(subject" "$out" && grep -q "define CJ_HEAD $h" "$out" || { echo "splice.sh: no swap in $out"; exit 2; }
  done
  for h in 0 2 4; do for v in a b c av cv; do   # R-6's compositions (cj_comp.h cs_C4a/b/c; rev 2: head 2 and the F-v rows av/cv, [r216 F6/F10]): c4VhH (c4VhHt over bt_)
    out="$R/c4${v}h${h}${suf}_$cell.c"
    sed -e "s/#include \"classscan.h\"/#define CJ_HEAD $h\\n#include \"cj.h\"/" -e "s/scan_position = cs_B(subject/scan_position = cs_C4$v(subject/" "$f" > "$out"
    grep -q "cs_C4$v(subject" "$out" && grep -q "define CJ_HEAD $h" "$out" || { echo "splice.sh: no swap in $out"; exit 2; }
  done; done
done
echo "splice.sh: $(ls "$R"/b4*_*.c "$R"/c4*_*.c | wc -l) arm-4 files"
