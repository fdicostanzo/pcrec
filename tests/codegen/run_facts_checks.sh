#!/usr/bin/env bash
# tests/codegen/run_facts_checks.sh — [PATFACTS] (D120/D126): the checks the
# pattern-facts record is born with (docs/design/patfacts/design.md §4.2.3,
# §11.6).
#
# =========================================================================
# [facts-groups] THE `group_offsets` FACT ([ENG-TDFA] U3, fixcap_design.md
#    2.1-2.3, 4.5) AGAINST ORACLES IT SHARES NO SOURCE WITH
# =========================================================================
# (a) THE MANIFEST: `group_offsets_check.py` lists every row of the four
#     committed manifest arms (census, gate, selftest, witness;
#     docs/design/dfa_engine/dfa_captures/) and compares; the manifest is the
#     model's output, oracle-checked against libpcre2. Each disagreement is
#     NAMED in that file with its evidence; each arm's population is counted
#     AND held to the literals below (GO_EXPECT, an independent source: a
#     deleted manifest row is red, r240 F5), and every reason facts.h can
#     list has a witness row (bar the file's NO_PRODUCER names).
# (b) HAND ROWS, written here from design 2.1's text, one per sabotage row's
#     site (S4546-S4551): the S/E spelling and its off-by-one, the
#     alternation's unset path, the repeat's last-iteration offset, the utf8
#     class's byte width (and the E2 invariance, which refuses the compile on
#     a disagreement), the lookaround and start-reset reasons, and the
#     ruled reason ORDER (r240 F1: path reasons before `width`/`repeated`,
#     the outer construct's path reason winning).
# (c) ROUTES of the delivered and {0}-call compositions: selfcall stays
#     on the VM with 6 slots, zerocall is a DFA with 6 slots, zerocallplain a
#     DFA with 2.
# (d) THE LISTINGS of the same compositions, `--emit-facts FILE --target T`
#     ([ENG-TDFA] U4b): which slots are delivered, by number (sabotage S5431).
#
# =========================================================================
# 1-2. WHO MAY REACH A DERIVATION (design §4.2.3)
# =========================================================================
# A consumer reads a pattern fact through `src/facts/facts.h`'s accessor. A
# DERIVATION called any other way is a second, unmemoized, undenied path to
# the same answer — the parallel mechanism the record exists to remove. Two
# assertions, and they cover different escapes:
#
#   1. INCLUDE GRAPH. The set of files that `#include "facts/facts_derive.h"`
#      EQUALS the generated owner list — not "is a subset of": an owner that
#      stops including the header means the list names a file that no longer
#      owns anything, and that is a failure too.
#   2. LINK SYMBOLS. No object outside the owner list references (`nm -u`) a
#      symbol that an OWNER object defines (`nm -g`) and `facts.h` does not
#      declare. The symbol set comes from `nm`, never from a list of names, so
#      a hand `extern` that bypasses the header — which (1) cannot see — fails
#      here.
#
# THE OWNER LIST IS GENERATED, from `src/facts/facts.def` as PLAIN TEXT: every
# `.c` file under `src/facts/` plus the sixth field of each `PF_FACT(` line.
# Never through the X-macro expansion, so a preprocessor defect cannot hide a
# row from the check that polices it (design §4.2.3, C4's rule).
#
# WHAT IT CANNOT SEE: a HAND RE-SPELLING — a consumer that writes its own walk
# calls no derivation and includes nothing. `src/facts/CLAUDE.md` names it as
# the residual a reviewer looks for.
#
# =========================================================================
# 3-5. THE `--emit-facts` LISTING (design §11.6 checks 2-4)
# =========================================================================
# Each against an oracle the listing does not share:
#
#   3. COMPLETENESS — one `facts` row per `facts.def` row per encoding. The
#      expected count is the table's PLAIN-TEXT row count (`PF_FACT(` line
#      markers), never the X-macro expansion the printer iterates, so a row
#      the preprocessor or the printer drops cannot vanish from both sides.
#   4. WHY-TRUTHFULNESS — for every DENY flag `src/core/axes.def` spells, a
#      compile under that flag lists `deny:<flag>` on EXACTLY the facts
#      `docs/spec/tuning.md`'s "Facts emptied" line for that flag names, and
#      on no other. The oracle is the hand-written spec (D80), not
#      `facts.def`'s deny column, which is what drives the deny logic — a
#      wrong column would be agreed with by both.
#   5. DECISIONS = STAMPS — the `decisions` section equals the value
#      `#define`s parsed out of the emitted C file by THIS script. The
#      printer lists the rows the stamp primitives left in the Job and parses
#      no text; this parser skips the named macros that are no decision by
#      NAME, so a new macro, a stamp written past the primitives, or a row out
#      of the file's order is a failure rather than a silent omission. One
#      witness per way a row reaches the record: each engine, a compound (its
#      parts' rows), a part-layout stamp (written late, over a mark), a callout,
#      an artifact that was held while a second one was built (facts_listing.md §1¶3).
#
# =========================================================================
# 7. THE E1 FACTS AGAINST THE PATTERN'S OWN STRUCTURE (step 3.2, design §3)
# =========================================================================
# The kind mask and nullability are sealed on the STRUCTURAL tree and
# re-derived on the LOWERED one at the E2 seal, where a disagreement refuses
# the compile with an internal error (`src/facts/facts.c`'s
# `pf_check_e1`). This check is that cross-check's detector and the E1 rows'
# oracle at once: every witness below must COMPILE under its encoding, and
# its listing's `kinds`/`nullable` values must equal the ones written here BY
# HAND from the pattern's structure — never read off the compiler.
#
# REACH: the cross-check can only disagree where the lowering REWRITES the
# tree, which is `-e utf8` with a class above U+007F; the witnesses are
# chosen so every kind bit and both nullability answers sit on such a tree.
# The check counts those witnesses, and fails if any `PF_KIND_*` bit
# `src/facts/facts.h` declares has no witness (a new bit arrives with one).
#
# =========================================================================
# 8. THE E3 FACTS: THE SEAL IS PER BRANCH, THE DECLINE NAMES THE ROUTE
#    (step 3.4, design §3 and §4.5)
# =========================================================================
# `kset_walk` and `run_pin` are sealed (E3) inside `compile_driver`'s
# ENG_UNANCH arm alone. Every other route answers them `absent` with a
# decline naming the route: `decline:attempt-unwrapped-nfa` (ENG_ATTEMPT —
# a forward NFA exists, never wrapped) or `decline:no-forward-nfa` (a VM
# route with no DFA scan). THE ROUTE ORACLE IS THE ARTIFACT, not the record:
# each witness's `RX_DFA_SCAN` stamp is read out of the emitted `.c` file
# (`unanchored`, `attempt`, or no stamp at all), and the E3 rows' status and
# `why` must be the ones that route implies. The witness's route is ALSO
# written by hand, so a witness that drifts to another route fails rather
# than silently re-testing a covered one; REACH requires all three routes.
# On the sealed route the walk and the pin must equal the values written BY
# HAND from the pattern (never read off the compiler). One witness is the
# pin's WIDENED DOMAIN (design §9 "Why 3.4 is flagged" (i)): the pin is set
# on an artifact whose forward scan has no offset-0 prefilter, and no pass
# asked for it — every pin reader carries the kind gate. SINCE K178 (lane
# k178fix4, 2026-12-06) THE DOMAIN HAS NO LIVE WITNESS: its only one, `\zabc`,
# is proven never-matching and ships the empty engine (route `empty`, a
# FOURTH route: E3 is still derived there, by compile_driver's unanchored
# arm, before the engine is chosen). A sweep of the whole corpus (6201
# distinct patterns, byte and utf8, `--features all`, default and the deny
# sets below; 45456 compiles) found 2702 unanchored + DFA_PF_NONE artifacts,
# every one with pin `none`: no MATCHABLE pattern is on the widened domain.
# The check therefore (a) keeps `\zabc` as the empty-route witness, whose pin
# on a DFA_PF_NONE artifact still proves the kind gate (used=no), and (b)
# asserts ZERO widened-domain pins on the unanchored route: one appearing is
# a finding to read (a live witness exists again: move it to the live count).
#
# Usage: bash tests/codegen/run_facts_checks.sh
# Env: PCREC (default <root>/build/pcrec); the objects are read from
# `$(dirname $PCREC)/obj`, the tree that binary was linked from.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
# [K37] every compiler call below is bounded by `$TIMEOUT_BIN`.
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run (its lever rule runs a --harness= call on pcrec-harness)
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
# The build directory the binary was linked in (a path computation, not an
# invocation): its `obj/` is what the link assertion reads, and its parent is
# the tree whose facts.def and spec the checks read.
BIN_DIR="${PCREC%/*}"
OBJ_DIR="$(cd "$BIN_DIR" && pwd)/obj"
TREE="$(cd "$BIN_DIR/.." && pwd)"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT

