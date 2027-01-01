#!/usr/bin/env bash
# tests/vm/run_subject_ceiling.sh -- [K236] `rx_info.subject_ceiling` is a
# promise (docs/spec/match_api.md §6, field 11): on a subject no longer than a
# stamp over 1 the default arrays are enough. ceiling_check.py draws patterns
# from a fixed seed, compiles them at a small capacity and runs every length up
# to the stamp, on texts chosen to spend the most; any PCREC_ERR_FRAMES there is
# a failure, and so is an answer that differs from libpcre2's. Without libpcre2
# the give-ups are still checked.
#
# [K276] The default capacity itself is the second half: need_check.py counts the
# deepest use of both stacks against `<P>_RESUME_FRAMES`/`<P>_TRAIL_FRAMES`.
#
# Env: PCREC, CC, PROCS; CEIL_N, CEIL_SEED, CEIL_PAST, CEIL_OUT (ceiling_check.py);
# NEED_N, NEED_SEED, NEED_OUT, NEED_ONLY (need_check.py).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
. "$ROOT_DIR/tests/lib/procs_default.sh"
export CC TIMEOUT_BIN PROCS="${PROCS:-$PROCS_DEFAULT}"
if [ "$PCRE2_AVAILABLE" = "1" ]; then
    export CEIL_CFLAGS="$PCRE2_CFLAGS" CEIL_LIBS="$PCRE2_LIBS"
else
    echo "SKIP: no libpcre2-8: answers are not compared, give-ups are"
fi
pass=0 fail=0
# [K292] four times the slowest measurement (763 s under ubsan on a 4-core
# cloud runner; 31 s on the dev box): a limit that fires says TIMEOUT, never a
# verdict. tests/ci/cloud_kinds.tsv's step limits stay above twice this.
LIMIT=3600
"$TIMEOUT_BIN" "$LIMIT" python3 -I "$ROOT_DIR/tests/vm/ceiling_check.py" "$PCREC" "$ROOT_DIR/tests/vm/ceiling_driver.c" "$TMPDIR"
rc=$?
if [ "$rc" -eq 0 ]; then
    echo "PASS: [K236] no artifact gives up at or below its stamped subject ceiling"
    pass=$((pass + 1))
elif [ "$rc" -eq 124 ]; then
    echo "FAIL: [K236] TIMEOUT after $LIMIT s (not a verdict on the code)" >&2
    fail=$((fail + 1))
else
    echo "FAIL: [K236] the subject ceiling check (above)" >&2
    fail=$((fail + 1))
fi
"$TIMEOUT_BIN" "$LIMIT" python3 -I "$ROOT_DIR/tests/vm/need_check.py" "$PCREC" "$ROOT_DIR/tests/vm/need_driver.c" "$TMPDIR"
rc=$?
if [ "$rc" -eq 0 ]; then
    echo "PASS: [K276] no artifact pushes more than its stamped capacities"
    pass=$((pass + 1))
elif [ "$rc" -eq 124 ]; then
    echo "FAIL: [K276] TIMEOUT after $LIMIT s (not a verdict on the code)" >&2
    fail=$((fail + 1))
else
    echo "FAIL: [K276] a stamped capacity is below what the program pushes (above)" >&2
    fail=$((fail + 1))
fi
echo "checks passed: $pass"; echo "checks failed: $fail"
[ "$fail" -eq 0 ]
