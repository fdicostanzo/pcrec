#!/usr/bin/env bash
# tests/codegen/run_size_term.sh — [ART-SIZE] the size term's structural check
# (D84; docs/design/artifact_size_term.md §7.4 item 4).
#
# IT READS THE ARTIFACT, NEVER THE STAMP ALONE. A stamp says what the compiler
# BELIEVES it did; this check asserts the artifact agrees — the emitted body
# copy count against the stamped K, the effective caps against the flags, and
# the six `_UNROLL_K_WHY` values against the path each one names.
#
# §5 IS WHY THIS SCRIPT BUILDS A SECOND COMPILER. `cap-rescue` — the path where
# the materiality bar declines a K and a cap takes it anyway — has a NATURAL
# POPULATION OF ZERO, and because the CLI overrides are RAISE-ONLY by ruling
# (D84 ruling 1) it cannot be forced from outside either. So the branch is
# driven through a REFERENCE COMPILER built with a cap lowered at pcrec's own
# compile time. That is [ENG-ABS]'s precedent, whose overflow arm has the same
# empty natural population and builds its reference compiler the same way; the
# three constants are `#ifndef`-overridable in src/core/limits.h for this one
# consumer, and the `-D` is a BUILD-time value so the raise-only rule stays
# true for every user of a shipped pcrec.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
CC="${CC:-cc}"
WORK="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"; trap 'rm -rf "$WORK"' EXIT
# [K37] every compiler invocation below is BOUNDED. gen_timeout.sh's
# `pcrec_run` is the project's one wrapper for that, and routing through it is
# not a formality here: this script compiles deliberately large patterns
# (a nested-repeat family, a cap-rescue witness) and an unbounded call on one
# of those is exactly the hang the rule exists to stop.
. "$ROOT_DIR/tests/lib/gen_timeout.sh"
. "$ROOT_DIR/tests/lib/lib_srcs.sh"   # [MEMFN] R4a: the library's source list (src/ + memfn/src/)

pass=0; fail=0
ok()  { printf 'PASS: %s\n' "$1"; pass=$((pass+1)); }
bad() { printf 'FAIL: %s\n' "$1"; fail=$((fail+1)); }
stamp() { grep -oE "^#define RX_$1 .*" "$2" 2>/dev/null | head -1 | sed "s/^#define RX_$1 //"; }

