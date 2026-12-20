#!/bin/sh
# r252 F1 premise test (lane landctx3, 2026-12-19). Run from a pcrec checkout at
# 6c2473822 with build/pcrec built (make CC=gcc-16) and a trace build in $SC/trb
# (make -s -j10 CC=gcc-16 BUILD_DIR=$SC/trb CFLAGS="-O2 -g -DPCREC_CAND_TRACE -DMF_TRACE" all).
# Part 1: what today's pres_layout_check takes as HEAD (FD slot=PRES links,
#   vVpPmMoO = verify, proof, members, order) and the handoff (CANDTRACE).
# Part 2: PLANT rev1sub: a scratch copy (git archive) whose pres_layout_check
#   computes `head` by rev 1's kit_pres_landmark rule; every witness but the
#   byte landmark fails mf_define. The plant is f1_rev1sub.py.
set -u
SC=${SC:?}; TREE=${TREE:-.}
for P in 'a.*z' '[a-c]z.{0,3}done' 'z\w*done' '(?<=item )done' '(?<=abc)z'; do
  echo "=== $P"
  PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1 timeout 60 "$SC/trb/pcrec" --features all -p rx \
    -o "$SC/w.c" --pattern "$P" 2>"$SC/w.trace" >/dev/null
  grep -E 'END table=arms .*phase=define|FD .*slot=PRES.*phase=define' "$SC/w.trace" |
    grep -oE 'site=[0-9]+|pred=[0-9]+|chosen=[a-z_]+|link=[a-z0-9]+' | paste -sd' ' -
  grep -E 'CANDTRACE.(FIRST|PRESENCE).*req-(handoff|site|gate)' "$SC/w.trace" | sort -u | tr '\t' ' '
  for B in T:"$TREE/build/pcrec" rev1sub:"$SC/rev1sub/build/pcrec"; do
    if out=$(timeout 60 "${B#*:}" --features all -p rx -o "$SC/o.c" --pattern "$P" 2>&1); then
      echo "${B%%:*}: compiles (rc 0)"; else echo "${B%%:*}: FAILS rc $? -- $(echo "$out" | head -1 | cut -c1-200)"; fi
  done
done
