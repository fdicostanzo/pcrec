#!/usr/bin/env bash
# tests/captures/run_span_store.sh -- a span's end is stored as unsigned, so that gcc keeps a match's start and end two stores
# (docs/design/dfa_engine/capture_repairs.md section 1): the emitted text, -Wconversion, and gcc's machine code for one witness
# of each way a search ends. What is asked and what must go red are in span_store_check.py's header.
#
# Why it is a check of its own: no answer shows it, a joined store is only slow. About 5 s at 4 jobs; compiles to assembly only.
# Env: PCREC, HARNESS_BIN (default pcrec-harness beside PCREC), CC, SPAN_CLANG, JOBS (default PROCS, else procs_default.sh).
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"; BIN_DIR="$(dirname "$PCREC")"
HARNESS_BIN="${HARNESS_BIN:-$BIN_DIR/pcrec-harness}"
export CC JOBS="${JOBS:-${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}}"
[ -x "$HARNESS_BIN" ] || { echo "FAIL: span-store: no $HARNESS_BIN, run \`make\` first" >&2; exit 1; }
# [K37] a bound for a hang; every compile has its own inside.
"$TIMEOUT_BIN" 900 python3 -I "$SCRIPT_DIR/span_store_check.py" "$HARNESS_BIN"