pass=0; fail=0
ok()   { echo "PASS: $1"; pass=$((pass + 1)); }
bad()  { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

DEF="$TREE/src/facts/facts.def"
HDR="$TREE/src/facts/facts.h"
# The PUBLIC headers whose names a non-owner may reference: the consumer
# header, plus the NFA-grain width walk's own surface (nfa_width.h: a pure
# function over an NFA that kset.c defines and the checker build calls,
# review r161 / lane u2c3tri), and the start-anchor walks (startanch.h: pure
# functions over a tree, lane caretrm). A symbol declared ONLY in facts_derive.h stays
# private. desc.h needs no row: desc.c is not an owner (CARVE below).
PUBLIC_HDRS="$HDR $TREE/src/facts/nfa_width.h $TREE/src/facts/startanch.h"

# ---- the owner list, from the table's text --------------------------------
# THE NODE-GRAIN CARVE-OUT (src/facts/CLAUDE.md; docs/design/alt_normal_form.md
# §3.5 r7 FIX-4): a file here that is a pure function over a subtree, reading
# no sealed fact, is not a derivation owner. Its own header is its public
# surface (the opt layer calls it: the owner's code-point call site), and it
# must NOT include facts_derive.h, which is checked below.
CARVE="src/facts/desc.c"
{
    (cd "$TREE" && ls src/facts/*.c 2>/dev/null) | grep -vxF "$(printf '%s\n' $CARVE)"
    grep -E '^PF_FACT\(' "$DEF" | awk -F',' '{ gsub(/[ "]/, "", $6); print $6 }'
} | LC_ALL=C sort -u > "$WORKDIR/owners"
nown="$(wc -l < "$WORKDIR/owners" | tr -d ' ')"
nrows="$(grep -cE '^PF_FACT\(' "$DEF")"
echo "REACH: facts.def rows: $nrows; generated owner list: $nown file(s)"
if [ "$nrows" -eq 0 ] || [ "$nown" -eq 0 ]; then
    bad "facts.def yielded no rows or no owners — the owner list is EMPTY, so both assertions below would pass vacuously"
fi
while read -r f; do
    [ -f "$TREE/$f" ] || bad "facts.def names owner '$f', which does not exist"
done < "$WORKDIR/owners"

for f in $CARVE; do
    if [ ! -f "$TREE/$f" ]; then
        bad "[facts-include] the carve-out names '$f', which does not exist"
    elif grep -qE '^[[:space:]]*#[[:space:]]*include[[:space:]]+"facts/facts_derive\.h"' "$TREE/$f"; then
        bad "[facts-include] carve-out '$f' includes facts_derive.h: a node-grain pure function reads no sealed fact"
    fi
done

# ---- 1. include graph -------------------------------------------------------
(cd "$TREE" && grep -rlE '^[[:space:]]*#[[:space:]]*include[[:space:]]+"facts/facts_derive\.h"' \
    src cli lib --include='*.c' --include='*.h' 2>/dev/null) | LC_ALL=C sort -u > "$WORKDIR/includers"
if cmp -s "$WORKDIR/owners" "$WORKDIR/includers"; then
    ok "[facts-include] the includers of facts/facts_derive.h are exactly the $nown owners facts.def names"
else
    bad "[facts-include] includers of facts/facts_derive.h != the owner list generated from facts.def (< owners only, > includers only):"
    diff "$WORKDIR/owners" "$WORKDIR/includers" | grep '^[<>]' >&2
fi

# ---- 2. link symbols --------------------------------------------------------
if ! command -v nm >/dev/null 2>&1; then
    bad "[facts-link] nm is unavailable — the link-symbol assertion cannot be skipped silently"
elif [ ! -d "$OBJ_DIR" ]; then
    bad "[facts-link] no object directory at $OBJ_DIR — build first"
else
    # Mach-O prepends `_` to every C symbol; ELF does not.
    under=""; [ "$(uname -s)" = Darwin ] && under="_"
    cat $PUBLIC_HDRS | grep -oE 'pcrec_[A-Za-z0-9_]+' | LC_ALL=C sort -u > "$WORKDIR/public"
    : > "$WORKDIR/defined"
    while read -r f; do
        o="$OBJ_DIR/${f#src/}"; o="${o%.c}.o"
        if [ ! -f "$o" ]; then bad "[facts-link] owner object $o is missing"; continue; fi
        nm -g "$o" | awk '$2 ~ /^[TDBSCR]$/ { print $3 }' | sed "s/^$under//" >> "$WORKDIR/defined"
    done < "$WORKDIR/owners"
    LC_ALL=C sort -u "$WORKDIR/defined" | LC_ALL=C comm -23 - "$WORKDIR/public" > "$WORKDIR/private"
    nsym="$(wc -l < "$WORKDIR/private" | tr -d ' ')"
    # The owner-defined symbols facts.h DOES declare: the accessors every
    # consumer legitimately calls. The control below joins against them.
    LC_ALL=C sort -u "$WORKDIR/defined" | LC_ALL=C comm -12 - "$WORKDIR/public" > "$WORKDIR/accessors"
    nobj=0; leaks=""; nacc=0
    while read -r o; do
        rel="src/${o#"$OBJ_DIR"/}"; rel="${rel%.o}.c"
        # A STALE object (its source moved or was deleted since the build
        # dir last saw it) is not linked into anything; skip it rather than
        # judge a file that no longer exists.
        [ -f "$TREE/$rel" ] || continue
        grep -qxF "$rel" "$WORKDIR/owners" && continue
        nobj=$((nobj + 1))
        # The NAME is the LAST field: Mach-O `nm -u` prints the bare name,
        # GNU nm prints `U name` behind an indent. Reading the whole line
        # joined nothing on ELF, so this assertion was vacuous on Linux
        # until lane r1mtriage (2026-10-05, S297 UNDETECTED there only).
        nm -u "$o" 2>/dev/null | awk '{ print $NF }' | sed "s/^$under//" |
            LC_ALL=C sort -u > "$WORKDIR/undef"
        hit="$(LC_ALL=C comm -12 "$WORKDIR/undef" "$WORKDIR/private" | tr '\n' ' ')"
        [ -n "$hit" ] && leaks="$leaks $rel: $hit;"
        nacc=$((nacc + $(LC_ALL=C comm -12 "$WORKDIR/undef" "$WORKDIR/accessors" | wc -l)))
    done < <(find "$OBJ_DIR" -name '*.o' | LC_ALL=C sort)
    echo "REACH: $nsym facts-private symbol(s) defined by the owners; $nobj non-owner object(s) scanned; $nacc accessor reference(s) joined"
    if [ "$nsym" -eq 0 ] || [ "$nobj" -eq 0 ]; then
        bad "[facts-link] no private derivation symbol or no non-owner object — the link assertion is vacuous"
    elif [ "$nacc" -eq 0 ]; then
        # THE PARSE'S OWN CONTROL: the same `nm -u` read that would find a
        # leak must find the consumers' LEGITIMATE accessor calls. Zero means
        # the read joins nothing, and a zero-leak PASS would be vacuous.
        bad "[facts-link] no non-owner object references any facts.h accessor — the nm -u parse joins nothing, so the link assertion is vacuous"
    elif [ -n "$leaks" ]; then
        bad "[facts-link] a non-owner object references a facts-private derivation symbol (a hand extern bypassing facts.h):$leaks"
    else
        ok "[facts-link] no non-owner object references any of the $nsym facts-private symbols"
    fi
fi

# ---- 3-5. the listing -------------------------------------------------------
# Columns are resolved BY HEADER NAME within a named section (the table
# contract's consumer rules), never by position.
sect() { # sect <file> <section> -> "col=value<TAB>..." per data row, header-keyed
    awk -F'\t' -v want="$2" '
        /^#section / { split($0, w, " "); insec = (w[2] == want); hdr = ""; next }
        !insec { next }
        /^#/ { hdr = substr($0, 2); next }
        { n = split(hdr, h, "\t"); line = "";
          for (i = 1; i <= n; i++) line = line (i > 1 ? "\t" : "") h[i] "=" $i;
          print line }' "$1"
}
col() { # col <name> : from stdin "k=v<TAB>..." rows, print field <name>
    awk -F'\t' -v want="$1" '{ for (i = 1; i <= NF; i++) {
        k = substr($i, 1, index($i, "=") - 1);
        if (k == want) print substr($i, index($i, "=") + 1) } }'
}

LISTPAT='/user|/users'
if ! "$TIMEOUT_BIN" 120 "$PCREC" --emit-facts=byte,utf8 --pattern "$LISTPAT" > "$WORKDIR/l2" 2> "$WORKDIR/l2.err"; then
    bad "[facts-complete] --emit-facts=byte,utf8 refused '$LISTPAT': $(cat "$WORKDIR/l2.err")"
else
    sect "$WORKDIR/l2" facts > "$WORKDIR/l2.facts"
    nlist="$(wc -l < "$WORKDIR/l2.facts" | tr -d ' ')"
    echo "REACH: listing facts rows (byte,utf8): $nlist; expected $((2 * nrows))"
    dup="$(col fact < "$WORKDIR/l2.facts" | LC_ALL=C sort | LC_ALL=C uniq -c | awk '$1 != 2 { print $2 }' | tr '\n' ' ')"
    if [ "$nrows" -eq 0 ]; then
        bad "[facts-complete] facts.def has no rows — the completeness check is vacuous"
    elif [ "$nlist" -ne $((2 * nrows)) ] || [ -n "$dup" ]; then
        bad "[facts-complete] the listing has $nlist facts rows for 2 encodings where facts.def has $nrows rows (each fact must appear once per encoding; off: $dup)"
    else
        ok "[facts-complete] one facts row per facts.def row per encoding ($nrows x 2)"
    fi
fi

# 4. why-truthfulness, over every deny flag axes.def spells.
TUNING="$TREE/docs/spec/tuning.md"
# [FLAG-DEMOTE] (flag_demote_map.md 6.1, rev 2.1 G10) plus every demoted
# axis's lever (`PCREC_XAXIS` rows), run on pcrec-harness and joined to its
# tuning.md section by the AXIS NAME (`### 2.N <axis> (internal key x<n>)`).
{ grep -oE '^PCREC_AXIS\([A-Z_0-9]+, *"-fno-[a-z0-9-]+"' "$TREE/src/core/axes.def" |
    grep -oE '"-fno-[a-z0-9-]+"' | tr -d '"'
  grep -oE '^PCREC_XAXIS\( *[0-9]+ *, *[A-Z_0-9]+ *, *"--harness=no-[a-z0-9-]+"' "$TREE/src/core/axes.def" |
    grep -oE '"--harness=no-[a-z0-9-]+"' | tr -d '"'
} > "$WORKDIR/denyflags"
nflags="$(wc -l < "$WORKDIR/denyflags" | tr -d ' ')"
nclaim=0; wbad=""
while read -r flag; do
    # The flag's own `### 2.N` section, and in it the "Facts emptied" line.
    case "$flag" in
        (--harness=no-*) hkey="${flag#--harness=no-} (internal key" ;;
        (*) hkey="\`$flag\`" ;;
    esac
    want="$(awk -v f="$hkey" '
        /^### / { insec = (index($0, f) > 0); next }
        insec && /^(<a id="[^"]*"><\/a>\[[^]]*\] )?\*\*Facts emptied\*\*/ {
            line = $0; sub(/^.*\): */, "", line); gsub(/[`.,]/, " ", line); print line }' "$TUNING" |
        tr ' ' '\n' | grep -v '^$' | LC_ALL=C sort -u | tr '\n' ' ')"
    [ -n "$want" ] && nclaim=$((nclaim + 1))
    if ! pcrec_run "$PCREC" --emit-facts "$flag" --pattern "$LISTPAT" > "$WORKDIR/lw" 2> "$WORKDIR/lw.err"; then
        wbad="$wbad $flag: refused ($(head -1 "$WORKDIR/lw.err"));"
        continue
    fi
    got="$(sect "$WORKDIR/lw" facts | awk -F'\t' -v tok="why=deny:$flag" '
        { for (i = 1; i <= NF; i++) if ($i == tok) { for (j = 1; j <= NF; j++)
              if (substr($j, 1, 5) == "fact=") print substr($j, 6) } }' |
        LC_ALL=C sort -u | tr '\n' ' ')"
    [ "$want" = "$got" ] || wbad="$wbad $flag: tuning.md names [${want% }], the listing denies [${got% }];"
done < "$WORKDIR/denyflags"
echo "REACH: $nflags deny flag(s) from axes.def; $nclaim carry a tuning.md \"Facts emptied\" line"
if [ "$nflags" -eq 0 ] || [ "$nclaim" -eq 0 ]; then
    bad "[facts-why] no deny flag or no \"Facts emptied\" claim found — the check is vacuous"
elif [ -n "$wbad" ]; then
    bad "[facts-why] a fact deny's listing disagrees with docs/spec/tuning.md:$wbad"
else
    ok "[facts-why] every one of the $nflags deny flags denies exactly the facts tuning.md says it empties ($nclaim with a claim)"
fi

# 5. decisions = stamps, on the ten witnesses below.
# ITER_INIT is the shared ABI block's iterator initializer ([FINDALL-NEXT] I1):
# a caller macro and no decision. PASS and FAIL are the callout ABI's two
# constants, the same on every artifact.
MACHINERY=' TIER_NOTE CHARGE_WORK PRUNE_TOO_SHORT PRUNE_CLAMP_SPAN TRAIL TRAIL_CHECK SET PUSH CUT CALL ITER_INIT PASS FAIL '
# The window search's WALK MACRO (R-64 U2', walk_vector.md rev 4.1 §0.7 item
# 12) and, since R-67 U1 (walk_loop.md §9), its LOOP and TEST macros `_WL`
# (defined twice, one per arm of its `#if`) and `_WT`: ONE general pattern
# `_MF<h>_W<V|L|T>(` (RECHECK-2) are program steps, no decision: exempted by
# their NAME PATTERN read off the raw line before the name is stripped,
# FUNCTION-LIKE only (the `(` right after
# the name), never by a hand list (handles are unbounded). A VALUE stamp named
# like it (`#define RX_MF1_WV 3`) is compared as every stamp is: the control
# below (S5899 drops the `[(]`). REAL REACH (r415 F1): the two `walk`
# witnesses (`\d{8}` B-walk, `\w` B-walk-table) each hold a walk macro, and
# the lines exempted over all witnesses are counted and floored at 1 (no
# other witness holds a walk site: `/user|/users` searches by memchr).
# stamps_walk FILE: how many of FILE's lines the exemption skips
WALKMACRO='^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_W[VLT][(]'   # `[(]`: awk -v reads backslashes
stamps_walk() { grep -cE "$WALKMACRO" "$1" || true; }
# stamps_of FILE: the emitted file's value stamps, `name<TAB>value`, in order
stamps_of() {
    grep -E '^#define (RX_|PCREC_FEATURE_)[A-Za-z0-9_]+' "$1" |
        awk -v mach="$MACHINERY" -v walk="$WALKMACRO" '{
            if ($0 ~ walk) next;
            name = $2; sub(/\(.*/, "", name);
            short = name; sub(/^RX_/, "", short);
            if (index(mach, " " short " ")) next;
            v = $0; sub(/^#define[ \t]+[A-Za-z0-9_]+(\([^)]*\))?[ \t]*/, "", v);
            print name "\t" v }'
}
# THE CONTROL (S5899's net, run every invocation): a value stamp named like the
# walk macro, with no decisions row, must be KEPT (and so red the compare),
# and the function-like walk macro beside it must be exempted, at handle 1
# and at handle 2 (a one-handle list `RX_MF1_WV[(]` keeps the second and
# reds, r415 F1). A function-like line with no `_MF<h>` before `_WV` is no
# walk macro and is KEPT (a looser pattern, `_WV[(]` or `[(]`, drops it and
# reds).
printf '%s\n' '#define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) while (rx_mf1_c < rx_mf1_n) rx_mf1_c++; ' \
    '#define RX_MF2_WV(rx_mf2_s, rx_mf2_n, rx_mf2_c) while (rx_mf2_c < rx_mf2_n) rx_mf2_c++; ' \
    '#define RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) (1)' \
    '#define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) for (;;) { break; } ' \
    '#define RX_SPAN_WV(x) x' \
    '#define RX_MF7_WV 3' > "$WORKDIR/walkctl.c"
if [ "$(stamps_of "$WORKDIR/walkctl.c")" != "$(printf 'RX_SPAN_WV\tx\nRX_MF7_WV\t3')" ]; then
    bad "[facts-decisions-control] the walk macro's exemption is not by its function-like name pattern alone: a value stamp RX_MF7_WV or the non-walk RX_SPAN_WV(x) was exempted, or a walk macro (handle 1 or 2) was compared"
else
    ok "[facts-decisions-control] a value stamp named like the walk macro and a non-walk function-like line are compared; the function-like walk macros at handles 1 and 2 are exempted"
fi
nstamp=0; nwalk=0; dbad=""
for spec in "dfa|/user|/users|" "walk|\\d{8}|--no-captures" "walk|\\w|--no-captures" "hybrid|(a|b)+c|" "vm|(a|b)+\\1c|--features all --engine=vm" \
            "compound|^abc|x+\$|" "layout|/user|--part-residual=shared" "callout|a(?C1)b|--features all" \
            "held|(?:^|\s)\p{L}+\d|-e utf8 --features all" \
            "held|(?:^|x|yy)ERR\p{L}+\.\.(?m:\$)|-e utf8 --features all"; do
    what="${spec%%|*}"; rest="${spec#*|}"; pat="${rest%|*}"; extra="${rest##*|}"
    # shellcheck disable=SC2086
    if ! "$TIMEOUT_BIN" 120 "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -o - $extra --pattern "$pat" > "$WORKDIR/d.c" 2>/dev/null ||
       ! "$TIMEOUT_BIN" 120 "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" $extra --emit-facts --pattern "$pat" > "$WORKDIR/d.l" 2>/dev/null; then
        dbad="$dbad $what: '$pat' did not compile;"; continue
    fi
    # The compound witness is there for the parts' rows: it must be one.
    if [ "$what" = compound ] &&
       { ! grep -q '^#define RX_COMPOUND "' "$WORKDIR/d.c" || grep -q '^#define RX_COMPOUND "none"' "$WORKDIR/d.c"; }; then
        dbad="$dbad $what: '$pat' is not a compound;"
    fi
    # A held witness is a pattern built twice whose FIRST artifact ships (compile_fitted): the listing is of that one.
    if [ "$what" = held ] &&
       ! "$TIMEOUT_BIN" 120 "$BIN_DIR/pcrec-harness" --harness=one-pass-caret $extra --emit-facts --pattern "$pat" 2>&1 >/dev/null |
           grep -qx "$(printf 'FIRSTRUN\t-\theld\tships')"; then
        dbad="$dbad $what: '$pat' no longer ships a held artifact;"
    fi
    # A walk witness must hold the walk macro it is there for.
    kw="$(stamps_walk "$WORKDIR/d.c")"; nwalk=$((nwalk + kw))
    if [ "$what" = walk ] && [ "$kw" -lt 1 ]; then
        dbad="$dbad $what: '$pat' holds no walk macro;"
    fi
    stamps_of "$WORKDIR/d.c" > "$WORKDIR/d.want"
    sect "$WORKDIR/d.l" decisions | awk -F'\t' '{ n = ""; v = "";
        for (i = 1; i <= NF; i++) { if (substr($i, 1, 6) == "stamp=") n = substr($i, 7);
                                    if (substr($i, 1, 6) == "value=") v = substr($i, 7) }
        print n "\t" v }' > "$WORKDIR/d.got"
    k="$(wc -l < "$WORKDIR/d.want" | tr -d ' ')"; nstamp=$((nstamp + k))
    [ "$k" -gt 0 ] || dbad="$dbad $what: the emitted file carried no stamp;"
    if ! cmp -s "$WORKDIR/d.want" "$WORKDIR/d.got"; then
        dbad="$dbad $what: decisions != the file's stamps ($(diff "$WORKDIR/d.want" "$WORKDIR/d.got" | grep -c '^[<>]') line(s) differ: $(diff "$WORKDIR/d.want" "$WORKDIR/d.got" | grep '^[<>]' | head -3 | tr '\t\n' ' ;'));"
    fi
done
echo "REACH: $nstamp stamp(s) compared across ten artifacts (each engine, two walk sites, a compound, a part layout, a callout, two held ones); $nwalk walk macro line(s) exempted"
if [ -n "$dbad" ]; then
    bad "[facts-decisions]$dbad"
elif [ "$nstamp" -eq 0 ]; then
    bad "[facts-decisions] no stamp compared — the check is vacuous"
elif [ "$nwalk" -lt 1 ]; then
    bad "[facts-decisions] the walk macro's exemption reached no real artifact ($nwalk exempted lines; floor 1) — its witnesses stopped holding a walk site"
else
    ok "[facts-decisions] the decisions section is the emitted file's $nstamp value stamps, in order ($nwalk walk macro line(s) exempted)"
fi

# 6. the query's own plumbing (docs/spec/cli.md §2): a QUERY that takes a
# pattern and no -o, composes with no other query mode, refuses an unknown
# encoding name — each refusal is exit 1 with nothing on stdout.
cbad=""
refuse() { # refuse <label> <args...>
    local label="$1"; shift
    local rc
    "$TIMEOUT_BIN" 60 "$PCREC" "$@" > "$WORKDIR/c.out" 2> "$WORKDIR/c.err"
    rc=$?
    if [ "$rc" -eq 0 ]; then
        cbad="$cbad $label: accepted;"
    elif [ "$rc" -ne 1 ] || [ -s "$WORKDIR/c.out" ] || [ ! -s "$WORKDIR/c.err" ]; then
        cbad="$cbad $label: rc $rc, not a lone diagnostic with exit 1;"
    fi
}
refuse "-o" --emit-facts -o "$WORKDIR/x.c" --pattern abc
refuse "no pattern" --emit-facts
refuse "unknown encoding" --emit-facts=byte,nosuch --pattern abc
refuse "empty list entry" --emit-facts=byte,,utf8 --pattern abc
refuse "with --emit-ir" --emit-facts --emit-ir --pattern abc
refuse "with --count-groups" --emit-facts --count-groups --pattern abc
refuse "with --list-syntax" --emit-facts --list-syntax
refuse "refused pattern" --emit-facts --pattern 'a('
# A file operand ([ENG-TDFA] U4b, fixcap_design.md section 12): one target.
FFIX="$TREE/tests/rxtsource/fixtures/deliver_forms.rxtin"
printf 'pattern a\nname lib\n' > "$WORKDIR/lib.rxtin"
printf 'target = one\npattern a(b|c)+\\x{e9}\nname one\nflags i\nencoding utf8\n' > "$WORKDIR/one.rxtin"
refuse "file, several targets, no --target" --features all --emit-facts "$FFIX"
grep -qF '(plaincall, sitecall, selfcall, flatcall)' "$WORKDIR/c.err" ||
    cbad="$cbad several targets: the refusal does not list them;"
refuse "file, unknown --target" --features all --emit-facts "$FFIX" --target nosuch
refuse "file, no target declared" --emit-facts "$WORKDIR/lib.rxtin"
refuse "file with -o" --emit-facts "$WORKDIR/one.rxtin" -o "$WORKDIR/x.c"
refuse "file with --emit-ir" --emit-facts "$WORKDIR/one.rxtin" --emit-ir
refuse "file with --count-groups" --emit-facts "$WORKDIR/one.rxtin" --count-groups
refuse "file with --list-syntax" --emit-facts "$WORKDIR/one.rxtin" --list-syntax
refuse "file with --flavour" --emit-facts "$WORKDIR/one.rxtin" --flavour pcre2
refuse "file with --pattern" --emit-facts "$WORKDIR/one.rxtin" --pattern a
refuse "file with --callout" --emit-facts "$WORKDIR/one.rxtin" --callout 1:once
refuse "another query with a file" --count-groups "$WORKDIR/one.rxtin"
# The file's listing is the listing of the same compile by --pattern, with the
# target's own prefix and options (flags, encoding) applied: byte for byte.
"$TIMEOUT_BIN" 60 "$PCREC" --emit-facts "$WORKDIR/one.rxtin" > "$WORKDIR/fl.file" 2>"$WORKDIR/c.err"
frc=$?
"$TIMEOUT_BIN" 60 "$PCREC" -p one -i -e utf8 --emit-facts --pattern 'a(b|c)+\x{e9}' > "$WORKDIR/fl.pat" 2>>"$WORKDIR/c.err"
prc=$?
if [ "$frc" -ne 0 ] || [ "$prc" -ne 0 ] || [ ! -s "$WORKDIR/fl.file" ] || ! cmp -s "$WORKDIR/fl.file" "$WORKDIR/fl.pat"; then
    cbad="$cbad a file target's listing differs from the same compile by --pattern (rc $frc/$prc);"
fi
# An `=ENC` list replaces the target's `encoding`, and a target's `callout`
# lines reach the compile as --callout does. Both byte for byte.
filecmp_pat() { # filecmp_pat <label> <file> <enc-flag> <pattern-args...>
    local label="$1" file="$2" ef="$3" a b; shift 3
    "$TIMEOUT_BIN" 60 "$PCREC" --features all "$ef" "$file" > "$WORKDIR/fc.file" 2>"$WORKDIR/c.err"
    a=$?
    "$TIMEOUT_BIN" 60 "$PCREC" --features all "$ef" "$@" > "$WORKDIR/fc.pat" 2>>"$WORKDIR/c.err"
    b=$?
    if [ "$a" -ne 0 ] || [ "$b" -ne 0 ] || [ ! -s "$WORKDIR/fc.file" ] || ! cmp -s "$WORKDIR/fc.file" "$WORKDIR/fc.pat"; then
        cbad="$cbad $label: the file's listing differs from the same compile by --pattern (rc $a/$b);"
    fi
}
filecmp_pat "=ENC list over a file" "$WORKDIR/one.rxtin" --emit-facts=byte,utf8 \
    -p one -i --pattern 'a(b|c)+\x{e9}'
printf 'target = co\npattern a(?C1)bc(x|y)+(?C2)def\nname co\ncallout 1 once\ncallout 2 consume\n' > "$WORKDIR/co.rxtin"
filecmp_pat "a file target's callout lines" "$WORKDIR/co.rxtin" --emit-facts \
    -p co --callout 1:once --callout 2:consume --pattern 'a(?C1)bc(x|y)+(?C2)def'
if [ -n "$cbad" ]; then
    bad "[facts-cli]$cbad"
else
    ok "[facts-cli] --emit-facts refuses -o, a missing pattern, an unknown or empty encoding, the other query modes and a refused pattern, and with a file operand a missing or unknown --target (19 cases); a file target lists what --pattern lists, with an =ENC list and with callout lines too"
fi

# 7. the E1 facts. One witness per line, TAB-separated (a pattern holds `|`):
# E1W, encoding, pattern, kinds, nullable, empty_admits, nullable_before_high
# (`no` where every empty path needs an ASCII next byte or the end, `^a*$`). `kinds` is the
# listing's comma-joined member list in bit order, or `none`. `empty_admits`
# ([NULLABLE-ANCH]) is `no` where the pattern is not nullable and where every
# empty path crosses a non-multiline start AND end anchor; the last two rows
# are that pair on a lowering-rewritten tree.
#
# [K69] THE CALL ROWS (the last six) are nullability that runs THROUGH A
# CALL, so they read `pcrec_nullable`'s `A_CALL` arm, i.e. the call graph's
# published `nonnullable`. The four `no` rows are the fixpoint's LEAST side:
# `(a|(?1))`'s group is `{a}` (a greatest fixpoint reads it nullable), and the
# other three are non-nullable only through a call whose answer must exist
# at the E1 seal (lane pf35's M2). The two `yes` rows are the other side: a
# nullable callee, directly and through a second call (g -> h = b?). By
# hand from the patterns; the answers are libpcre2 10.46's
# (tests/recursion/k69.rxt). Sabotage S318 (every call nullable) and S319
# (no call nullable) each turn one side red.
# [INLINE-C] 1b: `a(?C1)b` witnesses the `callout` bit (a check site:
# zero-width, so neither nullable nor empty-admitting through it).
# [UCP] U2: the byte lookaround row was `a?(?=b)`; a one-character body is
# T3's context node now (no `lookaround` kind — the prefilter reads it
# exactly), so the witness is two characters wide to stay a lookaround.
printf '%s\n' \
    'E1W	byte	abc	none	no	no	no' \
    'E1W	byte	a?(?=bc)	lookaround	yes	yes	yes' \
    'E1W	utf8	\x{3b1}	none	no	no	no' \
    'E1W	utf8	[\x{3b1}-\x{3c9}]	none	no	no	no' \
    'E1W	utf8	\x{3b1}?	none	yes	yes	yes' \
    'E1W	utf8	[\x{3b1}\x{3b2}]*	none	yes	yes	yes' \
    'E1W	utf8	(\x{3b1})\1	bref,live_capture	no	no	no' \
    'E1W	utf8	(a|(?1)\x{3b1})	linked_call,live_capture	no	no	no' \
    'E1W	utf8	x${v}\x{3b1}	var	no	no	no' \
    'E1W	utf8	(?>\x{3b1}|\x{3b1}b)c	atomic	no	no	no' \
    'E1W	utf8	(?=\x{3b1})a*	lookaround	yes	yes	yes' \
    'E1W	utf8	\x{3b1}{2,5}	collapsible_rep	no	no	no' \
    'E1W	byte	a(?C1)b	callout	no	no	no' \
    'E1W	byte	(a|(?1))	linked_call,live_capture	no	no	no' \
    'E1W	byte	(a)?(?1)	live_capture	no	no	no' \
    'E1W	byte	(?:(a)|)(?1)	live_capture	no	no	no' \
    'E1W	utf8	(?(DEFINE)(?<g>a))(?&g)	none	no	no	no' \
    'E1W	byte	(?(DEFINE)(?<g>a?))(?&g)	none	yes	yes	yes' \
    'E1W	utf8	(?(DEFINE)(?<g>(?&h)|a)(?<h>b?))(?&g)	none	yes	yes	yes' \
    'E1W	utf8	^\x{3b1}*$	none	yes	no	no' \
    'E1W	utf8	^\x{3b1}*	none	yes	yes	yes' > "$WORKDIR/e1w"
nwit=0; nlow=0; ebad=""
: > "$WORKDIR/e1kinds"
while IFS=$'\t' read -r _ enc pat wkinds wnull wadmit whigh; do
    nwit=$((nwit + 1))
    # A lowering-REWRITTEN tree: -e utf8 and some `\x{H}` above U+007F.
    if [ "$enc" = utf8 ]; then
        for h in $(grep -oE '\\x\{[0-9a-fA-F]+\}' <<< "$pat" | tr -d '\\x{}'); do
            if [ $((16#$h)) -gt 127 ]; then nlow=$((nlow + 1)); break; fi
        done
    fi
    tr ',' '\n' <<< "$wkinds" >> "$WORKDIR/e1kinds"
    if ! "$TIMEOUT_BIN" 120 "$PCREC" --features all -e "$enc" --emit-facts --pattern "$pat" > "$WORKDIR/e1.l" 2> "$WORKDIR/e1.err"; then
        ebad="$ebad $enc '$pat': refused ($(head -1 "$WORKDIR/e1.err"));"
        continue
    fi
    sect "$WORKDIR/e1.l" facts > "$WORKDIR/e1.f"
    gk="$(grep -F "$(printf 'fact=kinds\t')" "$WORKDIR/e1.f" | col value)"
    gn="$(grep -F "$(printf 'fact=nullable\t')" "$WORKDIR/e1.f" | col value)"
    ga="$(grep -F "$(printf 'fact=empty_admits\t')" "$WORKDIR/e1.f" | col value)"
    gh="$(grep -F "$(printf 'fact=nullable_before_high\t')" "$WORKDIR/e1.f" | col value)"
    [ "$gk" = "$wkinds" ] || ebad="$ebad $enc '$pat': kinds [$gk], by hand [$wkinds];"
    [ "$gn" = "$wnull" ]  || ebad="$ebad $enc '$pat': nullable [$gn], by hand [$wnull];"
    [ "$ga" = "$wadmit" ] || ebad="$ebad $enc '$pat': empty_admits [$ga], by hand [$wadmit];"
    [ "$gh" = "$whigh" ]  || ebad="$ebad $enc '$pat': nullable_before_high [$gh], by hand [$whigh];"
done < "$WORKDIR/e1w"
# The bits are the rows of facts.h's `PF_KIND_ROWS` X-list (one `X(NAME,
# "name")` row per bit since lane ic1bfix, 2026-10-26; the enum is generated
# from it), so the population is counted off those rows — inside that
# list's own `#define` alone, since facts.h holds other X-lists of the same
# row shape (the `group_offsets` reasons, [ENG-TDFA] U3).
nbits="$(awk '/^#define PF_KIND_ROWS\(X\)/ { on = 1 }
              on && /^[[:space:]]*X\([A-Z_]+,[[:space:]]*"/ { n++ }
              on && !/\\$/ { on = 0 }
              END { print n + 0 }' "$HDR")"
ncov="$(grep -v '^none$' "$WORKDIR/e1kinds" | LC_ALL=C sort -u | wc -l | tr -d ' ')"
echo "REACH: $nwit E1 witness(es), $nlow under utf8 with a class the lowering rewrites; $ncov of $nbits PF_KIND_* bit(s) witnessed"
if [ "$nwit" -eq 0 ] || [ "$nlow" -eq 0 ] || [ "$nbits" -eq 0 ]; then
    bad "[facts-e1] no witness, no lowering-rewritten witness or no PF_KIND_* bit found — the check is vacuous"
elif [ "$ncov" -ne "$nbits" ]; then
    bad "[facts-e1] $ncov kind(s) witnessed where facts.h declares $nbits PF_KIND_* bits — a bit has no witness"
elif [ -n "$ebad" ]; then
    bad "[facts-e1] the E1 facts disagree with the pattern's structure, or the E1 cross-check refused:$ebad"
else
    ok "[facts-e1] $nwit witnesses compile and list the kind mask, nullability, empty_admits and nullable_before_high written by hand ($nlow on a lowering-rewritten tree; all $nbits kind bits)"
fi

# 8. the E3 facts. One witness per line, TAB-separated: E3W, extra flags
# (`-` for none), pattern, the route by hand (`RX_DFA_SCAN`'s value, or
# `none` where the artifact has no DFA scan), and on the sealed route the
# walk and the pin by hand (`-` elsewhere). The walk is the listing's
# spelling: a singleton offset as its byte in decimal, a wider set as `[N]`.
# The pin is `run_pin`'s rendering: `o`, or `o:at+len` when its exact stretch
# is narrower than the run window (C3, docs/spec/facts_listing.md). Since C3
# (abi 59) `/abcd[xy]/user`'s run is the 8-byte masked window `/abcd[xy]/u`
# (the {x,y} cube joins it), so its pin at 6 keeps the exact stretch `/u`
# (6:6+2) where abi 58's exact run `/user` read `6`; since R-38 K38-2 the pin
# reads the WHOLE run `/abcd[xy]/user` (no cut window), so its exact stretch
# at 6 is `/user` again, 6:6+5. `\zabc` was the widened-
# domain witness (a pin on an artifact whose NEXT row is `none`); since
# [REQ-HANDOFF-L1] (abi 75) its run handoff re-enters (`handoff`), so it is
# compiled under `-fno-req-handoff` to stay on that domain. Since D172 S3 the
# fixed-width `abc` and `/abcd[xy]/user` are `cover` artifacts by default (no
# forward scan), so they are compiled under the cover row's deny,
# `--memfn=no-window-search` (registry.md §6¶8a), to stay on the unanchored route.
# Since [LANDWALK] stage 1 (abi 95) `\zabc` takes the `landmark-walk` LOCATE
# row under `-fno-req-handoff` (its landmark `c` is rarer than NEXT's start
# set), so it also carries the walk's deny, `-fno-landmark-walk` (tuning.md
# §2.54), to stay on the widened domain's unanchored route.
printf '%s\n' \
    'E3W	--memfn=no-window-search	abc	unanchored	97,98,99	0' \
    'E3W	--memfn=no-window-search	/abcd[xy]/user	unanchored	47,97,98,99,100,[2],47,117,115,101,114	6:6+5' \
    'E3W	-fno-req-run --memfn=no-window-search	/abcd[xy]/user	unanchored	47,97,98,99,100,[2],47,117,115,101,114	none' \
    'E3W	--engine=vm -fprefilter	abc+d	unanchored	97,98,99,[2]	0' \
    'E3W	-	\zabc	empty	97,98,99	0' \
    'E3W	-	^abc	attempt	-	-' \
    'E3W	--engine=vm -fprefilter	^foo(?=bar)baz	attempt	-	-' \
    'E3W	-	(a)\1b	none	-	-' > "$WORKDIR/e3w"
nwit3=0; nwide=0; nlive=0; e3bad=""
: > "$WORKDIR/e3routes"
while IFS=$'\t' read -r _ xf pat wroute wwalk wpin; do
    nwit3=$((nwit3 + 1))
    [ "$xf" = - ] && xf=""
    # shellcheck disable=SC2086
    if ! "$TIMEOUT_BIN" 120 "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all $xf -p rx -o - --pattern "$pat" > "$WORKDIR/e3.c" 2>/dev/null ||
       ! "$TIMEOUT_BIN" 120 "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all $xf --emit-facts --pattern "$pat" > "$WORKDIR/e3.l" 2> "$WORKDIR/e3.err"; then
        e3bad="$e3bad '$pat': refused;"; continue
    fi
    route="$(sed -n 's/^#define RX_DFA_SCAN "\(.*\)"$/\1/p' "$WORKDIR/e3.c")"
    [ -n "$route" ] || route=none
    echo "$route" >> "$WORKDIR/e3routes"
    if [ "$route" != "$wroute" ]; then
        e3bad="$e3bad '$pat': the artifact's route is [$route], by hand [$wroute];"; continue
    fi
    case "$route" in
        unanchored|empty) wst=derived; wwhy="" ;;
        attempt)    wst=absent;  wwhy="decline:attempt-unwrapped-nfa" ;;
        *)          wst=absent;  wwhy="decline:no-forward-nfa" ;;
    esac
    sect "$WORKDIR/e3.l" facts > "$WORKDIR/e3.f"
    for fact in kset_walk run_pin; do
        row="$(grep -F "$(printf 'fact=%s\t' "$fact")" "$WORKDIR/e3.f")"
        gst="$(col status <<< "$row")"; gwhy="$(col why <<< "$row")"; gval="$(col value <<< "$row")"
        [ "$gst" = "$wst" ] && [ "$gwhy" = "$wwhy" ] ||
            e3bad="$e3bad '$pat' ($route): $fact is [$gst/$gwhy], the route implies [$wst/$wwhy];"
        if [ "$route" = unanchored ] || [ "$route" = empty ]; then
            want="$wwalk"; [ "$fact" = run_pin ] && want="$wpin"
            [ "$gval" = "$want" ] || e3bad="$e3bad '$pat': $fact [$gval], by hand [$want];"
        elif [ -n "$gval" ]; then
            e3bad="$e3bad '$pat' ($route): an absent $fact lists a value [$gval];"
        fi
    done
    # The widened domain: a pin no pass asked for, on an artifact with no
    # offset-0 prefilter to carry an offset row.
    prow="$(grep -F "$(printf 'fact=run_pin\t')" "$WORKDIR/e3.f")"
    if { [ "$route" = unanchored ] || [ "$route" = empty ]; } && [ "$(col value <<< "$prow")" != none ] &&
       grep -q '^#define RX_DFA_PREFILTER "none"$' "$WORKDIR/e3.c"; then
        if [ "$route" = unanchored ]; then nlive=$((nlive + 1)); else nwide=$((nwide + 1)); fi
        [ "$(col used <<< "$prow")" = no ] ||
            e3bad="$e3bad '$pat': a pin on a DFA_PF_NONE artifact was ASKED by a pass (a reader without the kind gate);"
    fi
done < "$WORKDIR/e3w"
nroutes="$(LC_ALL=C sort -u "$WORKDIR/e3routes" | wc -l | tr -d ' ')"
echo "REACH: $nwit3 E3 witness(es) over $nroutes of 4 route(s); $nwide widened-domain pin(s) on the never-matching empty route, $nlive on a matchable unanchored one"
if [ "$nwit3" -eq 0 ] || [ "$nroutes" -ne 4 ] || [ "$nwide" -eq 0 ]; then
    bad "[facts-e3] the witnesses reach $nroutes of the 4 routes and $nwide empty-route widened-domain pin(s) — the check is vacuous where it is short"
elif [ "$nlive" -ne 0 ]; then
    bad "[facts-e3] $nlive widened-domain pin(s) on a MATCHABLE unanchored artifact: after K178 there was none (k178fix4 sweep); a live witness exists again — read it, then count it as live"
elif [ -n "$e3bad" ]; then
    bad "[facts-e3] the E3 facts disagree with the artifact's route or the pattern:$e3bad"
else
    ok "[facts-e3] $nwit3 witnesses: E3 is derived on the unanchored and empty routes alone, each other route declines by name, and the walk and pin are the ones written by hand ($nwide widened-domain pin on the never-matching empty route, asked by no pass; none live since K178)"
fi

# 9. [START-LANDING] SL1 THE HAND-WITNESS TABLE (start_landing.md §7.2,
# [r2 SL-C8]). `land_char` (Λ, the one-character fact) and `width` (the byte
# width interval) are listed EXACTLY as written here, by hand, from the
# definitions (§2.4, §3.1) — never read off either walk, so the table shares no
# source with the build or with the design's prototype probe. One witness per
# line, TAB-separated: enc, pattern, land_char (the value `one-char` /
# `one-char+guard` where it holds, else its `decline:` why), width.
# `+guard`: a first byte above the encoding's one-byte repertoire, §2.5.
# `a\bb`'s Λ is `assert-after` by §2.4's definition (an assertion before the
# accept); the design's table wrote "(empty engine)" there, which names the
# route RECOVER takes, not the fact. REACH: every decline the fact can name
# except `dead-start` (a start closure with no consumer, no accept and no
# assertion, which no pattern this parser builds produces; the decline is the
# safe answer for a malformed machine) has a witness.
# `(?:a\B\B)+` is unbounded through two assertions between the consuming state
# and the loop, so only the component pass's low-link propagation (S4825) finds
# the cycle.
printf '%s\n' \
    'byte	\w+	one-char	[1,inf)' \
    'byte	ab	decline:alive-not-accept	[2,2]' \
    'byte	\b\w+	decline:assert-at-start	[1,inf)' \
    'byte	\w+\b	decline:assert-after	[1,inf)' \
    'byte	x*y	decline:alive-not-accept	[1,inf)' \
    'byte	abcd	decline:alive-not-accept	[4,4]' \
    'byte	a\bb	decline:assert-after	[2,2]' \
    'byte	(?s).+	one-char	[1,inf)' \
    'byte	a*	decline:nullable	[0,inf)' \
    'byte	a|bc	decline:alive-not-accept	[1,2]' \
    'byte	(?:a\B\B)+	decline:assert-after	[1,inf)' \
    'utf8	.	one-char+guard	[1,4]' \
    'utf8	é	one-char+guard	[2,2]' \
    'utf8	.{3,8}	decline:alive-not-accept	[3,32]' \
    'utf8	[a-zé]+	one-char+guard	[1,inf)' \
    'utf8	\w+	one-char	[1,inf)' > "$WORKDIR/slw"
nsl=0; slbad=""
: > "$WORKDIR/slwhy"
while IFS=$'\t' read -r enc pat wland wwidth; do
    nsl=$((nsl + 1))
    case "$wland" in decline:*) echo "$wland" >> "$WORKDIR/slwhy" ;; esac
    if ! "$TIMEOUT_BIN" 120 "$PCREC" --features all -e "$enc" --emit-facts --pattern "$pat" > "$WORKDIR/sl.l" 2> "$WORKDIR/sl.err"; then
        slbad="$slbad $enc '$pat': refused ($(head -1 "$WORKDIR/sl.err"));"; continue
    fi
    sect "$WORKDIR/sl.l" facts > "$WORKDIR/sl.f"
    lrow="$(grep -F "$(printf 'fact=land_char\t')" "$WORKDIR/sl.f")"
    wrow="$(grep -F "$(printf 'fact=width\t')" "$WORKDIR/sl.f")"
    case "$(col status <<< "$lrow")" in
        derived)  gland="$(col value <<< "$lrow")" ;;
        declined) gland="$(col why <<< "$lrow")" ;;
        *)        gland="[$(col status <<< "$lrow")/$(col why <<< "$lrow")]" ;;
    esac
    gwidth="$(col value <<< "$wrow")"
    [ "$gland" = "$wland" ] || slbad="$slbad $enc '$pat': land_char [$gland], by hand [$wland];"
    [ "$gwidth" = "$wwidth" ] || slbad="$slbad $enc '$pat': width [$gwidth], by hand [$wwidth];"
done < "$WORKDIR/slw"
nslwhy="$(LC_ALL=C sort -u "$WORKDIR/slwhy" | wc -l | tr -d ' ')"
echo "REACH: $nsl [START-LANDING] witness(es), $nslwhy of 4 reachable land_char decline(s) witnessed"
if [ "$nsl" -eq 0 ] || [ "$nslwhy" -ne 4 ]; then
    bad "[facts-sl1] the hand table reaches $nslwhy of the 4 reachable declines — the check is vacuous where it is short"
elif [ -n "$slbad" ]; then
    bad "[facts-sl1] land_char/width disagree with the hand table:$slbad"
else
    ok "[facts-sl1] $nsl witnesses list land_char and width exactly as the definitions give them (all 4 reachable declines)"
fi

# 9b. [K159] THE WIDTH WALK'S CPU BOUND (growth-time-bound ruling, Frank
# 2026-11-21: CPU seconds). Nested `+` 14 deep (`(?:c|b)+` wrapped 13 more
# times as `(?:X|b)+`; the NFA doubles per level, about 65,000 states) once
# cost n frontier closures of an n-state frontier in `pcrec_width_walk`:
# 20.2 s CPU at main 715b90b5f (lane plusprof) and the same at 92f5e77b6.
# The first fix (a repeated-frontier stop) brought the WHOLE compile to
# 0.04 to 0.09 s CPU on the Linux dev box (lane k159r81, 2026-11-22, 6 runs,
# 52 MB RSS; [KSET-QUAD] replaced the stop with a longest-path walk over
# components, src/facts/kset.c `width_max`; loadshame never read QUIET: busy-cores 0.28 to 5.8, some of the
# load phantom iowait; review r81 measured 0.28 s CPU under load).
# BOUND 5 s CPU, DERIVED: 18x the worst fixed cost measured (0.28 s; 50x
# the lightest) so a slower box or a sanitized build stays far under it,
# and 4x under the unfixed cost on the FASTEST box we have (every other box
# is slower, so the old walk fails everywhere); CPU, not wall, so a loaded
# box does not move it, with a 120 s wall bound as the hang guard and a 1 GB
# RSS bound (20x the measured 52 MB) as the allocation guard.
# The value is written by hand: shortest match one byte (`c`), unbounded.
wp='c|b'
for i in $(seq 1 14); do
    if [ "$i" -lt 14 ]; then wp="(?:$wp)+|b"; else wp="(?:$wp)+"; fi
done
# ONE line: the K37 sweep reads a compiler site line by line, so the watchdog
# must share the line with the compiler word.
"$ROOT_DIR/scripts/watchdog" -l k159-width -c 5 -s 120 -m 1g -L "$WORKDIR/wd.log" -- "$PCREC" --emit-facts --pattern "$wp" > "$WORKDIR/wb.l" 2> "$WORKDIR/wb.err"
wrc=$?
wbv="$(sect "$WORKDIR/wb.l" facts | grep -F "$(printf 'fact=width\t')" | col value)"
if [ "$wrc" -eq 123 ]; then
    bad "[facts-width-cpu] nested + 14 deep spent more than 5 CPU seconds (K159: the width walk expands states again at every depth)"
elif [ "$wrc" -ne 0 ]; then
    bad "[facts-width-cpu] nested + 14 deep: rc $wrc ($(head -1 "$WORKDIR/wb.err"))"
elif [ "$wbv" != '[1,inf)' ]; then
    bad "[facts-width-cpu] nested + 14 deep: width [$wbv], by hand [[1,inf)]"
else
    ok "[facts-width-cpu] nested + 14 deep lists width [1,inf) within 5 CPU seconds"
fi

# 9c. [K159] BOUNDED WIDTH WITNESSES beside the cost guard (review r81
# CHECK-1). The guard's witness is unbounded, so a walk that calls too much
# unbounded also lists [1,inf) there and passes. These bounded patterns have
# frontiers that share states across depths; such a walk turns their finite
# bmax into inf. Values by hand (shortest
# and longest match in bytes) and identical on main 92f5e77b6 and this build:
#   (?:a|bb)c      a|bb is 1 or 2 bytes, then c: [2,3]
#   a{0,30}b       0 to 30 a's then b: [1,31]
#   (?:ab){2,5}c   2 to 5 two-byte units then c: [5,11]
printf '%s\n' \
    '(?:a|bb)c	[2,3]' \
    'a{0,30}b	[1,31]' \
    '(?:ab){2,5}c	[5,11]' > "$WORKDIR/wbnd"
nwb=0; wbbad=""
while IFS=$'\t' read -r wpat wwant; do
    nwb=$((nwb + 1))
    if ! "$TIMEOUT_BIN" 120 "$PCREC" --emit-facts --pattern "$wpat" > "$WORKDIR/wbd.l" 2> "$WORKDIR/wbd.err"; then
        wbbad="$wbbad '$wpat': refused ($(head -1 "$WORKDIR/wbd.err"));"; continue
    fi
    wgot="$(sect "$WORKDIR/wbd.l" facts | grep -F "$(printf 'fact=width\t')" | col value)"
    [ "$wgot" = "$wwant" ] || wbbad="$wbbad '$wpat': width [$wgot], by hand [$wwant];"
done < "$WORKDIR/wbnd"
echo "REACH: $nwb bounded width witness(es)"
if [ "$nwb" -ne 3 ]; then
    bad "[facts-width-bounded] $nwb of 3 witnesses ran — the check is short"
elif [ -n "$wbbad" ]; then
    bad "[facts-width-bounded] bounded widths moved:$wbbad"
else
    ok "[facts-width-bounded] $nwb bounded patterns whose frontiers share states list the hand-derived finite width"
fi

# ---- [RUN-POS-SET] stage 2p: the piece set ----------------------------------
# `req_pieces` (docs/design/alt_normal_form.md §3.4; facts_listing.md
# §4.1.2) on witnesses whose values are an INDEPENDENT model's
# (docs/dev/lanes/altbuild_evidence/p2_model.py, CaseFolding.txt and UTF-8
# alone: ci-moskva and the Kelvin fold class are in its population; the byte
# row is two strings by hand), plus one witness per decline. A CAT product
# that keeps only the shortest group (S-p) loses ci-moskva's widths 13-15.
ob='a|bb|ccc|dddd|eeeee|ffffff|ggggggg|hhhhhhhh|iiiiiiiii|jjjjjjjjjj|kkkkkkkkkkk'
printf '%s\n' \
    'utf8	(?i)москва	12:[208][156,188][208][158,190][208,209][129,161][208][154,186][208][146,178][208][144,176]|13:[208][156,188][208,225][158,178,190][130,208,209,225][129,161,178,208,209][129,131,161,208][154,186,208][154,186,225][178,208][128,146,178][208][144,176]|14:[208][156,188][208,225][158,178,190][130,225][178,208,209,225][129,131,161,178][131,208][154,186,208][154,186,225][178,208][128,146,178][208][144,176]|15:[208][156,188][225][178][130][225][178][131][208][154,186][225][178][128][208][144,176]' \
    'utf8	(?i)abcdKefgh	9:[65,97][66,98][67,99][68,100][75,107][69,101][70,102][71,103][72,104]|11:[65,97][66,98][67,99][68,100][226][132][170][69,101][70,102][71,103][72,104]' \
    'utf8	a|é|日|😀	1:[97]|2:[195][169]|3:[230][151][165]|4:[240][159][152][128]' \
    'byte	a(?:bc|d)e	3:[97][100][101]|4:[97][98][99][101]' \
    'byte	abc	decline:one-group' \
    'byte	x.*y	decline:not-fixed-width' \
    "byte	$ob	decline:over-bound" > "$WORKDIR/pw"
npw=0; pwbad=""
: > "$WORKDIR/pwhy"
while IFS=$'\t' read -r enc pat want; do
    npw=$((npw + 1))
    case "$want" in decline:*) echo "$want" >> "$WORKDIR/pwhy" ;; esac
    if ! "$TIMEOUT_BIN" 120 "$PCREC" --features all -e "$enc" --emit-facts --pattern "$pat" > "$WORKDIR/pw.l" 2> "$WORKDIR/pw.err"; then
        pwbad="$pwbad $enc '$pat': refused ($(head -1 "$WORKDIR/pw.err"));"; continue
    fi
    sect "$WORKDIR/pw.l" facts > "$WORKDIR/pw.f"
    prow="$(grep -F "$(printf 'fact=req_pieces\t')" "$WORKDIR/pw.f")"
    case "$(col status <<< "$prow")" in
        derived)  got="$(col value <<< "$prow")" ;;
        declined) got="$(col why <<< "$prow")" ;;
        *)        got="[$(col status <<< "$prow")/$(col why <<< "$prow")]" ;;
    esac
    [ "$got" = "$want" ] || pwbad="$pwbad $enc '$pat': req_pieces [$got], the model's [$want];"
