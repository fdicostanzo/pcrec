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
# `_search` and `_next`). Every cell but the `x*(?=ab)[ab]+` one starts at a
# primed `_match` site (that one's `rx_match` is unprimed: a reverse-only
# column). Each expected end is libpcre2 10.46's with PCRE2_ANCHORED,
# recorded at write time.
#
# ROLES (`pattern|table`, r171 CHECKS-2): a per-ROLE reach, one artifact per
# machine role: the artifact carries that role's priming table. A table
# SUBSTRING in FILES cannot tell which machine's column is present, and the
# retry machine's answers are (b)'s, so no `.rxt` answer reaches its column.
#
# DEADSTART (`subject|startpos|pattern`, K176): a reverse pass whose start
# can be DEAD (a lookahead's refuting bytes, or no byte right of the end)
# takes the walk's no-start exit and never steps from the dead sentinel.
# Each cell's `_search` runs under ASan+UBSan (no recover; plain when the
# compiler cannot build them, which still catches the SEGV) and must exit
# clean, and a copy of the artifact whose dead-entry statement also writes a
# marker must print it (the cell REACHES the dead start). The ANSWER is not
# checked: these hosts' answers are (c)'s (the lookahead accept value), r171
# ANSWERS-N1.
#
# DEADCOST (`pattern`, K176's cost, lane u2e2b2abi2): a DEFAULT compile (no
# levers) of a lookahead whose forward accept already reads the reverse
# seed's context: its RECOVER seed table holds dead cells, but no forward
# accept can land the walk on one (`dfa_seeded_entry_can_be_dead`), so the
# artifact is `RX_ENGINE "dfa"`, carries `rx_reverse_seed_state[` and does
# NOT carry the dead-entry line (it cost +1 instruction per reverse byte on
# the last row, u2e2b2abi's cost spot). The DEADSTART cells above are the
# other half: the same test still lands where a dead cell is reachable.
#
# At (f) the second lever goes: drop `--harness=product-emit` from LEVERS and
# keep the forced engine.
#
# Env: PCREC_HARNESS (default: the pcrec-harness beside $PCREC, so a
# sanitizer tree -- make ubsan/asan/san set PCREC to their own build dir --
# runs its own instrumented harness; [TT-9]), PCREC (default build/pcrec),
# CC (default gcc), GENCFLAGS (read by tests/harness/run.sh).
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT" || exit 2
. tests/lib/timeout_bin.sh
PCREC="${PCREC_HARNESS:-$(dirname "${PCREC:-build/pcrec}")/pcrec-harness}"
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
tests/lookaround/product_prime.rxt|(?<=aaaa)x|aaaax|4|5
tests/lookaround/product_prime.rxt|(?<=aaaa)x|aaaax|3|-
tests/lookaround/product_prime.rxt|(?<=aaaa)x|aaaaax|5|6
tests/lookaround/product_prime.rxt|(?<=aab)x|aabx|3|4
tests/lookaround/product_prime.rxt|(?<=aab)x|abx|2|-
'
# pattern | the role's table the artifact must carry
ROLES='
(?<=ab)c?|retry_primed_seed_state[
(?<=ab)c|anchored_primed_seed_state[
(?<=ab)c|forward_primed_seed_state[
x*(?=ab)[ab]+|reverse_primed_seed_state[
'
# subject | startpos | pattern (last: it may hold '|'): `_search` reaches a
# dead reverse start (K176)
DEADSTART='
xab|0|x*(?!ab)
xaaab|0|x*(?!a{3}b)
xab|0|[ab]*(?!ab)
xxab|0|x+(?!ab)
bab|0|[ax]*(?!ab)
xbc|0|x*(?!a|bc)
ab|0|x*(?=ab)
ab|0|[ab]*(?=ab)
a123|0|\w+(?=\d{3})
'
DEADCOST='
a*(?=b)
\w+(?=\W)
x*(?!a)
\b(?<![aeiou])\w+(?=[aeiou])
'

[ -x "$PCREC" ] || { echo "product-emit: $PCREC not built" >&2; exit 2; }
WORK="$(mktemp -d -p "${TMPDIR:-/var/tmp}" product_emit.XXXXXX)" || exit 2
trap 'rm -rf "$WORK"' EXIT
fails=0 passes=0 nfiles=0 nblocks=0 nmatch=0
bad() { echo "FAIL: product-emit: $*"; fails=$((fails + 1)); }
ok()  { echo "PASS: product-emit: $*"; passes=$((passes + 1)); }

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
        ok "$file: $pass cases under the levers"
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
    done < <("$TIMEOUT_BIN" 60 "$PCREC" --list-source "$file" |
             awk -F'\t' '/^#section/ { exit } !/^#/ && $1 == "pattern" { print $5 "\t" $7 }')
    nblocks=$((nblocks + blocks))
    if [ "$blocks" -gt 0 ] && [ "$reached" -eq "$blocks" ]; then
        ok "$file: $reached of $blocks blocks reach '$table' on RX_ENGINE \"dfa\""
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
    ok "_match: $nmatch cells answer libpcre2's"
fi

# per-role REACH
nroles=0
while IFS='|' read -r pat table; do
    [ -n "$pat" ] || continue
    nroles=$((nroles + 1))
    if ! compile "$pat" lookaround; then bad "role '$pat': does not compile: $(head -1 "$WORK/err")"; continue; fi
    if grep -qF "$table" "$WORK/art.c"; then ok "role '$pat' carries $table"
    else bad "role '$pat' carries no $table"; fi
done <<< "$ROLES"

# K176: a dead reverse start takes the no-start exit, sanitizer-clean
SAN="-fsanitize=address,undefined -fno-sanitize-recover=all"
if ! printf 'int main(void){return 0;}\n' | "$CC" $SAN -x c - -o "$WORK/probe" 2>/dev/null; then
    echo "SKIP: product-emit: $CC cannot build $SAN; the DEADSTART cells run plain (a SEGV still fails)" >&2
    SAN=""
fi
cat > "$WORK/sdrv.c" <<'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include ART
int main(int argc, char **argv)
{
    ptrdiff_t caps[1][2];
    (void)argc;
    return rx_search((const unsigned char *)argv[1], strlen(argv[1]),
                     (size_t)atol(argv[2]), caps) < 0;
}
EOF
ndead=0 dfails0=$fails
while IFS='|' read -r subj pos pat; do
    [ -n "$pat" ] || continue
    ndead=$((ndead + 1))
    if ! compile "$pat" all; then bad "deadstart '$pat': does not compile: $(head -1 "$WORK/err")"; continue; fi
    # the marked copy: the dead-entry statement also writes K176-DEAD-ENTRY
    sed 's/^\( *if (rx_reverse_is_dead(reverse_state))\) return 0;$/\1 { fputs("K176-DEAD-ENTRY\\n", stderr); return 0; }/' \
        "$WORK/art.c" > "$WORK/mark.c"
    if ! "$CC" -O1 -g -std=gnu11 -w $SAN -DART='"art.c"' -I"$WORK" -o "$WORK/sdrv" "$WORK/sdrv.c" ||
       ! "$CC" -O1 -std=gnu11 -w -DART='"mark.c"' -I"$WORK" -o "$WORK/mdrv" "$WORK/sdrv.c"; then
        bad "deadstart '$pat': the driver does not build"; continue
    fi
    ASAN_OPTIONS=detect_leaks=0 "$TIMEOUT_BIN" 20 "$WORK/sdrv" "$subj" "$pos" 2>"$WORK/san"
    rc=$?
    if [ "$rc" -ne 0 ] || grep -qE 'runtime error|AddressSanitizer' "$WORK/san"; then
        bad "deadstart '$pat' on \"$subj\" from $pos: rc $rc $(grep -m1 -E 'runtime error|ERROR: AddressSanitizer' "$WORK/san" | cut -c1-120)"
        continue
    fi
    "$TIMEOUT_BIN" 20 "$WORK/mdrv" "$subj" "$pos" 2>"$WORK/mark" >/dev/null
    grep -q K176-DEAD-ENTRY "$WORK/mark" ||
        bad "deadstart '$pat' on \"$subj\" from $pos: the dead entry was not taken (REACH)"
done <<< "$DEADSTART"
if [ "$ndead" -gt 0 ] && [ "$fails" -eq "$dfails0" ]; then
    ok "deadstart: $ndead cells take the dead entry, sanitizer-clean${SAN:+ under ASan+UBSan}"
fi

# DEADCOST: default compiles, no levers
ncost=0 cfails0=$fails
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    ncost=$((ncost + 1))
    if ! "$TIMEOUT_BIN" 120 "$PCREC" -p rx --features all -o "$WORK/cost.c" --pattern "$pat" 2>"$WORK/err"; then
        bad "deadcost '$pat': does not compile: $(head -1 "$WORK/err")"; continue
    fi
    if ! grep -q '^#define RX_ENGINE "dfa"' "$WORK/cost.c" || ! grep -q 'rx_reverse_seed_state\[' "$WORK/cost.c"; then
        bad "deadcost '$pat': not a seeded RECOVER walk on the DFA (the row no longer reaches the site)"; continue
    fi
    grep -q 'if (rx_reverse_is_dead(reverse_state)) return 0;' "$WORK/cost.c" &&
        bad "deadcost '$pat': the default artifact carries RECOVER's dead-entry test, which no forward accept reaches"
done <<< "$DEADCOST"
if [ "$ncost" -gt 0 ] && [ "$fails" -eq "$cfails0" ]; then
    ok "deadcost: $ncost default artifacts carry no unreachable dead-entry test"
fi

if [ "$nfiles" -eq 0 ] || [ "$nblocks" -eq 0 ] || [ "$nroles" -eq 0 ] || [ "$ndead" -eq 0 ] || [ "$ncost" -eq 0 ]; then
    bad "an empty population ($nfiles files, $nblocks blocks, $nroles roles, $ndead deadstart cells, $ncost deadcost rows)"
fi
echo "product-emit: $nfiles file(s), $nblocks blocks, $nmatch _match cells, $nroles roles, $ndead deadstart cells, $ncost deadcost rows"
echo "checks passed: $passes"
echo "checks failed: $fails"
[ "$fails" -eq 0 ]
