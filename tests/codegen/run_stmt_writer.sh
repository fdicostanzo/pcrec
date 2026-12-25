#!/usr/bin/env bash
# tests/codegen/run_stmt_writer.sh -- [VMREC] (a) ST: the static half of the
# VM body's one-writer rule (stmt_writer_scan.py has the rules). Static and
# light (no compiles); in `make test-codegen`. The run-time half is the
# body's own tiling check (src/gen/vm_stmt.c, vm_tile), which every VM
# compile in the suite exercises. [ENG-TDFA] U4a: and the DFA side's
# one-writer rule, a span write in emitted text stands in a listed writer
# (success_writer_scan.py has the rule and what it cannot see).
#
# Usage: bash tests/codegen/run_stmt_writer.sh
set -u
export LC_ALL=C
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
pass=0; fail=0
# The independent population: the same files, counted by the ONE lister
# (tests/lib/list_files.sh: git at a work tree's top, else find). Floor 60 =
# about half the measured sources (2026-12-06).
. "$ROOT_DIR/tests/lib/list_files.sh"
if ! lst=$(list_files "$ROOT_DIR" 60 '^(src|cli|lib)/.*\.[ch]$' srccli_ch); then
    echo "FAIL: the population walk failed (floor or population pin, message above), not an empty count"
    echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
n=$(printf '%s\n' "$lst" | grep -c .)
out=$(python3 -I "$SCRIPT_DIR/stmt_writer_scan.py" "$ROOT_DIR" "$n" 2>&1); rc=$?
printf '%s\n' "$out"
pass=$(printf '%s\n' "$out" | grep -c '^PASS:')
fail=$(printf '%s\n' "$out" | grep -c '^FAIL:')
[ "$rc" -ne 0 ] && [ "$fail" -eq 0 ] && fail=1
ns=$(printf '%s\n' "$lst" | grep -c '^src/')
out=$(python3 -I "$SCRIPT_DIR/success_writer_scan.py" "$ROOT_DIR" "$ns" 2>&1); rc=$?
printf '%s\n' "$out"
pass=$((pass + $(printf '%s\n' "$out" | grep -c '^PASS:')))
f=$(printf '%s\n' "$out" | grep -c '^FAIL:')
[ "$rc" -ne 0 ] && [ "$f" -eq 0 ] && f=1
fail=$((fail + f))
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
