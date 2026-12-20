#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (R-55 unit LC-1b, lane lc1b, 2026-12-20).
#
# memfn/tests/run_pctx_card.sh -- THE KIT CARD `pc` (docs/design/memfn/landctx_design.md rev 3.1, "The
# per-regime evidence plan"). INFORMATION ONLY: no verdict, no LOSE rule; exit 0 unless a cell's arms
# disagree with G2's reference loop (the card's own sanity, never a judgement of the row).
#
#   bash memfn/tests/run_pctx_card.sh [OUT.tsv]       (env: CC, LIB, REPS, CALLS, SPACING, NBYTES, JOBS)
#
# Generates the 144 cells (g2/g2_pctx_card.c: kind x w x per-position bits x hold rate, at SPACING, default
# 16, the dense regime's landmark spacing), compiles each (CC -O2, the arms in one program), and runs each
# arm under `perf stat -e instructions:u`: arm 0 the baseline (subject + reference loop only), arm 1 PC1,
# arm 2 PC2 (`--memfn=no-pres-ctx`), arm 3 the PER-CALL cell (CALLS calls returning at once). Columns:
#   calls1 calls2   the driver loop's calls per pass (find-all; PC1 consumes the rejected hits in-call)
#   reject_rate     rejected / hits, from the reference loop's count mode (g2_pctx_oracle_count)
#   dins_hit        (I1 - I2) / (hits x REPS), raw
#   dins_check      the same over hits whose bound held and whose chain ran (every hit: hits sit at c >= SPACING > w)
#   percall         (I3 - I0) / CALLS
#   dins_hit_net    (I1 - I2 + (calls2 - calls1) x REPS x percall) / (hits x REPS)
#   breakeven       dins_hit_net / reject_rate (inf where nothing is rejected), the consumer cost a rejected
#                   hit must save for PC1 to pay; a synthetic site has no consumer, so it is stated, not signed.
# instructions:u needs Linux perf: on a host without it (the Mac) the card prints its cells' counts and the
# arms' sanity only, and says UNAVAILABLE -- the card's numbers are a Linux leg.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$here/../.." && pwd)"
. "$ROOT/scripts/tmpdir.sh"
CC="${CC:-gcc}"
LIB="${LIB:-$ROOT/build/libpcrec.a}"
REPS="${REPS:-50}"
CALLS="${CALLS:-1000000}"
SPACING="${SPACING:-16}"
NBYTES="${NBYTES:-65536}"
JOBS="${JOBS:-8}"
OUT="${1:-}"
W="$(mktemp -d "${TMPDIR:-/var/tmp}/pctxcard.XXXXXX")"
trap 'rm -rf "$W"' EXIT
G2="$here/g2"
OR="$G2/pctx_oracle"
mkdir -p "$W/out"
"$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$ROOT/memfn/include" "$G2/g2_pctx_card.c" "$LIB" -o "$W/gen" \
    || { echo "FAIL: the card generator does not build"; exit 1; }
