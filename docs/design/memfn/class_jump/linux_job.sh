#!/usr/bin/env bash
# 300-classjump-dirtime: R-52 class_jump.md §4.2 step L0, the LINUX-FIRST DIRECTIONAL reading (Zen 4, gcc, pinned CPU)
# of today's cover (A), DFLT, D-hors (B0), B and its spellings (BT, BF, BFT, BU, BUT) and arm 4 at AVX2 (B4, B4T, and
# heads 2, 4, 22: B4H2, B4H4, B4H22 with T forms; §2.5's constants c_s, c_b, F re-derive from B and B4), R-6's three
# compositions 4a/4b/4c at heads 0 and 4 (C4AH0 .. C4CH4T, cj_comp.h), and R-8's table-vs-range cell at \\d, [0-9a-f], \\w
# (every `t` arm beside its range arm: scalar B, BF, BU and arm 4; bt_d* from splice.py), every regime of cjdrv.c, two rounds. A STUDY job (no kit form exists): it moves nothing and gates nothing; it
# is the D144 add. 1 reading the Mac numbers of class_jump.md §8 stand in for. Written by lane classjump, 2026-12-10.
# REV 2 (lane classjump2, 2026-12-11; review r216 F6/F7/F8/F27-F31): the arms of time.sh's `rev2` batch (arm 4 against
# J-front in ONE batch; heads 2, 4; F-lane and F-v; an A/A duplicate `bfaa`) over cells d32 d64 d128 d256 d1000 h32
# w40 (render_extra.sh adds d128/d256); AVX2 flags ONLY on the b4*/c4* arms (F31); count.c / cjcount.c run HERE on the
# box's libc (F30); every arm in a manifest (time.sh prints MISSING / FAILED and exits 1, F28); decide.py reads the two
# rounds and the counts by its stated rules and exits 1 on an incomplete manifest (F27).
#
# The boxqueue contract (docs/dev/lanes/RUNS.md "Queue template"): --dry-run / --ready / the work.
#   TREE  a checkout of the rev-2 commit on the box (default below; origin's ref is lane/memfn-classjump, local name
#         lane/classjump2), built (`make -j16`) by this job if build/pcrec is absent. CLASSJUMP_REV (when set) is the
#         commit the job must be running: the job REFUSES (`DONE rc=1`) if `git -C TREE rev-parse HEAD` does not start with it.
# Output (all under $S): out/lin_{1,2}.txt, out/linph_{1,2}.txt (time.sh rev2 / poshead lines), out/count_lin.txt,
# out/cjcount_lin.txt, out/decide_lin.txt (its head records the tree's HEAD and build/pcrec's sha256), out/poshead_lin.txt,
# artcheck_lin.txt, cases.bin. Every exit path ends with `classjump-dirtime: DONE rc=N` (rc=0 only when every step passed).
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
EST=5400 CAP=9000   # rev 2: 7 cells x 30 arms x 7 regimes x 2 rounds (Mac: about 20 min a round) + R-11 poshead 5 cells x 9 arms (Mac: 2 min a round)
case "${1:-}" in
    --dry-run)
        for f in "$D/cj.h" "$D/cj_avx2.h" "$D/cj_comp.h" "$D/splice.py" "$D/splice.sh" "$D/render_extra.sh" "$D/cjdrv.c" \
                 "$D/time.sh" "$D/decide.py" "$D/count.c" "$D/cjcount.c" "$C/render.sh" \
                 "$C/classscan.h" "$C/oracle_gen.py" "$C/artcheck.c" "$TREE/tests/lib/timeout_bin.sh"; do
            [ -f "$f" ] || { echo "classjump-dirtime: missing $f" >&2; exit 1; }
        done
        [ "$REH" = 1 ] || command -v taskset >/dev/null || { echo "classjump-dirtime: no taskset" >&2; exit 1; }
        echo "would run in $TREE: make -j16 (if unbuilt); classscan/render.sh; splice (classscan, splice.py, splice.sh, x86 tables);"
        echo "  build \$CC (gcc) -O2 (+ -mavx2 -mbmi -mbmi2 on b4*/c4* only); count.c/cjcount.c on this libc; artcheck every"
        echo "  timed arm against oracle_gen.py's cases; two rounds of time.sh rev2 (taskset -c $CPU_PIN) over 8 cells x 7 regimes, and of time.sh poshead (R-11: 5 cells);"
        echo "  decide.py --w 32, poshead.py"
        echo "boxqueue: cap $CAP"; echo "boxqueue: patience none"; echo "boxqueue: est $EST"; echo "boxqueue: idle-ok"
        echo 'boxqueue: expect done=1 lines=^classjump-dirtime: DONE rc=0$'
        exit 0 ;;
    --ready)      # a timing job: the box must be otherwise idle (the queue orders it); no other gate
        exit 0 ;;
