#!/usr/bin/env bash
# tests/vm/run_subject_ceiling.sh -- [K236] `rx_info.subject_ceiling` is a
# promise (docs/spec/match_api.md §6, field 11): on a subject no longer than a
# stamp over 1 the default arrays are enough. ceiling_check.py draws patterns
# from a fixed seed, compiles them at a small capacity and runs every length up
# to the stamp, on texts chosen to spend the most; any PCREC_ERR_FRAMES there is
# a failure, and so is an answer that differs from libpcre2's. Without libpcre2
# the give-ups are still checked.
#
# Env: PCREC, CC, PROCS; CEIL_N, CEIL_SEED, CEIL_PAST, CEIL_OUT (ceiling_check.py).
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
if "$TIMEOUT_BIN" 1200 python3 -I "$ROOT_DIR/tests/vm/ceiling_check.py" "$PCREC" "$ROOT_DIR/tests/vm/ceiling_driver.c" "$TMPDIR"; then
    echo "PASS: [K236] no artifact gives up at or below its stamped subject ceiling"
    echo "checks passed: 1"; echo "checks failed: 0"
else
    echo "FAIL: [K236] the subject ceiling check (above)" >&2
    echo "checks passed: 0"; echo "checks failed: 1"
    exit 1
fi
