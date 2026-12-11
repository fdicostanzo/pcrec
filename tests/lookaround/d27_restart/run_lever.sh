#!/usr/bin/env bash
# tests/lookaround/d27_restart/run_lever.sh -- the D27 restart corpus's LEVER arm
# (lane restartland). The default arm is `make test-corpus` (every .rxt under
# tests/); this runs the same six files with PCREC=build/pcrec-harness and
# RXTFLAGS=--harness=product (the checker-product lever, default engine
# selection), so a lookaround body hosted as a product must give the default's
# answers cell for cell. Green = every case passes, at least one runs, no
# pattern fails to compile. NOT `--engine=dfa`: forced DFA declines 10 of the 76
# patterns by design (measured 2026-12-10), a refusal and not an answer.
# Env: PCREC (default build/pcrec; the harness binary is the one beside it).
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
. "$ROOT/scripts/tmpdir.sh"
cd "$ROOT" || exit 2
. tests/lib/timeout_bin.sh
export PCREC="${PCREC_HARNESS:-$(dirname "${PCREC:-build/pcrec}")/pcrec-harness}"   # a PCREC= assignment invokes nothing (K37)
out="$(RXTFLAGS="--harness=product" "$TIMEOUT_BIN" 1200 bash tests/harness/run.sh tests/lookaround/d27_restart 2>&1)"
pass=$(printf '%s\n' "$out" | sed -n 's/^cases passed: //p')
fail=$(printf '%s\n' "$out" | sed -n 's/^cases failed: //p')
cerr=$(printf '%s\n' "$out" | sed -n 's/^pattern-compile failures (distinct): //p')
if [ "${pass:-0}" -gt 0 ] && [ "${fail:-1}" -eq 0 ] && [ "${cerr:-1}" -eq 0 ]; then
    echo "PASS d27_restart under --harness=product: $pass cases"
else
    echo "FAIL d27_restart under --harness=product: passed ${pass:-?} failed ${fail:-?} compile failures ${cerr:-?}"
    printf '%s\n' "$out" | grep -E '^FAIL' | head -5
    exit 1
fi
