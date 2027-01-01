#!/usr/bin/env bash
# tests/mech/groups_sum.sh -- the check groups of `compound` and `resource` run
# together exactly what the ungrouped script runs: each script whole, then every
# group of its GROUPS_ALL alone, and the two sorted lists of RESULT LINES must be
# equal (a check left outside every group would appear once per group; a declared
# group with no block would fail its own run). An UNDECLARED group is not seen
# here: each script's `group` fails on it. Both runs must be green.
# It cannot see WHICH group holds a check: a row's planted run does that.
# NO SUITE RUNS IT (about 15 min of CPU-bound work): run it by hand after adding
# or moving a check in either script. PCREC, PCREC_HARNESS: a built tree
# (default build/). ONLY_SCRIPT=compound|resource runs one. KEEP=1 keeps logs.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export PCREC="${PCREC:-$ROOT/build/pcrec}" PCREC_HARNESS="${PCREC_HARNESS:-$ROOT/build/pcrec-harness}"
W="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-groups.XXXXXX")"
[ "${KEEP:-0}" = 1 ] || trap 'rm -rf "$W"' EXIT
results() {   # LOG: the result lines, scratch paths and every number masked (some work
    # counts differ from run to run: the possessify pass's `discharge` steps)
    grep -E '^[[:space:]]*(PASS|FAIL|SKIP|INCONCLUSIVE|ok)\b' "$1" |
        sed -E 's#/[^ ]*/(pcrec-[A-Za-z]+\.|tmp\.)[A-Za-z0-9]+#TMP#g; s#[0-9]+(\.[0-9]+)?#N#g'
}
one() {   # NAME SCRIPT VAR
    local name="$1" script="$ROOT/$2" var="$3" g groups n
    groups="$(sed -n 's/^GROUPS_ALL="\(.*\)"$/\1/p' "$script")"
    [ -n "$groups" ] || { echo "FAIL: $name: no GROUPS_ALL in $2"; return 1; }
    env -u "$var" bash "$script" > "$W/$name.whole" 2>&1 & local whole=$!
    : > "$W/$name.split"
    local split_rc=0 whole_rc=0
    for g in $groups; do env "$var=$g" bash "$script" >> "$W/$name.split" 2>&1 || split_rc=$?; done
    wait "$whole" || whole_rc=$?
    # two runs that fail alike give two equal lists (r446 F7)
    if [ "$whole_rc" -ne 0 ] || [ "$split_rc" -ne 0 ] || grep -qE '^[[:space:]]*FAIL\b' "$W/$name.whole" "$W/$name.split"; then
        echo "FAIL: $name: the sums are judged on a green run only (whole rc $whole_rc, a group rc $split_rc):"
        grep -hE -m5 '^[[:space:]]*FAIL\b' "$W/$name.whole" "$W/$name.split" | head -5
        return 1
    fi
    results "$W/$name.whole" | LC_ALL=C sort > "$W/$name.a"; results "$W/$name.split" | LC_ALL=C sort > "$W/$name.b"
    n=$(wc -l < "$W/$name.a")
    if [ "$n" -gt 0 ] && cmp -s "$W/$name.a" "$W/$name.b"; then
        echo "PASS: $name: $n result lines whole, the same $(wc -l < "$W/$name.b") over its $(echo $groups | wc -w) groups"
    else
        echo "FAIL: $name: whole $n result lines, groups $(wc -l < "$W/$name.b"); first differences:"
        diff "$W/$name.a" "$W/$name.b" | head -20
        return 1
    fi
}
rc=0; pids=()
if [ "${ONLY_SCRIPT:-resource}" = resource ]; then one resource tests/resource/run_resource_tests.sh RESOURCE_ONLY & pids+=($!); fi
if [ "${ONLY_SCRIPT:-compound}" = compound ]; then
    EVERY="${EVERY:-8}" JOBS="${JOBS:-3}" one compound tests/compound/run_compound_unit.sh COMPOUND_ONLY & pids+=($!)
fi
for p in "${pids[@]}"; do wait "$p" || rc=1; done
exit $rc
