#!/usr/bin/env bash
# tests/codegen/run_cand_oracle.sh — [START-TABLE] the start table's
# TRACE-BUILD CHECK (C2's both-walks oracle until C5), run over named
# witnesses (docs/design/start_table.md §3.3 item 6, §3.4).
#
# WHAT IT CHECKS. Step C2 built `cand_rows[]`, the one start table, BESIDE the
# five old tables and the inline decisions it would replace (C3-C5), and the
# trace build (-DPCREC_CAND_TRACE) asked `cand_select` at every old start
# decision and ABORTED where the two chose differently, in both orders
# (-DPCREC_CAND_NEW_FIRST). C3, C4 and C5 deleted the old decisions slot by
# slot; SINCE C5 every slot's readers ask `cand_select` and nothing else, so
# nothing is left to compare and ONE trace build is all there is (the
# new-first build had no old walk to go second). At every reader the trace
# build runs a structural self-check of the table (slot order, unique
# identities, totality per asked (slot, route), handed types accepted, unique
# listing orders) and prints a `CANDROW` hit for the row the reader used; the
# entry slots (WINDOW, PRESENCE, FIRST), asked on CAND_ROUTE_DFA, also walk
# every other route the slot is asked on and abort (`row-differs-on-route`)
# unless it chooses the same row (`cand_hit_every`). This script builds that
# trace compiler and compiles every line of cand_oracle_witnesses.tsv with
# it. A line passes when it compiles with no `CANDORACLE` abort and prints a
# `CANDROW` hit for the row the line names: the witness REACHES its row
# ([MECH-REACH]). A plant on a row then MOVES the artifact (the table
# decides), and is caught here by its witness no longer reaching the row, or
# by the self-check; the byte sweep against the parent (start_table.md §3.3
# item 1) is each slot's selection control.
#
# THE POPULATION IS COUNTED (K35). Every row identity in the table's own
# source (`.c = { "<identity>"`, or the designated `.c = { .name =
# "<identity>"` a row with an internal deny key takes, inside `static const
# CandRow cand_rows[]`)
# must have a witness line, and the table must have at least one row.
#
# A ROW WITH NO PRODUCER YET ([RUN-POS-SET] stage 3, lane rps3c): a row the
# table carries ahead of the input that reaches it (`untestable`, whose
# premise is the memfn kit's run DECLINE, part_d.md §9 item 3, which no kit
# row produces until Part D lands) has no witness to give. It is listed in
# the same DECLARED-UNREACHED allowance below as a ROW line (ROUTE and HAND
# `-`) instead of a witness line, with the argument and the producer, and
# the allowance is held from both sides: a declared row that also has a
# witness line fails, a declared row that ANY witness compile reaches (a
# `CANDROW` hit naming it, on any slot) fails as stale, and a declared row
# that names no row of `cand_rows[]` fails. Every row is still witnessed or
# declared; the population check counts both.
#
# [OPT-REVEND] L0 THE FINISH TAKE CELLS (docs/design/locate_finish.md §2.3,
# [r2 C4]). A FINISH row is selected per (route, hand), so a row reached on
# one cell says nothing about its others: every take cell the table declares
# (`.take = { [CAND_ROUTE_X] = { CAND_HAND_Y, ... } }` on a FINISH row, read
# off the source) must be REACHED by some witness — a `CANDROW FINISH` hit
# naming the row, the route and the hand — or be listed in the DECLARED-
# UNREACHED allowance cand_oracle_unreached.tsv (one cell per line, with the
# argument why nothing reaches it yet and the commit that gives it a
# producer). An allowance cell that IS reached fails: the declaration is
# stale. Empty at L0, whose cells all have producers.
#
# WHAT IT CANNOT SEE. A row whose witness takes it on one compile only is
# checked on that compile; the corpus-wide byte and trace sweeps against the
# parent are each commit's gate (start_table.md §3.3), not this file's. A
# predicate's own truth is not checked against anything here: a plant that
# changes which row a witness reaches is.
#
# WHAT ONE WALK ASKS (review r293 C1). The rows of a table share what the rows
# before them asked (`CandWalk`); a row that asks again costs every compile
# that reaches it and moves no byte. The trace build counts at the ask itself
# and prints one `CANDASK` line a PRESENCE or FIRST walk. Held over every
# witness: at most two kit asks in a PRESENCE walk (two different questions:
# before and after the scan's own test of the run is known) and one read of
# the admission in a FIRST walk. The walks of four patterns are held to counts
# written by hand, since a second ask where one is right is within the bound.
# Counts, never time. Mech S4938-S4940.
#
# A separate section of `make test` (`make test-cand-oracle`), not part of
# `test-codegen`: it builds the compiler again, and `make smoke` includes
# `test-codegen` (run_premul_table.sh's measured argument). Mech arm
# `candoracle` (S594-S600; the selection reads' edges S606-S609 and a listed
# row without its desc, S610: [START-TABLE] C5b/C6; RECOVER's read of NEXT
# without the handoff deny, S844: [CAND-PATH-READS]).
#
# [CAND-PATH-READS] Every SELECTION a predicate makes is a checked read, not
# only those through `cand_read`: the trace build keeps the slots whose
# predicates are running and aborts (`CANDORACLE undeclared-read`) on a
# nested selection the slot graph does not declare. That is what holds the
# PATH reads (FIRST's `handoff` asks `cand_path_members`, which selects
# LOCATE, RECOVER and FINISH) to the graph the `table-read-cycle` check
# walks.
#
# Usage: bash tests/codegen/run_cand_oracle.sh [TREE]   (default: this repo)
# Env:   CC (the compiler the trace build uses; tests/lib/cc_resolve.sh's),
#        CAND_ORACLE_BINS="TRACE_BIN" to skip the build (a second word, the
#        pre-C5 new-first build, is accepted and ignored).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TREE="$(cd "${1:-$SCRIPT_DIR/../..}" && pwd)"
. "$TREE/tests/lib/timeout_bin.sh"
. "$TREE/tests/lib/cc_resolve.sh"
WIT="$TREE/tests/codegen/cand_oracle_witnesses.tsv"
UNR="$TREE/tests/codegen/cand_oracle_unreached.tsv"
EMIT="$TREE/src/gen/emit_dfa.c"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/candoracle.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