done < "$WORKDIR/pw"
npwhy="$(LC_ALL=C sort -u "$WORKDIR/pwhy" | wc -l | tr -d ' ')"
echo "REACH: $npw [RUN-POS-SET] piece witness(es), $npwhy of 3 req_pieces decline(s) witnessed"
if [ "$npw" -eq 0 ] || [ "$npwhy" -ne 3 ]; then
    bad "[facts-pieces] the witness table reaches $npwhy of the 3 declines — the check is vacuous where it is short"
elif [ -n "$pwbad" ]; then
    bad "[facts-pieces] req_pieces disagrees with the model:$pwbad"
else
    ok "[facts-pieces] $npw witnesses list req_pieces exactly as the independent model gives it (all 3 declines)"
fi

# [REQ-EMPTYCAT] span_arms E1 (§3.7): THE WALK'S RESTORED ARM and its
# `harness:` token (facts_listing.md §4.1.3¶4a). Through build/pcrec-harness
# alone (the lever is not a caller's): under the `empty` arm the walk runs T2
# row 1's old form, so the witness's run is cut in two again, and the walk
# facts the arm can change (walk_arms.def) plus every fact derived from them
# name the arm; a fact it cannot change (`kset_walk`; `req_set` until L1's
# CAT-SET, review r55 A, made the set movable by `empty`) keeps its plain why; the
# default build lists the unit's run and no token; an unknown arm is refused.
# The value under the lever is what shows the arm ACTS (a lever the walk
# ignored lists the token over the new run, S1907); the derived rows show the
# token travels along the asks (S1908). Expectations by hand from T2 (`(?:\b)*`
# is the unit, so the default joins `abcd` and `efgh`) and the run choice's
# rows (req.c `rn_choice_rows`): the cut halves tie on information, and the
# builtin prior's rarer scan byte breaks it, `b` (9886 ppm) over `g` (13375),
# so the old form keeps `abcd`; under utf8 (NONE) the nearer `abcd` wins.
# `req_whole_run` is DERIVED (it reads the prior), so its why is the rule.
HBIN="$BIN_DIR/pcrec-harness"
AP='abcd(?:\b)*efgh'
abad=""
arow() { grep -F "$(printf 'fact=%s\t' "$1")" "$2"; }
if [ ! -x "$HBIN" ]; then
    abad=" $HBIN is missing (make builds it);"
