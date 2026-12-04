#!/usr/bin/env bash
# tests/lookaround/run_product_emit.sh -- [CHECKERS] U2e-2 gate item 3a
# (docs/design/checkers.md, "U2e-2: the emitter"; u2e2b1 F1, r168b): each
# emitter commit's own `.rxt` file, run through the product route the day
# the commit lands, with its REACH read off the artifact.
#
# For every row of FILES (`file|table`):
#   1. the file exists (a listed file missing is red);
#   2. tests/harness/run.sh runs it with PCREC=build/pcrec-harness and
#      RXTFLAGS="--harness=product --harness=product-emit --engine=dfa": every
#      case passes, at least one runs, and no pattern fails to compile. The
#      forced engine REFUSES while `product-unemitted` declines, so a dropped
#      lever is a compile failure here, never a VM pass;
#   3. each pattern block's artifact under the same flags is
#      `RX_ENGINE "dfa"` and carries the row's table (the site's own text):
#      an answer-only file is green on the VM if a lever misses.
# And for every row of MATCHES (`file|pattern|subject|startpos|end`), the
# artifact's `<prefix>_match` from `startpos` ends at `end` (`-` = no match):
# no `.rxt` line reaches `_match` (the driver's `ms`/`mg` lines drive
# `_search` and `_next`), and its start is a primed site of its own. Each
# expected end is libpcre2 10.46's with PCRE2_ANCHORED, recorded at write time.
#
# At (f) the second lever goes: drop `--harness=product-emit` from LEVERS and
# keep the forced engine.
#
# Env: PCREC (default build/pcrec-harness), CC (default gcc).
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT" || exit 2
. tests/lib/timeout_bin.sh
PCREC="${PCREC:-build/pcrec-harness}"
CC="${CC:-gcc}"
LEVERS="--harness=product --harness=product-emit --engine=dfa"

# file | the table every block's artifact must carry
FILES='
tests/lookaround/product_prime.rxt|primed_seed_state
'
# file | pattern | subject | startpos | end of `_match` (`-` none), libpcre2 ANCHORED
MATCHES='
tests/lookaround/product_prime.rxt|(?<=ab)c|abc|2|3
tests/lookaround/product_prime.rxt|(?<=ab)c|abc|1|-
tests/lookaround/product_prime.rxt|(?<=ab)c|xabcabc|6|7
tests/lookaround/product_prime.rxt|(?<=abc)x|abcx|3|4
tests/lookaround/product_prime.rxt|(?<=a[bc])x|acx|2|3
tests/lookaround/product_prime.rxt|(?<!ab)c|abc|2|-
tests/lookaround/product_prime.rxt|(?<!ab)c|bc|1|2
tests/lookaround/product_prime.rxt|x(?<=ax)|ax|1|2
tests/lookaround/product_prime.rxt|(?<=a)b(?<=ab)|ab|1|2
tests/lookaround/product_prime.rxt|x*(?=ab)[ab]+|xxab|1|4
'

[ -x "$PCREC" ] || { echo "product-emit: $PCREC not built" >&2; exit 2; }
WORK="$(mktemp -d -p "${TMPDIR:-/var/tmp}" product_emit.XXXXXX)" || exit 2
trap 'rm -rf "$WORK"' EXIT
fails=0 nfiles=0 nblocks=0 nmatch=0
bad() { echo "FAIL: product-emit: $*"; fails=$((fails + 1)); }

# compile one pattern block under the levers into $WORK/art.c; 0 on success
compile() {   # pattern features
    "$TIMEOUT_BIN" 120 "$PCREC" $LEVERS -p rx --features "$2" -o "$WORK/art.c" \
        --pattern "$1" 2>"$WORK/err"
}

