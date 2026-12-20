#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (lane lc0fix, review r255
#   F4, 2026-12-19).
#
# memfn/tests/check_run_comment_order.sh -- THE NECESSARY-RUN COMMENT PRECEDES
# ITS FUNCTION (R-55 unit LC-0; landctx_design.md "THE FUNC DEFINE'S TWO
# HALVES", [r253 PFX-1] shape (i)). precheck_define runs the FUNC's decide
# half, then run_comment, then the render half, so in the `-fcomments`
# artifact the `THE NECESSARY-RUN SEARCH` comment sits ABOVE
# `static inline size_t rx_reqrun__body(`. The rejected shape (ii) (render
# before the comment) moves no answer and no default-tier byte, so no other
# net reads it: this is the standing detector of mech row S4651.
#
# Run by `make test-memfn-reach` (after tests/memfn/run_handoff_reach.sh,
# which calls it) and so by mech arm memfnreach. It is NOT in G2's presence
# family: that family drives the kit through its own generator, never through
# pcrec's -fcomments artifact, which is where the order is observable.
#
# THE INDEPENDENT CONTROL: ORDER_FLOOR is THIS literal, the K35 floor on the
# witnesses that carry both the comment and the body (a pattern that lost its
# comment or its function would otherwise pass vacuously); it shares no
# source with the witness list.
#
# Usage: bash memfn/tests/check_run_comment_order.sh [ROOT]
#   PCREC defaults to ROOT/build/pcrec; TMPDIR is the scratch.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"
ORDER_FLOOR=3

here="$(cd "$(dirname "$0")" && pwd)"
root="${1:-$(cd "$here/../.." && pwd)}"
pcrec="${PCREC:-$root/build/pcrec}"
work="$(mktemp -d "${TMPDIR:-/tmp}/runcmtorder.XXXXXX")" || exit 2
trap 'rm -rf "$work"' EXIT

passed=0
failed=0
ok()  { passed=$((passed + 1)); echo "PASS: $*"; }
bad() { failed=$((failed + 1)); echo "FAIL: $*"; }

echo "== necessary-run comment precedes rx_reqrun__body (-fcomments) =="
if [ ! -x "$pcrec" ]; then
    bad "no compiler at $pcrec (run make first)"
fi

reached=0
# patterns with a necessary run (a function part); the first two carry a
# set/offset run, `(?<=item )done` is the review's named witness
while IFS= read -r pat; do
    [ -z "$pat" ] && continue
    out="$work/w.c"
    rm -f "$out"
    if ! "$pcrec" --features all -fcomments -p rx -o "$out" --pattern "$pat" 2>"$work/err"; then
        bad "$pat: compile failed: $(head -c 200 "$work/err")"
        continue
    fi
    cl="$(grep -n 'THE NECESSARY-RUN SEARCH' "$out" | head -1 | cut -d: -f1)"
    bl="$(grep -n '^static inline size_t rx_reqrun__body(' "$out" | head -1 | cut -d: -f1)"
    if [ -z "$cl" ] || [ -z "$bl" ]; then
        bad "$pat: the artifact lacks the comment (line '${cl:-none}') or the body (line '${bl:-none}')"
    elif [ "$cl" -lt "$bl" ]; then
        ok "$pat: comment (line $cl) precedes rx_reqrun__body (line $bl)"
        reached=$((reached + 1))
    else
        bad "$pat: the necessary-run comment (line $cl) FOLLOWS rx_reqrun__body (line $bl)"
    fi
done <<'WITNESSES'
(?<=item )done
[a-c]z.{0,3}done
z\w*done
WITNESSES

echo "order witnesses reached: $reached (floor $ORDER_FLOOR)"
if [ "$reached" -lt "$ORDER_FLOOR" ]; then
    bad "only $reached order witnesses reached, below the floor of $ORDER_FLOOR"
else
    ok "order floor: $reached >= $ORDER_FLOOR"
fi

echo "checks passed: $passed"
echo "checks failed: $failed"
[ "$failed" -eq 0 ]
