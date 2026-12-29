#!/usr/bin/env bash
# tests/captures/run_finish.sh -- [ENG-TDFA] the finish of a pattern's moving groups (src/opt/mark_finish.c, mark_regs.c),
# which no artifact holds yet: its listing is walked against libpcre2, every group of every match and of every retry after
# an empty match. What is asked is in finish_check.py's header, the patterns in finish_pops.py.
#
# In `make test`: every named pattern, the shapes that have no finish, and a slice of each generated population (POPS below;
# a few seconds). FULL=1 asks them whole, about a quarter of an hour at 8 jobs; POPS='named ...' asks those alone.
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
# [K37] a bound for a hang; every compile has its own inside.
# shellcheck disable=SC2086  # a list of words
"$TIMEOUT_BIN" 3600 python3 "$SCRIPT_DIR/finish_check.py" "$HARNESS" "$WORKDIR" -j "$JOBS" ${POPS:-$SLICE}