while IFS='|' read -r file table; do
    [ -n "$file" ] || continue
    nfiles=$((nfiles + 1))
    if [ ! -f "$file" ]; then bad "$file: listed and missing"; continue; fi
    out="$(PCREC="$PCREC" RXTFLAGS="$LEVERS" "$TIMEOUT_BIN" 1200 bash tests/harness/run.sh "$file" 2>&1)"
    pass=$(printf '%s\n' "$out" | sed -n 's/^cases passed: //p')
    fail=$(printf '%s\n' "$out" | sed -n 's/^cases failed: //p')
    cerr=$(printf '%s\n' "$out" | sed -n 's/^pattern-compile failures (distinct): //p')
    if [ "${pass:-0}" -gt 0 ] && [ "${fail:-1}" -eq 0 ] && [ "${cerr:-1}" -eq 0 ]; then
        echo "PASS: product-emit: $file: $pass cases under the levers"
    else
        bad "$file: passed ${pass:-?} failed ${fail:-?} compile failures ${cerr:-?} under the levers"
        printf '%s\n' "$out" | grep -E '^FAIL' | head -5
    fi
    # REACH: every block's artifact is the DFA and carries the site's table
    blocks=0 reached=0
    while IFS=$'\t' read -r pat feats; do
        blocks=$((blocks + 1))
        if ! compile "$pat" "$feats"; then bad "$file: '$pat' does not compile: $(head -1 "$WORK/err")"; continue; fi
        if ! grep -q '^#define RX_ENGINE "dfa"' "$WORK/art.c"; then bad "$file: '$pat' is not a DFA artifact"; continue; fi
        if ! grep -q "$table" "$WORK/art.c"; then bad "$file: '$pat' carries no $table"; continue; fi
        reached=$((reached + 1))
    done < <("$PCREC" --list-source "$file" |
             awk -F'\t' '/^#section/ { exit } !/^#/ && $1 == "pattern" { print $5 "\t" $7 }')
    nblocks=$((nblocks + blocks))
    if [ "$blocks" -gt 0 ] && [ "$reached" -eq "$blocks" ]; then
        echo "PASS: product-emit: $file: $reached of $blocks blocks reach '$table' on RX_ENGINE \"dfa\""
    else
        bad "$file: $reached of $blocks blocks reach '$table'"
    fi
done <<< "$FILES"

# `_match` from a start position (no `.rxt` line reaches it)
cat > "$WORK/drv.c" <<'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "art.c"
int main(int argc, char **argv)
{
    rx_ctx c = {0};
    c.subject = (const unsigned char *)argv[1];
    c.len = strlen(argv[1]);
    c.pos = (size_t)atol(argv[2]);
    ptrdiff_t m = rx_match(&c);
    if (m >= 0) printf("%td\n", (ptrdiff_t)c.pos + m); else printf("-\n");
    return 0;
}
EOF
mfails0=$fails
while IFS='|' read -r file pat subj pos want; do
    [ -n "$file" ] || continue
    nmatch=$((nmatch + 1))
    if ! compile "$pat" lookaround; then bad "_match '$pat': does not compile"; continue; fi
    if ! "$CC" -O1 -std=gnu11 -w -o "$WORK/drv" "$WORK/drv.c" -I"$WORK"; then
        bad "_match '$pat': the driver does not build"; continue
    fi
    got="$("$TIMEOUT_BIN" 10 "$WORK/drv" "$subj" "$pos")"
    [ "$got" = "$want" ] || bad "_match '$pat' on \"$subj\" from $pos: got $got, libpcre2 $want"
done <<< "$MATCHES"
if [ "$nmatch" -gt 0 ] && [ "$fails" -eq "$mfails0" ]; then
    echo "PASS: product-emit: _match: $nmatch cells answer libpcre2's"
fi

if [ "$nfiles" -eq 0 ] || [ "$nblocks" -eq 0 ]; then bad "an empty population ($nfiles files, $nblocks blocks)"; fi
if [ "$fails" -gt 0 ]; then echo "product-emit: $fails failure(s)"; exit 1; fi
echo "product-emit: $nfiles file(s), $nblocks blocks, $nmatch _match cells, all green"