# THE WHOLE CORPUS, NOT A PREFIX (r42 critic-sem S5). The ceiling scans below
# used `head -400`, a fixed 20 % prefix that cut at `(?:a|ab)*+` — and 10 of
# the 37 patterns the term acts on under a lowered threshold sit PAST the cut,
# so a ceiling pinned at 0 was pinned over a fifth of its own population. Same
# shape as the `m6read_samples` `head -n N` lesson. These scans are EMIT ONLY
# (no gcc), which is what makes the full population affordable.
# LC_ALL=C on the sort is K35, guarded here rather than inherited: under this
# box's ambient en_US.UTF-8 a bare `sort -u` MERGES patterns that differ only
# in punctuation — measured during r42 at 634 of 2,002 collapsed.
corpus_patterns() {
    grep -h '^pattern ' "$ROOT_DIR"/tests/*/*.rxt "$ROOT_DIR"/tests/*/*/*.rxt 2>/dev/null \
        | sed 's/^pattern //' | LC_ALL=C sort -u
}

NEST8='((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,8}(){2,3}){1,2}){2,3}'

# --- 1. the stamps exist and are UNCONDITIONAL on every VM artifact (D81) ----
pcrec_run "$PCREC" -p rx --features all -o "$WORK/plain.c" --pattern 'a(b|c)+d' 2>/dev/null
for m in UNROLL_K UNROLL_K_WHY MAX_EMIT_CODE_BYTES MAX_EMIT_BYTES; do
    if [ -n "$(stamp "$m" "$WORK/plain.c")" ]; then
        ok "RX_$m is stamped on an ordinary VM artifact (D81: unconditional)"
    else
        bad "RX_$m is MISSING on an ordinary VM artifact — a selection fact must be stamped whether or not it fired"
    fi
done

# --- 2. the WHY values, each driven through the path it names ----------------
why_is() { # pattern, extra-flags, expected
    local out="$WORK/w.c"
    # shellcheck disable=SC2086
    if ! pcrec_run "$PCREC" -p rx --features all $2 -o "$out" --pattern "$1" 2>/dev/null; then
        bad "_UNROLL_K_WHY '$3': the compile refused, so the path was never reached"; return
    fi
    local got; got="$(stamp UNROLL_K_WHY "$out" | tr -d '"')"
    [ "$got" = "$3" ] && ok "_UNROLL_K_WHY '$3' reached" \
                      || bad "_UNROLL_K_WHY expected '$3', artifact says '$got'"
}
why_is 'a(b|c)+d'  ''                 default
why_is 'a(b|c)+d'  '--unroll=4'       option
why_is 'a(b|c)+d'  '-fno-size-term'   denied
why_is "$NEST8"    ''                 size-model

# --- 3. the stamped K is the K the ARTIFACT was built at --------------------
# Read from the artifact rather than trusted: an explicit --unroll=K must
# appear as that K, and the size term's own choice must appear as its choice.
for k in 1 2 4 8; do
    pcrec_run "$PCREC" -p rx --features all --unroll=$k -o "$WORK/k.c" --pattern 'a(b|c)+d' 2>/dev/null
    got="$(stamp UNROLL_K "$WORK/k.c")"
    [ "$got" = "$k" ] && ok "--unroll=$k is stamped as $k" \
                      || bad "--unroll=$k stamped as '$got'"
done
pcrec_run "$PCREC" -p rx --features all -o "$WORK/n8.c" --pattern "$NEST8" 2>/dev/null
got="$(stamp UNROLL_K "$WORK/n8.c")"
[ "$got" = "1" ] && ok "the size term's chosen K (1) is on the artifact" \
                 || bad "the size term chose a K the artifact does not carry: '$got'"

# NEST8's K=1 rests on `X+` NEVER taking the counter rung, K=1 included: a
# one-trip counter adds two trail entries per entry to the `+`, and at K=1 that
# lowers the declared capacity below the floor (§3.3a), so the term moves to
# K=2 (lane cfcount). Asserted directly from the rung stamp, so a regression
# is named here and not only through NEST8's K; `{2,}` is the control that the
# rung still serves an unbounded repeat with a mandatory count to chunk.
rung_counter() {   # rung_counter <file.c>: is the COUNTER bit in RX_VM_RUNGS?
    local m b
    m="$(sed -n 's/^#define RX_VM_RUNGS 0x\([0-9a-f]*\)u$/\1/p' "$1")"
    b="$(sed -n 's/^#define PCREC_VM_RUNG_COUNTER *0x\([0-9a-f]*\)u$/\1/p' "${1%.c}.h" "$1" | head -1)"
    [ -n "$m" ] && [ -n "$b" ] || { echo "unreadable"; return; }
    [ $(( 0x$m & 0x$b )) -ne 0 ] && echo yes || echo no
}
for cell in 'no|(?:ab|b)+c' 'yes|(?:ab|b){2,}c'; do
    want="${cell%%|*}"; p="${cell#*|}"
    pcrec_run "$PCREC" -p rx --features all --engine=vm --unroll=1 -o "$WORK/r1.c" --pattern "$p" 2>/dev/null
    got="$(rung_counter "$WORK/r1.c")"
    [ "$got" = "$want" ] && ok "--unroll=1: '$p' takes the counter rung: $got" \
                         || bad "--unroll=1: '$p' takes the counter rung: '$got', expected $want"
done

# --- 3c. an attempt stopped for its SIZE is answered by the ladder (limits.md
# 8.1p5, 8.4p1c; K151, K196) ------------------------------------------------
# EARLY_OK's default attempt (K=8) passes three times the code cap, so it is
# refused from a lower bound before it is measured; the ladder must still run
# and ship K=1. EARLY_NO's passes the VM-node limit, a size limit too.
EARLY_OK='(?:(?:(?:(?:(a|ab){0,9}c|y){0,9}d|y){0,9}e|y){0,9}f|y)'
EARLY_NO='(?:(?:(?:(?:(?:(a|ab){0,9}c|y){0,9}d|y){0,9}e|y){0,9}f|y){0,9}g|y)'
pcrec_run "$PCREC" -p rx --features all --unroll=8 -o "$WORK/e8.c" --pattern "$EARLY_OK" 2>"$WORK/e8.err"
case "$(cat "$WORK/e8.err")" in
    *"at least "*"bytes of emitted code"*) ok "early stop: the witness's K=8 attempt is refused from a lower bound" ;;
    *) bad "early stop: the witness's K=8 attempt is not refused early, so the two cells below test nothing: $(head -c 200 "$WORK/e8.err")" ;;
esac
if pcrec_run "$PCREC" -p rx --features all -o "$WORK/eok.c" --pattern "$EARLY_OK" 2>"$WORK/eok.err"; then
    [ "$(stamp UNROLL_K "$WORK/eok.c")" = 1 ] && ok "early stop: the ladder still runs and ships K=1" \
        || bad "early stop: the witness shipped K=$(stamp UNROLL_K "$WORK/eok.c"), expected 1"
else
    bad "early stop: a pattern the unroll ladder fits is refused: $(head -c 200 "$WORK/eok.err")"
fi
# stop_k LABEL WANT-K PATTERN [flags]: --engine=vm ships K by the size term
stop_k() {
    local l="$1" want="$2" p="$3"; shift 3
    if ! pcrec_run "$PCREC" -p rx --features all --engine=vm "$@" -o "$WORK/sk.c" --pattern "$p" 2>"$WORK/sk.err"; then
        bad "$l: refused: $(head -c 200 "$WORK/sk.err")"; return
    fi
    local k w; k="$(stamp UNROLL_K "$WORK/sk.c")"; w="$(stamp UNROLL_K_WHY "$WORK/sk.c" | tr -d '"')"
    [ "$k/$w" = "$want/size-model" ] && ok "$l: ships K=$k, size-model" || bad "$l: ships K=$k, $w, expected K=$want, size-model"
}
pcrec_run "$PCREC" -p rx --features all --engine=vm --unroll=8 --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000 -o "$WORK/e8.c" --pattern "$EARLY_NO" 2>"$WORK/e8.err"
grep -q 'VM exceeds' "$WORK/e8.err" && ok "node stop: the witness's K=8 attempt passes the VM-node limit, whatever the byte limits" \
    || bad "node stop: the witness's K=8 attempt does not pass the VM-node limit, so the next cell tests nothing: $(head -c 200 "$WORK/e8.err")"
stop_k "node stop: the unroll ladder answers it" 1 "$EARLY_NO" --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000
stop_k "early stop: the ladder answers the same pattern at the default limits" 1 "$EARLY_NO"
# THE DECLARED CAPACITY OF A STOPPED DEFAULT still holds every smaller K to it
# (r290 F5, F1). It is published before the attempt can stop. Taken as one, the
# first ships K=1, which declares less than K=8 does. The ring's
# default attempt has no sizes: read as sizes of zero it would never lose.
stop_k "a stopped default's capacity is the floor" 2 '(?:(?:(?:(a)|abc){26}c){14}+|y){15}'
stop_k "a stopped default is no candidate" 1 '(?:((?:(?:(?:(?:a(?>b|cb)d|e){12}f){3}g){20}h){0,14}i(?2)?)(a(?3)?)(a(?4)?)(a(?5)?)(a(?1)?)){0}x(?1)'
# ...and where no K that fits declares as much, the pattern is refused rather
# than shipped with less.
CAPREF='(?:(?:(?:(?:a|b){0,17}?c){9}|y){12}?){12}+needle'
if pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORK/cr.c" --pattern "$CAPREF" 2>"$WORK/cr.err"; then
    bad "capacity floor: '$CAPREF' ships K=$(stamp UNROLL_K "$WORK/cr.c"), which declares less than its stopped default"
else
    ok "capacity floor: a pattern whose fitting K all declare less than its stopped default is refused"
fi
pcrec_run "$PCREC" -p rx --features all --engine=vm --unroll=1 -o "$WORK/cr.c" --pattern "$CAPREF" 2>/dev/null \
    && ok "capacity floor: the same pattern compiles at an explicit --unroll=1, so only the floor refuses it" \
    || bad "capacity floor: the witness does not compile at --unroll=1 either, so the cell above tests nothing"

# UNDER --size-cap=refuse (limits.md 8.4p3) a default attempt past the VM-node
# limit is refused, though a byte limit would stop it first; one that is over on
# bytes alone keeps the size term's choice (r294 F3).
NEST41='((((((a|b){41}){41}){41}){41}){41}){41}'
if pcrec_run "$PCREC" -p rx --features all --size-cap=refuse -o "$WORK/nr.c" --pattern "$NEST41" 2>"$WORK/nr.err"; then
    bad "refuse, nodes: six nested {41} ship K=$(stamp UNROLL_K "$WORK/nr.c") under --size-cap=refuse, though the default factor passes the VM-node limit"
elif grep -q 'too large (VM exceeds' "$WORK/nr.err"; then
    ok "refuse, nodes: six nested {41} are refused for the VM-node limit under --size-cap=refuse"
else
    bad "refuse, nodes: six nested {41} are refused under --size-cap=refuse, but not for the VM-node limit: $(head -c 200 "$WORK/nr.err")"
fi
stop_k "refuse, nodes: without the switch the same pattern ships" 1 "$NEST41"
pcrec_run "$PCREC" -p rx --features all --engine=vm --unroll=8 --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000 -o "$WORK/e8.c" --pattern "$EARLY_OK" 2>"$WORK/e8.err" \
    && ok "refuse, bytes: the witness's K=8 program is within the VM-node limit" \
    || bad "refuse, bytes: the witness's K=8 program does not compile with the byte limits lifted, so the next cell tests nothing: $(head -c 200 "$WORK/e8.err")"
stop_k "refuse, bytes: the size term's choice stands under --size-cap=refuse" 1 "$EARLY_OK" --size-cap=refuse

# CAPACITIES THAT STOP INSTEAD OF WRAPPING (r294 F1). The counts of these nests
# multiply past 2^63; a wrapped product declared one frame, and the matcher
# gave up on the shortest subjects. Spans: libpcre2 on the equivalent
# `(?:a|bc)(?:x?(?:a|bc))*x?z`, since it refuses these counts itself.
for w in '4096 6' '65535 4' '60000 5'; do
    read -r n d <<< "$w"; p='(?:(?:a|bc)x?)'
    for ((i = 1; i < d; i++)); do p="(?:$p{1,$n})"; done
    p="$p{1,$n}z"; got=""
    if pcrec_run "$PCREC" -p rx --features all --engine=vm --emit-main -o "$WORK/wrap.c" --pattern "$p" 2>"$WORK/wrap.err" \
        && $CC -O0 -w -o "$WORK/wrap" "$WORK/wrap.c" 2>>"$WORK/wrap.err"; then
        for s in abcz aaaxbcbcz aaaaaaaaaaaaaaaaaaaaaaaaz aab; do got="$got$("$TIMEOUT_BIN" 20 "$WORK/wrap" "$s");"; done
    fi
    [ "$got" = "match 0 4;match 0 9;match 0 25;nomatch;" ] && ok "capacities: $d nested {1,$n} match short subjects" \
        || bad "capacities: $d nested {1,$n}: '$got' (frame_capacity $(sed -n 's/^ *\.frame_capacity = \([0-9]*\),$/\1/p' "$WORK/wrap.c")), expected four answers and no give-up: $(head -c 200 "$WORK/wrap.err")"
done

# THE ISLANDS OF A REPEATED BODY are weighed once a copy, their chains too (r294
# F12). An artifact gives up its islands only where the chains would fit the
# code limit instead; with the chains weighed once in all, this one gave them up
# for chains that do not fit, and shipped at 1.7 times the size.
ISLREP="(?:(?:$(python3 -I -c 'import random,string
random.seed(12)
print("|".join("".join(random.choice(string.ascii_lowercase) for _ in range(8)) for _ in range(150)))'))Z|y(q)){30}"
if pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORK/ir.c" --pattern "$ISLREP" 2>"$WORK/ir.err"; then
    n="$(sed -n 's/^#define RX_VM_ALT_ISLANDS \([0-9]*\)$/\1/p' "$WORK/ir.c")"
    [ "${n:-0}" = 1 ] && ok "islands: a repeated body's chains are weighed once a copy, so its island is kept" \
        || bad "islands: a repeated body stamps ${n:-0} islands, expected 1 ($(wc -c < "$WORK/ir.c") bytes): its copies were not all weighed"
else
    bad "islands: the repeated body does not compile: $(head -c 200 "$WORK/ir.err")"
fi

# A DROP ROW AFTER AN EARLY STOP (r274 F1, F6). Every row also restarts the
# ladder, so a row that is not asked after a stop loses the K that fits only
# without its bytes. The witness's code limit lies between the K=1 sizes with
# and without the row's bytes; both are read here from two refusals, so the
# window follows the emitted text. K=8 is far past three times that limit.
# early_row LABEL COMPILER PATTERN NOTE CAP -- NOTE is the drop note's phrase.
k1_code() {   # k1_code COMPILER PATTERN [flags]: the code size at K=1, read from its refusal
    local b="$1" p="$2"; shift 2
    pcrec_run "$b" -p rx --features all --engine=vm --size-cap=refuse --unroll=1 "$@" -o "$WORK/k1.c" --pattern "$p" 2>&1 \
        | sed -n 's/.*pattern too large: \([0-9][0-9]*\) bytes of emitted code.*/\1/p' | head -1
}
early_row() {
    local l="$1" b="$2" p="$3" note="$4" cap="$5"
    pcrec_run "$b" -p rx --features all --engine=vm --unroll=8 --max-emit-code-bytes="$cap" -o "$WORK/er8.c" --pattern "$p" 2>"$WORK/er8.err"
    grep -qE 'too large(: at least | \(VM exceeds)' "$WORK/er8.err" \
        || { bad "$l: the K=8 attempt is not stopped early at the limit $cap, so the cell tests nothing: $(head -c 160 "$WORK/er8.err")"; return; }
    if ! pcrec_run "$b" -p rx --features all --engine=vm --max-emit-code-bytes="$cap" -o "$WORK/er.c" --pattern "$p" 2>"$WORK/er.err"; then
        bad "$l: REFUSED at --max-emit-code-bytes=$cap, where K=1 fits once the row fires: $(grep -m1 'too large' "$WORK/er.err" | cut -c1-120)"
    elif [ "$(stamp UNROLL_K "$WORK/er.c")" != 1 ] || [ "$(grep -c "dropped $note" "$WORK/er.err")" != 1 ]; then
        bad "$l: shipped K=$(stamp UNROLL_K "$WORK/er.c") with $(grep -c "dropped $note" "$WORK/er.err") notes for '$note', expected K=1 and one"
    else
        ok "$l: the row fires after an early stop and K=1 ships (limit $cap)"
    fi
}
handoff_row() {   # handoff_row LABEL COMPILER-VARIABLE PATTERN
    local with without b="${!2}"
    with="$(k1_code "$b" "$3")"; without="$(k1_code "$b" "$3" -fno-req-handoff)"
    if [ -z "$with" ] || [ -z "$without" ] || [ $((with - without)) -lt 20 ]; then
        bad "$1: no window: K=1 is '$with' code bytes with the handoff and '$without' without"
    else
        early_row "$1" "$b" "$3" "the VM's required-run handoff" $(( (with + without) / 2 ))
    fi
}
handoff_row "early stop, handoff row" PCREC "((((((a|b){17}){17}){17}){17}){17})$(printf '(?:a|bc)d%.0s' $(seq 600))needle"
# ...and after a stop at the NODE limit, when a smaller K got past it and failed
# on bytes: the row still helps there, and only there (r294 F2, F10;
# run_fallback_table.sh `seq-nodes` is the other half).
handoff_row "node stop, handoff row" PCREC "(((((((((a|b){17}){17}){17}){17}){17}){17}){17}){17})$(printf '(?:a|bc)d%.0s' $(seq 600))needle"

# r274 F2: the analysis note belongs to the compile, not to each of its attempts
NOTE2='(((((a|b){17}){17}){17}){17}){17}'
pcrec_run "$PCREC" -p rx --features all --engine=vm -e utf8 --unroll=8 -o "$WORK/n2.c" --pattern "$NOTE2" 2>"$WORK/n28.err"
pcrec_run "$PCREC" -p rx --features all --engine=vm -e utf8 --analysis default -o "$WORK/n2.c" --pattern "$NOTE2" 2>"$WORK/n2.err"; n2rc=$?
n2n="$(grep -c "analysis 'default' declares no query" "$WORK/n2.err")"
if ! grep -q 'too large: at least ' "$WORK/n28.err"; then
    bad "early stop: the note witness's K=8 attempt is not stopped early, so its note count tests nothing"
elif [ "$n2rc" -eq 0 ] && [ "$n2n" = 1 ]; then ok "early stop: a compile of several attempts prints the analysis note once"
else bad "early stop: the note witness ended rc $n2rc with $n2n analysis notes, expected rc 0 and one"
fi