pass=0; fail=0
ok()  { pass=$((pass + 1)); echo "PASS: $*"; }
bad() { fail=$((fail + 1)); echo "FAIL: $*"; }

if [ -n "${CAND_ORACLE_BINS:-}" ]; then
    read -r BIN _ <<< "$CAND_ORACLE_BINS"
else
    BIN="$WORK/trace/pcrec"
    ccarg=(CC="${CC:-gcc}")
    if ! "$TIMEOUT_BIN" 900 make -s -C "$TREE" -j4 "${ccarg[@]}" \
            BUILD_DIR="$WORK/trace" CFLAGS="-O2 -g -DPCREC_CAND_TRACE" all \
            > "$WORK/make_trace.log" 2>&1; then
        bad "[cand-oracle-build] the trace build failed (last lines below)"
        tail -20 "$WORK/make_trace.log"
        echo "checks passed: $pass"; echo "checks failed: $fail"; exit 1
    fi
    ok "[cand-oracle-build] the trace build built"
fi

# [KIT-VERIFY] U1 Z2: a row whose availability is the TEST HARNESS's lever
# (`cover`, routed only by `--harness=kit-proof`) is reached by a witness whose
# FLAGS carry a `--harness=` option, compiled by the trace build's own
# `pcrec-harness` (the same sources, the same -DPCREC_CAND_TRACE). A SHIPPED
# build never routes such a row: the [cand-oracle-shipped] check below
# compiles the same witnesses WITHOUT the option and demands no hit on the row.
HBIN="$(dirname "$BIN")/pcrec-harness"
nharness=0

# The table's row identities, read off its source text.
rows="$(awk '/^static const CandRow cand_rows\[\] = \{/{f=1;next} f&&/^\};/{f=0} f' "$EMIT" \
        | grep -oE '\.c = \{ (\.name = )?"[^"]+"' | sed 's/.*"\([^"]*\)"/\1/' | sort -u)"
