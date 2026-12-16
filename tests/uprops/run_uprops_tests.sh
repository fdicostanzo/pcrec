#!/usr/bin/env bash
# tests/uprops/run_uprops_tests.sh — module `unicode-props` ([M5.0] stage 3):
# the structural and differential checks a `.rxt` file cannot make.
#
# SIX SECTIONS (§6 is [UPROP-MORE]'s, below §5), each asking something none of the others can:
#
#   §1 THE GENERATED TABLE IS NOT STALE. `third_party/ucd-16.0.0/generate.py
#      --check` re-derives the generated Unicode table from the vendored UCD
#      and fails if the committed file is not what the generator produces.
#      `src/parse/cls_bits.inc`'s precedent, made mechanical: the .inc's own
#      banner says "never hand-edited" and this is what makes that true.
#
#   §2 THE SHIPPED NAME SET, from a HAND-WRITTEN list. The list below is
#      derived from `docs/design/utf8_design.md` §3.4's families and the UCD's
#      own category vocabulary — the PROMISE side — never read out of the
#      generated table, so a property the generator silently dropped is a red
#      cell here rather than a name nobody asks about. The count is asserted
#      in BOTH directions against the .inc's row count, which is what closes
#      the other half (a property the generator silently ADDED).
#
#   §3 THE MEMBERSHIP DIFFERENTIAL. Every shipped property, both encodings,
#      the WHOLE code-point space, pcrec's own emitted artifacts against
#      libpcre2 — see `uprops_compare.py` for the Unicode-version drift policy
#      that makes this runnable on boxes whose oracle is not the pin.
#      SKIPS LOUDLY without libpcre2 (PC-3's pattern).
#
#   §4 THE SEMANTIC INVARIANTS pcrec can be held to WITHOUT an oracle, and
#      they are the ones a version-drifted oracle cannot arbitrate: `\P{X}` is
#      the complement of `\p{X}` within the encoding's alphabet, `\p{^X}` is
#      `\P{X}`, `\P{^X}` is `\p{X}`, and a caseless `\p{Lu}` is `\p{L&}`.
#      These hold at EVERY Unicode version, so they are the part of the check
#      that never degrades to a drift budget.
#   §5 THE SIZE-CAP LADDER'S LAST RUNG ([PF-DROP], D135): `(\p{Xwd})` under
#      `utf8`, rescued at default axes by dropping the VM hybrid's
#      prefilter, matches `\p{Xwd}` over the whole code-point space.
#
#   §6 BLOCK, AGE AND THE PYTHON CROSS-CHECKS ([UPROP-MORE], D178). Block and Age
#      are pcrec extensions libpcre2 refuses, so the data files are their own
#      oracle (uprops_ucdref.py re-reads them); Bidi_Mirrored and Bidi_Class
#      are also held to python's unicodedata where it is Unicode 16.0.0; and the
#      new axes' spelling identities and caseless invariance, oracle-free.
#
# Env: PCREC, CC, KEEP=1, ENC (limit to one encoding), UPROPS_NAMES (limit the
#   name set — for bisecting, never for a green run).

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
export WATCHDOG_SECTION="uprops"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
HARNESS_BIN="${PCREC_HARNESS:-$(dirname "$PCREC")/pcrec-harness}"
CC="${CC:-gcc}"
KEEP="${KEEP:-0}"

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-uprops.XXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "run_uprops_tests.sh: KEEP=1, kept: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()   { pass=$((pass+1)); echo "  ok: $*"; }
bad()  { fail=$((fail+1)); echo "FAIL: $*"; }

# THE HAND-WRITTEN CATEGORY LIST — the PROMISE side (design §3.4 + the UCD's
# own general-category vocabulary), deliberately not read from the generated
# table.  A name here that pcrec cannot compile is a red cell; a name pcrec
# ships that is NOT promised is caught by `uprops_names.py` in §2.
NAMES_MAJOR="C L M N P S Z"
NAMES_SUB="Lu Ll Lt Lm Lo Mn Mc Me Nd Nl No Pc Pd Ps Pe Pi Pf Po Sm Sc Sk So Zs Zl Zp Cc Cf Cs Co Cn"
NAMES_DERIVED="L& Lc Any Xan Xps Xsp Xuc Xwd"
CATEGORIES="$NAMES_MAJOR $NAMES_SUB $NAMES_DERIVED"

