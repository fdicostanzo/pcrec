#!/bin/bash
# time.sh RDIR TAG ROUND [premise|grid] -- one timing batch (NON-BINDING; classscan.md §Timings).
# Prints `uptime` before and after; every line: ROUND TAG CELL ARM <csdrv output>.
# Run only under the Mac suite lock (worktrees/.mac-suite.lock, owner classscan).
R=$1; TAG=$2; RND=$3; WHAT=${4:-grid}; C=$(cd "$(dirname "$0")" && pwd); O=$R/$TAG
uptime
if [ "$WHAT" = premise ]; then
  # neon_v §13 item 9's own driver and arms, as it ran them
  FL="-O2 -march=armv8-a"
  for a in nv_on nv_neon2; do gcc-16 $FL -o "$O/drv_$a" "$C/../neon_v/drv.c" "$O/$a.o"; done
  for m in rand eng dlog nmi_short; do for a in nv_on nv_neon2; do
    echo "$RND drv.c d32 $a $("$O/drv_$a" $m)"; done; done
  for m in rand eng dlog nmi_short; do for a in nv_on a_d32 nv_neon2 ref_d32; do
    echo "$RND csdrv d32 ${a%_d32} $("$O/t_$a" $m d 32)"; done; done
  uptime; exit 0
fi
while read -r cell cls K; do
  arms="dflt a b0t b c c2 ref"
  case $cell in h32|w40) arms="dflt a hors b0t b bt c ct c2 ref";; d32) arms="dflt a b0t b c c2 ref nv_neon2";; esac
  modes="rand eng dlog hitdense nearmiss"; [ $cell = d32 ] && modes="$modes nmi_short"
  for m in $modes; do for a in $arms; do
    t=$O/t_${a}_$cell; [ $a = nv_neon2 ] && t=$O/t_nv_neon2
    echo "$RND $TAG $cell $a $(timeout 300 "$t" $m $cls $K)"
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
