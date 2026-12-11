#!/usr/bin/env bash
# 300-classjump-dirtime: R-52 class_jump.md §4.2 step L0, the LINUX-FIRST DIRECTIONAL reading (Zen 4, gcc, pinned CPU)
# of today's cover (A), DFLT, D-hors (B0), B and its spellings (BT, BF, BFT, BU, BUT) and arm 4 at AVX2 (B4, B4T, and
# heads 2, 4, 22: B4H2, B4H4, B4H22 with T forms; §2.5's constants c_s, c_b, F re-derive from B and B4), R-6's three
# compositions 4a/4b/4c at heads 0 and 4 (C4AH0 .. C4CH4T, cj_comp.h), and R-8's table-vs-range cell at \\d, [0-9a-f], \\w
# (every `t` arm beside its range arm: scalar B, BF, BU and arm 4; bt_d* from splice.py), every regime of cjdrv.c, two rounds. A STUDY job (no kit form exists): it moves nothing and gates nothing; it
# is the D144 add. 1 reading the Mac numbers of class_jump.md §8 stand in for. Written by lane classjump, 2026-12-10.
#
# The boxqueue contract (docs/dev/lanes/RUNS.md "Queue template"): --dry-run / --ready / the work.
#   TREE  a checkout of lane/classjump on the box (default below), built (`make -j16`) by this job if build/pcrec is absent.
# Output: $S/out/lin_{1,2}.txt (time.sh lines), $S/out/tables_lin.txt, $S/artcheck_lin.txt; the last line of the work
# is `classjump-dirtime: DONE rc=0` (or rc=N).
set -u
export LC_ALL=C
TREE=${CLASSJUMP_TREE:-/home/pcrec/projects/pcrec/worktrees/classjump}
P=${PCREC_TMPDIR:-/var/tmp/pcrec-$(id -un)}
S=$P/scratch/classjump/lin
D=$TREE/docs/design/memfn/class_jump
C=$TREE/docs/design/memfn/classscan
CPU_PIN=${CLASSJUMP_CPU:-15}
# REHEARSAL on a box without the target (the Mac: CLASSJUMP_REHEARSE=1 CLASSJUMP_CC="clang -arch x86_64"): the whole
# pipeline with no pin, ONE round of ONE regime (rand), the binaries run under emulation: plumbing only, NO timing.
CC=${CLASSJUMP_CC:-gcc}; REH=${CLASSJUMP_REHEARSE:-0}
PIN="taskset -c $CPU_PIN"; MODES="rand eng dlog hitdense nearmiss exactk solid"; ROUNDS="1 2"
[ "$REH" = 1 ] && { PIN=""; MODES=rand; ROUNDS=1; S=$P/scratch/classjump/rehearse; }
EST=3700 CAP=7200
case "${1:-}" in
    --dry-run)
        for f in "$D/cj.h" "$D/cj_avx2.h" "$D/splice.py" "$D/splice.sh" "$D/cjdrv.c" "$D/tables.py" "$C/render.sh" \
                 "$C/classscan.h" "$C/oracle_gen.py" "$C/artcheck.c"; do
            [ -f "$f" ] || { echo "classjump-dirtime: missing $f" >&2; exit 1; }
        done
        [ "$REH" = 1 ] || command -v taskset >/dev/null || { echo "classjump-dirtime: no taskset" >&2; exit 1; }
        echo "would run in $TREE: make -j16 (if unbuilt); classscan/render.sh; splice (classscan, splice.py, splice.sh, x86 tables);"
        echo "  build \$CC (gcc) -O2 -mavx2 -mbmi -mbmi2; artcheck every timed arm against oracle_gen.py's cases; two rounds of"
        echo "  taskset -c $CPU_PIN cjdrv over 5 cells x 7 regimes; tables.py"
        echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"; echo "boxqueue: idle-ok"
        echo 'boxqueue: expect done=1 lines=^classjump-dirtime: DONE rc=0$'
        exit 0 ;;
    --ready)      # a timing job: the box must be otherwise idle (the queue orders it); no other gate
        exit 0 ;;
esac
mkdir -p "$S/tmp" "$S/out"; export TMPDIR=$S/tmp
R=$S/r; O=$R/x86; rm -rf "$R"; mkdir -p "$O"
fail() { echo "classjump-dirtime: $*"; echo "classjump-dirtime: DONE rc=1"; exit 1; }
[ -x "$TREE/build/pcrec" ] || (cd "$TREE" && make -j16 >"$S/make.log" 2>&1) || fail "make failed ($S/make.log)"
PATH=$TREE/build:$PATH bash "$C/render.sh" "$TREE" "$R" >"$S/render.log" 2>&1 || fail "render failed ($S/render.log)"
for c in "d32 32 d" "d64 64 d" "d1000 1000 d" "h32 32 h" "w40 40 w"; do
    set -- $c; [ "$1" = d1000 ] && continue
    python3 -I "$D/splice.py" "$R" $c >>"$S/render.log" || fail "splice.py $1"