# [UPROP-MORE] THE BINARY PROPERTIES AND Bidi_Class, hand-written PROMISE side:
# the 55 long names libpcre2 10.46 accepts (measured by probing every row of
# PropertyAliases.txt's "Binary Properties" section) plus `ASCII`, and the 23
# short Bidi_Class names (PCRE2 refuses the long ones).  The UCD has eighteen
# more binary properties (Hyphen, Other_*, Expands_On_*, ...) that PCRE2
# refuses; they are NOT promised and `uprops_names.py` fails if the table
# ships one.  Short aliases are re-derived from the vendored
# PropertyAliases.txt by `uprops_names.py`, not listed here.
NAMES_BINARY="ASCII ASCII_Hex_Digit Alphabetic Bidi_Control Bidi_Mirrored \
Cased Case_Ignorable Changes_When_Casefolded Changes_When_Casemapped \
Changes_When_Lowercased Changes_When_Titlecased Changes_When_Uppercased Dash \
Deprecated Default_Ignorable_Code_Point Diacritic Emoji_Modifier_Base \
Emoji_Component Emoji_Modifier Emoji Emoji_Presentation Extender \
Extended_Pictographic Grapheme_Base Grapheme_Extend Grapheme_Link Hex_Digit \
ID_Compat_Math_Continue ID_Compat_Math_Start ID_Continue Ideographic ID_Start \
IDS_Binary_Operator IDS_Trinary_Operator IDS_Unary_Operator Join_Control \
Logical_Order_Exception Lowercase Math Modifier_Combining_Mark \
Noncharacter_Code_Point Pattern_Syntax Pattern_White_Space \
Prepended_Concatenation_Mark Quotation_Mark Radical Regional_Indicator \
Soft_Dotted Sentence_Terminal Terminal_Punctuation Unified_Ideograph Uppercase \
Variation_Selector White_Space XID_Continue XID_Start"
BC_VALUES="AL AN B BN CS EN ES ET FSI L LRE LRI LRO NSM ON PDF PDI R RLE RLI RLO S WS"
NAMES_BC=""
for v in $BC_VALUES; do NAMES_BC="$NAMES_BC bc=$v"; done
NAMES_MORE="$NAMES_BINARY $NAMES_BC"

# THE SCRIPT NAMES ([M5.0] stage 5) come from the VENDORED SOURCE rather than
# from a fourth hand-written list, and the honest reason is that 171 values in
# four spellings each is not a list a human keeps right.  What that costs is
# stated where it is enforced (`uprops_names.py`'s own header): the source and
# the generated table share an origin, so this half cannot see a name PCRE2
# has and the UCD does not — that is the LIVE ORACLE's question, and PC-3's
# `check_gated_uprops_space` is where it is asked.
script_values() {
    awk -F';' '/^sc ;/ { gsub(/ /, "", $3);
                         if ($3 != "Katakana_Or_Hiragana") print $3 }' \
        "$ROOT_DIR/third_party/ucd-16.0.0/PropertyValueAliases.txt"
}

# THE DIFFERENTIAL'S POPULATION, per encoding, and the split is measured
# rather than tidy.  Under `byte` the universe is Latin-1, and only SEVENTEEN
# scripts have a code point at or below U+00FF (fifteen of them only through
# Script_Extensions, via U+00B7 MIDDLE DOT's fifteen-script list) — every
# other script's byte set is emptied by the encoding clamp, so 300-odd
# empty-vs-empty comparisons would buy the `make test` path minutes and one
# fact.  The byte arm therefore sweeps the seventeen plus a named EMPTY
# CONTROL, and `uprops_names.py` asserts the seventeen are exactly the scripts
# with a low code point, in both directions, so this list cannot silently stop
# being the right one.  The utf8 arm — opt-in — sweeps every value.
BYTE_SCRIPTS="Avestan Carian Common Coptic Duployan Elbasan Georgian \
Glagolitic Gothic Greek Gunjala_Gondi Han Latin Lydian Mahajani Old_Permic \
Shavian"
BYTE_SCRIPT_CONTROLS="Cyrillic Hiragana Katakana Kawi Thaana Unknown"

echo "== §1 the generated table is not stale =="
if python3 "$ROOT_DIR/third_party/ucd-16.0.0/generate.py" --check; then
    ok "the generated Unicode table matches what the generator produces from the vendored UCD"
else
    bad "the generated Unicode table is STALE — regenerate it (the message above says how)"
fi

# [DATA-PLAN] A1: everything below that needs the table's CONTENTS reads this
# program's output (the interface's own rows), never the generated file.
. "$ROOT_DIR/tests/lib/unit_cc.sh"
if ! { unit_build "$WORKDIR/ucd_dump" "$SCRIPT_DIR/ucd_dump.c" \
       && "$WORKDIR/ucd_dump" > "$WORKDIR/ucd_dump.tsv"; }; then
    bad "ucd_dump.c did not build or run (no table to read below)"
fi

echo "== §2 the shipped name set =="
if [ -z "${UPROPS_NAMES:-}" ]; then
    if UPROPS_BINARY="$NAMES_BINARY" UPROPS_BC="$BC_VALUES" \
            python3 "$SCRIPT_DIR/uprops_names.py" "$ROOT_DIR/third_party/ucd-16.0.0" \
            "$WORKDIR/ucd_dump.tsv" $CATEGORIES; then
        pass=$((pass+4))   # the script prints its own four ok: lines
    else
        bad "the shipped name set and the promise disagree (above)"
    fi