esac
mkdir -p "$S/tmp" "$S/out"; export TMPDIR=$S/tmp
R=$S/r; O=$R/x86; rm -rf "$R"; mkdir -p "$O"
fail() { echo "classjump-dirtime: $*"; echo "classjump-dirtime: DONE rc=1"; exit 1; }
# [L0JOB-3] GNU timeout (the Linux dev box's bare `timeout` is uutils: ~105 ms a call, an unpinned polling timer)
. "$TREE/tests/lib/timeout_bin.sh" || fail "tests/lib/timeout_bin.sh missing in $TREE"
# [L0JOB-7] provenance: the tree's commit, refused when it is not the commit the owner queued
HEAD_SHA=$(git -C "$TREE" rev-parse HEAD 2>/dev/null) || fail "$TREE is not a git checkout"
if [ -n "${CLASSJUMP_REV:-}" ]; then
    case $HEAD_SHA in "$CLASSJUMP_REV"*) ;; *) fail "REFUSED: $TREE HEAD $HEAD_SHA != CLASSJUMP_REV $CLASSJUMP_REV";; esac
fi
[ -x "$TREE/build/pcrec" ] || (cd "$TREE" && make -j16 >"$S/make.log" 2>&1) || fail "make failed ($S/make.log)"
PATH=$TREE/build:$PATH bash "$C/render.sh" "$TREE" "$R" >"$S/render.log" 2>&1 || fail "render failed ($S/render.log)"
for c in "d16 16 d" "d20 20 d" "d32 32 d" "d64 64 d" "d1000 1000 d" "h32 32 h" "w40 40 w"; do   # d16, d20: R-11's POS-HEAD cells
    set -- $c
    python3 -I "$D/splice.py" "$R" $c >>"$S/render.log" || fail "splice.py $1"
done
bash "$D/render_extra.sh" "$TREE" "$R" >>"$S/render.log" 2>&1 || fail "render_extra.sh"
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
for f in glob.glob(os.path.join(R, 'b4*_*.c')) + glob.glob(os.path.join(R, 'c4*_*.c')):   # rev 2: b4b* too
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
# the rev2 batch's arms (time.sh), plus hors/b0t for D-hors's own reading; a missing source is a MISSING line at time.sh
ARMS="a dflt hors b0t b bf bu bt bft but b4 b4t b4b b4bt b4h2 b4h2t b4h4 b4h4t c4ah2 c4ah2t c4ah4 c4ah4t c4ch2 c4ch2t c4ch4 c4ch4t c4avh4 c4avh4t c4cvh4 c4cvh4t bp bpt"   # bp, bpt: R-11's POS-HEAD (splice.py)
for cell in d16 d20 d32 d64 d128 d256 d1000 h32 h64 w40; do for a in $ARMS; do
    f=$R/${a}_$cell.c; [ -f "$f" ] || continue
    case $a.$cell in b0t.d256|b0t.d1000) continue;; esac   # classscan's B0 transplant: its uint8 shift table wraps at K >= 256 (K 256 hangs); not a rev2 arm
    case $a in b4*|c4*) XF="-mavx2 -mbmi -mbmi2";; *) XF="";; esac   # r216 F31: the SIMD-off arms compile as the scalar layer
    $CC -O2 $XF -w -Dmain=genmain -I"$R" -c -o "$O/${a}_$cell.o" "$f" || fail "compile $a $cell"
    $CC -O2 -o "$O/t2_${a}_$cell" "$D/cjdrv.c" "$O/${a}_$cell.o" && $CC -O2 -o "$O/k_${a}_$cell" "$C/artcheck.c" "$O/${a}_$cell.o" || fail "link $a $cell"