# --- 3d. COUNTS OF 2 TO 7 (K207; limits.md 8.4p1d) -------------------------
# No repeat below has a counter loop at K=8, so the size term never weighed
# them and each was refused, though K=1 fits. One witness for each refusal a
# smaller factor can answer.
nest() {   # nest BODY QUANTIFIER DEPTH
    local b="$1" i; for ((i = 0; i < $3; i++)); do b="(?:$b)$2"; done; printf '%s' "$b"
}
NOLIM=(--max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000)
# site LABEL REFUSAL-RE PATTERN [flags]: refused at the default factor by the
# limit REFUSAL-RE names; shipped at K=1 by default; and where the ladder may
# not run, refused by text that names --unroll=1.
site() {
    local l="$1" re="$2" p="$3" f k; shift 3
    # Without --size-cap=refuse a refusal is asked at up to four --tune positions.
    if PCRECTIMEOUT="${PCRECTIMEOUT:-80}" pcrec_run "$PCREC" -p rx --features all "$@" --unroll=8 -o "$WORK/s8.c" --pattern "$p" 2>"$WORK/s8.err" \
        || ! grep -qE "too large$re" "$WORK/s8.err"; then
        bad "$l: K=8 is not refused by the limit this cell is about: $(head -c 200 "$WORK/s8.err")"; return
    fi
    if ! pcrec_run "$PCREC" -p rx --features all "$@" -o "$WORK/s.c" --pattern "$p" 2>"$WORK/s.err"; then
        bad "$l: refused by default, though a smaller factor fits: $(head -c 200 "$WORK/s.err")"; return
    fi
    k="$(stamp UNROLL_K "$WORK/s.c")/$(stamp UNROLL_K_WHY "$WORK/s.c" | tr -d '"')"
    [ "$k" = 1/size-model ] && ok "$l: ships at K=1, size-model" || bad "$l: ships as $k, expected 1/size-model"
    for f in ${NO_LADDER:---size-cap=refuse -fno-size-term --unroll=8}; do
        if PCRECTIMEOUT="${PCRECTIMEOUT:-80}" pcrec_run "$PCREC" -p rx --features all "$@" "$f" -o "$WORK/s.c" --pattern "$p" 2>"$WORK/s.err"; then
            bad "$l, $f: ships K=$(stamp UNROLL_K "$WORK/s.c"), expected a refusal"
        elif grep -qE "too large$re.*try --unroll=1[^0-9]" "$WORK/s.err"; then
            ok "$l, $f: refused, and the text names --unroll=1"
        else
            bad "$l, $f: the refusal does not name --unroll=1: $(head -c 300 "$WORK/s.err")"
        fi
    done
}
S7X5="$(nest 'ab|c' '{7}' 5)"
site "small counts, code bytes, stopped"  ': at least [0-9]+ bytes of emitted code' "$S7X5"
site "small counts, code bytes, complete" ': [0-9]+ bytes of emitted code' '(((?:(?:(?:a|bc)d|y){7}){6}+){5}){2}'
site "small counts, source bytes"  ': at least [0-9]+ bytes of emitted C source' "$S7X5" --max-emit-code-bytes=4000000000
site "small counts, VM nodes"      ' \(VM exceeds' "$(nest 'ab|c' '{7}' 6)" "${NOLIM[@]}"
site "small counts, replication product" ': nested bounded repeats would replicate' "$(nest 'ab|c' '{7}' 7)"
site "small counts, captures"      ': at least [0-9]+ bytes of emitted code' "$(nest '(a)|bc' '{5}' 5)" --engine=vm
site "small counts, open ends"     ': at least [0-9]+ bytes of emitted code' "$(nest 'ab|c' '{3,}' 7)"
site "small counts, in a lookahead" ': at least [0-9]+ bytes of emitted code' "(?=$S7X5)."
# A DFA that a size limit declined leaves its own sizes behind; the ladder must
# not read them as the stopped VM attempt's. (Under --size-cap=refuse the DFA is
# not declined, so that refusal is the DFA's and names no factor.)
NO_LADDER="-fno-size-term --unroll=8" site "small counts, after a DFA declined for size" ': at least [0-9]+ bytes of emitted code' "(?:$(nest 'ab|c' '{7}' 4)){5}" \
    --max-dfa-states-goto=100000 --max-auto-dfa-elems=400000000 --max-subset-elems=400000000
# Read as the VM's, those sizes are over the source limit by text no factor
# shrinks: the drop rows then take what the ladder alone would have fitted.
pcrec_run "$PCREC" -p rx --features all --max-dfa-states-goto=100000 --max-auto-dfa-elems=400000000 --max-subset-elems=400000000 \
    -o "$WORK/s.c" --pattern "(?:$(nest 'ab|c' '{7}' 4)){5}" 2>"$WORK/s.err"
if ! grep -q 'dropped the DFA engine' "$WORK/s.err"; then
    bad "small counts, after a DFA declined for size: no DFA was declined, so this cell tests nothing: $(head -c 200 "$WORK/s.err")"
elif grep -q "dropped the VM" "$WORK/s.err"; then
    bad "small counts, after a DFA declined for size: a VM part was dropped too: $(grep -m1 'dropped the VM' "$WORK/s.err" | cut -c1-300)"
else
    ok "small counts, after a DFA declined for size: nothing of the VM is dropped"
fi

# the answer at 7^7 = 823,543 copies, and one short of it. libpcre2 answers the
# same on the nest written as calls, which it does not copy. (A subject this
# long is past one argument's limit, so not through --emit-main.)
cat > "$WORK/s77main.c" <<'EOC'
#include "s77.c"
#include <stdio.h>
#include <string.h>
static unsigned char s[823543];
int main(void)
{
    ptrdiff_t c[RX_NCAPS][2] = {{0}};
    memset(s, 'c', sizeof s);
    int r = rx_search(s, sizeof s, 0, c);
    printf("%d %td-%td;", r, c[0][0], c[0][1]);
    printf("%d", rx_search(s, sizeof s - 1, 0, c));
    return 0;
}
EOC
got=""
pcrec_run "$PCREC" -p rx -o "$WORK/s77.c" --pattern "$(nest 'ab|c' '{7}' 7)" 2>"$WORK/s77.err" \
    && $CC -O1 -w -o "$WORK/s77" "$WORK/s77main.c" 2>>"$WORK/s77.err" && got="$("$TIMEOUT_BIN" 20 "$WORK/s77")"
[ "$got" = "1 0-823543;0" ] && ok "small counts: seven nested {7} match 823543 repetitions and not one fewer" \
    || bad "small counts: seven nested {7}: '$got', expected '1 0-823543;0': $(head -c 200 "$WORK/s77.err")"

# A PATTERN ANOTHER RUNG FITS KEEPS THE DEFAULT FACTOR: the ladder is asked
# last there, so what compiled before K207 is byte for byte what it was.
KEEPK="($(python3 -I -c 'import random,string
random.seed(11)
print("|".join("".join(random.choice(string.ascii_lowercase) for _ in range(8)) for _ in range(400)))')){3}\\d+"
if ! pcrec_run "$PCREC" -p rx --features all -o "$WORK/kk.c" --pattern "$KEEPK" 2>"$WORK/kk.err"; then
    bad "small counts, kept factor: refused: $(head -c 200 "$WORK/kk.err")"
elif [ "$(stamp UNROLL_K "$WORK/kk.c")" = 8 ] && grep -q "dropped the VM's alternation islands" "$WORK/kk.err"; then
    ok "small counts, kept factor: a pattern the drop rows fit ships at K=8"
else
    bad "small counts, kept factor: ships K=$(stamp UNROLL_K "$WORK/kk.c"), expected 8 with its islands dropped"
fi

# THE LATE LADDER STARTS FROM THE STATE THE DEFAULT ATTEMPT HAD (r304 UNROLL-2).
# The drop rows tried before it leave deny flags behind; a rung compiled under
# them is not the program the final attempt compiles, and the identity control
# at the end of the ladder is an internal error. (S5067.)
WORDS="$(python3 -I -c 'import random,string
random.seed(1)
b="|".join("".join(random.choice(string.ascii_lowercase) for _ in range(8)) for _ in range(30))
for _ in range(4): b="(?:"+b+"){3}"
print(b+"\\d+needle")')"
if ! pcrec_run "$PCREC" -p rx --features all -o "$WORK/wn.c" --pattern "$WORDS" 2>"$WORK/wn.err"; then
    bad "small counts, dropped parts come back: refused: $(head -c 300 "$WORK/wn.err")"
else
    k="$(stamp UNROLL_K "$WORK/wn.c") $(stamp UNROLL_K_WHY "$WORK/wn.c") $(stamp REQ_HANDOFF "$WORK/wn.c")"
    [ "$k" = '1 "size-model" "0"' ] && ok "small counts, dropped parts come back: 30 words in four {3} ship at K=1 with their handoff" \
        || bad "small counts, dropped parts come back: ships as $k, expected 1 \"size-model\" \"0\""
fi

# WHAT A REFUSAL ADVISES IS TRUE (limits.md 8.4p4).
# advice LABEL PATTERN WANT [flags]: refused; the options its text names are
# WANT (`-`: none); and the pattern compiles with the factor alone, and with
# the named limits raised alone.
advice() {
    local l="$1" p="$2" want="$3" got o alt; local -a rest=() raise=() unroll=(); shift 3
    if pcrec_run "$PCREC" -p rx --features all "$@" -o "$WORK/a.c" --pattern "$p" 2>"$WORK/a.err"; then
        bad "$l: compiles (K=$(stamp UNROLL_K "$WORK/a.c")), expected a refusal"; return
    fi
    got="$(grep 'too large' "$WORK/a.err" | grep -oE -e '--(unroll=[0-9]+|max-[a-z-]+[a-z])' | tr '\n' ' ')"; got="${got% }"
    [ "${got:--}" = "$want" ] || { bad "$l: names '${got:--}', expected '$want': $(head -c 400 "$WORK/a.err")"; return; }
    [ "$want" = - ] && { ok "$l: refused, and no option is named"; return; }
    for o in $got; do
        case "$o" in --max-*) raise+=("$o=4000000000") ;; *) unroll+=("$o") ;; esac
    done
    for o in "$@"; do case "$o" in --unroll=*) ;; *) rest+=("$o") ;; esac; done
    for alt in unroll raise; do
        local -n opts="$alt"; [ "${#opts[@]}" -gt 0 ] || continue
        pcrec_run "$PCREC" -p rx --features all "${rest[@]}" "${opts[@]}" -o "$WORK/a.c" --pattern "$p" 2>"$WORK/a.err" \
            && ok "$l: names ${opts[*]}, and with it the pattern compiles" \
            || bad "$l: names ${opts[*]}, and with it the pattern is still refused: $(head -c 200 "$WORK/a.err")"
    done
}
advice "advice, no factor fits"          "$(nest 'ab|c' '{1,2}' 20)" -
advice "advice, a byte limit"            "$(nest 'ab|c' '{2,}' 11)" '--max-emit-code-bytes --max-emit-bytes'
advice "advice, --unroll=1 tried and too big" "$(nest 'ab|c' '{2,}' 11)" - --size-cap=refuse
advice "advice, less declared capacity"  "$CAPREF" '--unroll=4 --max-emit-code-bytes --max-emit-bytes' --engine=vm
advice "advice, past the node limit too" "$(nest 'ab|c' '{7}' 6)" --unroll=1 --engine=vm --unroll=8
advice "advice, after the late ladder"   "$(nest '(ab|c)' '{3,}' 5)q" '--unroll=1 --max-emit-code-bytes --max-emit-bytes'
advice "advice, one repeat's own copies" '((a)|ab){90}c' --unroll=1 --engine=vm --unroll=100