fi
compiles() {    # compiles <spelling> — with module unicode-props enabled
    "$TIMEOUT_BIN" 30 "$PCREC" --features unicode-props -p rx \
        -o "$WORKDIR/n.c" --pattern "\\p{$1}" >/dev/null 2>&1
}
cat_n=0
for n in $CATEGORIES; do
    cat_n=$((cat_n+1))
    compiles "$n" || bad "\\p{$n} does not compile with module unicode-props enabled"
done
[ "$fail" = "0" ] && ok "all $cat_n promised general-category names compile"
# EVERY SCRIPT VALUE IN EVERY NAMESPACE, because the three spellings are three
# different lookups over three different masks and a value can be reachable in
# one and missing from another.
script_n=0
for n in $(script_values); do
    script_n=$((script_n+1))
    for spell in "$n" "sc=$n" "scx=$n"; do
        compiles "$spell" || bad "\\p{$spell} does not compile with module unicode-props enabled"
    done
done
[ "$fail" = "0" ] && ok "all $script_n script values compile in all three namespaces (bare, sc=, scx=)"

more_n=0
for n in $NAMES_MORE; do
    more_n=$((more_n+1))
    compiles "$n" || bad "\\p{$n} does not compile with module unicode-props enabled"
done
[ "$fail" = "0" ] && ok "all $more_n promised binary-property and Bidi_Class names compile"

# sweep_names <enc> <outfile> NAME... — compile each \p{NAME}, sweep the whole
# code-point space of its emitted artifact, append `NAME lo-hi ...` to <outfile>.
sweep_names() {
    local enc="$1" out="$2" n extra="" maxcp comp="$PCREC"; shift 2
    # `--harness=no-premul-table` is an ANSWER-IDENTICAL axis (D82, and
    # `make test-axes` is what holds it to that), taken here because several
    # properties exceed D84's emitted-source cap under `utf8` at default
    # axes (see the lane report's size census).  Using it keeps the
    # differential's POPULATION the whole shipped set rather than the subset
    # that happens to fit: a property nobody can compile is a size finding,
    # not a reason to stop checking what it matches.
    [ "$enc" = "utf8" ] && { extra="--harness=no-premul-table"; comp="$HARNESS_BIN"; }
    maxcp=0xFF; [ "$enc" = "utf8" ] && maxcp=0x10FFFF
    : > "$out"
    for n in "$@"; do
        if ! "$TIMEOUT_BIN" 60 "$comp" --features unicode-props -e "$enc" $extra \
                -p rx -o "$WORKDIR/g.c" --pattern "\\p{$n}" >/dev/null 2>&1; then
            bad "$enc: \\p{$n} does not compile (the differential cannot run on it)"
            continue
        fi
        if ! gen_cc "uprops $enc \\p{$n}" "$CC" -O1 -std=gnu11 -I "$WORKDIR" \
                -DUPROPS_ARTIFACT='"g.c"' -DUPROPS_MAXCP=$maxcp \
                -o "$WORKDIR/sweep" "$SCRIPT_DIR/uprops_sweep.c" >/dev/null 2>&1; then
            bad "$enc: the sweep driver does not build against \\p{$n}'s artifact"
            continue
        fi
        printf '%s' "$n" >> "$out"
        gen_run "uprops $enc \\p{$n}" "$WORKDIR/sweep" 2>/dev/null >> "$out" \
            || bad "$enc: the sweep over \\p{$n} did not complete"
    done
}

echo "== §3 the membership differential =="
# [ORACLE-LINK] (D98, 2026-09-09): direct-links libpcre2 now, so the probe
# moves to BUILD time — tests/lib/resolve_pcre2.sh, before the compile is
# even attempted, rather than uprops_oracle.c's old runtime dlopen check.
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
if [ "$PCRE2_AVAILABLE" != "1" ]; then
    echo "SKIP: uprops: libpcre2 not resolvable (pkg-config libpcre2-8 absent"
    echo "SKIP: uprops: or its .pc file not on PKG_CONFIG_PATH, and a bare"
    echo "SKIP: uprops: '-lpcre2-8' compile+link probe with \$CC also failed)"
    echo "SKIP: uprops: — the \\p membership differential (44 properties x"
    echo "SKIP: uprops: both encodings x the whole code-point space) did not"
    echo "SKIP: uprops: run. §1/§2/§4 still ran."
elif ! "$CC" -O1 -std=gnu11 -Wall -Wextra -Werror -I "$ROOT_DIR/tests/fuzz" \
        $PCRE2_CFLAGS -o "$WORKDIR/uprops_oracle" "$SCRIPT_DIR/uprops_oracle.c" \
        $PCRE2_LIBS; then
    bad "uprops_oracle.c does not build"
