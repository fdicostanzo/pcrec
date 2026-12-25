#!/usr/bin/env bash
# tests/captures/run_fixed_captures.sh -- [ENG-TDFA] U4c: every group a DFA artifact reports, on every entry, against
# libpcre2, and against the definition of `&` where the pattern has one. What is asked, the populations and their floors
# are in fixed_check.py's header; the hand-written patterns are fixed_cases.tsv.
#
# Why it is a check of its own: the corpus runs these patterns on the default engine, which is the VM, so no .rxt cell
# reads a group a DFA wrote. About 20 s at 4 jobs, nearly all of it gcc's.
# Env: PCREC, CC, GENCFLAGS (a sanitizer's flags too), JOBS (default PROCS, else procs_default.sh), KEEP=1,
#      STRIDE=N asks one corpus pattern in N (by hand only).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
JOBS="${JOBS:-${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}}"
[ -x "$PCREC" ] || { echo "FAIL: fixed-captures: no compiler at $PCREC, run \`make\` first" >&2; exit 1; }
ONLY=cases,corpus,amp
if [ "${PCRE2_AVAILABLE:-0}" != 1 ]; then
    echo "SKIP: fixed-captures against libpcre2: libpcre2-8 is not available; only the \`&\` programs are asked"
    ONLY=amp
fi
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-fixedcaps.XXXXXX")"
[ "${KEEP:-0}" = 1 ] || trap 'rm -rf "$WORKDIR"' EXIT
export CC GENCFLAGS PCRE2_CFLAGS PCRE2_LIBS
# [K37] a bound for a hang; every compile and every run has its own inside.
"$TIMEOUT_BIN" 3600 python3 -I "$SCRIPT_DIR/fixed_check.py" "$PCREC" "$WORKDIR" --only "$ONLY" --stride "${STRIDE:-1}" -j "$JOBS"