nrows=$(printf '%s\n' "$rows" | grep -c . || true)
if [ "$nrows" -ge 1 ]; then ok "[cand-oracle-population] cand_rows[] has $nrows row identities"
else bad "[cand-oracle-population] no row identity read from cand_rows[] (table moved or renamed?)"; fi

# Every row has a witness line, or a ROW line in the allowance (ROUTE `-`).
wrows="$(grep -v '^#' "$WIT" | grep . | cut -f1 | sort -u)"
urows="$(grep -v '^#' "$UNR" 2>/dev/null | grep . | awk -F'\t' '$2=="-" && $3=="-" {print $1}' | sort -u || true)"
nurows=$(printf '%s\n' "$urows" | grep -c . || true)
missing="$(comm -23 <(printf '%s\n' "$rows") <(printf '%s\n' "$wrows" "$urows" | grep . | sort -u) | grep . || true)"
if [ -z "$missing" ]; then ok "[cand-oracle-coverage] every row of cand_rows[] has a witness line or a declared-unreached row line ($nurows)"
else bad "[cand-oracle-coverage] rows with no witness: $(echo $missing)"; fi
for r in $urows; do
    printf '%s\n' "$rows" | grep -qxF "$r" ||
        bad "[cand-oracle-coverage] declared-unreached row '$r' names no row of cand_rows[]"
    printf '%s\n' "$wrows" | grep -qxF "$r" &&
        bad "[cand-oracle-coverage] row '$r' is declared unreached AND has a witness line (drop the declaration)"
done
stale="$(comm -13 <(printf '%s\n' "$rows") <(printf '%s\n' "$wrows") | grep . || true)"
if [ -z "$stale" ]; then ok "[cand-oracle-coverage] every witness names a row of cand_rows[]"
else bad "[cand-oracle-coverage] witnesses naming no row: $(echo $stale)"; fi

# Each witness, on the trace build. Every witness's FINISH hits accumulate
# in $WORK/cells as `row route hand`.
nwit=0
: > "$WORK/cells"
: > "$WORK/hits"
: > "$WORK/asks"
while IFS=$'\t' read -r row flags pat; do
    case "$row" in ''|'#'*) continue ;; esac
    nwit=$((nwit + 1))
    fl=(); [ "$flags" != "-" ] && read -r -a fl <<< "$flags"
    wbin="$BIN"
    case " $flags " in
        *" --harness="*)
            wbin="$HBIN"; nharness=$((nharness + 1))
            if [ ! -x "$wbin" ]; then
                bad "[cand-oracle] no trace-built pcrec-harness beside $BIN for $flags $pat"; continue
            fi ;;
    esac
    "$TIMEOUT_BIN" 60 "$wbin" -p rx --features all "${fl[@]}" -o "$WORK/w.c" \
        --pattern "$pat" > /dev/null 2> "$WORK/err"
    rc=$?
    if grep -q '^CANDORACLE' "$WORK/err"; then
        bad "[cand-oracle] $(grep -m1 '^CANDORACLE' "$WORK/err" | tr '\t' ' ') on $flags $pat"
    elif [ "$rc" -ne 0 ]; then
        bad "[cand-oracle] rc=$rc compiling $flags $pat ($(tail -1 "$WORK/err"))"
    elif ! awk -F'\t' -v r="$row" '$1=="CANDROW" && $4==r {f=1} END {exit !f}' "$WORK/err"; then
        bad "[cand-oracle-reach] $flags $pat does not reach row '$row'"
    elif [ "$row" != cover ] && grep -q '^#define RX_DFA_SCAN "cover"$' "$WORK/w.c"; then
        # vacuity guard: a witness the window search now answers carries no
        # DFA hat, so a plant in the hat's code moves nothing (S1085, D172 S3)
        bad "[cand-oracle-reach] $flags $pat compiles to the cover route, not a DFA hat: add --memfn=no-window-search"
    else
        ok "[cand-oracle] $flags $pat reaches '$row', self-check clean"
    fi
    awk -F'\t' '$1=="CANDROW" && $2=="FINISH" {print $4" "$3" "$7}' "$WORK/err" >> "$WORK/cells"
    awk -F'\t' '$1=="CANDROW" {print $4}' "$WORK/err" >> "$WORK/hits"
    awk -F'\t' -v p="$flags $pat" '$1=="CANDASK" {print $2"\t"$4"\t"$5"\t"$6"\t"p}' "$WORK/err" >> "$WORK/asks"