else
    ver_line=$("$WORKDIR/uprops_oracle" --version)
    lib_ver=$(printf '%s' "$ver_line" | cut -f1)
    uni_ver=$(printf '%s' "$ver_line" | cut -f2)
    pin=$("$WORKDIR/ucd_dump" --version)
    echo "  oracle: libpcre2 $lib_ver, Unicode $uni_ver; pcrec pinned at Unicode $pin"
    for enc in ${ENC:-byte utf8}; do
        # `--harness=no-premul-table` is an ANSWER-IDENTICAL axis (D82, and
        # `make test-axes` is what holds it to that), taken here because five
        # of the 44 properties exceed D84's emitted-source cap under `utf8` at
        # default axes — see the lane report's size census. Using it keeps the
        # differential's POPULATION the whole shipped set rather than the
        # subset that happens to fit, which is the honest choice: a property
        # nobody can compile is a size finding, not a reason to stop checking
        # what it matches.
        # THE POPULATION, per encoding — see BYTE_SCRIPTS above for why the
        # two differ.  Both namespaces of each script are swept, because the
        # bare/`scx=` set and the `sc=` set are DIFFERENT sets on 151 of the
        # 171 values and a differential over one of them says nothing about
        # the other.
        if [ "$enc" = "byte" ]; then
            scripts="$BYTE_SCRIPTS $BYTE_SCRIPT_CONTROLS"
        else
            scripts="$(script_values)"
        fi
        NAMES="$CATEGORIES $NAMES_MORE"
        for s in $scripts; do NAMES="$NAMES $s sc=$s"; done
        NAMES="${UPROPS_NAMES:-$NAMES}"
        sweep_names "$enc" "$WORKDIR/pcrec-$enc.txt" $NAMES
        "$WORKDIR/uprops_oracle" "$enc" $NAMES > "$WORKDIR/oracle-$enc.txt" 2>/dev/null
        echo "  -- $enc --"
        # [ORWIRE] docs/design/oracle_interface.md §9 Step 1's migration
        # wiring: the utf8 arm ALSO consults the COMMITTED 10.46 reference
        # store (oracle_store/libpcre2-10.46/membership.tsv), beside — never
        # instead of — the live-oracle comparison above. The store holds only
        # the utf8-arm capture (tests/oracle/CLAUDE.md), so the byte arm's
        # comparison is unchanged. uprops_compare.py prints its own
        # provenance ([LIVE]/[STORE]) and coverage split every run.
        store_args=""
        if [ "$enc" = "utf8" ] && [ -f "$ROOT_DIR/oracle_store/libpcre2-10.46/membership.tsv" ]; then
            store_args="$ROOT_DIR/oracle_store libpcre2 10.46 utf8"
        fi
        if python3 "$SCRIPT_DIR/uprops_compare.py" "$WORKDIR/pcrec-$enc.txt" \
                "$WORKDIR/oracle-$enc.txt" "$pin" "$uni_ver" $store_args; then
            ok "$enc: pcrec and libpcre2 agree on every shipped property over the whole code-point space (within the stated drift budget; utf8 additionally checked exact against the committed 10.46 store)"
        else
            bad "$enc: the membership differential found an unexplained disagreement"
        fi
    done
fi

echo "== §4 the oracle-free semantic invariants =="
# Each cell is a pair of patterns pcrec must give the SAME artifact answer
# for, checked by sweeping both and comparing the member lists.  No oracle is
# consulted, so no Unicode version can weaken them.
sweep_one() {   # sweep_one <enc> <pattern> <outfile>
    local enc="$1" pat="$2" out="$3" extra="" maxcp=0xFF comp="$PCREC"
    [ "$enc" = "utf8" ] && { extra="--harness=no-premul-table"; maxcp=0x10FFFF; comp="$HARNESS_BIN"; }
    "$TIMEOUT_BIN" 60 "$comp" --features unicode-props -e "$enc" $extra \
        -p rx -o "$WORKDIR/inv.c" --pattern "$pat" >/dev/null 2>&1 || return 1
    gen_cc "uprops inv $enc $pat" "$CC" -O1 -std=gnu11 -I "$WORKDIR" \
        -DUPROPS_ARTIFACT='"inv.c"' -DUPROPS_MAXCP=$maxcp \
        -o "$WORKDIR/invsweep" "$SCRIPT_DIR/uprops_sweep.c" >/dev/null 2>&1 || return 1
    gen_run "uprops inv $enc $pat" "$WORKDIR/invsweep" 2>/dev/null > "$out"
}
# The caseless arm uses the CLI's own `-i` rather than an inline `(?i)`: the
# inline spelling is module `modifiers`, and asking for a second module would
# make a red cell here ambiguous between the two.
sweep_one_i() { # sweep_one_i <enc> <pattern> <outfile>
    local enc="$1" pat="$2" out="$3" extra="" maxcp=0xFF comp="$PCREC"
    [ "$enc" = "utf8" ] && { extra="--harness=no-premul-table"; maxcp=0x10FFFF; comp="$HARNESS_BIN"; }
    "$TIMEOUT_BIN" 60 "$comp" --features unicode-props -i -e "$enc" $extra \
        -p rx -o "$WORKDIR/inv.c" --pattern "$pat" >/dev/null 2>&1 || return 1
    gen_cc "uprops inv -i $enc $pat" "$CC" -O1 -std=gnu11 -I "$WORKDIR" \
        -DUPROPS_ARTIFACT='"inv.c"' -DUPROPS_MAXCP=$maxcp \
        -o "$WORKDIR/invsweep" "$SCRIPT_DIR/uprops_sweep.c" >/dev/null 2>&1 || return 1
    gen_run "uprops inv -i $enc $pat" "$WORKDIR/invsweep" 2>/dev/null > "$out"
}
same() {        # same <enc> <patA> <patB> <label>
    if ! sweep_one "$1" "$2" "$WORKDIR/a.txt"; then bad "$4: '$2' did not build"; return; fi
    if ! sweep_one "$1" "$3" "$WORKDIR/b.txt"; then bad "$4: '$3' did not build"; return; fi
    if cmp -s "$WORKDIR/a.txt" "$WORKDIR/b.txt"; then ok "$4 ($1)"
    else bad "$4 ($1): '$2' and '$3' answer different member sets"; fi
}
differ() {      # differ <enc> <patA> <patB> <label> — the non-vacuity control
    if ! sweep_one "$1" "$2" "$WORKDIR/a.txt"; then bad "$4: '$2' did not build"; return; fi
    if ! sweep_one "$1" "$3" "$WORKDIR/b.txt"; then bad "$4: '$3' did not build"; return; fi
    if cmp -s "$WORKDIR/a.txt" "$WORKDIR/b.txt"; then
        bad "$4 ($1): '$2' and '$3' answer the SAME member set — this control is meant to disagree, so the comparison above proves nothing"
    else ok "$4 ($1), control disagrees as required"; fi
}
for enc in ${ENC:-byte utf8}; do
    same   "$enc" '\p{^L}'   '\P{L}'   "caret negation is \\P"
    same   "$enc" '\P{^L}'   '\p{L}'   "caret under \\P double-negates"
    same   "$enc" '[^\p{L}]' '\P{L}'   "class negation of a property agrees with \\P"
    differ "$enc" '\p{L}'    '\P{L}'   "\\p and \\P are not the same set"
