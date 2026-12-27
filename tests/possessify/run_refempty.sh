#!/usr/bin/env bash
# tests/possessify/run_refempty.sh -- refempty_diff.py's suite entry (K265, K266): a
# loop followed by a group and a reference that are empty TOGETHER, and a loop
# whose body has two empty ways that a reference can tell apart: every
# short text, against libpcre2 and Python's `re`. Skips loudly without a
# libpcre2 to link. PROCS batches run at once; arguments go to the script.
set -u
ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
. "$ROOT_DIR/scripts/tmpdir.sh"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
if [ "${PCRE2_AVAILABLE:-0}" != 1 ]; then
    echo "SKIP: refempty: no linkable libpcre2-8, so nothing was compared"
    exit 0
fi
export CC PCRE2_CFLAGS PCRE2_LIBS
export PROCS="${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}"
exec python3 -B "$ROOT_DIR/tests/possessify/refempty_diff.py" "$@"