done < "$WIT"

# [KIT-VERIFY] U1 Z2 THE SHIPPED BUILD DECLINES A HARNESS-ONLY ROW. Every
# witness that carries a `--harness=` option is compiled again by the shipped
# trace compiler WITHOUT it, and must print no `CANDROW` hit for its row: a
# row only the lever routes that a default build reached would be shipped.
# The population is counted (K35): at least one harness witness exists, and
# every harness witness is checked.
#
# A HARNESS-ONLY ROW is a row whose EVERY witness carries a `--harness=`
# option: a row some lever-free witness reaches is a shipped row however a
# lever also reaches it. Since [FLAG-DEMOTE] (D195) a `--harness=no-<axis>`
# DENY is spelled like a routing lever, and a deny steers a compile to a row
# the default also reaches (`verify-at` on \s+$ under no-rev-end-onewalk):
# that is not a shipped harness-only row, so the population is chosen by the
# rows' witnesses, never by the option's spelling (flagtri2).
pubrows="$(grep -v '^#' "$WIT" | awk -F'\t' 'NF>=3 && (" " $2 " ") !~ / --harness=/ {print $1}' | sort -u)"
nhonly=0
nshipped=0
while IFS=$'\t' read -r row flags pat; do
    case "$row" in ''|'#'*) continue ;; esac
    case " $flags " in *" --harness="*) ;; *) continue ;; esac
    printf '%s\n' "$pubrows" | grep -qxF "$row" && continue
    nhonly=$((nhonly + 1))
    fl=(); read -r -a all <<< "$flags"
    for o in "${all[@]}"; do case "$o" in --harness=*) ;; *) fl+=("$o") ;; esac; done
    nshipped=$((nshipped + 1))
    "$TIMEOUT_BIN" 60 "$BIN" -p rx --features all "${fl[@]}" -o "$WORK/w.c" \
        --pattern "$pat" > /dev/null 2> "$WORK/err"
    if grep -q '^CANDORACLE' "$WORK/err"; then
        bad "[cand-oracle-shipped] $(grep -m1 '^CANDORACLE' "$WORK/err" | tr '\t' ' ') on $pat"
    elif awk -F'\t' -v r="$row" '$1=="CANDROW" && $4==r {f=1} END {exit !f}' "$WORK/err"; then
        bad "[cand-oracle-shipped] the SHIPPED compiler reaches harness-only row '$row' on $pat"
    else
        ok "[cand-oracle-shipped] the shipped compiler declines '$row' on $pat"
    fi
done < "$WIT"
if [ "$nhonly" -eq 0 ] && [ "$nshipped" -eq 0 ]; then
    # D172 S3 routed `cover`, the one row only the lever routed, by default: no
    # harness-only row exists, so this check has no population. Said so, never
    # scored as a pass; it bites again when a lever routes a row of its own.
    echo "UNREACHED: [cand-oracle-shipped] no harness-only row exists (cover ships since D172 S3)"
elif [ "$nshipped" -ge 1 ] && [ "$nshipped" -eq "$nhonly" ]; then
    ok "[cand-oracle-shipped] $nshipped harness-only-row witnesses (of $nharness lever witnesses), each also compiled without the lever"
else bad "[cand-oracle-shipped] $nhonly harness-only-row witnesses, $nshipped checked without the lever"; fi

