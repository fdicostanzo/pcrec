#!/usr/bin/env bash
# tests/lookaround/run_landctx_fixtures.sh -- [FLIP-LOSSES] unit 4: the
# `lookbehind_descs` and `landmark_ctx` facts against landctx_fixtures.tsv
# (expected values written from the design, the file's header). One
# `--emit-facts` compile per row; a row whose value or why differs is RED.
# CONTROLS: the population is counted and floored per fact (an emptied or
# unread fixture file cannot pass), and a planted copy with one value
# altered per fact must red exactly that many rows.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
H="${PCREC_HARNESS:-$ROOT_DIR/build/pcrec-harness}"
FIX="$ROOT_DIR/tests/lookaround/landctx_fixtures.tsv"
T="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"; trap 'rm -rf "$T"' EXIT
fail=0
check() {   # $1 fixture file; prints "<fact>\t<ok|bad>\t<message>" per row
    while IFS=$'\t' read -r fl pat fact val why; do
        case "$fl" in '#'*|'') continue ;; esac
        set --
        [ "$fl" = - ] || set -- $fl
        [ "$why" = - ] && why=""
        got="$("$H" --features all "$@" --emit-facts --pattern "$pat" 2>&1 |
               awk -F'\t' -v f="$fact" '$2 == f { print $7 "\t" $8; exit }')"
        if [ "$got" = "$val"$'\t'"$why" ]; then printf '%s\tok\n' "$fact"
        else printf '%s\tbad\t%s [%s]: got [%s], the fixture states [%s]\n' "$fact" "$pat" "$fl" "$got" "$val	$why"; fi
    done < "$1"
}
check "$FIX" > "$T/out"
while IFS=$'\t' read -r f r m; do [ "$r" = bad ] && { echo "FAIL: $m"; fail=1; }; done < "$T/out"
for f in lookbehind_descs:30 landmark_ctx:22; do   # each floor IS its population (r258 F9)
    n="$(awk -F'\t' -v f="${f%%:*}" '$1 == f && $2 == "ok"' "$T/out" | wc -l | tr -d ' ')"
    if [ "$n" -lt "${f##*:}" ]; then echo "FAIL: ${f%%:*}: $n passing rows, floor ${f##*:}"; fail=1; fi
    echo "${f%%:*}: $n rows passed"
done
# the planted control: one value altered per fact, each must red
awk -F'\t' -v OFS='\t' '$0 !~ /^#/ && !s[$3]++ { $4 = $4 "X" } { print }' "$FIX" > "$T/plant.tsv"
check "$T/plant.tsv" > "$T/pout"
np="$(awk -F'\t' '$2 == "bad"' "$T/pout" | wc -l | tr -d ' ')"
nf="$(awk -F'\t' '$0 !~ /^#/ && NF >= 4 { s[$3] = 1 } END { print length(s) }' "$FIX")"
if [ "$np" -ne "$nf" ]; then echo "FAIL: the planted copy redded $np rows, expected $nf"; fail=1; fi
[ "$fail" = 0 ] && echo "run_landctx_fixtures: PASS" || echo "run_landctx_fixtures: FAIL"
exit "$fail"
