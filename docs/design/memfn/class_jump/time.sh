#!/bin/bash
# time.sh RDIR TAG ROUND [pass] -- one timing batch of the arms this note adds beside classscan's
# (DIRECTIONAL, Mac; class_jump.md §8). Run ONLY under the Mac suite lock (owner classjump).
# Prints `uptime` before and after; every line: ROUND TAG CELL ARM <classscan/csdrv.c output>.
# `pass`: the pass-dominated regimes exactk and solid, by cjdrv.c's binaries (t2_ARM, build.sh).
# `unroll`: B's unrolled-chain variants (splice.py: bf, bu) and arm 4's scalar head (b4h2, b4h4)
#   beside A, DFLT, B0, B, B4 in every regime of cjdrv.c (t2_ARM); an arm with no binary is skipped.
R=$1; TAG=$2; RND=$3; WHAT=${4:-grid}; O=$R/$TAG
uptime
while read -r cell cls K; do
  arms="dflt a b0t b b4 b4b b4f c2"
  case $cell in h32|w40) arms="dflt a hors b0t b bt b4 b4t b4b b4bt b4f b4ft c2";; esac
  modes="rand eng dlog hitdense nearmiss"; [ $cell = d32 ] && modes="$modes nmi_short"; t=t
  [ "$WHAT" = pass ] && { modes="exactk solid"; t=t2; }
  if [ "$WHAT" = unroll ]; then
    modes="rand eng dlog hitdense nearmiss exactk solid"; t=t2
    arms="a dflt b0t b bf bu b4 b4h2 b4h4"
    case $cell in h32|w40) arms="a dflt b0t b bt bf bft bu but b4 b4t b4h2 b4h2t b4h4 b4h4t";; esac
  fi
  for m in $modes; do for a in $arms; do
    [ -x "$O/${t}_${a}_$cell" ] || continue
    echo "$RND $TAG $cell $a $(timeout 300 "$O/${t}_${a}_$cell" $m $cls $K)"
  done; done
done <<'CELLS'
d32 d 32
d16 d 16
d20 d 20
d64 d 64
d1000 d 1000
h32 h 32
w40 w 40
CELLS
uptime