elif ! "$TIMEOUT_BIN" 120 "$PCREC" --features all --emit-facts --pattern "$AP" > "$WORKDIR/ad.l" 2> "$WORKDIR/ad.err" ||
     ! "$TIMEOUT_BIN" 120 "$HBIN" --features all --harness=restore=empty --emit-facts --pattern "$AP" > "$WORKDIR/ar.l" 2> "$WORKDIR/ar.err"; then
    abad=" '$AP' refused ($(head -1 "$WORKDIR/ad.err" "$WORKDIR/ar.err" 2>/dev/null | tr '\n' ' '));"
else
    sect "$WORKDIR/ad.l" facts | grep -F "$(printf 'encoding=byte\t')" > "$WORKDIR/ad.f"
    sect "$WORKDIR/ar.l" facts | grep -F "$(printf 'encoding=byte\t')" > "$WORKDIR/ar.f"
    printf '%s\n' \
        'ad	req_whole_run	6162636465666768	rate:builtin-prior' \
        'ar	req_whole_run	61626364	harness:empty' \
        'ar	req_byte	-	harness:empty' \
        'ar	req_pieces	-	harness:empty' \
        'ar	kset_walk	-	' > "$WORKDIR/aw"
    while IFS=$'\t' read -r side fact wval wwhy; do
        r="$(arow "$fact" "$WORKDIR/$side.f")"
        gval="$(col value <<< "$r")"; gwhy="$(col why <<< "$r")"
        [ "$wval" = "-" ] || [ "$gval" = "$wval" ] || abad="$abad $side $fact value [$gval], want [$wval];"
        [ "$gwhy" = "$wwhy" ] || abad="$abad $side $fact why [$gwhy], want [$wwhy];"
    done < "$WORKDIR/aw"
    grep -qF 'harness:' "$WORKDIR/ad.f" && abad="$abad the default build lists a harness: token;"
    if "$TIMEOUT_BIN" 60 "$HBIN" --harness=restore=empty+nosuch --emit-facts --pattern "$AP" > /dev/null 2>&1; then
        abad="$abad an unknown arm ('nosuch') was accepted;"
    fi
    # The error names the bad arm alone, not the rest of the list.
    "$TIMEOUT_BIN" 60 "$HBIN" --harness=restore=bogus+empty --emit-facts --pattern "$AP" 2>&1 > /dev/null |
        grep -qF "(no arm 'bogus')" || abad="$abad the refusal does not name the bad arm alone;"
    "$TIMEOUT_BIN" 60 "$HBIN" --harness=restore=emp --emit-facts --pattern "$AP" > /dev/null 2>&1 &&
        abad="$abad a prefix of an arm ('emp') was accepted;"
    # CHECK-2/3: the lever's reach on the ARTIFACT (not only the listing), on
    # another encoding, on the m>=1 half of row 1 (default and lever), and on
    # a SPLIT artifact, whose compound part must take the same arms
    # (compound.c's part compile; the parent's stamp alone would stay green
    # with a half-restored artifact). Hand values from T2: a width-0 body
    # joins its neighbours at any m, and the old form is the gap (m=0) or the
    # best-only copy (m>=1); its equal halves go to the rarer scan byte (`b`
    # over `g`, `b` over `c`) or, under utf8's NONE, to the nearer. The `rep`
    # arm rides the same part path: `xy(?:ab){2}zw` in the part restores to
    # its best-only copy, whose three 2-byte runs go to the rarest, `zw`; and
    # E2's `zero` arm: `abcd\Befgh` in the part restores to the cut, whose
    # equal halves go to the rarer scan byte, `abcd`.
    # tag, encoding, pattern, arm?, RX_REQ_RUN-line prefix (RX_ top, RX__Q_ part)
    printf '%s\n' \
        'RX_REQ_RUN	byte	abcd(?:\b)*efgh	empty	61626364' \
        'RX_REQ_RUN	byte	abcd(?:\b)*efgh	-	6162636465666768' \
        'RX_REQ_RUN	utf8	abcd(?:\b)*efgh	empty	61626364' \
        'RX_REQ_RUN	utf8	abcd(?:\b)*efgh	-	6162636465666768' \
        'RX_REQ_RUN	byte	ab(?:\B){3}cd	-	61626364' \
        'RX_REQ_RUN	byte	ab(?:\B){3}cd	empty	6162' \
        'RX_REQ_RUN	byte	abcd(?:)+efgh	-	6162636465666768' \
        'RX_REQ_RUN	byte	abcd(?:)+efgh	empty	61626364' \
        'RX__Q_REQ_RUN	byte	^a|abcd(?:\b)*efgh$	-	6162636465666768' \
        'RX__Q_REQ_RUN	byte	^a|abcd(?:\b)*efgh$	empty	61626364' \
        'RX__Q_REQ_RUN	byte	^a|abcd\Befgh$	-	6162636465666768' \
        'RX__Q_REQ_RUN	byte	^a|abcd\Befgh$	zero	61626364' \
        'RX__Q_REQ_RUN	byte	^a|xy(?:ab){2}zw$	-	7879616261627a77' \
        'RX__Q_REQ_RUN	byte	^a|xy(?:ab){2}zw$	rep	7a77' > "$WORKDIR/ac"
    nac=0
    while IFS=$'\t' read -r mac enc pat arm want; do
        nac=$((nac + 1)); larm=(); [ "$arm" = "-" ] || larm=("--harness=restore=$arm")
        if ! "$TIMEOUT_BIN" 120 "$HBIN" --features all -e "$enc" "${larm[@]}" -p rx --emit-main -o "$WORKDIR/ac.c" --pattern "$pat" > /dev/null 2> "$WORKDIR/ac.err"; then
            abad="$abad '$pat' [$enc/$arm] refused ($(head -1 "$WORKDIR/ac.err"));"; continue
        fi
        # the run's bytes only: since R-38 K38-2 the `@` is the searching
        # site's (span_runs_sheet.md §4.1's table), not the arm's to move
        got="$(sed -n "s/^#define $mac \"\(.*\)\"\$/\1/p" "$WORKDIR/ac.c" | head -1 | sed 's/@[0-9]*//')"
        [ "$got" = "$want" ] || abad="$abad '$pat' [$enc/$arm] $mac [$got], want [$want];"
    done < "$WORKDIR/ac"
    echo "REACH: $nac restored-arm artifact cells (top, utf8, m>=1, split part under empty and rep)"
