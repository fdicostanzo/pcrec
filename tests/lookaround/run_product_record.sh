#!/usr/bin/env bash
# tests/lookaround/run_product_record.sh -- [CHECKERS] U3 step 1 PRODUCT-NODE-RECORD's
# BINDING (checkers.md U3 step 1; r195 EQUIV-1): "a trace-build assert that each
# asker's old walk and the record agree on every compile of the corpus run".
# The assert is `product_record_selfcheck` (src/opt/select_engine.c, under
# -DPCREC_CAND_TRACE): it re-runs the askers' old whole-AST walk and fails the
# compile when the record disagrees. WITHOUT `--harness=product` the record is
# empty and the assert compares nothing with nothing, so this runner builds the
# traced compiler, compiles EVERY pattern block of tests/lookaround/*.rxt under
# the lever, and COUNTS the population: `PRODREC` lines (one per product-bearing
# attempt, printed under PCREC_PRODUCT_RECORD_TRACE) are pinned, a zero or short
# population is RED (learnings §3, K35), and a disagreement is RED by its
# message. The control arm compiles a slice under the lever PLUS the row's deny
# `-fno-long-lookaround-dfa` (U3 step 2: lever vs lever + deny) and must print
# no PRODREC (the product row is what populates the record). Removed with the
# assert at U3 step 3.
set -u
export LC_ALL=C
cd "$(dirname "$0")/../.." || exit 2
TREE="$PWD"
. tests/lib/timeout_bin.sh
. scripts/tmpdir.sh
mkdir -p "$TMPDIR/scratch" || exit 2
WORK="$(mktemp -d "$TMPDIR/scratch/prodrec.XXXXXX")" || exit 2
trap 'rm -rf "$WORK"' EXIT
JOBS="${PROCS:-$(( $(sh tests/lib/procs_default.sh) / 2 ))}"
[ "$JOBS" -ge 1 ] 2>/dev/null || JOBS=1

NPAT=316 NPROD=128   # pinned: patterns compiled under the lever / PRODREC lines
fails=0
bad() { echo "FAIL: product-record: $*"; fails=$((fails + 1)); }

if ! "$TIMEOUT_BIN" 900 make -s -C "$TREE" -j"$JOBS" BUILD_DIR="$WORK/tb" CFLAGS="-O1 -DPCREC_CAND_TRACE" \
        "$WORK/tb/libpcrec.a" > "$WORK/tb.log" 2>&1 ||
   ! gcc -O1 -std=gnu11 -DPCREC_HARNESS -Ilib -Isrc -o "$WORK/pcrec-trace" cli/main.c "$WORK/tb/libpcrec.a" >> "$WORK/tb.log" 2>&1; then
    tail -10 "$WORK/tb.log"; bad "the traced compiler does not build"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
PT="$WORK/pcrec-trace"

n=0 prodrec=0
: > "$WORK/pop.tsv"
for f in tests/lookaround/*.rxt; do
    "$TIMEOUT_BIN" 60 build/pcrec --list-source "$f" |
        awk -F'\t' '/^#section/ { exit } !/^#/ && $1 == "pattern" { print $5 "\t" $7 }' >> "$WORK/pop.tsv"
done
while IFS=$'\t' read -r pat feats; do
    printf -v pat '%b' "$pat"
    n=$((n + 1))
    PCREC_PRODUCT_RECORD_TRACE=1 "$TIMEOUT_BIN" 120 "$PT" --harness=product -p rx --features "$feats" \
        -o "$WORK/a.c" --pattern "$pat" 2> "$WORK/err" > /dev/null
    k=$(grep -c '^PRODREC ' "$WORK/err")
    prodrec=$((prodrec + k))
    if grep -q 'PRODUCT-NODE-RECORD disagrees' "$WORK/err"; then
        bad "'$pat': $(grep -m1 'PRODUCT-NODE-RECORD disagrees' "$WORK/err")"
    fi
done < "$WORK/pop.tsv"

# the control: the row denied, no record, no PRODREC (the assert would compare NULL with NULL)
ctl=0
while IFS=$'\t' read -r pat feats; do
    printf -v pat '%b' "$pat"
    k=$(PCREC_PRODUCT_RECORD_TRACE=1 "$TIMEOUT_BIN" 120 "$PT" --harness=product -fno-long-lookaround-dfa \
            -p rx --features "$feats" -o "$WORK/a.c" \
            --pattern "$pat" 2>&1 >/dev/null | grep -c '^PRODREC ')
    ctl=$((ctl + k))
done < <(head -60 "$WORK/pop.tsv")
[ "$ctl" -eq 0 ] || bad "the control arm (lever + deny) printed $ctl PRODREC lines: the product row is not what populates the record"

[ "$prodrec" -gt 0 ] || bad "ZERO product records over $n patterns: the binding compares nothing (the lever did not reach)"
[ "$n" -eq "$NPAT" ] || bad "$n patterns compiled under the lever, pinned $NPAT (re-pin DELIBERATELY)"
[ "$prodrec" -eq "$NPROD" ] || bad "$prodrec PRODREC lines (product-bearing attempts), pinned $NPROD (re-pin DELIBERATELY)"
if [ "$fails" -eq 0 ]; then
    echo "PASS: product-record: the record agreed with the old whole-AST walk on $prodrec product-bearing attempts over $n patterns of tests/lookaround/*.rxt (control: 0 under the lever + deny)"
    echo "checks passed: 1"; echo "checks failed: 0"; exit 0
fi
echo "checks passed: 0"; echo "checks failed: $fails"; exit 1