# --- 4. the effective caps follow the flags --------------------------------
pcrec_run "$PCREC" -p rx --features all -o "$WORK/c1.c" --pattern 'a(b|c)+d' 2>/dev/null
[ "$(stamp MAX_EMIT_BYTES "$WORK/c1.c")" = "1000000" ] \
    && ok "the default total cap is stamped" || bad "default total cap stamp wrong"
pcrec_run "$PCREC" -p rx --features all --max-emit-bytes=4000000 -o "$WORK/c2.c" --pattern 'a(b|c)+d' 2>/dev/null
[ "$(stamp MAX_EMIT_BYTES "$WORK/c2.c")" = "4000000" ] \
    && ok "a raised total cap is stamped as the EFFECTIVE value" \
    || bad "a raised cap is not reflected in the stamp"
if pcrec_run "$PCREC" -p rx --max-emit-bytes=400000 -o "$WORK/c3.c" --pattern 'a' 2>/dev/null; then
    bad "--max-emit-bytes accepted a value BELOW the default; raise-only is what stops these being used to manufacture a refusal"
else
    ok "--max-emit-bytes is raise-only (a below-default value is refused)"
fi

# --- 4b. the TOTAL cap's stamp is on BOTH ENGINES -------------------------
# The total-bytes cap applies to whatever was emitted, not to one engine, so by
# D81 a DFA artifact must say which limit it was built under too. This cell
# exists because the emitter did NOT do that until the delivery size_diff
# caught it — `match_api.md` §6.3 and `limits.md` §8 both already claimed it,
# which is a spec/implementation divergence no check could see. Asserted on an
# artifact that is DFA by construction, and the VM-only stamps asserted ABSENT
# there in the same breath, so a future "stamp everything everywhere" change
# fails here rather than silently making `_UNROLL_K` meaningless on an engine
# with no counter rung.
pcrec_run "$PCREC" -p rx --features all -o "$WORK/dfa.c" --pattern 'abc' 2>/dev/null
if [ "$(stamp ENGINE "$WORK/dfa.c" | tr -d '"')" != "dfa" ]; then
    bad "the DFA-stamp cell's own pattern no longer selects the DFA engine — the cell is vacuous until its pattern is re-chosen"
else
    [ -n "$(stamp MAX_EMIT_BYTES "$WORK/dfa.c")" ] \
        && ok "RX_MAX_EMIT_BYTES is stamped on a DFA artifact (the total cap applies to both engines)" \
        || bad "RX_MAX_EMIT_BYTES is MISSING on a DFA artifact, but the cap applies to it and the spec says so"
    if [ -z "$(stamp UNROLL_K "$WORK/dfa.c")" ] && [ -z "$(stamp MAX_EMIT_CODE_BYTES "$WORK/dfa.c")" ]; then
        ok "the VM-only size stamps are ABSENT on a DFA artifact (no counter rung, so no K to report)"
    else
        bad "a VM-only size stamp appears on a DFA artifact — _UNROLL_K on an engine with no counter rung is a fact about nothing"
    fi
fi

# --- 5. cap-rescue, through a reference compiler with a LOWERED cap ---------
REF="$WORK/pcrec_lowcap"
srcs=$(pcrec_lib_srcs "$ROOT_DIR" | tr '\n' ' ')
# shellcheck disable=SC2086
# BOTH constants move, and that is not belt-and-braces. The size term's
# threshold gates on CODE bytes, so lowering only the cap gives a compiler in
# which the ladder never runs on the witness (its code is under the shipped
# 120,000 threshold) and the pattern simply refuses at K=8. The rescue needs
# the ladder to RUN and then be OVERRULED, which is threshold below the
# witness's code AND cap between two of its ladder rungs.
#
# [OPT-4] 2026-08-29 — THE WITNESS CHANGED, AND WHY IT HAD TO. This cell used
# `((a)|ab){0,2047}c` against a 30,000 cap. That pattern is one of the 23 whose
# hybrid prefilter [OPT-4] rebuilds from the count-collapsed language, so its
# artifact shrank at every K and the cell's whole calibration went with it: at
# the new sizes the size model's own bar TAKES the rung (K1/K8 = 0.625, far
# under the materiality constant), so `_UNROLL_K_WHY` reads `size-model` and
# the cap is never asked. There is no threshold that restores `cap-rescue` for
# that pattern — the bar takes it at every one.
#
# The new witness is `(?:aa|a){8,12}+b`, chosen so this cell stops being
# COUPLED to the prefilter-language axis at all: it stamps
# `RX_VM_PREFILTER_LANG "exact"` (`exact nfa 55 <= 128`), i.e. it sits below
# [OPT-4]'s knee and its size cannot move when that knee or that lowering
# changes. Picking a witness that the axis under some other row's control
# cannot reach is the durable fix; re-deriving the constants against a
# collapsed pattern would only have deferred this.
#
# It is deliberately the SAME pattern §9's materiality cell pins as the one the
# bar DECLINES, and that makes the story here coherent rather than coincidental:
# this cell's claim is literally "the bar declined this K; the lowered cap took
# it anyway", so the two cells are the two halves of one witness's path. The
# ladder is { 6, 4, 3, 2, 1 } and this pattern's code is NON-MONOTONIC in K
# (K=6 is 35,427 B, LARGER than K=8's 35,157), which is what makes the
# largest-fitting assertion below bite: at a 31,000 cap the walk rejects 6 and
# takes 4 (30,347 B), and a ladder walked in the wrong direction would land on
# 1 (28,502 B) while still being "different from the default".
#
# RE-CALIBRATED 31,000 -> 31,500, 2026-09-27 ([FINDINGS] B1, abi 39 -> 40):
# every artifact grew by 385 bytes of code as the size model measures it (the
# `<PREFIX>_FINDINGS` line and the rx_info initializer, 111 in the `.c`, plus
# the struct's appended `findings` member and its essential doc-comment in the
# ABI block), which put K=4 at 31,068 B, just OVER the old cap, so the ladder
# correctly took K=2. Re-measured on this reference build: K=6 36,149, K=4
# 31,068, K=3 31,953, K=2 29,838. At 31,500 the shape is the one this cell
# exists for again: 6 and 3 do not fit, 4 does and is the largest that does,
# and 2 fits too, so the wrong-direction walk is still distinguishable.
#
# RE-MEASURED, NOT RE-CALIBRATED, 2026-09-30 ([OPT-HYB-RESEED], abi 46 -> 47,
# lane reseedfix after r1 panel chk F1). The witness is a CLAMPED
# over-approximating hybrid (the possessive's cut is erased from its
# prefilter), and lane reseed's first cut gave every such hybrid the adaptive
# retry text: +569 B, which put K=4 at ~31,640 and the ladder took K=2. The
# fix shrank that text and kept clamped hybrids on today's retry (the
# `clamped` row, tuning.md §2.35), so the witness gains only its
# `RX_VM_RESEED` stamp. Re-measured on this reference build (code bytes, .c
# plus .h, the size model's own measure): K=6 36,211, K=4 31,130, K=3
# 32,015, K=2 29,900 — every rung +62 against the B1 figures. 31,500 still
# gives the shape this cell exists for (6 and 3 do not fit, 4 does and is
# the largest that does, 2 fits too), so the cap does not move.
#
# RE-CALIBRATED 31,500 -> 31,900, 2026-09-30 ([UTF-VALID], abi 49 -> 50, lane
# uvbuild): every artifact gains `<prefix>_valid_upto` (declaration and
# definition), its `.c`-only `<prefix>_VALID_LB` macro, the
# `<PREFIX>_UTF_CHECK` stamp and `#define PCREC_ERR_UTF (-9)` in the ABI
# block — K-invariant, +425 B of code on this witness at every rung, which
# put K=4 at 31,555, just over the old cap, so the ladder correctly took K=2.
# MEASURED on this reference build by bisecting the cap (the largest cap at
# which the rescue still takes K=2 is 31,554): K=4 31,555; the other rungs
# move by the same K-invariant +425 (K=6 36,636, K=3 32,440, K=2 30,325). At
# 31,900 the shape is this cell's again: 6 and 3 do not fit, 4 does and is
# the largest that does, and 2 fits too.
#
# RE-CALIBRATED 31,900 -> 32,300, 2026-10-06 ([MEMFN] R4a′ on the merged
# tree, lane memfnbump; the abi 62 -> 63 event). Every artifact gained the
# kit's two stamp lines after `RX_RUN_WORDS` (+61 B of code here: FORMS +30,
# LIBC "memchr" +31), and the every-artifact stamps since [UTF-VALID]
# (RUN_WORDS, REQ_HANDOFF, VM_START_SCAN) had already used up all but 54 B
# of the old cap's headroom: K=4 sat at 31,846 on main 57db5152 and now sits
# at 31,907, just over, so the ladder correctly took K=2. MEASURED on this
# reference build by bisecting the cap (the largest cap at which the rescue
# still takes K=2 is 31,906): K=4 31,907; the other rungs, read through
# `--unroll=K --warn-emit-bytes=1`'s "N of code" on the default build (which
# reads K=4 at 31,902, 5 B under the ladder's own text) and corrected by the
# same +5: K=6 ~36,988, K=3 ~32,792, K=2 ~30,677. At 32,300 (verified: K=4
# taken) the shape is this cell's again, with ~390 B of headroom for the next
# every-artifact stamp and ~490 B under K=3: 6 and 3 do not fit, 4 does and
# is the largest that does, and 2 fits too.
#
# RE-CALIBRATED 32,300 -> 33,200, 2026-10-11 ([REQ-HANDOFF-L1], lane
# rlhbuild; the abi 74 -> 75 event). The witness's `b` is now a BYTE landmark
# the hybrid's first prefilter call is handed off from (`RX_REQ_HANDOFF "24"`),
# and its one-byte gate keeps its position through the kit's generic ASSIGN
# loop in place of the discard `memchr`: +571 B of code at every K. Read
# through `--unroll=K --warn-emit-bytes=1` on the default build (base / now):
# K=6 37,311 / 37,882, K=4 32,230 / 32,801, K=3 33,115 / 33,686, K=2 31,000 /
# 31,571 (K=4 already sat 70 B under 32,300 on main 48343196). At 33,200 the
# shape is this cell's again: 6 and 3 do not fit, 4 does (~400 B headroom)
# and is the largest that does, and 2 fits too.
# RE-CALIBRATED 33,200 -> 35,015, 2026-10-29 ([K134], lane trailgc3, abi 93).
# The trail checkpoint's compaction routine adds a FIXED 1,815 B of code to
# every artifact whose program carries a checkpoint (measured: the same +1,815
# on three unrelated lowsize witnesses), so every rung moves by it: K=6 ~39,697,
# K=4 ~34,616, K=3 ~35,501, K=2 ~33,386. The cap moves by the same 1,815, which
# restores this cell's shape exactly (6 and 3 do not fit, 4 does with ~400 B
# headroom and is the largest that does, 2 fits too).
if $CC -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
       -DPCREC_SIZE_TERM_THRESHOLD=20000 \
       -DPCREC_MAX_VM_EMIT_CODE_BYTES=35015 \
       -o "$REF" "$ROOT_DIR/cli/main.c" $srcs 2>"$WORK/ref.err"; then
    ok "reference compiler built with the threshold at 20000 and the code cap at 35015"
    RESCUE='(?:aa|a){8,12}+b'
    if "$REF" -p rx --features all -o "$WORK/r.c" --pattern "$RESCUE" 2>/dev/null; then
        got="$(stamp UNROLL_K_WHY "$WORK/r.c" | tr -d '"')"
        [ "$got" = "cap-rescue" ] \
            && ok "_UNROLL_K_WHY 'cap-rescue' reached (the bar declined this K; the lowered cap took it anyway)" \
            || bad "_UNROLL_K_WHY expected 'cap-rescue' under the lowered cap, got '$got'"
        # ANSWER IDENTITY: the restarted artifact must answer as the default build does
        pcrec_run "$PCREC" -p rx --features all -o "$WORK/d.c" --pattern "$RESCUE" 2>/dev/null
        rk="$(stamp UNROLL_K "$WORK/r.c")"; dk="$(stamp UNROLL_K "$WORK/d.c")"
        if [ "$rk" != "$dk" ]; then
            ok "the rescue chose a different K ($rk) from the default build ($dk) — the arms are not vacuously equal"
        else
            bad "the rescue and the default build chose the same K ($rk); this cell proves nothing"
        fi
        # THE RESCUE MUST TAKE THE LARGEST FITTING K, PINNED (r42 critic-sem
        # S2). "different from the default" was too weak a claim: the loop
        # walked the ladder in the wrong direction for a release, taking the
        # SMALLEST fitting K (1) where 3 and 2 both fit, and this cell stayed
        # green throughout because 1 != 8. A rescue gives up as little
        # throughput as it can or it is not the rescue the design describes.
        if [ "$rk" = "4" ]; then
            ok "the rescue took the LARGEST fitting K (4) — not merely a different one"
        else
            bad "the rescue took K=$rk; under this reference build the ladder's rung 6 does NOT fit (~39,697 B against the 35,015 cap) and rung 4 does (~34,616 B, re-measured 2026-10-29 at [K134]), so the largest fitting rung is 4. A smaller K here means the ladder is being walked in the wrong direction"
        fi
        # [PF-DROP] (D135) THE RESCUE IS A DEGRADING ROW of the size-cap
        # ladder (a smaller K measured ~1.03-1.06x slower, pfdrop_report.md
        # §2), so `--size-cap=refuse` denies it: the same witness under the same
        # reference compiler must REFUSE on the code cap rather than ship K=4.
        if "$REF" -p rx --features all --size-cap=refuse -o "$WORK/ff.c" --pattern "$RESCUE" 2>"$WORK/ff.err"; then
            bad "--size-cap=refuse did not deny the unroll ladder's cap rescue: '$RESCUE' compiled (K=$(stamp UNROLL_K "$WORK/ff.c"))"
        elif grep -q 'bytes of emitted code' "$WORK/ff.err"; then
            ok "--size-cap=refuse denies the cap rescue: the witness refuses on the code cap"
        else
            bad "--size-cap=refuse refused the cap-rescue witness, but not on the code cap: $(head -1 "$WORK/ff.err")"
        fi
    else
        bad "the cap-rescue witness '$RESCUE' did not compile under the lowered-cap compiler"
    fi
else
    bad "could not build the lowered-cap reference compiler: $(head -2 "$WORK/ref.err")"
fi

# --- 6. the NATURAL cap-rescue population is a CEILING, pinned at 0 ---------
# It is 0 today and the check says so loudly if that changes: a corpus pattern
# landing in the band (code between the corpus's worst and the cap) is the
# signal that the band this row could not measure has an inhabitant.
nat=0
while IFS= read -r p; do
    [ -n "$p" ] || continue
    if pcrec_run "$PCREC" -p rx --features all -o "$WORK/nat.c" --pattern "$p" 2>/dev/null; then
        [ "$(stamp UNROLL_K_WHY "$WORK/nat.c" | tr -d '"')" = "cap-rescue" ] && nat=$((nat+1))
    fi
done < <(corpus_patterns)
if [ "$nat" -eq 0 ]; then
    ok "natural cap-rescue population is 0 (the ceiling holds; the branch is reachable only through a lowered-cap build)"
else
    bad "natural cap-rescue population is $nat, expected 0 — a real pattern now lands in the band docs/design/artifact_size_term.md §4.2b says is empty; re-derive that band, do not widen this pin"
fi

# --- 7. the DECLARED-CAPACITY FLOOR (§3.3a) --------------------------------
# `K` is answer-identical in the LANGUAGE and not in the DEPTH an artifact
# reaches: a smaller K raises the per-iteration frame need, so the same default
# budgets carry a shorter subject. A compiler-chosen K that turns a MATCH into
# a frames give-up is an answer change no flag asked for, so a rung whose
# artifact declares LESS capacity than the default K's is not a candidate.
#
# THIS BRANCH ALSO HAS A NATURAL POPULATION OF ZERO, and for a reason worth
# stating rather than discovering later: MEASURED over all 2,772 corpus
# patterns, 69 have a `.subject_ceiling`/`.frame_capacity` that MOVES with K,
# and NONE of the 69 has the counter rung — so no corpus pattern can reach the
# floor at all. §6's pin below has the same shape for cap-rescue. The witness
# is therefore synthetic and the threshold is lowered to reach it, exactly as
# §5 does.
CAPW='(((?:a{0,2}b)+c){0,20}d){0,20}e'
REF2="$WORK/pcrec_lowthr"
# shellcheck disable=SC2086
if $CC -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
       -DPCREC_SIZE_TERM_THRESHOLD=1000 \
       -o "$REF2" "$ROOT_DIR/cli/main.c" $srcs 2>"$WORK/ref2.err"; then
    ok "reference compiler built with the size-term threshold at 1000"

    # (a) the witness is REAL: its argmin is the rung the floor removes, and
    #     EVERY lower rung lowers the ceiling. Asserted from the artifacts, so
    #     the cell cannot go green on a witness that stopped witnessing.
    base_sc=""; worst_sc=""; argmin_k=""; argmin_n=""
    for k in 8 6 4 3 2 1; do
        pcrec_run "$PCREC" -p rx --features all --engine=vm --unroll=$k \
            -o "$WORK/cap$k.c" --pattern "$CAPW" 2>/dev/null || continue
        sc="$(grep -oE '\.subject_ceiling = [-0-9]+' "$WORK/cap$k.c" | grep -oE '[-0-9]+$')"
        n="$(grep -cE '^rx_L[0-9]+:' "$WORK/cap$k.c")"
        [ "$k" = 8 ] && base_sc="$sc"
        if [ -z "$argmin_n" ] || [ "$n" -lt "$argmin_n" ]; then argmin_n="$n"; argmin_k="$k"; worst_sc="$sc"; fi
    done
    if [ -n "$base_sc" ] && [ -n "$worst_sc" ] && [ "$argmin_k" != 8 ] && [ "$worst_sc" -lt "$base_sc" ]; then
        ok "the capacity witness is real: argmin is K=$argmin_k ($argmin_n nodes) and it declares subject_ceiling $worst_sc against the default K's $base_sc"
    else
        bad "the capacity witness no longer witnesses (base_sc=$base_sc argmin K=$argmin_k sc=$worst_sc) — re-choose it, do not weaken this cell"
    fi

    # (b) with the ladder RUNNING on it, the term must decline and say why
    if "$REF2" -p rx --features all --engine=vm -o "$WORK/cap.c" --pattern "$CAPW" 2>/dev/null; then
        why="$(stamp UNROLL_K_WHY "$WORK/cap.c" | tr -d '"')"
        gotk="$(stamp UNROLL_K "$WORK/cap.c")"
        gotsc="$(grep -oE '\.subject_ceiling = [-0-9]+' "$WORK/cap.c" | grep -oE '[-0-9]+$')"
        [ "$why" = "capacity-declined" ] \
            && ok "_UNROLL_K_WHY 'capacity-declined' reached (the K the term wanted would have lowered the declared capacity)" \
            || bad "_UNROLL_K_WHY expected 'capacity-declined' with the ladder running on the capacity witness, got '$why'"
        [ "$gotk" = "8" ] && [ "$gotsc" = "$base_sc" ] \
            && ok "the declined artifact keeps the DEFAULT K's declared capacity (K=$gotk, subject_ceiling=$gotsc)" \
            || bad "the term shipped K=$gotk with subject_ceiling=$gotsc; the floor must leave the default K's $base_sc intact"
    else
        bad "the capacity witness did not compile under the lowered-threshold compiler"
    fi

    # (c) ANTI-VACUITY: the same compiler must still TAKE a K where capacity
    #     is flat, or (b) would pass on a compiler whose ladder never runs.
    if "$REF2" -p rx --features all --engine=vm -o "$WORK/flat.c" --pattern '((a)|ab){0,12}c' 2>/dev/null; then
        fwhy="$(stamp UNROLL_K_WHY "$WORK/flat.c" | tr -d '"')"
        case "$fwhy" in
            size-model|size-model-declined|cap-rescue)
                ok "the lowered-threshold compiler's ladder DOES run and choose ('$fwhy' on a flat-capacity pattern) — (b) is not vacuous" ;;
            *) bad "the lowered-threshold compiler stamped '$fwhy' on a flat-capacity pattern: its ladder is not running, so the capacity cell above proves nothing" ;;
        esac
    else
        bad "the anti-vacuity pattern did not compile under the lowered-threshold compiler"
    fi