fi
# span_arms E2: the `zero` arm runs T3's rows E-4 and E-5 in today's form
# (the CUT), so a witness holding one node of each (`\B`, E-4; a positive
# lookbehind, E-5) lists today's run `xyz` again under it, where the default
# joins all seven bytes across both. A row that ignored the arm lists all seven
# bytes `78797a61626364` (E-4's, S1928) or `78797a6162` (E-5's) instead. Expectations by hand from T3.
ZP='xyz(?<=yz)ab\Bcd'
if [ -x "$HBIN" ] && [ -z "$abad" ]; then
    if ! "$TIMEOUT_BIN" 120 "$PCREC" --features all --emit-facts --pattern "$ZP" > "$WORKDIR/zd.l" 2> "$WORKDIR/zd.err" ||
       ! "$TIMEOUT_BIN" 120 "$HBIN" --features all --harness=restore=zero --emit-facts --pattern "$ZP" > "$WORKDIR/zr.l" 2> "$WORKDIR/zr.err"; then
        abad="$abad '$ZP' refused ($(head -1 "$WORKDIR/zd.err" "$WORKDIR/zr.err" 2>/dev/null | tr '\n' ' '));"
    else
        sect "$WORKDIR/zd.l" facts | grep -F "$(printf 'encoding=byte\t')" > "$WORKDIR/zd.f"
        sect "$WORKDIR/zr.l" facts | grep -F "$(printf 'encoding=byte\t')" > "$WORKDIR/zr.f"
        printf '%s\n' \
            'zd	req_whole_run	78797a61626364	rate:builtin-prior' \
            'zr	req_whole_run	78797a	harness:zero' \
            'zr	req_byte	-	harness:zero' \
            'zr	req_pieces	-	harness:zero' \
            'zr	req_set	-	harness:zero' > "$WORKDIR/zw"
        while IFS=$'\t' read -r side fact wval wwhy; do
            r="$(arow "$fact" "$WORKDIR/$side.f")"
            gval="$(col value <<< "$r")"; gwhy="$(col why <<< "$r")"
            [ "$wval" = "-" ] || [ "$gval" = "$wval" ] || abad="$abad $side $fact value [$gval], want [$wval];"
            [ "$gwhy" = "$wwhy" ] || abad="$abad $side $fact why [$gwhy], want [$wwhy];"
        done < "$WORKDIR/zw"
        grep -qF 'harness:' "$WORKDIR/zd.f" && abad="$abad the default build lists a harness: token for '$ZP';"
    fi
fi
# span_arms E2 took T3 row E-1 (an `A_EMPTY` node, the unit) and restores it
# under the `empty` arm: `abcd()efgh` lists the cut's halves again under it,
# whose equal information goes to the rarer scan byte (R1's `rn_choice_rows`),
# `abcd`, and the default joins all eight bytes (S1929: E-1's row ignores the
# arm).
EP='abcd()efgh'
if [ -x "$HBIN" ] && [ -z "$abad" ]; then
    if ! "$TIMEOUT_BIN" 120 "$PCREC" --features all --emit-facts --pattern "$EP" > "$WORKDIR/ed.l" 2> /dev/null ||
       ! "$TIMEOUT_BIN" 120 "$HBIN" --features all --harness=restore=empty --emit-facts --pattern "$EP" > "$WORKDIR/er.l" 2> /dev/null; then
        abad="$abad '$EP' refused;"
    else
        sect "$WORKDIR/ed.l" facts | grep -F "$(printf 'encoding=byte\t')" > "$WORKDIR/ed.f"
        sect "$WORKDIR/er.l" facts | grep -F "$(printf 'encoding=byte\t')" > "$WORKDIR/er.f"
        printf '%s\n' \
            'ed	req_whole_run	6162636465666768	rate:builtin-prior' \
            'er	req_whole_run	61626364	harness:empty' > "$WORKDIR/ew"
        while IFS=$'\t' read -r side fact wval wwhy; do
            r="$(arow "$fact" "$WORKDIR/$side.f")"
            gval="$(col value <<< "$r")"; gwhy="$(col why <<< "$r")"
            [ "$gval" = "$wval" ] || abad="$abad $side $fact value [$gval], want [$wval];"
            [ "$gwhy" = "$wwhy" ] || abad="$abad $side $fact why [$gwhy], want [$wwhy];"
        done < "$WORKDIR/ew"
    fi
fi
echo "REACH: 3 restored-arm witnesses ('$AP' empty, '$EP' empty, '$ZP' zero), $(cat "$WORKDIR/aw" "$WORKDIR/ew" "$WORKDIR/zw" 2>/dev/null | wc -l) listing cells"
if [ -n "$abad" ]; then
    bad "[facts-arm] the walk's restored arm or its harness: token is wrong:$abad"
else
    ok "[facts-arm] under --harness=restore=empty the walk runs T2 row 1's and T3 E-1's old forms, under restore=zero T3's E-4/E-5 cut, and their facts name the arm; the default lists the units' runs"
fi

# [REPEAT-RUN] span_arms R1 (§3, T2 rows 2-3): A REPEAT IS ITS COPIES, on the
# listing. Expectations by hand from T2 and the description's cat:
#   - `xy(?:ab){2}zw` is `xyababzw`; under `--harness=restore=rep` (build/
#     pcrec-harness) today's best-only copy again, whose three 2-byte runs
#     `xy`, `ab`, `zw` tie on information and go to the rarest scan byte
#     (`rn_choice_rows`: `z`, 498 ppm), with the token on the walk facts,
#     `req_set` included since L1's CAT-SET (review r55 A: a restored copy
#     can drop a guard's narrowing; the set's VALUE is unmoved here) (S1921:
#     a row that the arm no longer passes over keeps the new run); the same for T2 row 3, `xy(?:ab){1,2}zw` (`abzw` by
#     default, the `xyab`/`abzw` tie to the rarer `z`; `zw` restored; S1922);
#   - a body that is not `all` saturates at TWO copies (`rr_pow_count`):
#     `(?:ab.cd){3}` is the join `cdab` (S1923 stops at one copy: `ab`);
#     `.` (255 members) carries no information, so it is outside the run
#     domain at any bound. Before the S2 joint landing this cell was
#     `(?:ab[0-9]cd){3}`; since stage 3 `[0-9]` is a run position, that
#     body is `all` and the repeat is the whole pattern (its own cell);
#   - W-R5: `(?:abc){20}` unrolls ceil(32/3) = 11 copies, so the run is the
#     storage bound's 32 positions, (abc)^10 ab (S1918 stops one copy short:
#     30 positions, sound, seen only here);
#   - the pieces are the body's copies for an EXACT repeat only:
#     `(?:a|bc){2}` is three widths (2 `aa`, 3 the hull of `abc` and `bca`,
#     4 `bcbc`); `(?:ab){20}(?:c|de)` keeps each group's last 32 positions at
#     widths 41 and 42 (S1920: the saturated copies add no width); a variable
#     repeat stays `not-fixed-width`: `x(?:ab){1,2}(?:y|zz)` (two groups
#     after it, so a rule that described `X{m,n}` as its `m` copies would list
#     the 4- and 5-wide pieces, not only a `why`; S4640);
#   - the description's per-kind rule (src/facts/desc.c) decides T2 row 1 at
#     the default arms only (flipcand_design.md F7 (B)); a RESTORED arm keeps
#     its old writes: under `empty` rows 2-3 meet a width-0 body and keep
#     today's copies/none (`[ab](?<=(?:a{0})*b)x`: set `120`, no run; the
#     rule's unit would list `98,120` and `6278`), under `zero` and `rep` row
#     1 keeps `runs.maxw == 0` (`xy(?:\b)*zw`, `xy(?:a{0})*zw`: `xyzw` joined;
#     the rule's predicate would split it to `zw`).
#   - the repeat's DESCRIPTION override (req.c `rb_rep_desc`, keyed on ANY
#     restored arm, r250 F1): under EVERY restored arm rows 1-3 keep their
#     own old write; load-bearing under `empty` (rows 2-3, the cells above)
#     and under `zero` and `rep` (row 1's own unit): `xy(?:\b){2}(?:zw|u)`
#     restore=zero and `xy(?:a{0}){2,3}(?:zw|u)` restore=rep list their
#     `req_pieces` (a rule-only description reads `none`).
RP='xy(?:ab){2}zw'
rbad=""; nrw=0
rget() { # rget <bin> <arm-or-flag-or-empty> <pattern> <fact> [enc] -> "value<TAB>why" (byte unless enc)
    local enc="${5:-byte}"
    local arm=()   # an arm name is a --harness=restore= arm; a `-f...` is a compiler flag
    case "$2" in "") ;; -*) read -ra arm <<< "$2" ;; *) arm=("--harness=restore=$2") ;; esac   # flags split on spaces
    # the lever rule (tests/lib/lever_bin.sh): a `--harness=` flag in a `-f...`
    # cell (a D195 internal key, e.g. --harness=no-ctx-node) runs on pcrec-harness
    "$TIMEOUT_BIN" 120 "$ROOT_DIR/tests/lib/pcrec_lever" "$1" --features all "${arm[@]}" --emit-facts="$enc" --pattern "$3" > "$WORKDIR/rp.l" 2> "$WORKDIR/rp.err" ||
        { printf 'REFUSED\t%s\n' "$(head -1 "$WORKDIR/rp.err")"; return; }
    sect "$WORKDIR/rp.l" facts | grep -F "$(printf 'encoding=%s\t' "$enc")" | arow "$4" /dev/stdin > "$WORKDIR/rp.r"
    printf '%s\t%s\n' "$(col value < "$WORKDIR/rp.r")" "$(col why < "$WORKDIR/rp.r")"
}
if [ ! -x "$HBIN" ]; then
    rbad=" $HBIN is missing (make builds it);"
else
    while IFS=$'\t' read -r bin arm pat fact want wwhy; do
        nrw=$((nrw + 1))
        b="$PCREC"
        [ "$bin" = h ] && b="$HBIN"
        enc=byte; [ "$bin" = u ] && enc=utf8   # bin u: pcrec, the utf8 rows
        [ "$arm" = - ] && arm=""
        got="$(rget "$b" "$arm" "$pat" "$fact" "$enc")"
        gval="${got%%$'\t'*}"; gwhy="${got#*$'\t'}"
        [ "$wwhy" = - ] && wwhy=""
        [ "$gval" = "$want" ] || rbad="$rbad '$pat'${arm:+ restore=$arm} $fact value [$gval], want [$want];"
        [ "$gwhy" = "$wwhy" ] || rbad="$rbad '$pat'${arm:+ restore=$arm} $fact why [$gwhy], want [$wwhy];"
    done <<RPEOF
p	-	$RP	req_whole_run	7879616261627a77	rate:builtin-prior
h	rep	$RP	req_whole_run	7a77	harness:rep
h	rep	$RP	req_pieces	none	harness:rep
h	rep	$RP	req_set	97,98,119,120,121,122	harness:rep
p	-	.*87.*78	req_whole_run	3738	rate:builtin-prior
u	-	.*87.*78	req_whole_run	3738	rate:none(utf8)->rightmost
p	-	(?:abc){20}	req_whole_run	6162636162636162636162636162636162636162636162636162636162636162	rate:builtin-prior
p	-	xy(?:ab){1,2}zw	req_whole_run	61627a77	rate:builtin-prior
h	rep	xy(?:ab){1,2}zw	req_whole_run	7a77	harness:rep
p	-	(?:ab.cd){3}	req_whole_run	63646162	rate:builtin-prior
p	-	(?:ab[0-9]cd){3}	req_whole_run	6162[30-39]63646162[30-39]63646162[30-39]6364	rate:builtin-prior
p	-	(?:a|bc){2}	req_pieces	2:[97][97]|3:[97,98][98,99][97,99]|4:[98][99][98][99]	-
h	rep	(?:a|bc){2}	req_pieces	none	harness:rep
p	-	(?:ab){20}(?:c|de)	req_pieces	41@9:[98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][99]|42@10:[97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][97][98][100][101]	-
p	-	xy(?:ab){1,2}zw	req_pieces	none	decline:not-fixed-width
p	-	x(?:ab){1,2}(?:y|zz)	req_pieces	none	decline:not-fixed-width
h	empty	[ab](?<=(?:a{0})*b)x	req_set	120	harness:empty
h	empty	[ab](?<=(?:a{0})*b)x	req_whole_run	none	harness:empty
h	zero	xy(?:\b)*zw	req_whole_run	78797a77	harness:zero
h	rep	xy(?:a{0})*zw	req_whole_run	78797a77	harness:rep
h	zero	xy(?:\b){2}(?:zw|u)	req_pieces	3:[120][121][117]|4:[120][121][122][119]	harness:zero
h	rep	xy(?:a{0}){2,3}(?:zw|u)	req_pieces	3:[120][121][117]|4:[120][121][122][119]	harness:rep
RPEOF
fi
echo "REACH: $nrw [REPEAT-RUN] listing cell(s)"
if [ "$nrw" -eq 0 ] || [ -n "$rbad" ]; then
    bad "[facts-rep] the power arm's listing is wrong:${rbad:- no cell was read}"
else
    ok "[facts-rep] $nrw cells: an exact repeat lists its copies (run and pieces), the storage bound's 32 positions at W-R5, and --harness=restore=rep the old form"
fi

