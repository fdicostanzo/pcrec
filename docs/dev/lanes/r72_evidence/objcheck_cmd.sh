#!/usr/bin/env bash
# r72 objcheck_cmd.sh: COMPILE ONLY (no timing, no clock read). R-72's CHECK FIRST (r72_rulings.md R-0): gcc's object
# code for the 684 timed rows of R-71 (r71_evidence/time/pop.tsv) under the NEW default must equal R-71's forced arm, and
# clang's must equal today's (main b7e963b89's default). objcheck72.py (beside this file) is the reader; its docstring
# says what is compared.
#
# ONE command on main's Linux box, from THIS lane's checkout (lane/memfn-r72), at its pushed tip:
#   bash docs/dev/lanes/r72_evidence/objcheck_cmd.sh
#   -> $PCREC_TMPDIR/scratch/r72/objcheck/r72_objcheck.tar.xz (objcheck.tsv, texts.tsv, legs.txt, run.log; last line:
#      its size and sha256). The verdict is run.log's `objcheck: COMPLETE ... differ K text-fail T` line: 0 and 0 = PASS.
# Builds: this checkout (`make -j16`, the NEW binary), and by scripts/borrowtree (D230) main b7e963b89 (BASE) and R-71's
# tip 59d2b693a (R71), each copied to OUT/bin. Writes ONLY under $PCREC_TMPDIR/scratch/r72/ and this checkout's build/.
# Heavy (684 rows x 5 texts + 3 compiles x 2 legs, ~4,000 cc calls): the census runs under scripts/boxlock
# (label r72-objcheck), 8 jobs (J). Bounded by timeout 2400.
#
# The Mac direction run (the same script; no x86 gcc there: gcc-16 arm64, clang arm64 and clang x86 Mach-O):
#   OBJ_LEGS='gcc16=gcc-16 clangarm=clang clangx86=clang:-target:x86_64-apple-macos' OBJ_MAKE='make CC=gcc-16 -j8' \
#   OBJ_BIN_BASE=PATH OBJ_BIN_R71=PATH PCREC_BOXLOCK=0 bash docs/dev/lanes/r72_evidence/objcheck_cmd.sh
# (borrowtree refuses on the Mac, /var being a link: r71fix_report.md. OBJ_BIN_BASE / OBJ_BIN_R71 name prebuilt binaries
# instead, e.g. emit_sweep --keep's src_ref/build/pcrec; where none is given for R71 on the Mac, say what stood in.)
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); ROOT=$(cd "$H/../../../.." && pwd)
. "$ROOT/scripts/tmpdir.sh"
OUT=${OBJ_OUT:-$PCREC_TMPDIR/scratch/r72/objcheck}
LEGS=${OBJ_LEGS:-gcc=gcc clang=clang}
export OBJ_IDS=${OBJ_IDS:-}
BASE=${OBJ_BASE:-b7e963b89} R71=${OBJ_R71:-59d2b693a}
TO=$(command -v gnutimeout || command -v timeout)
if [ "${R72OBJ_INNER:-}" != 1 ]; then R72OBJ_INNER=1 exec "$TO" 2400 bash "${BASH_SOURCE[0]}"; fi
[ -e "$OUT" ] && { echo "objcheck: $OUT exists; move it away or set OBJ_OUT" >&2; exit 1; }
mkdir -p "$OUT/bin" "$OUT/tmp" || exit 1
export TMPDIR=$OUT/tmp
exec > >(tee "$OUT/run.log") 2>&1
echo "objcheck: $(date) tree $(git -C "$ROOT" rev-parse --short HEAD) base $BASE r71 $R71 legs $LEGS"
(cd "$ROOT" && ${OBJ_MAKE:-make -j16} >/dev/null) || { echo "objcheck: make failed" >&2; exit 1; }
cp "$ROOT/build/pcrec" "$OUT/bin/pcrec.new" || exit 1
[ -n "${OBJ_BIN_BASE:-}" ] && { cp "$OBJ_BIN_BASE" "$OUT/bin/pcrec.base" || exit 1; echo "objcheck: base = $OBJ_BIN_BASE (given)"; }
[ -n "${OBJ_BIN_R71:-}" ] && { cp "$OBJ_BIN_R71" "$OUT/bin/pcrec.r71" || exit 1; echo "objcheck: r71 = $OBJ_BIN_R71 (given)"; }
for r in "base:$BASE" "r71:$R71"; do
  [ -x "$OUT/bin/pcrec.${r%%:*}" ] && continue
  "$ROOT/scripts/borrowtree" -C "$ROOT" --lane r72 --ref "${r#*:}" --paths ':!docs/dev' --paths ':!studies' --build \
    -- cp build/pcrec "$OUT/bin/pcrec.${r%%:*}" 2>&1 | tail -1
  [ -x "$OUT/bin/pcrec.${r%%:*}" ] || { echo "objcheck: no ${r%%:*} binary (borrowtree)" >&2; exit 1; }
done
# shellcheck disable=SC2086
"$ROOT/scripts/boxlock" run --label r72-objcheck -- python3 -I "$H/objcheck72.py" "$OUT" \
  "$OUT/bin/pcrec.new" "$OUT/bin/pcrec.base" "$OUT/bin/pcrec.r71" $LEGS
rc=$?
tar -C "$OUT" -cJf "$OUT/r72_objcheck.tar.xz" objcheck.tsv texts.tsv legs.txt run.log &&
  { ls -la "$OUT/r72_objcheck.tar.xz"; (sha256sum "$OUT/r72_objcheck.tar.xz" 2>/dev/null || shasum -a 256 "$OUT/r72_objcheck.tar.xz"); }
echo "objcheck: rc=$rc"
exit $rc