else
    bad "could not build the lowered-threshold reference compiler: $(head -2 "$WORK/ref2.err")"
fi

# --- 7b. the NATURAL capacity-floor population is a CEILING, pinned at 0 ----
# The floor can only bite where a pattern has the COUNTER rung (the ladder's
# own gate) AND its declared capacity moves with K. Measured at 0 today; this
# says so loudly if it changes, because the first inhabitant is the first
# pattern whose shipped K this floor actually moves.
natcap=0
while IFS= read -r p; do
    [ -n "$p" ] || continue
    pcrec_run "$PCREC" -p rx --features all --engine=vm --unroll=8 -o "$WORK/n8.c" --pattern "$p" 2>/dev/null || continue
    rungs="$(stamp VM_RUNGS "$WORK/n8.c")"
    case "$rungs" in *[!0-9a-fA-Fx]*|"") continue ;; esac
    [ $(( rungs & 0x10 )) -ne 0 ] || continue
    pcrec_run "$PCREC" -p rx --features all --engine=vm --unroll=1 -o "$WORK/n1.c" --pattern "$p" 2>/dev/null || continue
    s8="$(grep -oE '\.subject_ceiling = [-0-9]+' "$WORK/n8.c" | grep -oE '[-0-9]+$')"
    s1="$(grep -oE '\.subject_ceiling = [-0-9]+' "$WORK/n1.c" | grep -oE '[-0-9]+$')"
    [ -n "$s8" ] && [ -n "$s1" ] || continue
    [ "$s8" -gt 0 ] && { [ "$s1" -eq 0 ] || [ "$s1" -lt "$s8" ]; } && natcap=$((natcap+1))