# [facts-look] span arms L1 (span_arms.md §14.4 L1, §5.2, §5.7): a positive
# lookaround's bytes NARROW the consumed run positions they overlap, CAT-SET
# puts every position a meet narrows to one byte in the necessary set
# whatever run TOP chooses (review r55 A: `restore=tie` moves no set), the
# run pin claims only what the k-set walk proves (r55 B: a narrowed run keeps
# its base pin), and a walk
# that proves no attempt can match lists `req_whole_run`'s why `dead`
# (facts_listing.md §4.1.3¶1a). Expectations by hand from §14.2's L1 rows,
# every answer libpcre2's (tests/litscan/spanarms.rxt):
#   - `xy(?=bc)[bc]c`: `[bc]` meets `b`, the run is `xybc` and `b` joins the
#     set; under `--harness=restore=look` the plain unit again (the set and
#     the masked run of the base, `harness:look` on all three walk facts);
#   - `a(?=b)[bc]` (W-S1's row): the byte moves from `a` to `b`;
#   - W-L4 `bar(?=baz)`: TOP's AHEAD row (span_arms L2) joins the trailing
#     lookahead's bytes, `barbaz` at K 0 (at L1 it stayed `bar`);
#   - W-D1 `foo(?=bar)baz`, W-D2 `(?<=ab)(?<=cb)c`, W-D8 `x[^\x00-\xff]y`
#     and W-D9 `x(?=[^\x00-\xff])y` (the empty position as an `A_CTX` item,
#     r55 C; under `--harness=no-ctx-node` too) list `dead` (`dead` ranks above
#     `harness:`); W-D3, W-D4, W-D5, W-D6 and
#     W-D7 (the contradiction is optional, one branch, negated, repeated zero
#     times; W-T1's live pattern) do NOT;
#   - the run is equal with and without `--harness=no-ctx-node` where the lowering
#     can differ (`a(?=b)[bc]`, `ab[xy](?=(?<=x)y)[xy]`: the item is the
#     lookaround's body or its context node, one answer, §14.4 L1 Tests).
# span arms L3 (span_arms.md §14.4 L3, BACK): a left guard standing at the
# root joins the head as a run that begins up to the declared lookbehind
# length before the attempt start (K < 0), and `req_byte` and the run pin
# read only its CONSUMED extent (D-6). By hand from §14.2's L3 rows:
#   - `(?<=foo)bar` is `foobar` at -3, pinned over `bar` only (`0:3+3`);
#     `restore=look` gives back `bar` (S-L, W-L1);
#   - `(?<=ab|b)c` is `bc` at -1, the union of the branches' -1 term (W-L3);
#   - `(?<=abc)x` is `abcx` (S1887's pattern);
#   - W-S4c `(?<=qz)ab`: `req_byte` is `b`, a consumed byte, never `z`;
#   - W-L17 `(?<=foobar)\d*x` and W-L19 `(?<=a{32})b`: an EMPTY consumed
#     extent, so the set's pick (120, 98) and no pin; W-L18 `(?<=foo)` has no
#     set byte at all, `req_byte` none;
#   - W-T3's listing row `(?<=a{20})b{20}`: `a^20 b^12` at -20, the FIRST 32
#     positions (a keep-last `++` states `a^12 b^20`);
#   - `(?<=foo)bar(?=baz)` is `foobarbaz` at -3 under `--engine=vm` (BACK's
#     `++ rg` clause, span_arms L2), consumed `[3,6)`: `req_byte` stays `b`
#     (98, never `z`) and the pin `0:3+3` (an unchanged-value row: the pin
#     claims only what the k-set walk proves, review r132 EXTENT-1);
#   - W-D2 `(?<=ab)(?<=cb)c` is still `dead`, and its run is now BACK's `bc`
#     at -1 (D-4's BACK row has no never conjunct; any run is sound for a
#     pattern that never matches).
# Review r65 A (the REV 3.3 addendum's pick rule, now src/facts/facts.c
# `run_choice_rows`, which takes BACK's run or the consumed one):
# where a forward scan may re-enter on the run (every compile but
# `--engine=vm` / `-fno-req-handoff`), BACK displaces only a consumed run
# that is empty or unbounded, and an empty consumed extent displaces none.
# So every L3 row above runs under `--engine=vm` (its run_pin rows under
# `-fno-req-handoff`: the pin is an E3 fact of the forward NFA; neither has
# a forward re-entry, so the run choice decides), and the default route lists BASE's run where the
# consumed part has a bounded one: `(?<=foo)bar` `bar` at 0, `(?<=qz)x?a:`
# `a:` at 1 (the x10 shape), `(?<=x)qzjv[a-z]*\d` K 0 (CONTRACT-5's shape);
# `(?<=xyz)a+xyz` keeps BACK's `xyza` at -3 (the consumed best `xyz` is
# unbounded), `(?<=foo)` keeps `foo` at -3 (no consumed run), and
# `(?<=foobar)\d*x` lists no run (the BACK run's consumed extent is empty);
# `-fno-req-handoff` is the no-re-entry route too. W-D2 lists BASE's `none`
# by default and BACK's `bc` under `--engine=vm`. S3455 is the plant (the
# column passed over), red on these default-route cells.
# Review r66 (the REV 3.5 addendum): `-fprefilter` forces the forced VM a
# hybrid prefilter whose forward scan re-enters, so `--engine=vm
# -fprefilter` keeps `(?<=qz)x?a:`'s `a:` at 1 (EMIT-2; plant S3480); an
# EMPTY consumed run keeps BASE's BYTE landmark where a necessary byte sits
# at a bounded K, so `(?<=qz)(?:a.|.a)` lists no run with landmark K 1 by
# default and BACK's `qz` at -2 under `--engine=vm` (EMIT-3; plant S3481);
# `(?<=a)(b)\1x` lists BACK's `ab` at -1 by default on byte (its consumed
# best is the rate-picked `x`, unbounded; CHECK-2). The rule's narrowing
# plants (CHECK-4): S3482 (no empty-best disjunct, red on `(?<=foo)`),
# S3483 (no unbounded disjunct, red on `(?<=xyz)a+xyz`), S3484 (no engine
# clause, red on the `--engine=vm` cells).
# span arms L2 (span_arms.md §14.4 L2, AHEAD; review r131/r132): a right
# guard standing at the root joins the consumed tail (the head where the root
# is one string) as a run reaching past the match end, at the tail's K, its
# consumed extent the tail's. An AHEAD candidate displaces a consumed run
# only where its K is bounded, or where BACK's clauses (1)/(2) hold, on EVERY
# route (R-1). By hand from the census table (rev 3.7), every answer
# libpcre2's (tests/litscan/spanarms.rxt):
#   - `bar(?=baz)` `barbaz` at 0 on default and vm; `xyz(?=abc)` `xyzabc`;
#     `[a-z]?[a-z]a(?=bc)` (W-L9) `[a-z]abc` at K 1; `(?<=foo)bar(?=baz)`
#     AHEAD's `barbaz` at 0 where the options leave a forward re-entry (default, `--engine=vm
#     -fprefilter`: BACK refused), `foobarbaz` at -3 elsewhere;
#   - DISPLACES-1's witnesses `qz\w*x(?=yz)` and `xyz\d*(?=abcd)` keep today's
#     run at K 0 on default AND `--engine=vm` (the unbounded `xyz` / `abcd`
#     is refused; plants S3675 always-true, S3677 a no-re-entry
#     disjunct given to AHEAD, the latter red on the vm cells); S3676 (the
#     bounded disjunct dropped) is red on `bar(?=baz)`'s default cell;
#   - EMPTY-4: `(?=abc)` `abc` at 0 with no consumed byte (`req_byte` none),
#     `a*(?=bc)` `bc` unbounded, `[a-c]?(?=qz)` `qz` at K 1, `(?<=foo)(?=bar)`
#     `foobar` at -3 on both routes;
#   - POP-11's spellings `item(*pla: done)` and `ab(?*cd)` read as `(?=`;
#   - W-T2 `a{20}(?=b^20)`: `a^20 b^12`, the FIRST 32 positions (S3680, a
#     keep-last join, states `a^12 b^20`);
#   - S3673 (BACK's `++ rg` dropped) is red on `(?<=foo)bar(?=baz)`'s vm run
#     cell; S3674 (BACK's extent `hi = r.n`) on its vm `req_byte`
#     cell (98 -> 122; no longer the no-handoff one, l2fix R-3).
# Review r140 (lane l2fix):
#   - MOVERS-1 `(?<=foo)\w*(?=bar)`: BACK displaces the empty consumed best
#     with `foo` at -3, and AHEAD's unbounded `bar` is then judged against
#     that RUNNING best and refused, on default and vm (S3713, the cells
#     reading the consumed best again, lists `bar` unbounded); l2fix R-1:
#     only a run that clears the run floor is judged, so `(?<=f)\w*(?=bar)`'s
#     unlisted one-position `f` does not block `bar` unbounded (S3715, the
#     floor test dropped, lists no run there);
#   - CHECK-2 `\d*xyz(?=abcd)`: AHEAD admitted by clause (2) of
#     `rb_top_landmark_free` (the consumed `xyz` at no static bound, the
#     candidate keeping a consumed position): `xyzabcd` (S3483 red here too);
#   - CHECK-4 `ab\d?c(?=de)`: a NON-EMPTY head before a trailing lookahead on
#     a root that is not one string: AHEAD's run is the tail's `cde` at K 3,
#     never the head's (S3714, the head joined where non-empty, states `abde`).
# l2fix R-3 (lane l2fix2): TOP joins the right guard only where a handoff row
# may take the run (`rb_top_rg`), so under `-fno-req-handoff` every run is
# L3's: `z(?=abc)` lists no run (its landmark `z`, req_byte 122),
# `bar(?=baz)` `626172`, `(?<=foo)bar(?=baz)` `666f6f626172` at -3 (BACK's
# `++ rg` gone too); `--engine=vm` keeps AHEAD (its attempt loop's handoff
# rows take it). S3716 (the condition dropped) is red on the `z(?=abc)` and
# `bar(?=baz)` cells; S3717 (BACK reading `rg` past it) on
# `(?<=foo)bar(?=baz)`'s `-fno-req-handoff` run cell.
lbad=""; nlk=0
if [ ! -x "$HBIN" ]; then
    lbad=" $HBIN is missing (make builds it);"
else
    while IFS=$'\t' read -r bin arm pat fact want wwhy; do
        nlk=$((nlk + 1))
        b="$PCREC"
        [ "$bin" = h ] && b="$HBIN"
        [ "$arm" = - ] && arm=""
        got="$(rget "$b" "$arm" "$pat" "$fact")"
        gval="${got%%$'\t'*}"; gwhy="${got#*$'\t'}"
        [ "$wwhy" = - ] && wwhy=""
        [ "$gval" = "$want" ] || lbad="$lbad '$pat'${arm:+ restore=$arm} $fact value [$gval], want [$want];"
        [ "$gwhy" = "$wwhy" ] || lbad="$lbad '$pat'${arm:+ restore=$arm} $fact why [$gwhy], want [$wwhy];"
    done <<'LKEOF'
p	-	xy(?=bc)[bc]c	req_whole_run	78796263	rate:builtin-prior
p	-	bar(?=baz)	req_whole_run	62617262617a	rate:builtin-prior
p	-	xy(?=bc)[bc]c	req_set	98,99,120,121	-
p	-	xy(?=bc)[bc]c	req_set_maxoff	98:2,99:3,120:0,121:1	-
h	look	xy(?=bc)[bc]c	req_whole_run	78796263/fffffeff	harness:look
h	look	xy(?=bc)[bc]c	req_set	99,120,121	harness:look
h	look	xy(?=bc)[bc]c	req_set_maxoff	99:3,120:0,121:1	harness:look
p	-	a(?=b)[bc]	req_byte	98	rate:builtin-prior
p	-	foo(?=bar)baz	req_whole_run	666f6f62617a	dead
h	look	foo(?=bar)baz	req_whole_run	666f6f62617a	harness:look
p	-	(?<=ab)(?<=cb)c	req_whole_run	none	dead
p	--engine=vm	(?<=ab)(?<=cb)c	req_whole_run	6263	dead
p	-	x[^\x00-\xff]y	req_whole_run	none	dead
p	-	x(?=[^\x00-\xff])y	req_whole_run	7879	dead
p	--harness=no-ctx-node	x(?=[^\x00-\xff])y	req_whole_run	7879	dead
h	look	x(?=[^\x00-\xff])y	req_whole_run	7879	harness:look
p	-	y(?=q)[pq].e(?=e)[ae]	req_set	101,113,121	-
h	tie	y(?=q)[pq].e(?=e)[ae]	req_set	101,113,121	-
p	-	x(?:[ab](?=b)){2}	req_set	98,120	-
h	rep	x(?:[ab](?=b)){2}	req_set	120	harness:rep
p	-	x[ab](?=b)()[ab]	req_set	98,120	-
h	empty	x[ab](?=b)()[ab]	req_set	120	harness:empty
h	rep	x(?:ab){2}(?=c)d	req_whole_run	6162	dead
h	rep	x(?:ab){2}(?=c)d	req_byte	98	harness:rep
p	-	xy(?=bc)[bc]c	run_pin	0:0+2	-
p	-	foo(?=b)[bc]{2,4}	run_pin	0:0+3	-
h	look	x[^\x00-\xff]y	req_whole_run	none	dead
p	-	x(?:foo(?=bar)baz)?y	req_whole_run	none	-
p	-	(?:foo(?=bar)baz|q)	req_whole_run	none	-
p	-	x(?!foo(?=bar)baz)y	req_whole_run	7879	rate:builtin-prior
p	-	(?:foo(?=bar)baz){0}x	req_whole_run	none	-
p	-	[ac]{17}[bc]{17}(?<=(?<=ca{16})b{17}).	req_whole_run	6161616161616161616161616161616161626262626262626262626262626262/fdfdffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff	rate:builtin-prior
p	--engine=vm	(?<=foo)bar	req_whole_run	666f6f626172	rate:builtin-prior
p	--engine=vm	(?<=foo)bar	req_landmark_maxoff	-3	-
p	-fno-req-handoff	(?<=foo)bar	run_pin	0:3+3	-
h	look	(?<=foo)bar	req_whole_run	626172	harness:look
p	--engine=vm	(?<=ab|b)c	req_whole_run	6263	rate:builtin-prior
p	--engine=vm	(?<=ab|b)c	req_landmark_maxoff	-1	-
p	--engine=vm	(?<=abc)x	req_whole_run	61626378	rate:builtin-prior
p	--engine=vm	(?<=qz)ab	req_byte	98	rate:builtin-prior
p	--engine=vm	(?<=foobar)\d*x	req_whole_run	666f6f626172	rate:builtin-prior
p	--engine=vm	(?<=foobar)\d*x	req_byte	120	rate:builtin-prior
p	-fno-req-handoff	(?<=foobar)\d*x	run_pin	none	-
p	--engine=vm	(?<=foo)	req_whole_run	666f6f	rate:builtin-prior
p	--engine=vm	(?<=foo)	req_byte	none	-
p	--engine=vm	(?<=a{32})b	req_landmark_maxoff	-32	-
p	--engine=vm	(?<=a{32})b	req_byte	98	rate:builtin-prior
p	-fno-req-handoff	(?<=a{32})b	run_pin	none	-
p	--engine=vm	(?<=a{20})b{20}	req_whole_run	6161616161616161616161616161616161616161626262626262626262626262	rate:builtin-prior
p	--engine=vm	(?<=a{20})b{20}	req_landmark_maxoff	-20	-
p	--engine=vm	(?<=foo)bar(?=baz)	req_whole_run	666f6f62617262617a	rate:builtin-prior
p	-	(?<=foo)bar	req_whole_run	626172	rate:builtin-prior
p	-	(?<=foo)bar	req_landmark_maxoff	0	-
p	-	(?<=qz)x?a:	req_whole_run	613a	rate:builtin-prior
p	-	(?<=qz)x?a:	req_landmark_maxoff	1	-
p	-	(?<=x)qzjv[a-z]*\d	req_landmark_maxoff	0	-
p	-	(?<=xyz)a+xyz	req_whole_run	78797a61	rate:builtin-prior
p	-	(?<=xyz)a+xyz	req_landmark_maxoff	-3	-
p	-	(?<=foo)	req_whole_run	666f6f	rate:builtin-prior
p	-	(?<=foobar)\d*x	req_whole_run	none	-
p	-fno-req-handoff	(?<=foo)bar	req_whole_run	666f6f626172	rate:builtin-prior
p	--engine=vm -fprefilter	(?<=qz)x?a:	req_whole_run	613a	rate:builtin-prior
p	--engine=vm -fprefilter	(?<=qz)x?a:	req_landmark_maxoff	1	-
p	-	(?<=qz)(?:a.|.a)	req_whole_run	none	-
p	-	(?<=qz)(?:a.|.a)	req_landmark_maxoff	1	-
p	--engine=vm	(?<=qz)(?:a.|.a)	req_whole_run	717a	rate:builtin-prior
p	--engine=vm	(?<=qz)(?:a.|.a)	req_landmark_maxoff	-2	-
p	-	(?<=a)(b)\1x	req_whole_run	6162	rate:builtin-prior
p	-	(?<=a)(b)\1x	req_landmark_maxoff	-1	-
p	-	bar(?=baz)	req_landmark_maxoff	0	-
p	-	bar(?=baz)	req_byte	98	rate:builtin-prior
p	--engine=vm	bar(?=baz)	req_whole_run	62617262617a	rate:builtin-prior
p	-	xyz(?=abc)	req_whole_run	78797a616263	rate:builtin-prior
p	-	[a-z]?[a-z]a(?=bc)	req_whole_run	[61-7a]616263	rate:builtin-prior
p	-	[a-z]?[a-z]a(?=bc)	req_landmark_maxoff	1	-
p	--engine=vm	[a-z]?[a-z]a(?=bc)	req_landmark_maxoff	1	-
p	-	(?<=foo)bar(?=baz)	req_whole_run	62617262617a	rate:builtin-prior
p	-	(?<=foo)bar(?=baz)	req_landmark_maxoff	0	-
p	--engine=vm -fprefilter	(?<=foo)bar(?=baz)	req_whole_run	62617262617a	rate:builtin-prior
p	--engine=vm	(?<=foo)bar(?=baz)	req_landmark_maxoff	-3	-
p	--engine=vm	(?<=foo)bar(?=baz)	req_byte	98	rate:builtin-prior
p	-fno-req-handoff	(?<=foo)bar(?=baz)	req_whole_run	666f6f626172	rate:builtin-prior
p	-fno-req-handoff	(?<=foo)bar(?=baz)	req_byte	98	rate:builtin-prior
p	-fno-req-handoff	(?<=foo)bar(?=baz)	run_pin	0:3+3	-
p	-	qz\w*x(?=yz)	req_whole_run	717a	rate:builtin-prior
p	-	qz\w*x(?=yz)	req_landmark_maxoff	0	-
p	--engine=vm	qz\w*x(?=yz)	req_whole_run	717a	rate:builtin-prior
p	--engine=vm	qz\w*x(?=yz)	req_landmark_maxoff	0	-
p	-	xyz\d*(?=abcd)	req_whole_run	78797a	rate:builtin-prior
p	-	xyz\d*(?=abcd)	req_landmark_maxoff	0	-
p	--engine=vm	xyz\d*(?=abcd)	req_whole_run	78797a	rate:builtin-prior
p	--engine=vm	xyz\d*(?=abcd)	req_landmark_maxoff	0	-
p	-	(?=abc)	req_whole_run	616263	rate:builtin-prior
p	-	(?=abc)	req_byte	none	-
p	-	a*(?=bc)	req_whole_run	6263	rate:builtin-prior
p	-	a*(?=bc)	req_landmark_maxoff	unbounded	decline:unbounded
p	-	[a-c]?(?=qz)	req_whole_run	717a	rate:builtin-prior
p	-	[a-c]?(?=qz)	req_landmark_maxoff	1	-
p	-	(?<=foo)(?=bar)	req_whole_run	666f6f626172	rate:builtin-prior
p	-	(?<=foo)(?=bar)	req_landmark_maxoff	-3	-
p	--engine=vm	(?<=foo)(?=bar)	req_whole_run	666f6f626172	rate:builtin-prior
p	-	item(*pla: done)	req_whole_run	6974656d20646f6e65	rate:builtin-prior
p	-	ab(?*cd)	req_whole_run	61626364	rate:builtin-prior
p	-	a{20}(?=bbbbbbbbbbbbbbbbbbbb)	req_whole_run	6161616161616161616161616161616161616161626262626262626262626262	rate:builtin-prior
p	-	(?<=foo)\w*(?=bar)	req_whole_run	666f6f	rate:builtin-prior
p	-	(?<=foo)\w*(?=bar)	req_landmark_maxoff	-3	-
p	--engine=vm	(?<=foo)\w*(?=bar)	req_whole_run	666f6f	rate:builtin-prior
p	--engine=vm	(?<=foo)\w*(?=bar)	req_landmark_maxoff	-3	-
p	-	(?<=f)\w*(?=bar)	req_whole_run	626172	rate:builtin-prior
p	-	(?<=f)\w*(?=bar)	req_landmark_maxoff	unbounded	decline:unbounded
p	--engine=vm	(?<=f)\w*(?=bar)	req_whole_run	626172	rate:builtin-prior
p	-	\d*xyz(?=abcd)	req_whole_run	78797a61626364	rate:builtin-prior
p	--engine=vm	\d*xyz(?=abcd)	req_whole_run	78797a61626364	rate:builtin-prior
p	-	ab\d?c(?=de)	req_whole_run	636465	rate:builtin-prior
p	-	ab\d?c(?=de)	req_landmark_maxoff	3	-
p	--engine=vm	ab\d?c(?=de)	req_whole_run	636465	rate:builtin-prior
p	-fno-req-handoff	z(?=abc)	req_whole_run	none	-
p	-fno-req-handoff	z(?=abc)	req_byte	122	rate:builtin-prior
p	-fno-req-handoff	bar(?=baz)	req_whole_run	626172	rate:builtin-prior
LKEOF
    for pat in 'a(?=b)[bc]' 'ab[xy](?=(?<=x)y)[xy]'; do
        nlk=$((nlk + 1))
        for side in on off; do
            fl=(); [ "$side" = off ] && fl=(--harness=no-ctx-node)
            "$TIMEOUT_BIN" 120 "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all "${fl[@]}" --emit-facts --pattern "$pat" > "$WORKDIR/lk.l" 2> /dev/null ||
                { lbad="$lbad '$pat' refused ($side);"; continue; }
            sect "$WORKDIR/lk.l" facts | grep -F "$(printf 'encoding=byte\t')" | arow req_whole_run /dev/stdin | col value > "$WORKDIR/lk.$side"
        done
        cmp -s "$WORKDIR/lk.on" "$WORKDIR/lk.off" && [ -s "$WORKDIR/lk.on" ] && ! grep -qx none "$WORKDIR/lk.on" ||
            lbad="$lbad '$pat' run [$(cat "$WORKDIR/lk.on")] with the context node, [$(cat "$WORKDIR/lk.off")] under --harness=no-ctx-node;"
    done