done; done
# r216 F30: the per-probe counts on THIS box's libc rand() (decide.py reads hits and the walk histogram from them)
$CC -O2 -o "$O/count" "$D/count.c" || fail "count.c"
$CC -O2 -mavx2 -mbmi -mbmi2 -DCJ_HEAD=4 -I"$R" -o "$O/cjcount" "$D/cjcount.c" || fail "cjcount.c"   # -I$R: cs_scalar.h
# [L0JOB-1] a SUBSHELL: `exit` in a { } group ends the job itself, before `fail` can print the DONE line
( for c in "d 32" "d 64" "d 1000" "h 32" "w 40"; do for m in $MODES; do "$O/count" $m $c || exit 1; done; done ) \
    >"$S/out/count_lin.txt" 2>&1 || fail "count ($S/out/count_lin.txt)"
( for c in "d 32" "d 64" "d 1000" "w 40" "w 1000"; do for m in $MODES; do "$O/cjcount" $m $c || exit 1; done; done ) \
    >"$S/out/cjcount_lin.txt" 2>&1 || fail "cjcount ($S/out/cjcount_lin.txt)"
python3 -I "$C/oracle_gen.py" "$S/cases.bin" 1 >"$S/oracle_gen.log" || fail "oracle_gen"   # KS includes 128 [L0JOB-2]
bad=0; : >"$S/artcheck_lin.txt"
for k in "$O"/k_*; do a=$(basename "$k"); cell=${a##*_}
    case $cell in d*) id=0; K=${cell#d};; h*) id=1; K=${cell#h};; w40) id=2; K=40;; esac
    out=$("$TIMEOUT_BIN" 300 "$k" "$S/cases.bin" $id $K) || bad=$((bad + 1)); echo "$a $out" >>"$S/artcheck_lin.txt"
    case $out in *": cases 0 x"*) bad=$((bad + 1)); echo "$a VACUOUS: cases 0" >>"$S/artcheck_lin.txt";; esac   # [L0JOB-2] no vacuous pass
done
[ "$bad" = 0 ] || fail "$bad timed arms disagree with the oracle or ran 0 cases ($S/artcheck_lin.txt)"
for rnd in $ROUNDS; do
    CJ_PIN="$PIN" CJ_MODES="$MODES" bash "$D/time.sh" "$R" x86 "$rnd" rev2 >"$S/out/lin_$rnd.txt" 2>&1 \
        || fail "time.sh round $rnd: missing or failed arms ($S/out/lin_$rnd.txt)"
    CJ_PIN="$PIN" CJ_MODES="$MODES" bash "$D/time.sh" "$R" x86 "$rnd" poshead >"$S/out/linph_$rnd.txt" 2>&1 \
        || fail "time.sh poshead round $rnd: missing or failed arms ($S/out/linph_$rnd.txt)"   # R-11
done
TF=(); for rnd in $ROUNDS; do TF+=("$S/out/lin_$rnd.txt"); done
if [ "$REH" = 1 ]; then DX=(--regimes "$(echo $MODES | tr ' ' ,)" --min-rounds 1); else DX=(); fi
{ echo "# provenance: tree $HEAD_SHA (CLASSJUMP_REV ${CLASSJUMP_REV:-unset}); build/pcrec sha256 $( (sha256sum "$TREE/build/pcrec" || shasum -a 256 "$TREE/build/pcrec") 2>/dev/null | cut -d' ' -f1); cc $CC; timeout $TIMEOUT_BIN"
  echo "# provenance: pcrec $("$TREE/build/pcrec" --version 2>&1 | head -1)"; } >"$S/out/decide_lin.txt"
head -2 "$S/out/decide_lin.txt"
python3 -I "$D/decide.py" --counts "$S/out/count_lin.txt" --w 32 "${DX[@]}" "${TF[@]}" >>"$S/out/decide_lin.txt"; rc=$?
tail -3 "$S/out/decide_lin.txt"
PF=(); for rnd in $ROUNDS; do PF+=("$S/out/linph_$rnd.txt"); done
python3 -I "$D/poshead.py" "${DX[@]}" "${PF[@]}" >"$S/out/poshead_lin.txt"; prc=$?   # R-11's reading
tail -1 "$S/out/poshead_lin.txt"; [ $prc = 0 ] || rc=1
echo "classjump-dirtime: DONE rc=$rc"
exit $rc