done < <(corpus_patterns)
if [ "$natcap" -eq 0 ]; then
    ok "natural capacity-floor population is 0 (no corpus pattern has BOTH the counter rung and a K-sensitive declared capacity)"
else
    bad "natural capacity-floor population is $natcap — a real pattern now reaches the floor; record the acceptance change, do not widen this pin"
fi

# --- 7c. [K209] a rung whose ceiling is under one byte declares 1, not "none" -
# (review r322 F1). At K=1 these two declare 1, below the default K's ceiling, so
# the floor drops the rung: the larger pattern is refused and names the factor
# that compiles, its smaller sibling keeps the default factor. A rung declaring 0
# read as "no limit" would be taken instead.
K209B='(?:(?:a{1,3}+b?c?[d-f]?[g-j]{0,2}[k-m]{0,3}n?o?p?[qrs]?){4000}x?){1,500}z'
K209S='(?:(?:a{1,3}+b?){4000}x?){1,500}z'
if pcrec_run "$PCREC" -p rx --features all -o "$WORK/k209.c" --pattern "$K209B" 2>"$WORK/k209.err"; then
    bad "[K209] the large witness compiles by default (K=$(stamp UNROLL_K "$WORK/k209.c")): the rung under one byte was taken"
elif grep -q 'too large.*try --unroll=4' "$WORK/k209.err"; then
    ok "[K209] the large witness is refused and names --unroll=4"
else
    bad "[K209] the large witness is refused by other text: $(head -c 200 "$WORK/k209.err")"
fi
if pcrec_run "$PCREC" -p rx --features all --unroll=4 -o "$WORK/k209.c" --pattern "$K209B" 2>"$WORK/k209.err"; then
    ok "[K209] the large witness compiles at --unroll=4"
else
    bad "[K209] the large witness does not compile at --unroll=4: $(head -c 200 "$WORK/k209.err")"
fi
if pcrec_run "$PCREC" -p rx --features all -o "$WORK/k209.c" --pattern "$K209S" 2>"$WORK/k209.err"; then
    k209="$(stamp UNROLL_K "$WORK/k209.c")/$(stamp UNROLL_K_WHY "$WORK/k209.c" | tr -d '"')/$(grep -oE '\.subject_ceiling = [0-9]+' "$WORK/k209.c" | grep -oE '[0-9]+$')"
    [ "$k209" = "8/capacity-declined/6" ] \
        && ok "[K209] the smaller sibling keeps the default K and its ceiling ($k209)" \
        || bad "[K209] the smaller sibling ships K/why/ceiling $k209, expected 8/capacity-declined/6"
else
    bad "[K209] the smaller sibling does not compile: $(head -c 200 "$WORK/k209.err")"
fi
# [K236] an empty branch under a count makes every factor's artifact declare 1,
# and the factors still differ in depth: the floor reads the per-byte figure too.
K236W='(?:(?:a{1,3}+b?){4000}x?){1,500}(?:|c){3000}z'
if pcrec_run "$PCREC" -p rx --features all -o "$WORK/k236.c" --pattern "$K236W" 2>"$WORK/k236.err"; then
    k236="$(stamp UNROLL_K "$WORK/k236.c")/$(stamp UNROLL_K_WHY "$WORK/k236.c" | tr -d '"')/$(grep -oE '\.subject_ceiling = [0-9]+' "$WORK/k236.c" | grep -oE '[0-9]+$')"
    [ "$k236" = "8/capacity-declined/1" ] \
        && ok "[K236] a pattern that declares 1 at every factor keeps the default K ($k236)" \
        || bad "[K236] a pattern that declares 1 at every factor ships K/why/ceiling $k236, expected 8/capacity-declined/1"
else
    bad "[K236] the ladder witness does not compile: $(head -c 200 "$WORK/k236.err")"
fi

# --- 8. a RAISE must never make a build fail that would have succeeded ------
# `limits.md` §8's promise, and it was briefly false (r42 critic-sem S1): the
# size stop is `3 x cap` in uint64, and any --max-emit-bytes above
# ULLONG_MAX/3 WRAPPED it to a tiny number. Every trial then stopped at its
# first append, the term fell through to the default K, and the CODE cap
# refused a pattern that compiles with no flag at all — a raise turning a
# success into a failure, which is exactly what the raise-only rule exists to
# prevent. The bound saturates now; this cell is the pin.
HUGE=6148914691236517206      # ULLONG_MAX/3 + 1, the smallest wrapping value
pcrec_run "$PCREC" -p rx --features all -o "$WORK/nr.c" --pattern "$NEST8" 2>/dev/null
base_k="$(stamp UNROLL_K "$WORK/nr.c")"
if pcrec_run "$PCREC" -p rx --features all --max-emit-bytes=$HUGE -o "$WORK/hr.c" --pattern "$NEST8" 2>/dev/null; then
    hk="$(stamp UNROLL_K "$WORK/hr.c")"
    [ -n "$base_k" ] && [ "$hk" = "$base_k" ] \
        && ok "--max-emit-bytes past ULLONG_MAX/3 compiles what the default compiles, at the same K ($hk) — the size stop saturates instead of wrapping" \
        || bad "a raised cap changed the chosen K ($base_k -> $hk): the size stop is not saturating"
else
    bad "--max-emit-bytes=$HUGE REFUSED a pattern that compiles with no flag — a raise must never make a build fail that would have succeeded (limits.md §8)"
fi

# --- 9. the MATERIALITY BAR, bracketed by a WITNESS POOL --------------------
#
# WHAT THIS BLOCK ASSERTS, and the distinction panel r53's checks critic had to
# force twice. The forced-`--unroll=K` ladder below is an INSTRUMENT: it yields
# each member's RATIO (argmin-over-K emitted code bytes / the default K's) so
# the table can be read. It is NOT the assertion. The ASSERTION is that the
# COMPILER'S OWN DECISION at the default — `<PREFIX>_UNROLL_K_WHY`, which reads
# `size-model` when the ladder TOOK a rung and `size-model-declined` /
# `capacity-declined` when it refused one — agrees with what that ratio
# PREDICTS against the materiality constant, for members on BOTH sides of it.
#
# THE FIRST VERSION OF THIS BLOCK DID NOT DO THAT AND WAS VACUOUS. It computed
# the ratios itself and compared them against a LITERAL `0.75` written in this
# script, so `src/core/compile.c`'s constant could be changed to 60 or 85 and
# every cell stayed green while the failure text still claimed "a constant of
# 0.70 or 0.80 would fail this file". Nothing in it read the compiler. The
# sabotage that proves the current shape is not vacuous is recorded in this
# lane's commit: with the constant at 70 and again at 85 in a scratch build,
# this block goes RED both ways, naming the members whose stamp stopped
# matching their prediction.
#
# THE POOL, AND WHY IT IS A POOL. This used to pin TWO fixed patterns' values.
# Both were alternation-bearing, so ONE emitter axis moved them together:
# [ENG-ISL]'s alternation island took `(?:aa|a){8,12}+b` below the bar and the
# bracket was gone. Island-free witnesses would only move the fragility to the
# next axis, so the shape changed instead. Each member carries a SHAPE tag, and
# the check requires at least two DISTINCT shapes on each side of the bar — one
# family straddling it on its own (which is what `(?:aa|a){8,12}+` with and
# without a trailing character amounted to) is one axis away from flattening.
#
# TWO MEMBERS ACTUALLY STAMP AN ISLAND, verified from the artifact rather than
# assumed. The first pool shipped labelled three members "island TAKEN" and NOT
# ONE of them stamped one — `((a)|ab)` was never eligible, because `(a)` is a
# capture inside a branch. That mislabel is why the `.island` column below is
# read off `<PREFIX>_VM_ALT_ISLANDS` and asserted, not written by hand.
#
# THE BAND (0.05) IS ASSERTED, NOT DERIVED. A straddling pair at 0.55 and 0.95
# would satisfy "one either side" while saying nothing about WHERE the constant
# is; requiring both members within 0.05 of the bar keeps the surviving claim
# close to "a constant of 0.70 or 0.80 fails this file". The number is a
# judgement about how tight a claim is worth keeping, and it is written here
# rather than computed so that moving it is a visible decision.
#
# NO STRADDLING PAIR IS RED WITH THE WHOLE TABLE — the honest "this population
# can no longer bracket the constant" finding, never a silent pass, and the
# failure says in as many words not to adjust the constant to make it green.
#
# THE QUANTITY IS THE ARGMIN RUNG'S BYTES against the default K's, NOT the
# delivered artifact's: for a DECLINED pattern the delivered artifact IS the
# K=8 artifact plus a longer stamp, so a ratio taken from it reads ~1.0004 for
# every declined pattern by construction. `--engine=vm` is load-bearing too —
# the DFA hybrid's prefilter tables are K-invariant and pull every ratio toward
# 1. Both run under §7's threshold-1000 reference compiler, because at the
# shipped threshold no witness reaches the ladder at all.
#
# Members are CORPUS patterns (tests/counterk/counterk.rxt) so that another
# lane's change to the corpus keeps them honest. Fields: pattern, shape tag.
#
# `(|a){0,12}b` JOINED AT abi 54 (lane k7980, K80): the shared block's valued
# guard and `#error` prelude add a K-INVARIANT ~200 code bytes to every
# artifact, which raises every ratio a little. `(a{1,3}){64}` sat at 0.7498
# and moved to 0.7514, so it now stamps `size-model-declined` (prediction and
# stamp still agree), and the below-bar side was left with one shape. The new
# member is a corpus pattern at 0.7345, a shape no other member has.
#
# `(?:abcd|abc|ab|a){17}z` JOINED AT abi 62 (lane ssbuild2, [START-SET]
# stage 2): every member is a VM-hat mover and gains a K-INVARIANT start-set
# table and seek (~1.8 KB of TOTAL bytes), which raises every ratio on the
# compiler's quantity. `(|a){0,12}b` moved 0.7353 -> 0.7503 and now stamps
# `size-model-declined` (prediction and stamp agree), leaving the in-band
# below-bar side with one shape. The new member is a corpus pattern at
# 0.7162, a prefix-chain alternation no other member has.
# `((a)|ab){0,17}c` JOINED AT abi 66 (lane possbuild, re-pinned by posstri,
# [ART-POSS-ARMS]): the VM stamp block gained `#define RX_VM_POSS_ARMS 0x0u`,
# a K-INVARIANT +29 bytes of TOTAL on every VM artifact, which raises every
# ratio a little again. MEASURED on this block's own reference compiler,
# abi 65 (main 8cada7b9) against abi 66, no other pool input changing (every
# member stamps `arms=0x0u`, so it is the stamp line and not the arms):
# `(?:ab|ba|aa|bb){24}c` 0.7498 -> 0.7500, i.e. it crossed the bar and now
# stamps `size-model-declined` (prediction and stamp still agree), leaving the
# in-band below-bar side with one shape (`prefix-chain`) and failing the
# two-shapes-a-side bracket. The new member is a corpus pattern
# (tests/counterk/counterk.rxt:475) at 0.7199 (0.7196 at abi 65), `size-model`
# taken, with the SAME body as `capture-alt` but a bounded {0,17} count where
# that member is an exact {4000}: it sits below the bar where its sibling sits
# above, which is the bracket the pool is for. The constant is not adjusted.
# `(?:ab|cd|aqr|cst){8}z` REPLACED `(?:ab|ba|aa|bb){24}c` as `island-4lit` at
# the alternation owner (lane altbuild2, 2026-11-06, ruling R4 (a)): the
# owner's rule M merges `ab|ba|aa|bb` into a class pair, so the old member
# stamped no island and `UNROLL_K_WHY "default"`, a prediction/stamp
# mismatch. The new member keeps four literals the owner leaves whole
# (measured: RX_ALTCLS_MERGES 0, RX_ALTCLS_FACTORED 0): 0.7158, `size-model`
# taken, 1 island, on this block's own reference compiler.
POOL_PATTERNS='((a)|ab){4000}c	capture-alt
(|a){0,12}b	empty-branch
(?:[ab]a|[ab]){8,12}+b	class-leading
(?:ab|cd|aqr|cst){8}z	island-4lit
(a{1,3}){64}	no-alternation
(a{10,20}){10,50}	no-alternation
(?:cat|cats|dog|dogs){12}z	island-4word
(?:aa|a){8,12}+b	narrow-aa-a
(?:[ab]a|[ab]){9,12}+b	class-leading
(?:ab|a){8,12}+b	narrow-ab-a
(?:abcd|abc|ab|a){17}z	prefix-chain
((a)|ab){0,17}c	capture-alt-bounded'
BAR=0.75
BAND=0.05