fi
echo "REACH: $nlk [facts-look] listing cell(s)"
if [ "$nlk" -eq 0 ] || [ -n "$lbad" ]; then
    bad "[facts-look] the lookaround item's listing is wrong:${lbad:- no cell was read}"
else
    ok "[facts-look] $nlk cells: a lookaround narrows the run and joins the set, --harness=restore=look restores the unit, dead is listed exactly where no attempt can match, and the run is the same under --harness=no-ctx-node"
fi

# [facts-choice] the run choice's rows ([LOOK-LOCATE] RM, src/facts/facts.c
# `run_choice_rows`): which of the walk's two candidates the artifact states.
# Each row is asked for BY NAME on one pattern, through the test-only trace
# `--harness=run-choice` (one `RUNCHOICE<TAB>row` line per choice, on stderr;
# it moves no byte, which the last arm holds: the artifact with the trace is
# the artifact without it). By hand: `--engine=vm` leaves no forward re-entry;
# the consumed run `d` of row 2's pattern is one byte, unstated, behind an
# unbounded part, so nothing is kept; `(?<=ab)cd` keeps `cd` at 0.
cbad=""; nch=0
if [ ! -x "$HBIN" ]; then
    cbad=" $HBIN is missing (make builds it);"
else
    mkdir -p "$WORKDIR/ch.on" "$WORKDIR/ch.off"
    while IFS=$'\t' read -r want arm pat; do
        nch=$((nch + 1))
        [ "$arm" = - ] && arm=""
        rm -f "$WORKDIR/ch.on/x.c" "$WORKDIR/ch.off/x.c"
        # shellcheck disable=SC2086
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm --harness=run-choice -p rx -o "$WORKDIR/ch.on/x.c" --pattern "$pat" > /dev/null 2> "$WORKDIR/ch.err" ||
            cbad="$cbad '$pat' ${arm:-default} refused under the trace;"
        # shellcheck disable=SC2086
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm -p rx -o "$WORKDIR/ch.off/x.c" --pattern "$pat" > /dev/null 2>&1 ||
            cbad="$cbad '$pat' ${arm:-default} refused;"
        rows="$(sed -n 's/^RUNCHOICE\t//p' "$WORKDIR/ch.err" | LC_ALL=C sort -u | tr '\n' ' ')"
        [ "$rows" = "$want " ] || cbad="$cbad '$pat' ${arm:-default} chose by row [${rows% }], want [$want];"
        cmp -s "$WORKDIR/ch.on/x.c" "$WORKDIR/ch.off/x.c" || cbad="$cbad '$pat' ${arm:-default}: the trace moves the artifact;"
    done <<'CHEOF'
no-reentry	--engine=vm	(?<=nop)st
landmark-free	-	(?<=key=)[a-z]+[^#]*d(?:$|^)
consumed	-	(?<=ab)cd
CHEOF
fi
echo "REACH: $nch [facts-choice] row(s) asked by name"
if [ "$nch" -ne 3 ] || [ -n "$cbad" ]; then
    bad "[facts-choice] the run choice's rows:${cbad:- $nch rows read, want 3}"
else
    ok "[facts-choice] each of the run choice's 3 rows answers its named pattern, and the trace that says so moves no byte"
fi

# [facts-scan] which scan a pattern takes (docs/design/caret_scan_design.md, "The
# table", "The bound"; src/opt/scan_choice.c): the row selection FORESEES on the
# tree and the row the TABLE answers on the NFA, both read before a denied row is
# passed over, through the test-only trace `--harness=scan-choice` (it moves no
# byte, held as above). Columns: options, forecast, table (`-`: no machine is
# built), the part (`-`: the whole pattern), the pattern. By hand: the called
# groups hold a `\G` or `^` that stands only inside a lookaround, and the machine
# carries a called group wherever it stands; `(?:\G){0}` is in the tree and in
# no machine, the one direction the forecast may be wrong; part `f` of a split
# is one attempt by request, so it is pinned though the pattern is not; a
# look-behind longer than one character beside `^` does not unpin it (r383);
# a set of two bytes, or of a byte and a long character, is no one byte;
# 0xE9 is one character of one byte in `byte` and of two in `utf8`; after "not
# ASCII" stands a character of several bytes, which is no one byte; a linked
# call's body is not read ("not known": `ordinary`), a spliced one's is.
# `(?:^a)?b$` compiles at all only while an optional item says nothing about
# where a match begins: the driver holds that walk to the machine it built.
sbad=""; nsc=0
if [ ! -x "$HBIN" ]; then
    sbad=" $HBIN is missing (make builds it);"
else
    while IFS=$'\t' read -r arm wb wt part pat; do
        nsc=$((nsc + 1))
        rm -f "$WORKDIR/ch.on/x.c" "$WORKDIR/ch.off/x.c"
        # shellcheck disable=SC2086
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm --harness=scan-choice -p rx -o "$WORKDIR/ch.on/x.c" --pattern "$pat" > /dev/null 2> "$WORKDIR/ch.err" ||
            sbad="$sbad '$pat' $arm refused under the trace: $(grep -v '^SCANCHOICE' "$WORKDIR/ch.err" | head -1);"
        # shellcheck disable=SC2086
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm -p rx -o "$WORKDIR/ch.off/x.c" --pattern "$pat" > /dev/null 2>&1 ||
            sbad="$sbad '$pat' $arm refused;"
        gb="$(awk -F'\t' -v p="$part" '$1=="SCANCHOICE" && $2==p && $3=="bound" {print $4}' "$WORKDIR/ch.err")"
        gt="$(awk -F'\t' -v p="$part" '$1=="SCANCHOICE" && $2==p && $3=="table" {print $4}' "$WORKDIR/ch.err")"
        [ "${gb:--}" = "$wb" ] && [ "${gt:--}" = "$wt" ] ||
            sbad="$sbad '$pat' $arm part $part: foreseen [$gb], answered [$gt], want [$wb], [$wt];"
        cmp -s "$WORKDIR/ch.on/x.c" "$WORKDIR/ch.off/x.c" || sbad="$sbad '$pat' $arm: the trace moves the artifact;"
    done <<'SCEOF'
-e byte	no-anchor	no-anchor	-	(?<=,)x
-e byte	gstart	no-anchor	-	(?:\G){0}[a-z]+@x
-e byte	gstart	gstart	-	(?:^|\G)a+
-e byte	gstart	gstart	-	(?=(\Ga|b)c)(?1)x
-e byte	gstart	gstart	-	(?!(\Ga|b)c)(?1)x|z
-e byte	gstart	gstart	-	(?<=(\Ga|b))(?1)x
-e byte	ordinary	ordinary	-	(?=(^a|b)c)(?1)x
-e byte	pinned	pinned	-	^abc
-e byte	pinned	pinned	-	^\w+(?<=ab)c
-e byte	ordinary	ordinary	-	(?:^|b)[a-c]+\d
-e byte	pinned	pinned	f	(?:^|b)[a-c]+\d
-e byte	one-byte-before	one-byte-before	-	(?m)^abc
-e byte	one-byte-before	one-byte-before	-	(?:\A|(?<=/))\.\.
-e byte	one-byte-before	one-byte-before	-	(?:^|(?<=\xe9))[a-c]+\d
-e byte	ordinary	ordinary	-	(?:^|(?<=[ab]))x
-e utf8	ordinary	ordinary	-	(?:^|(?<=[a\x{e9}]))x
-e utf8	ordinary	ordinary	-	(?:^|(?<=\x{e9}))[a-c]+\d
-e utf8	ordinary	ordinary	-	(?:^|(?<![\x00-\x7f]))[a-c]+\d
-e byte	one-byte-before	one-byte-before	-	(?(DEFINE)((?<=x)ab))(?:^q|(?1)c)
-e byte	ordinary	-	-	(?(DEFINE)((?<=x)a(?1)?b))(?:^q|(?1)c)
-e byte	ordinary	ordinary	-	(?:^a)?b$
SCEOF
fi
echo "REACH: $nsc [facts-scan] pattern(s) asked"
# selection acts on the forecast: beside a scan that may be the attempt scan, a
# look-behind longer than one character is what needs the VM, and is named; the
# second pattern's `^` stands only in a group it calls inside a lookaround. The
# control is the default, where the one-pass scan hosts the look-behind
for wp in '(?<=ab)c|^d' '(?<=bb)c(?1)(?=(^a|b)c)'; do
    got="$("$TIMEOUT_BIN" 120 "$PCREC" --features all --no-captures --engine=dfa -fno-one-pass-caret -p rx -o "$WORKDIR/sc.c" --pattern "$wp" 2>&1)"
    [ "$got" = 'pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)' ] ||
        sbad="$sbad '$wp' --engine=dfa says [$got];"
    got="$("$TIMEOUT_BIN" 120 "$PCREC" --features all --no-captures --engine=dfa -p rx -o "$WORKDIR/sc.c" --pattern "$wp" 2>&1)"
    case "$wp" in   # the second holds a lookahead the DFA cannot host either
        *'(?1)'*) [ "$got" = 'pcrec: (?=...) requires the VM engine, which --engine=dfa excludes (pattern offset 12)' ] ;;
        *)        [ -z "$got" ] ;;
    esac || sbad="$sbad '$wp' --engine=dfa says by default [$got];"
done
if [ "$nsc" -ne 21 ] || [ -n "$sbad" ]; then
    bad "[facts-scan] which scan a pattern takes:${sbad:- $nsc patterns read, want 21}"
else
    ok "[facts-scan] 21 patterns: selection foresees and the table answers the stated scan rows, the trace moves no byte, and a look-behind beside the attempt scan is named"
fi

# [REPEAT-RUN] the lever's REACH on a `.rxt` FILE compile (sar1mrg pairb,
# 2026-11-10): `--harness=restore=` reached `--pattern` but not
# `compile_sources`, so every file-path sweep under a restored arm ran the new
# form (vacuous). `(a{3,5}){3,6}` is an R1 mover: by default the run is
# emitted; restored (old form) it is `dominated`. The FILE compile must answer
# as the `--pattern` compile does, under the arm and without it.
if [ ! -x "$HBIN" ]; then
    bad "[facts-rep-file] $HBIN is missing (make builds it)"
