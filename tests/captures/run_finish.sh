#!/usr/bin/env bash
# tests/captures/run_finish.sh -- [ENG-TDFA] the finish of a pattern's moving groups (src/opt/mark_finish.c, mark_regs.c,
# src/gen/emit_finish.c), read twice against libpcre2, every group of every match and of every retry after an empty match:
# its listing is walked (finish_check.py), and the artifact that holds it is compiled and asked (moving_check.py). What is
# asked is in their headers, the patterns in finish_pops.py.
#
# In `make test`: every named pattern, the shapes that have no finish, and a slice of each generated population (POPS below;
# a few seconds). FULL=1 asks them whole, and the forced VM beside libpcre2, about half an hour at 8 jobs; POPS='named ...' asks those alone,
# and ARTIFACTS='named ...' names the ones the artifacts are asked (they cost a gcc run or two a pattern).
# Env: PCREC (its pcrec-harness beside it is asked), CC, JOBS (default PROCS, else procs_default.sh), POPS, FULL=1, KEEP=1.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
HARNESS="$(dirname "${PCREC:-$ROOT_DIR/build/pcrec}")/pcrec-harness"
JOBS="${JOBS:-${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}}"
[ -x "$HARNESS" ] || { echo "FAIL: finish: no compiler at $HARNESS, run \`make\` first" >&2; exit 1; }
if [ "${PCRE2_AVAILABLE:-0}" != 1 ]; then
    echo "SKIP: finish: libpcre2-8 is not available, and it is the judge"
    exit 0
fi
SLICE="named declined fields big family empties:1:12 page:61:250 anchored:61:250 utf8:7:80"
WHOLE="named declined fields big family empties page:61:15000 anchored:61:10000 utf8:7:2000"
[ "${FULL:-0}" = 1 ] && SLICE="$WHOLE"
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-finish.XXXXXX")"
[ "${KEEP:-0}" = 1 ] || trap 'rm -rf "$WORKDIR"' EXIT
export CC PCRE2_CFLAGS PCRE2_LIBS
ASLICE="guard named declined big corpus:3:7 family:1:8 empties:1:60 page:61:40 anchored:61:60 utf8:7:24"
AWHOLE="guard named declined big corpus family empties:1:4 page:61:1500 anchored:61:1500 utf8:7:500"
VM=
[ "${FULL:-0}" = 1 ] && ASLICE="$AWHOLE" VM=--vm   # the forced VM is asked beside libpcre2
export GENCFLAGS
rc=0
# A list given empty (POPS= or ARTIFACTS=) leaves its reader out.
LISTED="${POPS-$SLICE}" COMPILED="${ARTIFACTS-$ASLICE}"
# [K37] a bound for a hang; every compile has its own inside.
# shellcheck disable=SC2086  # lists of words
[ -z "$LISTED" ] || "$TIMEOUT_BIN" 3600 python3 "$SCRIPT_DIR/finish_check.py" "$HARNESS" "$WORKDIR" -j "$JOBS" $LISTED || rc=1
# shellcheck disable=SC2086
[ -z "$COMPILED" ] || "$TIMEOUT_BIN" 7200 python3 "$SCRIPT_DIR/moving_check.py" "${PCREC:-$ROOT_DIR/build/pcrec}" "$WORKDIR" -j "$JOBS" $VM $COMPILED || rc=1
if [ -n "$COMPILED" ]; then
    # the .rxt blocks of the same patterns; the format cannot ask for the DFA, so the run does
    RXTFLAGS="--engine=dfa" SKIP_ORACLE=1 PROCS="$JOBS" bash "$ROOT_DIR/tests/harness/run.sh" "$SCRIPT_DIR/moving.rxt" > "$WORKDIR/rxt.log" 2>&1
    if [ $? = 0 ] && grep -Eq '^cases passed: [1-9][0-9][0-9]' "$WORKDIR/rxt.log"; then
        echo "PASS: moving.rxt under --engine=dfa"
    else
        echo "FAIL: moving.rxt under --engine=dfa"; tail -20 "$WORKDIR/rxt.log"; rc=1
    fi
fi
exit "$rc"
