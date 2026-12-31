#!/usr/bin/env bash
# reach_fake_all.sh [ID..] -- every row's SAB_REACH probe (or the named rows')
# on a clean build and with the two fake compilers (lib/reach_fake.sh), outside
# the matrix. Builds committed HEAD. PROCS rows at once (default and cap 8).
# MECH_SAB_DIR: another definitions directory. OUT: where to work (kept);
# default a new directory under the temp root. CLEAN=DIR: an already built tree.
# Output: OUT/table.tsv (id, real, true, false, fake verdict, seconds real,
# seconds both fakes), a summary, and `reach-fake-all: DONE rc=N` (rc 1: a
# probe passes under both, or fails on the clean tree in a row that neither
# declares UNREACHED nor is bound to another CPU family).
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
. "$ROOT/scripts/tmpdir.sh"
. "$ROOT/tests/lib/timeout_bin.sh"
. "$HERE/lib/reach_fake.sh"
CC="${CC:-gcc}"

if [ "${1:-}" = "--one" ]; then   # one row of the table
    f="$2"; d="$OUT/rows/$(basename "$f" .sh)"; mkdir -p "$d"
    SAB_REACH=""; SAB_REACH_EXPECT=""; SAB_REACH_TIMEOUT=""; SAB_EXPECT=""; SAB_REACH_FAMILY=""
    . "$f" > /dev/null 2>&1
    rc=0; t0=$SECONDS
    reach_probe_run "$CLEAN" "$d/real" "$d/real.log" "${SAB_REACH_TIMEOUT:-120}" "$SAB_REACH" || rc=$?
    reach_expect_check "$d/real.log" "$SAB_REACH_EXPECT"
    real=pass; [ "$rc" = 124 ] && real=timeout; [ "$reach_missing" = 0 ] || real=FAIL
    [ "$real" != pass ] && [ "$SAB_EXPECT" = UNREACHED ] && real=declared-unreached
    [ "$real" != pass ] && [ -n "$SAB_REACH_FAMILY" ] && real="FAIL-family-$SAB_REACH_FAMILY"
    t1=$SECONDS
    reach_fake_check "$OUT/fake" "$d" "${SAB_REACH_TIMEOUT:-120}" "$SAB_REACH" "$SAB_REACH_EXPECT"
    printf '%s\t%s\t%s\t%s\t%s\t%d\t%d\n' "$(basename "$f" .sh)" "$real" "$fake_true" "$fake_false" "$fake_verdict" \
        "$((t1 - t0))" "$((SECONDS - t1))" > "$d/result"
    exit 0
fi

defs="${MECH_SAB_DIR:-$HERE/sabotages}"
PROCS="${PROCS:-8}"; [ "$PROCS" -le 8 ] 2>/dev/null || PROCS=8
OUT="${OUT:-$(mktemp -d "${TMPDIR:-/var/tmp}/reach-fake-all.XXXXXX")}"
mkdir -p "$OUT/rows" || exit 2
if [ -z "${CLEAN:-}" ]; then
    CLEAN="$OUT/clean"; mkdir -p "$CLEAN"
    git -C "$ROOT" archive HEAD | tar -x -C "$CLEAN" || exit 2
    make -C "$CLEAN" -j"$PROCS" all CC="$CC" > "$OUT/build.log" 2>&1 ||
        { echo "reach-fake-all: FATAL: the clean tree does not build ($OUT/build.log)"; exit 2; }
fi
reach_fake_tree "$CLEAN" "$OUT/fake/true" 0 && reach_fake_tree "$CLEAN" "$OUT/fake/false" 1 ||
    { echo "reach-fake-all: FATAL: could not build the fake trees under $OUT/fake"; exit 2; }
export OUT CLEAN CC

files=()
for f in "$defs"/S*.sh; do
    grep -qE '^[[:space:]]*SAB_REACH=.' "$f" || continue
    if [ "$#" -gt 0 ]; then
        base="${f##*/}"; hit=""
        for id in "$@"; do case "$base" in "$id"_*) hit=1 ;; esac; done
        [ -n "$hit" ] || continue
    fi
    files+=("$f")
done
[ "${#files[@]}" -gt 0 ] || { echo "reach-fake-all: FATAL: no row with a probe selected"; exit 2; }
printf '%s\0' "${files[@]}" | xargs -0 -n 1 -P "$PROCS" bash "$HERE/reach_fake_all.sh" --one

for f in "${files[@]}"; do
    n="$(basename "$f" .sh)"
    cat "$OUT/rows/$n/result" 2>/dev/null || printf '%s\tLOST\t-\t-\tlost\n' "$n"
done > "$OUT/table.tsv"
count() { awk -F'\t' "$1 { n++ } END { print n + 0 }" "$OUT/table.tsv"; }
list() { echo "-- $1:"; awk -F'\t' "$2 { print \$1 }" "$OUT/table.tsv" | sed 's/_.*//' | tr '\n' ' '; echo; }
list "passing under both fakes" '$5 == "vacuous"'
list "passing under one" '$5 == "one"'
list "not reached by a fake" '$5 == "unreached"'
list "timed out (any run)" '$2 == "timeout" || $3 == "timeout" || $4 == "timeout"'
list "failing on the clean tree" '$2 ~ /^(FAIL|timeout)$/ || $2 == "LOST"'
list "failing, but declared UNREACHED or another family's" '$2 == "declared-unreached" || $2 ~ /^FAIL-family/'
awk -F'\t' '{ r += $6; k += $7 } END { print "probe seconds, summed: real " r ", both fakes " k }' "$OUT/table.tsv"
echo "reach-fake-all: ${#files[@]} probes; vacuous=$(count '$5 == "vacuous"') one=$(count '$5 == "one"') not-reached=$(count '$5 == "unreached"') honest=$(count '$5 == "honest"') real-fail=$(count '$2 ~ /^(FAIL|timeout)$/ || $2 == "LOST"') in $OUT"
rc=0; [ "$(count '$5 == "vacuous" || $2 ~ /^(FAIL|timeout)$/ || $2 == "LOST"')" = 0 ] || rc=1
echo "reach-fake-all: DONE rc=$rc"
exit "$rc"
