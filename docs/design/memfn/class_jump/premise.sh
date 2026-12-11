#!/bin/bash
# premise.sh SCRATCH -- class_jump.md rev 2's PREMISE re-run (lane classjump2): r216 SOUND's own splice harness
# (r216_sound/bj.py + drv.c, kept AS THE CRITIC WROTE THEM) over rev 1's text, on W's real artifact, at r216's two hole
# sites and its control. Expected (r216 V1): h1 and h2 MISMATCH under every spelling, the control 0. Output in
# premise_run.txt. Directional evidence; never built or run by make.
H=$(cd "$(dirname "$0")" && pwd); P=${CJ_PCREC:-$H/../../../../build/pcrec}; S=${1:?scratch dir}; mkdir -p "$S"
run() { # pat whi tag
  "$P" -p ro -o $S/$3_ro.c --pattern "$1" && "$P" -p rj -o $S/$3_rj.c --pattern "$1" || return
  echo "$1: $(grep -o '[A-Z]*_DFA_SCAN "[a-z]*"' $S/$3_ro.c | head -1)"
  for sp in loop front rev; do
    python3 -I $H/r216_sound/bj.py $S/$3_rj.c $S/$3_s_$sp.c rj 0 $2 $2 $sp >/dev/null &&
    ${CJ_CC:-gcc-16} -O1 -I$S -o $S/$3_t_$sp $H/r216_sound/drv.c $S/$3_ro.c $S/$3_s_$sp.c &&
    echo "  $sp: $($S/$3_t_$sp 0123456789abcdefZ 20000 80 | tail -1)"
  done
}
run '[0-9a-f]{8}[\s\S][0-9a-f]{7}' 15 h1
run '[0-9a-f]{12}(?s:.)[0-9a-f]{12}' 24 h2
run '[0-9a-f]{16}' 15 c0