# WHAT ONE WALK ASKS (header). `deep` counts the PRESENCE walks that went past
# `dominated`, the only ones where a row could ask a second time.
over="$(awk -F'\t' '($1=="PRESENCE" && $3>2) || ($1=="FIRST" && $4>1)' "$WORK/asks" | sort | uniq -c | sort -rn | head -3)"
deep=$(awk -F'\t' '$1=="PRESENCE" && $2 ~ /^(lone-test|untestable|set-leads|emitted)$/' "$WORK/asks" | grep -c . || true)
nfirst=$(awk -F'\t' '$1=="FIRST" && $4>0' "$WORK/asks" | grep -c . || true)
if [ "$deep" -lt 1 ] || [ "$nfirst" -lt 1 ]; then
    bad "[cand-oracle-asks] nothing to count: $deep PRESENCE walks past dominated, $nfirst FIRST walks that read the admission"
elif [ -n "$over" ]; then bad "[cand-oracle-asks] a walk asks again what it has asked (walks, slot, row, kit asks, admission reads, witness): $over"
else ok "[cand-oracle-asks] $deep PRESENCE walks past dominated and $nfirst FIRST walks, none asks twice"; fi
# PATTERN, then the one value every PRESENCE walk of it prints (row, kit asks)
# and every FIRST walk (row, admission reads). `foo\d*,` asks two questions:
# its scan tests the run `foo`.
nask=0
while IFS=$'\t' read -r pat want; do
    nask=$((nask + 1))
    "$TIMEOUT_BIN" 60 "$BIN" -p rx --features all -o "$WORK/w.c" --pattern "$pat" \
        > /dev/null 2> "$WORK/err"
    got="$(awk -F'\t' '$1=="CANDASK" {print $2" "$4" "($2=="FIRST" ? $6 : $5)}' "$WORK/err" | sort -u | paste -sd'|' -)"
    if [ "$got" = "$want" ]; then ok "[cand-oracle-asks] $pat: $want"
    else bad "[cand-oracle-asks] $pat: '${got:-no CANDASK line}', want '$want'"; fi
done <<'ASKS'
<[^>]+>	FIRST scan-from-startpos 1|PRESENCE lone-test 1
foo\d*,	FIRST scan-from-startpos 1|PRESENCE lone-test 2
(\d+)-(\d+)	FIRST scan-from-startpos 1|PRESENCE emitted 1
(a)\1b	FIRST scan-from-startpos 1|PRESENCE emitted 1
ASKS
[ "$nask" -eq 4 ] || bad "[cand-oracle-asks] $nask patterns read, want 4"

# [OPT-REVEND] L0 THE BOUNDARY PROJECTION (locate_finish.md §1.2, LR-S2): a
# hybrid whose prefilter's language is the pattern's records `BOUNDARY vm
# SPAN`, one whose lowering erased something records `LOWER`. Both
# directions, so neither a projection that always says SPAN nor one that
# always says LOWER passes.
# The lookahead row carries the deny `-fno-long-lookaround-dfa` (RE-AIMED
# 2026-12, the lookaround default flip: the DFA hosts `(?=)` by default, so the
# pattern is no longer the hybrid whose lowering erased something).
for bw in "SPAN	(a+)b	" 'LOWER	\w{1,2}(?:(?=)|)$	-fno-long-lookaround-dfa' 'LOWER	(?>a|ab)c(d)	'; do
    want="${bw%%	*}"; rest="${bw#*	}"; pat="${rest%%	*}"; bflag="${rest#*	}"
    "$TIMEOUT_BIN" 60 "$BIN" -p rx --features all $bflag -o "$WORK/w.c" --pattern "$pat" \
        > /dev/null 2> "$WORK/err"
    got="$(awk -F'\t' '$1=="CANDTRACE" && $2=="BOUNDARY" {print $4}' "$WORK/err" | sort -u | tr '\n' ' ')"
    if grep -q '^CANDORACLE' "$WORK/err"; then
        bad "[cand-oracle-boundary] $(grep -m1 '^CANDORACLE' "$WORK/err" | tr '\t' ' ') on $pat"
    elif [ "$got" = "$want " ]; then ok "[cand-oracle-boundary] $pat records BOUNDARY vm $want"
    else bad "[cand-oracle-boundary] $pat records '${got:-nothing}', want BOUNDARY vm $want"; fi
done

# The FINISH take cells, read off the table's source: every one reached or
# declared unreached, and no declared one reached.
decl="$(awk '/^static const CandRow cand_rows\[\] = \{/{f=1;next} f&&/^\};/{f=0} f' "$EMIT" \
        | python3 -c '