if [ -x "$REF2" ]; then
    pool_rows=""; pool_n=0; pool_band=0; mismatch=0; islanded=0
    while IFS="$(printf '\t')" read -r ppat pshape; do
        [ -n "$ppat" ] || continue
        best=""; dflt=""
        for k in 1 2 3 4 5 6 7 8; do
            "$REF2" -p rx --features all --engine=vm --unroll=$k \
                --warn-emit-bytes=1 -o "$WORK/pool.c" --pattern "$ppat" \
                2>"$WORK/pool.err" || continue
            # [F9] HARD-FAIL rather than fall back to whole-file bytes. The
            # quantity this block acts on is the COMPILER'S OWN: the
            # materiality bar in `size_term_choose` (src/core/compile.c)
            # compares COMMENT-EXCLUDED TOTAL bytes (tables included), the
            # first figure `--warn-emit-bytes` prints. The file size is a
            # different number, and silently substituting it is the
            # [ART-SIZE] quantity confusion learnings §3 records — a ratio
            # taken from the wrong quantity looked clean and was not.
            #
            # IT READ `(N of code)` UNTIL [START-SET] stage 2 (abi 62, lane
            # ssbuild2), and that was the wrong quantity agreeing by
            # coincidence: a VM artifact carried almost no table bytes, so
            # its total and code ratios differed in the third decimal. The
            # VM hat adds a K-INVARIANT 256-entry table (~1.47 KB of TABLE
            # bytes) to every mover, all ten members here among them, which
            # separated the two: `(|a){0,12}b` reads 0.7383 on code and 0.7502
            # on total, and the compiler, on total, declines it. Measured on
            # this block's own reference compiler: every member's stamp agrees
            # with its TOTAL ratio (docs/dev/lanes/ssbuild2_report.md §6).
            pb="$(sed -n 's/.*large artifact: \([0-9]*\) bytes of emitted C.*/\1/p' "$WORK/pool.err" | head -1)"
            if [ -z "$pb" ]; then
                echo "run_size_term.sh: FATAL: --warn-emit-bytes printed no 'N bytes of emitted C' figure for pool member '$ppat' at K=$k. This block acts on the compiler's COMMENT-EXCLUDED TOTAL bytes and must not substitute the file size for them; the warning's wording changed, or the flag stopped taking effect." >&2
                exit 2
            fi
            [ "$k" = 8 ] && dflt="$pb"
            if [ -z "$best" ] || [ "$pb" -lt "$best" ]; then best="$pb"; fi
        done
        if [ -z "$best" ] || [ -z "$dflt" ] || [ "$dflt" -le 0 ]; then
            bad "the pool member '$ppat' did not compile at the eight K values under the threshold-1000 reference compiler — a member that cannot be measured is not a member, and a pool that silently shrinks is how a bracket stops being one"
            continue
        fi
        r="$(awk "BEGIN{printf \"%.4f\", $best/$dflt}")"

        # THE COMPILER'S OWN DECISION at the default, and the island stamp,
        # both read off ONE artifact this block did not force a K on.
        "$REF2" -p rx --features all --engine=vm -o "$WORK/poold.c" --pattern "$ppat" \
            2>/dev/null || true
        why="$(sed -n 's/^#define RX_UNROLL_K_WHY "\([a-z-]*\)"$/\1/p' "$WORK/poold.c" | head -1)"
        isl="$(sed -n 's/^#define RX_VM_ALT_ISLANDS \([0-9]*\)$/\1/p' "$WORK/poold.c" | head -1)"
        [ "${isl:-0}" -gt 0 ] && islanded=$((islanded + 1))

        # PREDICTION from the ratio; VERDICT from the stamp.
        pred="$(awk "BEGIN{print ($r < $BAR) ? \"taken\" : \"declined\"}")"
        case "$why" in
            size-model)                         verdict=taken ;;
            size-model-declined|capacity-declined) verdict=declined ;;
            *)                                  verdict="none($why)" ;;
        esac
        inband="$(awk "BEGIN{d=$r-$BAR; if(d<0)d=-d; print (d<=$BAND)?\"y\":\"n\"}")"
        [ "$inband" = y ] && pool_band=$((pool_band + 1))
        [ "$verdict" != "$pred" ] && mismatch=$((mismatch + 1))
        pool_rows="$pool_rows$(printf '%s\t%s\t%s\t%s\t%s\t%s\t%s' \
            "$ppat" "$pshape" "$r" "$pred" "$verdict" "$inband" "${isl:-0}")
"
        pool_n=$((pool_n + 1))
    done <<POOL_EOF
$POOL_PATTERNS
POOL_EOF

    echo "size-term §9 materiality pool (bar $BAR, band ±$BAND asserted; ratio = argmin-K total bytes / default-K total bytes, comment-excluded, the compiler's own quantity; --engine=vm, threshold-1000 reference):"
    printf '  %-26s %-22s %-7s %-9s %-9s %-6s %s\n' pattern shape ratio predicts stamp-says in-band islands
    printf '%s' "$pool_rows" | while IFS="$(printf '\t')" read -r a b c d e f g; do
        [ -n "$a" ] || continue
        printf '  %-26s %-22s %-7s %-9s %-9s %-6s %s\n' "$a" "$b" "$c" "$d" "$e" "$f" "$g"
    done

    # distinct SHAPES on each side, counted over BAND-ELIGIBLE members only —
    # an out-of-band member says nothing about where the constant sits.
    below_shapes="$(printf '%s' "$pool_rows" | awk -F'\t' '$6=="y" && $4=="taken"    {print $2}' | LC_ALL=C sort -u | wc -l)"
    above_shapes="$(printf '%s' "$pool_rows" | awk -F'\t' '$6=="y" && $4=="declined" {print $2}' | LC_ALL=C sort -u | wc -l)"

    if [ "$mismatch" -ne 0 ]; then
        bad "$mismatch pool member(s) have a UNROLL_K_WHY stamp that disagrees with what their ratio predicts against $BAR. That is the materiality constant not being where this file says it is — read the table above; do NOT adjust the constant to make this green, and do not adjust the bar in this script either, which would only re-break the tie in the other direction."
    elif [ "$pool_band" -lt 4 ]; then
        bad "only $pool_band pool member(s) are within ±$BAND of $BAR (want at least 4): the pool still MEASURES the constant but has stopped BRACKETING it tightly, so the surviving claim is weaker than this file states"
    elif [ "$below_shapes" -lt 2 ] || [ "$above_shapes" -lt 2 ]; then
        bad "the band-eligible pool has $below_shapes distinct shape(s) below $BAR and $above_shapes above (want at least 2 each): a side carried by ONE shape is one emitter axis away from being flattened, which is exactly how the fixed PAIR this pool replaced failed"
    elif [ "$islanded" -lt 2 ]; then
        bad "only $islanded pool member(s) stamp RX_VM_ALT_ISLANDS > 0 (want at least 2): the pool has lost its coverage of the alternation-island axis, and the first version of this block labelled three members 'island TAKEN' when none was"
    else
        ok "the materiality bar is bracketed by a $pool_n-member pool: every member's UNROLL_K_WHY stamp matches what its ratio predicts against $BAR, $pool_band are within ±$BAND, both sides carry ≥2 distinct shapes ($below_shapes below / $above_shapes above), and $islanded stamp an alternation island"
    fi
else
    bad "the materiality pool needs §7's threshold-1000 reference compiler and it is not built"
fi