done
# [M5.0] stage 5 — THE SPELLING IDENTITIES AND THE ONE THAT MUST DISAGREE.
#
# The `differ` cell is the stage's whole finding as a check, and it is the
# only one of these that can be red for an interesting reason: `\p{Greek}` is
# `Script | Script_Extensions` and `\p{sc=Greek}` is `Script` alone, so an
# implementation that read `Scripts.txt` and wired every namespace to it
# passes all four `same` cells and fails this one.  U+0342 COMBINING GREEK
# PERISPOMENI is the code point it turns on, and it is in the corpus as a
# match cell too.
#
# It holds under `byte` as well, for a reason worth stating rather than
# relying on: U+00B7 MIDDLE DOT's Script is Common and its Script_Extensions
# name fifteen scripts including Greek, so the two sets differ inside Latin-1
# and the byte arm is not quietly comparing two empty sets.
for enc in ${ENC:-byte utf8}; do
    same   "$enc" '\p{scx=Greek}'    '\p{Greek}'      "the bare spelling IS scx="
    same   "$enc" '\p{Script=Greek}' '\p{sc=Greek}'   "Script= is sc="
    same   "$enc" '\p{scx:Greek}'    '\p{scx=Greek}'  "the : separator is the = separator"
    same   "$enc" '\p{Grek}'         '\p{Greek}'      "the four-letter alias is the long name"
    same   "$enc" '\p{sc=Grek}'      '\p{sc=Greek}'   "the alias carries into the sc= namespace"
    same   "$enc" '\p{^Greek}'       '\P{Greek}'      "caret negation works on a script"
    differ "$enc" '\p{sc=Greek}'     '\p{Greek}'      "sc= is NOT the bare spelling"
done
# THE CASELESS RULE, measured (mod_uprops.c's one `pcrec_ucd_find` call, ucd_tables.h): under `-i`,
# `Lu`/`Ll`/`Lt` ARE `L&` and every other property is unchanged.  Both
# directions are asserted, because a build that ignored caselessness entirely
# would pass the second set of cells alone.
ci_same() {     # ci_same <enc> <ci-pattern> <plain-pattern> <label>
    local enc="$1"
    if ! sweep_one_i "$enc" "$2" "$WORKDIR/a.txt"; then bad "$4: built no artifact"; return; fi
    if ! sweep_one "$enc" "$3" "$WORKDIR/b.txt"; then bad "$4: built no artifact"; return; fi
    if cmp -s "$WORKDIR/a.txt" "$WORKDIR/b.txt"; then ok "$4 ($enc)"
    else bad "$4 ($enc): -i $2 and $3 answer different member sets"; fi
}
for enc in ${ENC:-byte utf8}; do
    ci_same "$enc" '\p{Lu}' '\p{L&}' "caseless \\p{Lu} is \\p{L&}"
    ci_same "$enc" '\p{Ll}' '\p{L&}' "caseless \\p{Ll} is \\p{L&}"
    ci_same "$enc" '\p{Lt}' '\p{L&}' "caseless \\p{Lt} is \\p{L&}"
    ci_same "$enc" '\p{L}'  '\p{L}'  "caseless \\p{L} is unchanged"
    ci_same "$enc" '\p{Nd}' '\p{Nd}' "caseless \\p{Nd} is unchanged"
    # SCRIPTS ARE CASELESS-INVARIANT, in every namespace.  MEASURED
    # exhaustively at the stage (171 values x 3 spellings over every code
    # point CaseFolding.txt names, zero differences), which is what makes the
    # generator right to give a script row the same span twice.
    ci_same "$enc" '\p{Greek}'     '\p{Greek}'     "caseless \\p{Greek} is unchanged"
    ci_same "$enc" '\p{sc=Greek}'  '\p{sc=Greek}'  "caseless \\p{sc=Greek} is unchanged"
    ci_same "$enc" '\p{scx=Latin}' '\p{scx=Latin}' "caseless \\p{scx=Latin} is unchanged"
    differ  "$enc" '\p{Lu}' '\p{L&}' "\\p{Lu} and \\p{L&} differ WITHOUT -i"
