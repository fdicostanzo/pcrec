#!/usr/bin/env bash
# run_arm_floors.sh -- the emit_sweep DIFFER floors, run (lane armfloor, lane armfloor 2026-12-15).
# scripts/emit_sweep.py carries a per-arm DIFFER floor (DIFFER_PINS: an arm must still change at least N corpus
# artifacts against its base, proving the arm still acts) but nothing ran `--arms start` over the corpus, so four
# floors sat stale after the lookaround default flip with every suite green (u3floor_report.md "Who runs it").
# This is that run: ONE binary on both sides (build/pcrec, or $PCREC), streams c-default,c-vm, the full corpus,
# every DIFFER_PINS arm; the sweep itself exits non-zero on a FLOOR/identity/manifest line. Run by `make test-axes`
# and by cloud axes shard 1 (tests/ci/cloud_axes_shard.sh); from the repo root. ARM_FLOORS_SCRATCH redirects the
# scratch dir (the planted-floor proof uses a scratch copy of emit_sweep.py via ARM_FLOORS_SWEEP).
set -u
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd)
. "$root/scripts/tmpdir.sh"
bin=${PCREC:-$root/build/pcrec}
[ -x "$bin" ] || { echo "FAIL: run_arm_floors: no compiler at $bin (run make first)"; exit 1; }
sweep=${ARM_FLOORS_SWEEP:-$root/scripts/emit_sweep.py}
out=$(mktemp -d "${ARM_FLOORS_SCRATCH:-${TMPDIR:-/var/tmp}}/arm_floors.XXXXXX"); trap 'rm -rf "$out"' EXIT
jobs=${PROCS:-$(bash "$root/tests/lib/procs_default.sh")}
echo "run_arm_floors: emit_sweep --arms start, one binary $bin, -j$jobs"
python3 -I "$sweep" --ref-bin "$bin" --bin "$bin" --tree "$root" --out "$out" --arms start \
    --streams c-default,c-vm --no-self-check --jobs "$jobs" > "$out/log" 2>&1
rc=$?
grep -E 'FLOOR|FAIL|DIFFER|MANIFEST|ASSERTED|MOVERS|ASYMMETRIC|^\[emit_sweep\] (RESULT|DONE)' "$out/log" | tail -80
tail -3 "$out/log"
[ "$rc" = 0 ] && echo "PASS: run_arm_floors: every DIFFER floor holds" || echo "FAIL: run_arm_floors: emit_sweep rc=$rc (log tail above)"
exit "$rc"