"$W/gen" "$W/out" "$SPACING" "$NBYTES" || { echo "FAIL: the kit refused a card cell"; exit 1; }
ncell=$(($(wc -l < "$W/out/cells.tsv") - 1))
[ "$ncell" = 144 ] || { echo "FAIL: $ncell cells, want 144 (2 kinds x 4 w x 3 bits x 6 hold rates)"; exit 1; }
# shellcheck disable=SC2016
seq 0 $((ncell - 1)) | xargs -P "$JOBS" -I{} sh -c '"$1" -std=gnu11 -O2 -Wall -Wextra -Werror -I"$2" "$3/cell_$4.c" "$2/g2_pctx_oracle.c" -o "$3/c$4" || echo "FAIL: cell $4 does not compile"' _ "$CC" "$OR" "$W/out" {} > "$W/cc.log" 2>&1
if grep -q '^FAIL' "$W/cc.log"; then grep '^FAIL' "$W/cc.log" | head; exit 1; fi
perf_ok=0
if command -v perf > /dev/null 2>&1 && perf stat -x, -e instructions:u true > /dev/null 2>&1; then perf_ok=1; fi
ins() {   # ins EXE ARM REPS: instructions:u of one run (perf's CSV first field)
    perf stat -x, -e instructions:u "$1" "$2" "$3" 2>&1 >/dev/null | awk -F, '/instructions/ { print $1; exit }'
}
fails=0
{
printf 'id\tkind\tw\tbits\thold\thits\treject_rate\tcalls1\tcalls2\tdins_hit\tdins_check\tpercall\tdins_hit_net\tbreakeven\n'
tail -n +2 "$W/out/cells.tsv" | while IFS=$'\t' read -r id kind w bits hold; do
    x="$W/out/c$id"
    r1=$("$x" 1 1) || { echo "FAIL: cell $id arm 1: $r1" >&2; echo FAIL > "$W/fail.$id"; continue; }
    r2=$("$x" 2 1) || { echo "FAIL: cell $id arm 2: $r2" >&2; echo FAIL > "$W/fail.$id"; continue; }
    hits=$(echo "$r1" | grep -oE 'hits=[0-9]+' | cut -d= -f2)
    rej=$(echo "$r1" | grep -oE 'rejected=[0-9]+' | cut -d= -f2)
    c1=$(echo "$r1" | grep -oE 'calls=[0-9]+' | cut -d= -f2)
    c2=$(echo "$r2" | grep -oE 'calls=[0-9]+' | cut -d= -f2)
    if [ "$perf_ok" = 1 ]; then
        i0=$(ins "$x" 0 "$REPS"); i1=$(ins "$x" 1 "$REPS"); i2=$(ins "$x" 2 "$REPS"); i3=$(ins "$x" 3 "$CALLS")
        awk -v id="$id" -v k="$kind" -v w="$w" -v b="$bits" -v h="$hold" -v hits="$hits" -v rej="$rej" \
            -v c1="$c1" -v c2="$c2" -v i0="$i0" -v i1="$i1" -v i2="$i2" -v i3="$i3" -v R="$REPS" -v C="$CALLS" 'BEGIN {
            rr = rej / hits; d = (i1 - i2) / (hits * R); pc = (i3 - i0) / C
            net = (i1 - i2 + (c2 - c1) * R * pc) / (hits * R)
            be = rr > 0 ? sprintf("%.2f", net / rr) : "inf"
            printf "%s\t%s\t%s\t%s\t%s\t%d\t%.4f\t%d\t%d\t%.3f\t%.3f\t%.3f\t%.3f\t%s\n", id, k, w, b, h, hits, rr, c1, c2, d, d, pc, net, be }'
    else
        awk -v id="$id" -v k="$kind" -v w="$w" -v b="$bits" -v h="$hold" -v hits="$hits" -v rej="$rej" \
            -v c1="$c1" -v c2="$c2" 'BEGIN { printf "%s\t%s\t%s\t%s\t%s\t%d\t%.4f\t%d\t%d\tUNAVAILABLE\tUNAVAILABLE\tUNAVAILABLE\tUNAVAILABLE\tUNAVAILABLE\n", id, k, w, b, h, hits, rej / hits, c1, c2 }'
    fi
done
} > "$W/card.tsv"
fails=$(ls "$W"/fail.* 2>/dev/null | wc -l | tr -d ' ')
[ -n "$OUT" ] && cp "$W/card.tsv" "$OUT"
column -t -s $'\t' "$W/card.tsv" 2>/dev/null || cat "$W/card.tsv"
[ "$perf_ok" = 1 ] || echo "instructions:u UNAVAILABLE on this host (no Linux perf): the card's numbers are a Linux leg; arms' sanity only"
echo "pctx card: $ncell cells, $fails cell(s) whose arms disagree with the reference loop (REPS $REPS, CALLS $CALLS, SPACING $SPACING, NBYTES $NBYTES)"
[ "$fails" = 0 ]