done

echo "== §5 the size-cap ladder's last rung ([PF-DROP], D135) =="
# `(\p{Xwd})` under `-e utf8` is a VM hybrid whose byte-DFA PREFILTER alone
# puts it over the 1,000,000-byte total cap. The ladder's last rung drops the
# prefilter and re-emits; before D135 the compile REFUSED (the failing
# direction: build this section's first cell at 736a07f1 and it is red).
# Asked here, at DEFAULT axes, because a flag would be the caller choosing
# the smaller form rather than the ladder choosing it. This section holds
# what the rescued artifact MATCHES; tests/resource/run_resource_tests.sh's
# [PF-DROP] section holds what compiling it does (stamps, note, identity with
# `-fno-prefilter`, and `--size-cap=refuse`'s refusal).
# A utf8-arm section (the witness is `utf8`-only, and the sweep is the whole
# code-point space), so `make test-uprops`'s byte arm skips it and
# `make test-uprops-utf8` runs it.
# [START-LANDING] (lane slbuild, 2026-10-10): the witness takes the `landing`
# start by default and then fits with its prefilter (a FIT mover), so the
# compile denies that row to keep reaching the rung whose artifact this
# section sweeps; `-fno-start-landing` is masked and moves no answer.
# RE-AIMED 2026-11-06 (lane altfix): [RUN-POS-SET] stage 1 shrank
# `(\p{Xwd})`'s tables (933,498 B), so it fits with its prefilter and no
# longer reaches the rung. `(\p{Xwd}|\p{Nd}x|\p{Sc}y)` does (hybrid
# 1,058,204 B) and has the same member set over this sweep's subject: `\p{Nd}`
# is inside `\p{Xwd}`, and no `\p{Sc}` code point is followed by `y` in the
# ascending code-point string, so every match is one `\p{Xwd}` member.
wit='(\p{Xwd}|\p{Nd}x|\p{Sc}y)'
mkdir -p "$WORKDIR/pd"
case " ${ENC:-byte utf8} " in
  *" utf8 "*) ;;
  *) echo "SKIP: uprops §5: ENC excludes utf8 (make test-uprops-utf8 runs it)"; wit="" ;;
esac
if [ -z "$wit" ]; then :
elif "$TIMEOUT_BIN" 60 "$PCREC" -e utf8 -fno-start-landing -p rx -o "$WORKDIR/pd/pd.c" \
        --pattern "$wit" 2>"$WORKDIR/pd.err"; then
    ok "utf8: $wit compiles at default axes (the prefilter-drop rung rescued it)"
    # WHAT IT MATCHES: the whole code-point space, against the plain
    # `\p{Xwd}` artifact §3 holds to libpcre2 (oracle-free, so it runs on
    # every box) and, where the oracle is here, against libpcre2 directly.
    if gen_cc "uprops pfdrop" "$CC" -O1 -std=gnu11 -I "$WORKDIR/pd" \
            -DUPROPS_ARTIFACT='"pd.c"' -DUPROPS_MAXCP=0x10FFFF \
            -o "$WORKDIR/pdsweep" "$SCRIPT_DIR/uprops_sweep.c" >/dev/null 2>&1 &&
       { printf 'Xwd'; gen_run "uprops pfdrop" "$WORKDIR/pdsweep" 2>/dev/null; } > "$WORKDIR/pd.txt" &&
       sweep_one utf8 '\p{Xwd}' "$WORKDIR/px.txt"; then
        if cmp -s <(tail -c +4 "$WORKDIR/pd.txt") "$WORKDIR/px.txt"
        then ok "utf8: $wit answers \\p{Xwd}'s member set over the whole code-point space"
        else bad "utf8: $wit and \\p{Xwd} answer different member sets"; fi
        if [ "$PCRE2_AVAILABLE" = "1" ] && [ -x "$WORKDIR/uprops_oracle" ]; then
            # `Xwd`'s drift exception is stated over `Mn` and `Pc`, and the
            # drift policy reads each side's own `Cn`, so the comparator
            # needs pcrec's own sweep of all three beside it.
            for n in Mn Pc Cn; do
                sweep_one utf8 "\\p{$n}" "$WORKDIR/pdx.txt" &&
                    { printf '%s' "$n"; cat "$WORKDIR/pdx.txt"; } >> "$WORKDIR/pd.txt"
            done
            "$WORKDIR/uprops_oracle" utf8 Xwd Mn Pc Cn > "$WORKDIR/pdo.txt" 2>/dev/null
            if python3 "$SCRIPT_DIR/uprops_compare.py" "$WORKDIR/pd.txt" \
                    "$WORKDIR/pdo.txt" "$pin" "$uni_ver" >/dev/null
            then ok "utf8: $wit agrees with libpcre2 $lib_ver (within the stated drift budget)"
            else bad "utf8: $wit disagrees with libpcre2 $lib_ver"; fi
        else
            echo "SKIP: uprops §5: no libpcre2 oracle here; the member set was checked against \\p{Xwd}'s artifact only"
        fi
    else bad "utf8: the membership sweep over $wit did not run"; fi
