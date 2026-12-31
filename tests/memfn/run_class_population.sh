#!/usr/bin/env bash
# tests/memfn/run_class_population.sh -- the kit's deny rows (`pcrec --list-axes`,
# its `memfn` section = memfn/src/options.def) must equal the keys of
# tests/axes/memfn_arm.py's MEMFN_CLASS, in `make test` (`make test-memfn-rows`).
# Seconds, no corpus compile. Before this the same comparison ran only in the opt-in
# axes tier, so R-62's `byte-table` row went red in 17 cloud axes shards (r62axfix).
# Then the D252 check (below). Prints `checks passed:` / `checks failed:`; rc 1 on a failure.
set -u
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
if [ ! -x "$PCREC" ]; then
    echo "FAIL: $PCREC is absent: run make first"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
. "$ROOT_DIR/tests/lib/timeout_bin.sh"   # [K37] every compiler call bounded
. "$ROOT_DIR/scripts/tmpdir.sh"          # TMPDIR -> the pcrec temp root even when not run under make (K287's class)
# Then THE D252 CHECK (R-67 U1, walk_loop.md rev 2 §10a; S5999's net): no kit
# table, option, probe or environment read names a compiler, emitted compiler
# conditions stand only in their listed form writers, sizes read the whole
# text; its four in-script controls red. ONE summed trailer for both (mech's
# mfclass arm takes the first `checks failed:` line).
W="$(mktemp -d "${TMPDIR:-/var/tmp}/classpop.XXXXXX")" || exit 1
rc=0
"$TIMEOUT_BIN" 300 python3 -I "$ROOT_DIR/tests/axes/memfn_arm.py" --pcrec "$PCREC" --root "$ROOT_DIR" --population-only \
    > "$W/pop.log" 2>&1 || rc=1
"$TIMEOUT_BIN" 300 python3 -I "$ROOT_DIR/tests/memfn/compiler_agnostic_check.py" --root "$ROOT_DIR" --pcrec "$PCREC" \
    > "$W/d252.log" 2>&1 || rc=1
P=0; F=0
for f in pop d252; do
    sed -E "s/^checks (passed|failed):/$f checks \1:/" "$W/$f.log"
    p="$(grep -m1 '^checks passed:' "$W/$f.log" | grep -oE '[0-9]+')"
    q="$(grep -m1 '^checks failed:' "$W/$f.log" | grep -oE '[0-9]+')"
    if [ -z "$p" ] || [ -z "$q" ]; then echo "FAIL: [classpop-trailer] $f wrote no trailer"; q=1; p=0; rc=1; fi
    P=$((P + p)); F=$((F + q))
done
if [ "$rc" -ne 0 ] && [ "$F" -eq 0 ]; then echo "FAIL: [classpop-trailer] a checker exited non-zero after a clean trailer"; F=1; fi
echo "checks passed: $P"
echo "checks failed: $F"
[ "$F" -eq 0 ] || rc=1
exit $rc
