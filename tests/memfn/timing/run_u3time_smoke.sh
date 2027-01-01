#!/usr/bin/env bash
# run_u3time_smoke.sh -- the u3time job's STANDING SELFTEST (review r424 PROCESS, the kit manager's R-7: "a timing job ships with
# a 2-row end-to-end smoke"): `u3time_job.sh --smoke`, bundle -> census -> run -> ana on 2 rows of this checkout, at the box's own
# target (the Mac also builds the x86 bundle and census under `clang -target`). Opt-in, never run by `make` (timing tools;
# tests/memfn/timing/CLAUDE.md). Bounded whole by "$TIMEOUT_BIN" (K37; the job's own pcrec and compiler calls are each bounded
# by its python steps' subprocess timeouts). Its last line is the smoke's VERDICT line; rc 0 iff the job's smoke PASSes.
#   bash tests/memfn/timing/run_u3time_smoke.sh          env: U3T_OUT (the output root), U3T_SMOKE_IDS, U3T_SMOKE_ROUNDS, U3T_Q16
set -u
here="$(cd "$(dirname "$0")" && pwd)"
. "$here/../../lib/timeout_bin.sh"
"$TIMEOUT_BIN" "${U3T_SMOKE_SECS:-2400}" bash "$here/u3time_job.sh" --smoke
rc=$?
[ "$rc" -eq 124 ] && echo "run_u3time_smoke: TIMED OUT after ${U3T_SMOKE_SECS:-2400} s (a finding)"
exit "$rc"