else
    bad "utf8: $wit REFUSED at default axes: $(head -c 300 "$WORKDIR/pd.err")"
fi

echo "== §6 Block, Age and the python cross-checks ([UPROP-MORE]) =="
# Block and Age are pcrec EXTENSIONS beyond PCRE2 (D178): libpcre2 refuses
# both prefixes, so §3's oracle cannot arbitrate them.  `uprops_ucdref.py`
# re-reads `Blocks.txt` / `DerivedAge.txt` itself and compares the artifacts'
# whole-space member sets exactly (and checks the structure no single set
# shows).  The same sweep file feeds the python `unicodedata` control for
# Bidi_Mirrored / Bidi_Class, which needs no oracle either.
for enc in ${ENC:-byte utf8}; do
    ext_names=$(python3 -I "$SCRIPT_DIR/uprops_ucdref.py" names \
                "$ROOT_DIR/third_party/ucd-16.0.0" "$enc") \
        || { bad "$enc: uprops_ucdref.py names failed"; continue; }
    sweep_names "$enc" "$WORKDIR/ext-$enc.txt" $ext_names
    if python3 -I "$SCRIPT_DIR/uprops_ucdref.py" ext \
            "$ROOT_DIR/third_party/ucd-16.0.0" "$enc" "$WORKDIR/ext-$enc.txt"
    then pass=$((pass+1)); else bad "$enc: Block/Age disagree with the data files"; fi
    sweep_names "$enc" "$WORKDIR/py-$enc.txt" Bidi_Mirrored $NAMES_BC
    if python3 -I "$SCRIPT_DIR/uprops_ucdref.py" pyuni "$enc" "$WORKDIR/py-$enc.txt"
    then pass=$((pass+1)); else bad "$enc: Bidi_Mirrored/Bidi_Class disagree with python unicodedata"; fi
done
# The spelling identities of the new axes (oracle-free, like §4's).
for enc in ${ENC:-byte utf8}; do
    same   "$enc" '\p{bc=R}'            '\p{Bidi_Class:R}'   "bc= is Bidi_Class:"
    same   "$enc" '\p{Alpha}'           '\p{Alphabetic}'     "the short alias is the long name"
    same   "$enc" '\p{WSpace}'          '\p{space}'          "PropertyAliases' third spelling"
    same   "$enc" '\p{blk=Basic_Latin}' '\p{Block:BasicLatin}' "blk= is Block: , loose names"
    same   "$enc" '\p{blk=ASCII}'       '\p{Block=Basic Latin}'  "the block's short alias"
    same   "$enc" '\p{^Alphabetic}'     '\P{Alphabetic}'     "caret negation works on a binary property"
    same   "$enc" '[^\p{Emoji}]'        '\P{Emoji}'          "class negation of a binary property"
    differ "$enc" '\p{Emoji}'           '\p{Emoji_Presentation}' "Emoji is not Emoji_Presentation"
    ci_same "$enc" '\p{Alphabetic}' '\p{Alphabetic}' "caseless \\p{Alphabetic} is unchanged"
    ci_same "$enc" '\p{Lowercase}'  '\p{Lowercase}'  "caseless \\p{Lowercase} is unchanged"
    ci_same "$enc" '\p{bc=L}'       '\p{bc=L}'       "caseless \\p{bc=L} is unchanged"
done
echo "== §7 the generator's coverage check is live ([UPROP-MORE]) =="
# The generator FAILS when a promised property name has no source line (K35: a
# population nobody counts).  A check that has never been seen failing is a
# claim, so each cell below damages a COPY of the vendored data and demands the
# generator's refusal by name.  The control (an undamaged copy) must pass
# `--check`, which proves the copy is a faithful stand-in and the failures
# below are the damage's.
sab="$WORKDIR/sab"
mkdir -p "$sab/third_party" "$sab/src/parse" "$sab/src/core" "$sab/src/enc"
cp -R "$ROOT_DIR/third_party/ucd-16.0.0" "$sab/third_party/ucd-16.0.0"
# the generator names its own products (--list-products), so no file name is repeated here
for f in $(python3 "$ROOT_DIR/third_party/ucd-16.0.0/generate.py" --list-products); do
    cp "$ROOT_DIR/$f" "$sab/$f"
