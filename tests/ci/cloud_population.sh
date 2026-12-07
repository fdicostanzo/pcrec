#!/usr/bin/env bash
# tests/ci/cloud_population.sh -- `make test-cloud-population` (a TEST_SECTIONS member): the cloud shard tables of the
# mech, axes, ubsan and asan kinds hold their populations EXACTLY (every sabotage plant, axes job and sanitizer script in
# exactly one shard). These are the kinds' own `population` checks from cloud_kinds.tsv, run at a lane's own `make test` so
# a plant / axes job / san script added without regenerating the tables goes red where it was added, not in the cloud full
# suite (2026-12-06: 186 rows in no shard after ~50 commits). The `test` kind's check is test-ci-shards; the rest of
# `make cloud-check` (workflow permissions etc.) stays opt-in. ~7 s; the axes check needs build/pcrec (make test builds it).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd)
K=$here/cloud_kinds.sh
fail=0
for k in mech axes ubsan asan; do
    pc=$(bash "$K" population "$k"); sel=$(bash "$K" get "$k" selector)
    [ -n "$pc" ] || { echo "FAIL: kind $k: no population check declared"; fail=1; continue; }
    pc=${pc//\{selector\}/$sel}
    if out=$(cd "$root" && bash -c "$pc" 2>&1); then echo "PASS: kind $k: $(echo "$out" | tail -1)"
    else
        echo "FAIL: kind $k: its cloud shard table $sel does not hold the population:"; echo "$out" | sed 's/^/  /'
        echo "  FIX: regenerate the table: make cloud-reweight KIND=$k   (then commit it; no measuring needed, MEASURE=1 is not required)"
        fail=1
    fi
done
[ "$fail" -eq 0 ] || exit 1
echo "cloud population: all kinds hold their populations"