done
bash "$D/splice.sh" "$R" >>"$S/render.log" || fail "splice.sh"
# x86: classscan.h (NEON) is replaced by its scalar half (cs_A, cs_B cut verbatim) for every arm that includes it
{ echo '#include <stddef.h>'; echo '#include <stdint.h>'
  echo '#define CS_INL static inline __attribute__((always_inline, unused))'
  sed -n '/^CS_INL size_t cs_A(/,/^}/p' "$C/classscan.h"; sed -n '/^CS_INL size_t cs_B(/,/^}/p' "$C/classscan.h"; } > "$R/cs_scalar.h"
cp "$R/cs_scalar.h" "$R/classscan.h"; cp "$D/cj_avx2.h" "$D/cj_comp.h" "$R/"
# arm 4's nibble tables as constants (as the kit emits them, window_vform.c), per class
python3 -I - "$R" <<'PY' || fail "x86 tables"
import glob, os, re, sys
R = sys.argv[1]
M = {'d': lambda b: 48 <= b <= 57, 'h': lambda b: 48 <= b <= 57 or 97 <= b <= 102,
     'w': lambda b: 48 <= b <= 57 or 65 <= b <= 90 or 97 <= b <= 122 or b == 95}
for f in glob.glob(os.path.join(R, 'b4h*_*.c')) + glob.glob(os.path.join(R, 'b4_*.c')) + glob.glob(os.path.join(R, 'b4t_*.c')) + glob.glob(os.path.join(R, 'c4*_*.c')):
    cell = os.path.basename(f)[:-2].split('_', 1)[1]
    inm = M[cell[0]]
    lo, hi = [0] * 16, [0] * 16
    for x in range(256):
        if inm(x):
            if x < 128: lo[x & 15] |= 1 << (x >> 4)
            else: hi[x & 15] |= 1 << ((x >> 4) - 8)
    t = lambda v: ', '.join(str(z) for z in v + v)
    s = open(f).read()
    assert '#include "cj.h"' in s
    s = s.replace('#include "cj.h"', 'static const unsigned char cjx_lo[32] = { %s };\nstatic const unsigned char cjx_hi[32] = { %s };\n'
                  '#define CJX_LO cjx_lo\n#define CJX_HI cjx_hi\n#include "cj.h"' % (t(lo), t(hi)), 1)
    open(f, 'w').write(s)
PY
ARMS="dflt a hors b0t b bt bf bft bu but b4 b4t b4h2 b4h2t b4h4 b4h4t b4h22 b4h22t c4ah0 c4ah0t c4bh0 c4bh0t c4ch0 c4ch0t c4ah4 c4ah4t c4bh4 c4bh4t c4ch4 c4ch4t"
for cell in d32 d64 d1000 h32 w40; do for a in $ARMS; do
    f=$R/${a}_$cell.c; [ -f "$f" ] || continue
    $CC -O2 -mavx2 -mbmi -mbmi2 -w -Dmain=genmain -I"$R" -c -o "$O/${a}_$cell.o" "$f" || fail "compile $a $cell"
    $CC -O2 -o "$O/t2_${a}_$cell" "$D/cjdrv.c" "$O/${a}_$cell.o" && $CC -O2 -o "$O/k_${a}_$cell" "$C/artcheck.c" "$O/${a}_$cell.o" || fail "link $a $cell"
done; done
python3 -I "$C/oracle_gen.py" "$S/cases.bin" 1 >"$S/oracle_gen.log" || fail "oracle_gen"
bad=0; : >"$S/artcheck_lin.txt"
for k in "$O"/k_*; do a=$(basename "$k"); cell=${a##*_}
    case $cell in d*) id=0; K=${cell#d};; h32) id=1; K=32;; w40) id=2; K=40;; esac
    out=$(timeout 300 "$k" "$S/cases.bin" $id $K) || bad=$((bad + 1)); echo "$a $out" >>"$S/artcheck_lin.txt"
done
[ "$bad" = 0 ] || fail "$bad timed arms disagree with the oracle ($S/artcheck_lin.txt)"
for rnd in $ROUNDS; do
    { uptime
      while read -r cell cls K; do for m in $MODES; do for a in $ARMS; do
          t=$O/t2_${a}_$cell; [ -x "$t" ] || continue
          echo "$rnd lin $cell $a $(timeout 300 $PIN "$t" $m $cls $K)"
      done; done; done <<'CELLS'
d32 d 32
d64 d 64
d1000 d 1000
h32 h 32
w40 w 40
CELLS
      uptime; } >"$S/out/lin_$rnd.txt" 2>&1
done
TF=(); for rnd in $ROUNDS; do cp "$S/out/lin_$rnd.txt" "$S/out/lin_unroll_$rnd.txt"; TF+=("$S/out/lin_unroll_$rnd.txt"); done
python3 -I "$D/tables.py" "${TF[@]}" >"$S/out/tables_lin.txt"; rc=$?
tail -2 "$S/out/tables_lin.txt"
echo "classjump-dirtime: DONE rc=$rc"
exit $rc