done
gen_sab() { python3 "$sab/third_party/ucd-16.0.0/generate.py" --check 2>&1; }
restore() { cp "$ROOT_DIR/third_party/ucd-16.0.0/$1" "$sab/third_party/ucd-16.0.0/$1"; }
if gen_sab >/dev/null; then ok "control: an undamaged copy of the data passes the generator's --check"
else bad "control: an undamaged copy of the data FAILS --check, so the cells below prove nothing"; fi
sab_cell() {    # sab_cell <file> <sed-delete-ERE> <expected message ERE> <label>
    sed -E "/$2/d" "$ROOT_DIR/third_party/ucd-16.0.0/$1" > "$sab/third_party/ucd-16.0.0/$1"
    out=$(gen_sab); rc=$?
    if [ "$rc" != "0" ] && printf '%s' "$out" | grep -Eq "$3"; then ok "sabotage: $4"
    else bad "sabotage: $4 -- rc=$rc, output: $(printf '%s' "$out" | tail -2 | tr '\n' ' ' | head -c 200)"; fi
    restore "$1"
}
sab_cell PropList.txt '; Variation_Selector( |$)' "promised binary property 'Variation_Selector' has no source" \
    "a binary property with no line in PropList.txt is refused by name"
sab_cell emoji-data.txt '; Extended_Pictographic( |#|$)' "promised binary property 'Extended_Pictographic' has no source" \
    "a binary property with no line in emoji-data.txt is refused by name"
sab_cell DerivedCoreProperties.txt '; Default_Ignorable_Code_Point( |#|$)' "promised binary property 'Default_Ignorable_Code_Point' has no source" \
    "a binary property with no line in DerivedCoreProperties.txt is refused by name"
sab_cell DerivedBidiClass.txt '; FSI( |#|$)' "promised Bidi_Class 'FSI' has no source" \
    "a Bidi_Class value with no line in DerivedBidiClass.txt is refused by name"
sab_cell Blocks.txt '; Greek and Coptic' "disagree on the block list" \
    "a block missing from Blocks.txt is refused"
sab_cell DerivedAge.txt '; 16\.0( |#|$)' "disagree on the age list" \
    "an age with no line in DerivedAge.txt is refused"
# A planted WRONG ALIAS: the generator still runs, but the table it writes
# differs from the committed one, so --check names it STALE.
sed -E 's/^Alpha( *);/Alfa\1;/' "$ROOT_DIR/third_party/ucd-16.0.0/PropertyAliases.txt" \
    > "$sab/third_party/ucd-16.0.0/PropertyAliases.txt"
out=$(gen_sab); rc=$?
if [ "$rc" != "0" ] && printf '%s' "$out" | grep -q "STALE"; then
    ok "sabotage: a planted wrong alias (Alpha -> Alfa) makes the committed table STALE"
else bad "sabotage: a planted wrong alias was not detected -- rc=$rc"; fi
restore PropertyAliases.txt
echo "== §8 the D27 blinded corpus's two independent oracles (tests/uprops/d27) =="
# d27/*.rxt rides test-corpus for pcrec's answers; `d27_check.py` re-derives
# each expectation WITHOUT pcrec: `ucd` from the vendored UCD files (single
# code point blocks, incl. the Age/Block extensions libpcre2 refuses), `pcre2`
# from libpcre2 (every block it can compile).  Each arm is shown live by a
# planted wrong expectation.
d27="$SCRIPT_DIR/d27"
if python3 -I "$d27/d27_check.py" ucd; then pass=$((pass+1)); else bad "d27 corpus disagrees with the UCD files"; fi
if pkg-config --exists libpcre2-8 2>/dev/null; then
    if python3 -I "$d27/d27_check.py" pcre2 --list >"$WORKDIR/d27p2.log" 2>&1
    then pass=$((pass+1)); tail -1 "$WORKDIR/d27p2.log"
    else bad "d27 corpus disagrees with libpcre2"; tail -5 "$WORKDIR/d27p2.log"; fi
else echo "SKIP: libpcre2-8 absent -- the d27 libpcre2 arm did not run"; fi
mkdir -p "$WORKDIR/d27sab"
sed '0,/^n "A"/s//m "A" 0 1/' "$d27/emoji.rxt" > "$WORKDIR/d27sab/emoji.rxt"
for arm in ucd pcre2; do
    [ "$arm" = pcre2 ] && ! pkg-config --exists libpcre2-8 2>/dev/null && continue
    if python3 -I "$d27/d27_check.py" $arm "$WORKDIR/d27sab/emoji.rxt" >/dev/null
    then bad "sabotage: a planted wrong d27 expectation passed the $arm arm"
    else ok "sabotage: a planted wrong d27 expectation fails the $arm arm"; fi
done
echo
echo "uprops: $pass passed, $fail failed"
[ "$fail" = "0" ] || exit 1