# --- 10. [K100] a RESTARTING row re-runs the ladder from the caller's K ------
# `prefilter-collapse` and `drop-prefilter` restart the size term (their
# `sets.restart` cell): the artifact the ladder chose K for no longer exists.
# The restart reset the term's phase and record but NOT `defo.unroll_k`, which
# the ladder's trials and FINAL attempt had written, so the "restarted" default
# attempt ran at the leaked K, its term read `option` and the ladder never ran
# again (known_issues.md K100, decfbB1_report.md F1). Only a lowered-cap build
# reaches it (natural population 0 at the shipped caps), so this is the
# emit_sweep `lowsize` variant's `-D` set.
#
# THE VERDICT IS THE STAMP'S OWN PROMISE: `_UNROLL_K_WHY "option"` means an
# explicit --unroll (docs/spec/tuning.md §2.16), and none is given here. The
# first witness, `(?:aa|a){8,12}+ab`, refused under the leak until K207's late
# ladder (12a86bf88) rescued it into the same artifact, and the cell stopped
# seeing the fault. So this one is a restart whose default attempt FITS: it
# ships, with no later rescue to overwrite what the restart left behind.
# KEEP IT AWAY FROM BOTH EDGES. Bytes of emitted code at the K262 tip, against
# the 30000 limit: hybrid 32917, count-collapsed 31469 (both over, so the row
# that drops the prefilter restarts), and the no-prefilter attempt at K=8 is
# at most 27300 (under). The witness before this one, `(?>a){8,30}?c`, sat
# under 300 bytes from an edge and K262 moved it across: its collapsed attempt
# came to fit at K=1, so no VM_PREFILTER_WHY was written.
K100W='(?>a){3,30}?cccc'
REF3="$WORK/pcrec_lowsize"
# shellcheck disable=SC2086
if $CC -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
       -DPCREC_MAX_VM_EMIT_CODE_BYTES=30000 -DPCREC_MAX_EMIT_BYTES=60000 \
       -DPCREC_SIZE_TERM_THRESHOLD=10000 \
       -o "$REF3" "$ROOT_DIR/cli/main.c" $srcs 2>"$WORK/ref3.err"; then
    ok "reference compiler built with emit_sweep's lowsize limits (code 30000, total 60000, threshold 10000)"
    ladder_why() { case "$1" in size-model|size-model-declined|cap-rescue) return 0 ;; esac; return 1; }
    # Reach, part 1: with the limits raised out of the way the same compiler
    # ships the FIRST attempt's artifact, and the ladder ran on it.
    if "$REF3" -p rx --features all --max-emit-code-bytes=100000 --max-emit-bytes=200000 \
           -o "$WORK/k100f.c" --pattern "$K100W" 2>"$WORK/k100.err"; then
        fwhy="$(stamp UNROLL_K_WHY "$WORK/k100f.c" | tr -d '"')"
        fpf="$(stamp VM_PREFILTER "$WORK/k100f.c" | tr -d '"')"
        if [ "$fpf" = hybrid ] && ladder_why "$fwhy"; then
            ok "[K100] with raised limits the witness is a hybrid the ladder ran on (UNROLL_K_WHY '$fwhy')"
        else
            bad "[K100] with raised limits: prefilter '$fpf', UNROLL_K_WHY '$fwhy' -- no ladder ran before the restart, so this cell proves nothing"
        fi
    else
        bad "[K100] the witness does not compile with raised limits ($(head -1 "$WORK/k100.err" | cut -c1-120))"
    fi
    if "$REF3" -p rx --features all -o "$WORK/k100.c" --pattern "$K100W" 2>"$WORK/k100.err"; then
        ok "[K100] '$K100W' compiles under the lowsize limits"
        why="$(stamp UNROLL_K_WHY "$WORK/k100.c" | tr -d '"')"
        k="$(stamp UNROLL_K "$WORK/k100.c")"
        pfw="$(stamp VM_PREFILTER_WHY "$WORK/k100.c" | tr -d '"')"
        # Reach, part 2: the default limits forced a restart.
        case "$pfw" in
            "size cap retry"*) ok "[K100] a restarting row fired (VM_PREFILTER_WHY '$pfw')" ;;
            *) bad "[K100] VM_PREFILTER_WHY is '$pfw': the compile no longer goes through a restarting row, so it does not witness the restart" ;;
        esac
        if ladder_why "$why"; then
            ok "[K100] the restarted term ran its own ladder (K=$k, UNROLL_K_WHY '$why')"
        else
            bad "[K100] UNROLL_K_WHY is '$why' (K=$k) with no --unroll: the restart did not start the size term over"
        fi
        # Oracle (python 3.11+ `re`, atomic groups): the shipped
        # artifact must answer what the pattern means.
        if "$REF3" -p rx --features all --emit-main -o "$WORK/k100m.c" --pattern "$K100W" 2>/dev/null \
           && $CC -O1 -o "$WORK/k100m" "$WORK/k100m.c" 2>/dev/null; then
            nd=0; nc=0
            for n in 2 3 4 29 30 31 40; do
                for subj in "$(printf 'a%.0s' $(seq 1 "$n"))cccc" "x$(printf 'a%.0s' $(seq 1 "$n"))ccccaccc"; do
                    got="$(gen_cell "$WORK/k100m" "$subj" 2>/dev/null)"
                    want="$(python3 -c 'import re,sys
m=re.search(sys.argv[1], sys.argv[2])
print("match %d %d" % m.span() if m else "nomatch")' "$K100W" "$subj")"
                    nc=$((nc+1))
                    [ "$got" = "$want" ] || { nd=$((nd+1)); printf '  K100 subject %s: artifact %s, python %s\n' "$subj" "$got" "$want"; }
                done
            done
            [ "$nd" -eq 0 ] && ok "[K100] the restarted artifact agrees with python re on $nc subjects" \
                            || bad "[K100] the restarted artifact disagrees with python re on $nd of $nc subjects"
        else
            bad "[K100] could not build the witness's --emit-main matcher"
        fi
    else
        bad "[K100] '$K100W' REFUSED under the lowsize compiler ($(head -1 "$WORK/k100.err" | cut -c1-120)) (known_issues.md K100)"
    fi

    # --- 10b. section 3c's drop rows, at limits a short pattern reaches -----
    HOROW='(((((a|b){17}){17}){17}){17}){17}needle'
    handoff_row "lowsize, handoff row" REF3 "$HOROW"
    cp "$WORK/er.c" "$WORK/horow.c" 2>/dev/null; HOCAP="$(( ($(k1_code "$REF3" "$HOROW") + $(k1_code "$REF3" "$HOROW" -fno-req-handoff)) / 2 ))"
    # 40 random words (seed 40): one alternation island. One byte under the
    # K=1 size with islands and without the handoff, only the chain fits.
    ISLROW="((((a|b){17}){17}){17}){17}(?:$(python3 -I -c '
import random
r = random.Random(40)
print("|".join(sorted({"".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(8)) for _ in range(40)})))'))Z"
    ISLCAP="$(k1_code "$REF3" "$ISLROW" -fno-req-handoff)"
    if [ -n "$ISLCAP" ]; then
        ISLCAP=$((ISLCAP - 1))
        early_row "lowsize, islands row" "$REF3" "$ISLROW" "the VM's alternation islands" "$ISLCAP"
        cp "$WORK/er.c" "$WORK/islrow.c" 2>/dev/null
    else
        bad "lowsize, islands row: no K=1 size to set the limit from"
    fi

    # --- 10c. a pattern longer than a limit: refused by its text, at the edge -
    text_edge() {   # text_edge WHAT LIMIT UNIT-TEXT [flags]
        local w="$1" n="$2" u="$3" m e; shift 3
        for m in "$n" $((n + 1)); do
            pcrec_run "$REF3" -p rx "$@" -o "$WORK/te.c" --pattern "$(head -c "$m" /dev/zero | tr '\0' a)" 2>"$WORK/te.err"
            e="$(head -1 "$WORK/te.err")"
            case "$m:$e" in
                "$n":*"its own text"*) bad "text refusal, $w: a pattern of exactly the limit ($n bytes) is refused by its text" ;;
                "$n":*) ok "text refusal, $w: a pattern of exactly the limit ($n bytes) is not refused by its text" ;;
                *": pattern too large: its own text is $m bytes of $u (limit $n)"*) ok "text refusal, $w: one byte more is refused by its text" ;;
                *) bad "text refusal, $w: $m bytes against a limit of $n: '$(printf %s "$e" | cut -c1-140)'" ;;
            esac
        done
    }
    text_edge "code limit" 30000 "emitted code"
    text_edge "total limit" 60000 "emitted C source" --max-emit-code-bytes=70000

    # --- 11. THE EARLY STOP'S PREMISES (r274 F5; K151) -----------------------
    # -DPCREC_SIZE_FLOOR_CHECK builds a compiler that never stops early and
    # holds, on every attempt it measures, that the two floors asked while the
    # program was written never pass the finished code and source, and that the handoff
    # answer a stop would give is what the emitter wrote. A broken premise is
    # an internal error. (a) every corpus pattern under --engine=vm, in both
    # encodings, byte with -fcomments (comments are the text the floor leaves
    # out: without them S4790 stays under the finished size); (b) the patterns above that ship after a stop get the bytes
    # of this compiler, which never stopped.
    CHK="$WORK/pcrec_floorcheck"
    # shellcheck disable=SC2086
    if ! $CC -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" -DPCREC_SIZE_FLOOR_CHECK \
           -DPCREC_MAX_VM_EMIT_CODE_BYTES=30000 -DPCREC_MAX_EMIT_BYTES=60000 -DPCREC_SIZE_TERM_THRESHOLD=10000 \
           -o "$CHK" "$ROOT_DIR/cli/main.c" $srcs 2>"$WORK/chk.err"; then
        bad "could not build the floor-check compiler: $(head -2 "$WORK/chk.err")"
    else
        NP="${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}"
        npat="$(corpus_patterns | wc -l)"
        for enc in byte utf8; do
            com=-fno-comments; [ "$enc" = byte ] && com=-fcomments
            corpus_patterns | tr '\n' '\0' | CHK="$CHK" ENC="$enc" COM="$com" WORK="$WORK" TB="$TIMEOUT_BIN" xargs -0 -P "$NP" -n 20 bash -c '
                o="$WORK/fc.$$.c"
                for p in "$@"; do
                    e="$("$TB" 240 "$CHK" -p rx --features all --engine=vm -e "$ENC" "$COM" -o "$o" --pattern "$p" 2>&1)"; rc=$?
                    case "$rc:$e" in
                        *"internal error"*) r=PREMISE ;; 0:*) r=ok ;; 1:*) r=refused ;; *) r="RC$rc" ;;
                    esac
                    case "$r" in ok|refused) echo "$r" ;; *) printf "%s %s :: %s\n" "$r" "$p" "$(printf %s "$e" | grep -m1 -a "internal error" | cut -c1-160)" ;; esac
                done; rm -f "$o" "${o%.c}.h"' _ > "$WORK/fc.$enc"
            nok="$(grep -cx ok "$WORK/fc.$enc")"; nref="$(grep -cx refused "$WORK/fc.$enc")"; nbad="$(grep -cvxE 'ok|refused' "$WORK/fc.$enc")"
            if [ $((nok + nref + nbad)) -ne "$npat" ]; then
                bad "floor check [$enc]: $((nok + nref + nbad)) answers for $npat corpus patterns"
            elif [ "$nok" -lt 3000 ]; then
                bad "floor check [$enc]: only $nok of $npat corpus patterns compiled (floor 3000): the sweep does not reach what it measures"
            elif [ "$nbad" -ne 0 ]; then
                bad "floor check [$enc]: $nbad corpus patterns break a premise or die: $(grep -vxE 'ok|refused' "$WORK/fc.$enc" | head -3 | cut -c1-300)"
            else
                ok "floor check [$enc]: the early size is a lower bound and the early handoff answer is right on $nok compiled corpus patterns ($nref refused, $npat asked)"
            fi
        done
        same_as_complete() {   # same_as_complete LABEL ARTIFACT PATTERN CAP
            if pcrec_run "$CHK" -p rx --features all --engine=vm --max-emit-code-bytes="$4" -o "$WORK/er.c" --pattern "$3" 2>"$WORK/sc.err" \
               && cmp -s "$WORK/er.c" "$2"; then
                ok "early stop, $1: the artifact is the one of a compiler that never stops early"
            else
                bad "early stop, $1: the artifact differs from the one of a compiler that never stops early: $(head -c 160 "$WORK/sc.err")"
            fi
        }
        same_as_complete "handoff row" "$WORK/horow.c" "$HOROW" "$HOCAP"
        same_as_complete "islands row" "$WORK/islrow.c" "$ISLROW" "${ISLCAP:-0}"
    fi
else
    bad "could not build the lowsize reference compiler: $(head -2 "$WORK/ref3.err")"
fi

printf '\nchecks passed: %d\nchecks failed: %d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