else
    fbad=""
    printf 'pattern (a{3,5}){3,6}\nm "aaaaaaaaa" 0 9\n' > "$WORKDIR/fr.rxt"
    for arm in "" "--harness=restore=rep"; do
        mkdir -p "$WORKDIR/fr.d"; rm -f "$WORKDIR/fr.d"/*
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm "$WORKDIR/fr.rxt" -o "$WORKDIR/fr.d" > /dev/null 2>&1 || fbad="$fbad file compile ${arm:-default} refused;"
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm -p rx --emit-main -o "$WORKDIR/fr.p.c" --pattern '(a{3,5}){3,6}' > /dev/null 2>&1 || fbad="$fbad pattern compile ${arm:-default} refused;"
        fl="$(grep -hE 'define RX_REQ_(RUN|WHY) ' "$WORKDIR/fr.d"/*.c | tr '\n' ' ')"
        pl="$(grep -hE 'define RX_REQ_(RUN|WHY) ' "$WORKDIR/fr.p.c" | tr '\n' ' ')"
        [ -n "$fl" ] && [ "$fl" = "$pl" ] || fbad="$fbad ${arm:-default}: file [$fl] pattern [$pl];"
        case "$arm" in
            "") case "$fl" in (*emitted*) ;; (*) fbad="$fbad default does not emit the run;" ;; esac ;;
            *)  case "$fl" in (*dominated*) ;; (*) fbad="$fbad restore=rep did not restore the old form;" ;; esac ;;
        esac
    done
    if [ -n "$fbad" ]; then
        bad "[facts-rep-file] the harness lever does not reach a .rxt file compile like --pattern:$fbad"
    else
        ok "[facts-rep-file] --harness=restore=rep reaches a .rxt FILE compile as it reaches --pattern (R1 mover, default and restored)"
    fi
fi

# [facts-tie] span arms R1's tie rule has its own restore arm (`restore=tie`,
# src/facts/walk_arms.def): `abcd.efgh` holds two required 4-byte runs of equal
# information. By default the RARER one is stamped (`abcd` on the default
# rate table); restored, the predecessor's choice (the later, `efgh`). Both the
# --pattern compile and a .rxt FILE compile must answer so. (R-38 K38-2: the
# stamp's `@` is the searching site's; this `cover` artifact's window search
# may read a position outside the stamped run, so the `@` is optional here.)
if [ ! -x "$HBIN" ]; then
    bad "[facts-tie] $HBIN is missing (make builds it)"
else
    tbad=""
    printf 'pattern abcd.efgh\nm "abcdXefgh" 0 9\n' > "$WORKDIR/ft.rxt"
    for arm in "" "--harness=restore=tie"; do
        mkdir -p "$WORKDIR/ft.d"; rm -f "$WORKDIR/ft.d"/*
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm "$WORKDIR/ft.rxt" -o "$WORKDIR/ft.d" > /dev/null 2>&1 || tbad="$tbad file compile ${arm:-default} refused;"
        "$TIMEOUT_BIN" 120 "$HBIN" --features all $arm -p rx --emit-main -o "$WORKDIR/ft.p.c" --pattern 'abcd.efgh' > /dev/null 2>&1 || tbad="$tbad pattern compile ${arm:-default} refused;"
        fl="$(grep -hE 'define RX_REQ_RUN ' "$WORKDIR/ft.d"/*.c | tr '\n' ' ')"
        pl="$(grep -hE 'define RX_REQ_RUN ' "$WORKDIR/ft.p.c" | tr '\n' ' ')"
        [ -n "$fl" ] && [ "$fl" = "$pl" ] || tbad="$tbad ${arm:-default}: file [$fl] pattern [$pl];"
        case "$arm" in
            "") case "$fl" in (*'"61626364'[@\"]*) ;; (*) tbad="$tbad default does not stamp the rarer run;" ;; esac ;;
            *)  case "$fl" in (*'"65666768'[@\"]*) ;; (*) tbad="$tbad restore=tie did not restore the predecessor's run;" ;; esac ;;
        esac
    done
    if [ -n "$tbad" ]; then
        bad "[facts-tie] the tie arm is wrong:$tbad"
    else
        ok "[facts-tie] --harness=restore=tie reaches --pattern and a .rxt FILE compile alike (abcd.efgh: rarer run by default, the predecessor's restored)"
    fi
fi

# [facts-tie-min] [FACTS-POSMASS] the rarity a run is judged by is its RAREST
# position's, the one a scan is placed on, not its commonest: `ze.th` holds two
# required 2-byte runs, `ze` with the rarest byte of the four and the
# commonest one, so the least-mass rule stamps `ze` and a most-mass rule `th`
# (`abcd.efgh` above reads the same either way). Reach proof: S4892.
mpc="$("$TIMEOUT_BIN" 120 "$PCREC" --features all -p rx -o - --pattern 'ze.th' 2>/dev/null | grep -E 'define RX_REQ_RUN ')"
case "$mpc" in
    *'"7a65'[@\"]*) ok "[facts-tie-min] ze.th stamps the run holding the rarest byte (ze)" ;;
    *) bad "[facts-tie-min] ze.th stamps [$mpc], expected the run 7a65 (ze), whose z is the rarest byte" ;;
esac

# [facts-ahead] [RUN-POS-SET] stage 3 (DEFAULT since the S2 joint landing,
# lane s2land) and stage 2a rule (1) (DEFAULT since lane r1on, abi 107, the
# manager's ON ruling on the s2r1b census). The default walk is the stage-3
# DOMAIN (a run position any set of at most 128 members, no cube clause) with
# alt_normal_form.md §6's `rr_alt` row 1 (every branch `all`, equal
# untruncated width: the alternation is `all`, its run the per-position
# union); the restored arm `alt` of build/pcrec-harness
# (`--harness=restore=alt`, src/facts/walk_arms.def) is row 2 alone, so each
# rule (1) cell has its restored twin. Every cell is a real compile the kit
# must ACCEPT: the rows from `[α-ω]foo` down are the ones today's kit refused
# before Part D (K-1, docs/dev/lanes/rps3b_report.md "go green only after the
# flip"), so a kit that regresses to cube-only run positions reds here as
# REFUSED. Rule (1)'s cells deny altcls (bits 10, 11) where altcls would
# otherwise factor the alternation into a class before the walk sees it.
# Expectations by hand from req.c's rules (the memo's §3 table, alt_normal_form
# §5 stage 2a's predicted movers, readiness memo U-d's `cat|dog` ->
# `{c,d}{a,o}{t,g}`), each confirmed on the landing build. `xy(?:ab|abc)zw` is
# S-c, the unequal-width control row 1 must never claim (S3130 drops the
# equal-width test). The rows from `AKIA|...` down are one witness per mover
# class of the s2r1b census (lane/s2r1 508bec313, docs/dev/lanes/
# s2r1b_report.md "MOVERS BY CLASS"): literal-set branches, the head- vs
# tail-aligned union, a repeat of a capturing alternation, nested groups,
# zero-width branches, the empty branch, a utf8 range lowered to equal-width
# byte branches, the handoff-shrinking repeat, and `(?i)Ελληνικά`, whose
# outer alternation has a 3-byte fold branch (U+1FBE) beside 2-byte ones, so
# the run ENDS at the fold set's common head.
abad=""; nah=0
aget() { # aget <levers> <denies> <enc> <pattern> -> the req_whole_run value
    local lv=() dn=()
    case "$1" in (*alt*) lv+=(--harness=restore=alt) ;; esac
    [ "$2" = noaltcls ] && dn=(-fno-altcls-merge -fno-altcls-factor)
    "$TIMEOUT_BIN" 120 "$HBIN" --features all "${lv[@]}" "${dn[@]}" -e "$3" --emit-facts --pattern "$4" > "$WORKDIR/ah.l" 2> "$WORKDIR/ah.err" ||
        { printf 'REFUSED(%s)' "$(head -1 "$WORKDIR/ah.err")"; return; }
    sect "$WORKDIR/ah.l" facts | grep -F "$(printf 'encoding=%s\t' "$3")" | arow req_whole_run /dev/stdin | col value
}
if [ ! -x "$HBIN" ]; then
    abad=" $HBIN is missing (make builds it);"
else
    while IFS=$'\t' read -r lv dn enc pat want; do
        nah=$((nah + 1))
        got="$(aget "$lv" "$dn" "$enc" "$pat")"
        [ "$got" = "$want" ] || abad="$abad [$lv $dn $enc] '$pat' req_whole_run [$got], want [$want];"
    done <<'AHEOF'
-	-	byte	\d{3}-\d{4}	[30-39][30-39][30-39]2d[30-39][30-39][30-39][30-39]
-	-	byte	[a-z]{8}	[61-7a][61-7a][61-7a][61-7a][61-7a][61-7a][61-7a][61-7a]
-	-	byte	xy/users\d+	78792f7573657273[30-39]
-	-	byte	\w+@example\.com	[30-3941-5a5f61-7a]406578616d706c652e636f6d
-	-	byte	GET /[a-z]+ HTTP	[61-7a]2048545450
-	-	utf8	(?i)xyzłw	[5878][5979][5a7a]c5[8182][5777]
-	noaltcls	byte	abcd(?:ab|ab)efgh	61626364616265666768
alt	noaltcls	byte	abcd(?:ab|ab)efgh	616263646162
-	noaltcls	byte	(?:ab|Ab)(?:cd|Cd)(?:ef|Ef)	416243644566/dfffdfffdfff
alt	noaltcls	byte	(?:ab|Ab)(?:cd|Cd)(?:ef|Ef)	41624364/dfffdfff
-	noaltcls	byte	xy(?:ab|ac)zw	787961627a77/fffffffeffff
alt	noaltcls	byte	xy(?:ab|ac)zw	61627a77/fffeffff
-	noaltcls	byte	xy(?:abc|abd)zw	78796162[6364]7a77
alt	noaltcls	byte	xy(?:abc|abd)zw	6162[6364]7a77
-	noaltcls	byte	xy(?:ab|abc)zw	78796162
alt	noaltcls	byte	xy(?:ab|abc)zw	78796162
-	-	utf8	[α-ω]foo	[cecf][80-89b1-bf]666f6f
-	-	utf8	abc[α-ω]defg	616263[cecf][80-89b1-bf]64656667
alt	-	utf8	abc[α-ω]defg	[cecf][80-89b1-bf]64656667
-	-	utf8	(?i)αβγ	ce[91b1][cecf][9092b2]ce[93b3]
alt	-	utf8	(?i)αβγ	ce[91b1][cecf][9092b2]
-	-	utf8	(?i)xyzβw	[5878][5979][5a7a][cecf][9092b2][5777]
alt	-	utf8	(?i)xyzβw	[5878][5979][5a7a][cecf][9092b2]
-	-	utf8	(?i)москва	[b2d0d1][8183a1]d0[9aba][d0e1][92b2]
-	-	byte	cat|dog	[6364][616f][6774]
alt	-	byte	cat|dog	[6364][616f][6774]
-	-	byte	(?:ab|cd)xy	[6163][6264]7879
alt	-	byte	(?:ab|cd)xy	[6163][6264]7879
-	-	byte	q(?:cat|dog)q	71[6364][616f][6774]71
alt	-	byte	q(?:cat|dog)q	71[6364][616f][6774]
-	noaltcls	byte	xy(?:ab|cd|ef)zw	7879[616365][626466]7a77
alt	noaltcls	byte	xy(?:ab|cd|ef)zw	[616365][626466]7a77
-	-	byte	AKIA|AGPA|AIDA|AROA	41[47494b52][44494f50]41
alt	-	byte	AKIA|AGPA|AIDA|AROA	41[47494b52][44494f50]
-	-	byte	frank|zred|brad	[62667a]72[6165][646e]
alt	-	byte	frank|zred|brad	[62727a][6172][61656e][646b]
-	-	byte	((a)|b){3}c	[6162][6162][6162]63
alt	-	byte	((a)|b){3}c	none
-	noaltcls	byte	(a(b|c)(d|e))	616264/fffefe
alt	noaltcls	byte	(a(b|c)(d|e))	none
-	-	byte	-+(?:(?=a)|)A	2d41
alt	-	byte	-+(?:(?=a)|)A	none
-	noaltcls	byte	abcd(?:|)efgh	6162636465666768
alt	noaltcls	byte	abcd(?:|)efgh	61626364
-	-	utf8	x[\x{800}-\x{ffff}]y	78e0808079/fff0c0c0ff
alt	-	utf8	x[\x{800}-\x{ffff}]y	78e08080/fff0c0c0
-	noaltcls	utf8	(?i)Ελληνικά	[cecf][95b5]ce[9bbb]ce[9bbb]ce[97b7]ce[9dbd][cdcee1][8599b9be]
alt	noaltcls	utf8	(?i)Ελληνικά	ce9bce9b/ffdfffdf
-	noaltcls	byte	(?:ab|ba|aa|bb){24}c	[6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162][6162]63
alt	noaltcls	byte	(?:ab|ba|aa|bb){24}c	[6162][6162][6162][6162]
-	-	byte	ab|a\Gb	6162
alt	-	byte	ab|a\Gb	none
AHEOF
fi
echo "REACH: $nah [facts-ahead] listing cell(s)"
if [ "$nah" -eq 0 ] || [ -n "$abad" ]; then
    bad "[facts-ahead] the stage-3 run or rule (1)'s default lists the wrong run:${abad:- no cell was read}"
else
    ok "[facts-ahead] $nah cells: the default walk states stage-3 set positions the kit accepts and makes an equal-width all-branch alternation all (never an unequal one), each rule (1) cell beside its restore=alt twin"
fi

# ---- [facts-groups] (header above) ----
GOCHK="$TREE/tests/codegen/group_offsets_check.py"
# The manifest arms' row counts, pinned here: re-pin ON PURPOSE when a
# manifest file gains or loses a row (r240 F5).
GO_EXPECT="census=820,gate=43,unread=13,selftest=19,witness=8"
if goout=$("$TIMEOUT_BIN" 600 python3 -I "$GOCHK" "$PCREC" "$TREE" --expect "$GO_EXPECT" 2>&1); then
    ok "[facts-groups] manifest: $(printf '%s\n' "$goout" | tail -1)"
else
    printf '%s\n' "$goout" | head -20 >&2
    bad "[facts-groups] the C group_offsets fact disagrees with the manifest: $(printf '%s\n' "$goout" | tail -1)"
fi
# ENC <TAB> PATTERN <TAB> VALUE, written by hand from fixcap_design.md 2.1.
ngh=0; ghbad=
while IFS=$'\t' read -r genc gpat gwant; do
    [ -z "$gpat" ] && continue
    ngh=$((ngh + 1))
    ggot=$("$TIMEOUT_BIN" 60 "$PCREC" --features all -e "$genc" --emit-facts --pattern "$gpat" \
               2>"$WORKDIR/gh_err" | awk -F'\t' '$2 == "group_offsets" { print $7 }')
    [ "$ggot" = "$gwant" ] ||
        ghbad="$ghbad [$genc] $gpat: want $gwant, got '${ggot}'$( [ -s "$WORKDIR/gh_err" ] && printf ' (%s)' "$(head -1 "$WORKDIR/gh_err")")"
done <<'GHEOF'
byte	foo(bar)	g1=S+3..S+6
byte	^(ab)c	g1=S+0..S+2
byte	x([a-z]*)	g1=S+1..E-0
byte	(a)+b	g1=E-2..E-1
byte	(?:(a)b){3}	g1=S+4..S+5
byte	a(b|c)+d	g1=E-2..E-1
byte	(a|bc)d	g1=S+0..E-1
byte	(a)|b	g1=tracked(unset-path)
byte	x(a)?y	g1=tracked(unset-path)
byte	(a|bc)(d|ef)	g1=tracked(width);g2=tracked(width)
byte	^(a?)(?2)$(?(DEFINE)(a))	g1=S+0..E-1;g2=dead
byte	(?!(a))b	g1=tracked(lookaround)
byte	(?=(a|bc))x	g1=tracked(lookaround)
byte	(?=(a)|b)x	g1=tracked(lookaround)
byte	a\K(b)	g1=tracked(start-reset)
byte	(a)b\K	g1=tracked(start-reset)
byte	(a)\1	g1=tracked(read)
byte	abc	none
utf8	x(é)y	g1=S+1..S+3
utf8	([\x{80}-\x{7ff}])z	g1=S+0..S+2
utf8	x(.)y	g1=S+1..E-1
utf8	(a|\x{e9})+$	g1=tracked(width)
utf8	(?i)k(a)y	g1=E-2..E-1
GHEOF
echo "REACH: $ngh [facts-groups] hand row(s)"
if [ "$ngh" -lt 23 ] || [ -n "$ghbad" ]; then
    bad "[facts-groups] hand rows ($ngh read):${ghbad:- fewer rows than written}"
else
    ok "[facts-groups] $ngh hand rows list the value design 2.1 gives, byte and utf8"
fi
# (c) routes: TARGET <TAB> FILE <TAB> ENGINE <TAB> NCAPS
nrt=0; rtbad=
while IFS=$'\t' read -r rt rf reng rnc; do
    [ -z "$rt" ] && continue
    nrt=$((nrt + 1))
    rh="$WORKDIR/route_$rt"
    if ! "$TIMEOUT_BIN" 120 "$PCREC" --features all "$TREE/tests/rxtsource/fixtures/$rf" \
            --target "$rt" -o "$rh.c" >/dev/null 2>&1; then
        rtbad="$rtbad $rt: did not compile"; continue
    fi
    up=$(printf '%s' "$rt" | tr '[:lower:]' '[:upper:]')
    geng=$(cat "$rh.c" "$rh.h" 2>/dev/null | awk -v m="${up}_ENGINE" '$1 == "#define" && $2 == m { print $3; exit }')
    gnc=$(cat "$rh.c" "$rh.h" 2>/dev/null | awk -v m="${up}_NCAPS" '$1 == "#define" && $2 == m { print $3; exit }')
    [ "$geng" = "\"$reng\"" ] && [ "$gnc" = "$rnc" ] || rtbad="$rtbad $rt: want $reng/$rnc, got $geng/$gnc"
    # zerocall: the delivered rows stay in the named-group table (design 4.5)
    if [ "$rt" = zerocall ]; then
        for nrow in '{ "s.kept", 4, 4, "piece" }' '{ "s.other", 5, 5, "piece" }'; do
            grep -qF "$nrow" "$rh.c" "$rh.h" 2>/dev/null || rtbad="$rtbad zerocall: no row $nrow"
        done
    fi
done <<'RTEOF'
selfcall	deliver_forms.rxtin	vm	6
sitecall	deliver_forms.rxtin	vm	6
plaincall	deliver_forms.rxtin	dfa	2
zerocall	deliver_zerocall.rxtin	dfa	6
zerocallplain	deliver_zerocall.rxtin	dfa	2
RTEOF
if [ "$nrt" -ne 5 ] || [ -n "$rtbad" ]; then
    bad "[facts-groups] composition routes ($nrt read):${rtbad:- fewer rows than written}"
else
    ok "[facts-groups] $nrt composition routes: the delivered call keeps the VM, the {0}-call is a DFA with every slot"
fi
# (d) THE LISTINGS of the composition targets (section 12), written by hand
# from design 2.3 and 4.5: TARGET <TAB> FILE <TAB> VALUE. The delivered set
# is keyed on the SITE's destination slots (g4, g5), never the callee's
# groups; a call every path to which crosses a {0} delivers nothing.
nls=0; lsbad=
while IFS=$'\t' read -r lt lf lwant; do
    [ -z "$lt" ] && continue
    nls=$((nls + 1))
    lgot=$("$TIMEOUT_BIN" 120 "$PCREC" --features all --emit-facts "$TREE/tests/rxtsource/fixtures/$lf" \
               --target "$lt" 2>"$WORKDIR/ls_err" | awk -F'\t' '$2 == "group_offsets" { print $7 }')
    [ "$lgot" = "$lwant" ] ||
        lsbad="$lsbad $lt: want $lwant, got '${lgot}'$( [ -s "$WORKDIR/ls_err" ] && printf ' (%s)' "$(head -1 "$WORKDIR/ls_err")")"
done <<'LSEOF'
selfcall	deliver_forms.rxtin	g1=dead;g2=dead;g3=dead;g4=tracked(read:delivered);g5=tracked(read:delivered)
sitecall	deliver_forms.rxtin	g1=dead;g2=dead;g3=dead;g4=tracked(read:delivered);g5=tracked(read:delivered)
zerocall	deliver_zerocall.rxtin	g1=dead;g2=dead;g3=dead;g4=dead;g5=dead
LSEOF
if [ "$nls" -ne 3 ] || [ -n "$lsbad" ]; then
    bad "[facts-groups] composition listings ($nls read):${lsbad:- fewer rows than written}"
else
    ok "[facts-groups] $nls composition listings: the delivered slots read read:delivered, a {0}-call's are dead"
fi

# [FLIP-LOSSES] unit 4 [facts-landctx]: the `lookbehind_descs` and
# `landmark_ctx` facts against the fixtures written from the design
# (tests/lookaround/landctx_fixtures.tsv; the runner's own floors and planted
# control). Run on the pcrec-harness beside $PCREC, the build under test (a
# plant reaches it here; the fixtures name --harness= levers).
if PCREC_HARNESS="$BIN_DIR/pcrec-harness" bash "$TREE/tests/lookaround/run_landctx_fixtures.sh" > "$WORKDIR/landctx" 2>&1; then
    ok "[facts-landctx] $(grep -c 'rows passed' "$WORKDIR/landctx") facts' fixtures: $(grep 'rows passed' "$WORKDIR/landctx" | tr '\n' ' ')"
else
    bad "[facts-landctx] $(grep -E '^FAIL' "$WORKDIR/landctx" | head -5 | tr '\n' ';')"
fi

echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
