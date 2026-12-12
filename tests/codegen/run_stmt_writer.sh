#!/usr/bin/env bash
# tests/codegen/run_stmt_writer.sh -- [VMREC] (a) ST: the static half of the
# VM body's one-writer rule (stmt_writer_scan.py has the rules). Static and
# light (no compiles); in `make test-codegen`. The run-time half is the
# body's own tiling check (src/gen/vm_stmt.c, vm_tile), which every VM
# compile in the suite exercises.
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
n=$(list_files "$ROOT_DIR" 60 '^(src|cli|lib)/.*\.[ch]$' 123 | grep -c .) || n=0
out=$(python3 -I "$SCRIPT_DIR/stmt_writer_scan.py" "$ROOT_DIR" "$n" 2>&1); rc=$?
printf '%s\n' "$out"
pass=$(printf '%s\n' "$out" | grep -c '^PASS:')
fail=$(printf '%s\n' "$out" | grep -c '^FAIL:')
[ "$rc" -ne 0 ] && [ "$fail" -eq 0 ] && fail=1
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