import re, sys
src = sys.stdin.read()
for row in re.split(r"\n    \{ \.c = ", src)[1:]:
    if "CAND_SLOT_FINISH" not in row:
        continue
    name = re.match(r"\{ \"([^\"]+)\"", row).group(1)
    take = row[row.index(".take"):] if ".take" in row else ""
    for rt, hs in re.findall(r"\[CAND_ROUTE_(\w+)\]\s*=\s*\{([^}]*)\}", take):
        for h in re.findall(r"CAND_HAND_(\w+)", hs):
            print(name, rt.lower(), h)
')"
ncell=$(printf '%s\n' "$decl" | grep -c . || true)
if [ "$ncell" -ge 1 ]; then ok "[cand-oracle-cells] $ncell FINISH take cells declared in cand_rows[]"
else bad "[cand-oracle-cells] no FINISH take cell read from cand_rows[] (table moved or renamed?)"; fi
# A declared-unreached ROW that some witness compile reaches is stale.
nhits=$(grep -c . "$WORK/hits" || true)
for r in $urows; do
    if grep -qxF "$r" "$WORK/hits"; then
        bad "[cand-oracle-coverage] row '$r' is declared unreached but a witness compile reaches it (stale allowance)"
    elif [ "$nhits" -ge 1 ]; then
        ok "[cand-oracle-coverage] row '$r' declared unreached, reached by none of $nhits witness row hits"
    else bad "[cand-oracle-coverage] no CANDROW hit recorded at all, so '$r' unreached proves nothing"; fi
done
allowed="$(grep -v '^#' "$UNR" 2>/dev/null | grep . | awk -F'\t' '$2!="-" {print $1" "$2" "$3}' || true)"
reached="$(sort -u "$WORK/cells")"
while read -r cell; do
    [ -n "$cell" ] || continue
    if printf '%s\n' "$reached" | grep -qxF "$cell"; then
        if printf '%s\n' "$allowed" | grep -qxF "$cell"; then
            bad "[cand-oracle-cells] '$cell' is declared unreached but a witness reaches it (stale allowance)"
        else ok "[cand-oracle-cells] '$cell' reached"; fi
    elif printf '%s\n' "$allowed" | grep -qxF "$cell"; then
        ok "[cand-oracle-cells] '$cell' declared unreached (cand_oracle_unreached.tsv)"
    else
        bad "[cand-oracle-cells] take cell '$cell' is reached by no witness and not declared unreached"
    fi
done <<< "$decl"
while read -r cell; do
    [ -n "$cell" ] || continue
    printf '%s\n' "$decl" | grep -qxF "$cell" ||
        bad "[cand-oracle-cells] allowance '$cell' names no take cell of cand_rows[]"
done <<< "$allowed"
if [ $((nwit + nurows)) -ge "$nrows" ]; then ok "[cand-oracle-population] $nwit witness lines + $nurows declared-unreached rows for $nrows rows"
else bad "[cand-oracle-population] $nwit witness lines + $nurows declared-unreached rows for $nrows rows"; fi

# [MEMFN] R17-b' B3a THE FIVE-PICK SHADOW (KW-8, SN-6): the same trace
# build's `MFPICK` records over tests/memfn/pres_pick_witnesses.tsv
# (tests/memfn/run_pres_picks.sh). Its counts join this script's.
PRES_PICKS_BIN="$BIN" bash "$TREE/tests/memfn/run_pres_picks.sh" "$TREE" > "$WORK/picks.log" 2>&1
grep -E '^(PASS|FAIL):' "$WORK/picks.log"
pp=$(sed -n 's/^checks passed: //p' "$WORK/picks.log"); pf=$(sed -n 's/^checks failed: //p' "$WORK/picks.log")
if [ -z "$pp" ] || [ -z "$pf" ]; then
    bad "[pres-picks] run_pres_picks.sh printed no counts (last lines below)"; tail -5 "$WORK/picks.log"
else
    pass=$((pass + pp)); fail=$((fail + pf))
fi

echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
