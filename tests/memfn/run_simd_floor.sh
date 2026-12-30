#!/usr/bin/env bash
# tests/memfn/run_simd_floor.sh -- C18, the floor rule's four legs and the
# guard lint, plus C9-x86 ([MEMFN] R4e' batch 1, request R-13;
# docs/design/memfn/integration.md §R4.9.8): `make test-memfn-simdfloor`.
# Builds the levels dumper (tests/memfn/simd_levels.c, linked against
# build/libpcrec.a) and runs simd_floor_check.py over the whole corpus and
# the named batch-1 witnesses (its docstring says what each leg checks
# against), then the walk macro's wrap shape check (wrap_shape_check.py,
# R-64 U2). Mech arm `simdfloor` (S716-S730).
#
# Usage: bash tests/memfn/run_simd_floor.sh [TREE] [--every N]
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TREE="$SCRIPT_DIR/../.."
EVERY=1
while [ $# -gt 0 ]; do
    case "$1" in
        --every) EVERY="$2"; shift 2 ;;
        *) TREE="$1"; shift ;;
    esac
done
TREE="$(cd "$TREE" && pwd)"
. "$TREE/tests/lib/timeout_bin.sh"
PCREC="${PCREC:-$TREE/build/pcrec}"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/simdfloor.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
if ! "$TIMEOUT_BIN" 120 "${CC:-gcc}" -O2 -I "$TREE/memfn/include" -o "$WORK/simd_levels" \
        "$TREE/tests/memfn/simd_levels.c" "$TREE/build/libpcrec.a" 2> "$WORK/cc.log"; then
    echo "FAIL: [simd-floor-build] the levels dumper did not build"; cat "$WORK/cc.log"
    echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
# R-47 U4: the vector span's pin cells read the k source (block_span.md §10.1): the
# finder row from a TRACED build (the kit swapped for its -DMF_TRACE copy), k from
# the harness build's head-0 lever compile
if ! "$TIMEOUT_BIN" 600 make -s -C "$TREE" build/libpcrec_mftrace.a > "$WORK/mftrace.log" 2>&1 \
   || ! "$TIMEOUT_BIN" 300 "${CC:-gcc}" -O1 -I "$TREE/lib" -I "$TREE/src" -DPCREC_HARNESS \
        -o "$WORK/pcrec-trace" "$TREE/cli/main.c" "$TREE/build/libpcrec_mftrace.a" 2>> "$WORK/mftrace.log"; then
    echo "FAIL: [span-pins-build] the traced compiler did not build"; cat "$WORK/mftrace.log"
    echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
# Two checkers, ONE trailer: each one's own "checks passed/failed" lines are
# renamed in the log and summed below, so a reader taking the first trailer
# (mech's simdfloor arm, `grep -m1 '^checks failed:'`) scores both.
TMPDIR="$WORK" "$TIMEOUT_BIN" 2400 python3 "$TREE/tests/memfn/simd_floor_check.py" --pcrec "$PCREC" \
    --levels "$WORK/simd_levels" \
    --harness "${PCREC_HARNESS:-$(dirname "${PCREC:-$TREE/build/pcrec}")/pcrec-harness}" --trace "$WORK/pcrec-trace" --every "$EVERY" --jobs "${SIMD_FLOOR_JOBS:-4}" \
    > "$WORK/c18.log" 2>&1
rc=$?
# R-64 U2 (walk_vector.md §6): the wrap identity check's same-binary arm at
# make tier, beside C18: the walk macro's default-vs-deny diff in its
# declared shape over the corpus and its witnesses at every target row
TMPDIR="$WORK" "$TIMEOUT_BIN" 1800 python3 "$TREE/tests/memfn/wrap_shape_check.py" --pcrec "$PCREC" \
    --root "$TREE" --every "$EVERY" --jobs "${SIMD_FLOOR_JOBS:-4}" > "$WORK/wrap.log" 2>&1 || rc=1
# R-67 U1 (walk_loop.md §9): the loop macro's default-vs-deny diff in its
# declared shape (the gcc arm's literal, the band and bit-test clauses), the
# same arm over the same corpus and its own witnesses
TMPDIR="$WORK" "$TIMEOUT_BIN" 1800 python3 "$TREE/tests/memfn/wrap_shape_check.py" --pcrec "$PCREC" \
    --root "$TREE" --form walk-loop --every "$EVERY" --jobs "${SIMD_FLOOR_JOBS:-4}" > "$WORK/wrapl.log" 2>&1 || rc=1
# R-68 unit (a) (hop_limits.md rev 3 section 2.6 and 2.8): the hop's shortest window,
# the same arm: the default declines every k = 2 hop to the row below D-hors,
# the deny restores it, k >= 3 keeps the hop (its witnesses and nulls)
TMPDIR="$WORK" "$TIMEOUT_BIN" 1800 python3 "$TREE/tests/memfn/wrap_shape_check.py" --pcrec "$PCREC" \
    --root "$TREE" --form skip-floor --every "$EVERY" --jobs "${SIMD_FLOOR_JOBS:-4}" > "$WORK/wraps.log" 2>&1 || rc=1
P=0; F=0
for f in c18 wrap wrapl wraps; do
    sed -E "s/^checks (passed|failed):/$f checks \1:/" "$WORK/$f.log"
    p="$(grep -m1 '^checks passed:' "$WORK/$f.log" | grep -oE '[0-9]+')"
    q="$(grep -m1 '^checks failed:' "$WORK/$f.log" | grep -oE '[0-9]+')"
    if [ -z "$p" ] || [ -z "$q" ]; then echo "FAIL: [simd-floor-trailer] $f wrote no trailer"; q=1; p=0; rc=1; fi
    P=$((P + p)); F=$((F + q))
done
# a checker that exits non-zero after a clean trailer (killed by its timeout
# after printing, a later crash) still reds the summed trailer (r411 CHECKERS-5)
if [ "$rc" -ne 0 ] && [ "$F" -eq 0 ]; then
    echo "FAIL: [simd-floor-trailer] a checker exited non-zero after a clean trailer"; F=1
fi
echo "checks passed: $P"
echo "checks failed: $F"
[ "$F" -eq 0 ] || rc=1
exit $rc
