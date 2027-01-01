#!/usr/bin/env bash
# tests/lookaround/run_lookaround_diff.sh — [M6.6.2]'s behavioural instrument
# for module `lookaround`: the things tests/lookaround/*.rxt structurally
# CANNOT assert, each against libpcre2.
#
#   §1  THE `# pcre2-only` SWEEP. `tests/harness/verify_rxt.py` cross-checks
#       every corpus expectation against python3 `re` — except in a
#       `# pcre2-only` block, which is precisely where it cannot. This module
#       has a WHOLE FILE in that state (`nonatomic_ahead.rxt`: python has no
#       `(?*` at all, design §7 G5), so without this section the non-atomic
#       family — one of the two the module ships — would have exactly ONE
#       oracle behind it, the same one that generated its expectations. This
#       section drives every such pattern through libpcre2 at EVERY startpos
#       over a shared subject set and compares THE MATCH SPAN AND EVERY GROUP
#       SPAN.
#
#   §2  THE ATOMICITY DISCRIMINATOR ARM, and it is the only section whose
#       population is required to DISAGREE with itself. `(?=(a|ab))\1$` and
#       `(?*(a|ab))\1$` differ in exactly one thing — whether the assertion
#       commits to the body's first success — and design §2.2 measures that on
#       "abab" as NOMATCH vs (2,4). A compiler that emitted the cut for both
#       (sabotage S131) or for neither (S122) answers the two IDENTICALLY, so
#       the section asserts an EXACT number of disagreeing cells as well as
#       agreement with libpcre2 on each side. An arm that only checked
#       agreement would go green on both sabotages.
#
#   §3  THE FOLLOW-SCOPING ARM (design §3.2.1), over a generated `a^k b`
#       family rather than the two hand cells. The failure it exists for is
#       the one silent miscompile in §3: an unscoped `v->fmin` bounds a
#       lookahead body by the follow's width, and because the body's bytes and
#       the follow's bytes ARE THE SAME BYTES that bound is a double-count.
#       On the POSITIVE form the cost is a missed match; on the NEGATIVE form
#       the pruned body FAILS, which makes the assertion HOLD — a FALSE MATCH.
#       Both polarities are swept here, at every width, because the second is
#       the direction a span-comparing suite is least likely to be pointed at.
#
#   §4  THE ENGINE ARMS AND THE ANSWER GATE ([CHECKERS] U2e-2 gate item 3,
#       docs/design/checkers/checkers.md): every cell of the DEFAULT selection's
#       artifact compared with libpcre2 (the VERDICT), and `--engine=vm`'s
#       artifact compared with libpcre2 too as a SECOND OPINION (a VM
#       disagreement is a counted NOTE naming the cell, never the verdict).
#       Without a lever the default is a VM artifact that carries the DFA
#       PREFILTER, built from the lookaround-ERASED pattern (src/ir/nfa.c
#       lowers an A_LOOK to an epsilon): sound as a filter and a MISCOMPILE as
#       a machine, and only SR-8's VM_ONLY stamp stands between the two
#       readings (sabotage S126 removes the stamp; this arm and the corpus's
#       own capture-free `(?=a)b` cell are what see it). The default is the
#       checker PRODUCT's DFA artifact (since [CHECKERS] U3 step 4), and the
#       per-site COUNT pins below say it reached every emitter site the gate
#       names; they are counted only with LOOK_FLAGS empty (any flag moves the
#       artifacts they count: the deny, `--engine=vm`, `-fprefilter`; review
#       r232 F4). `make test-lookaround` runs the script twice: the default,
#       and LOOK_FLAGS=-fno-long-lookaround-dfa (the deny's program keeps its
#       answer net, review r232 F1).
#
# EVERY POPULATION IS ASSERTED EXACT, NEVER PRINTED, and never as a floor. A
# sweep that generated nothing prints the same silence as one that agreed
# everywhere, and this project's own record is full of that shape.
#
# IT REUSES `tests/backrefs/bref_oracle.py` AND `tests/backrefs/bref_batch.c`
# RATHER THAN COPYING THEM. Design §10.2 asks for `la_oracle.py` and a batch
# driver "modelled on" those two; MODELLED ON would have meant a third copy of
# one mechanism (tests/atomic_groups/ already holds the second), and D24 is the
# standing rule against a second home for one fact. Neither file is
# backref-specific in behaviour: the oracle takes `<key>\t<ngroups>\t<pattern>`
# and sweeps every startpos over a subject directory, and the driver takes
# `<subject-file>\t<startpos>` on stdin and prints the span plus every
# `RX_NCAPS` group pair. Both are what this module needs, unchanged.
#
# Usage: bash tests/lookaround/run_lookaround_diff.sh
# Env: PCREC, CC, GENCFLAGS, KEEP=1, LOOK_FLAGS
#
# LOOK_FLAGS ([CHECKERS] U2e; checkers.md 6.3, r126 A10): extra compiler flags
# appended to EVERY compile this script runs except vlb_accept.py's (its own
# driver), e.g. LOOK_FLAGS=-fno-long-lookaround-dfa (the twin: the VM's
# answers; the default is the product machine's answer gate since U3 step 4).
#
# SKIPS LOUDLY when libpcre2 is absent (PC-3's pattern), never silently.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"   # [ORACLE-LINK] D98: exports PCREC_PCRE2_PATH for the python ctypes oracle this script invokes
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
LOOK_FLAGS="${LOOK_FLAGS:-}"
. "${ROOT_DIR}/tests/lib/gen_timeout.sh"  # [K37] pcrec_run
. "$ROOT_DIR/tests/lib/cc_resolve.sh"   # [MACPORT] resolves a real GNU gcc when bare gcc is Apple clang
KEEP="${KEEP:-0}"
GENCFLAGS="${GENCFLAGS:--O1 -std=gnu11}"
ORACLE="$ROOT_DIR/tests/backrefs/bref_oracle.py"
BATCH="$ROOT_DIR/tests/backrefs/bref_batch.c"
FEATS="lookaround,backrefs,atomic-groups,assertions,classes,modifiers,named-groups,match-start-reset"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "lookaround-diff: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }
finish() { echo; echo "checks passed: $pass"; echo "checks failed: $fail"; \
           [ "$fail" -eq 0 ] || exit 1; exit 0; }
die()    { bad "$1"; finish; }

[ -x "$PCREC" ] || die "compiler $PCREC is missing or not executable — run \`make\` first"
[ -f "$ORACLE" ] || die "the shared libpcre2 oracle $ORACLE is missing"
[ -f "$BATCH" ]  || die "the shared batch driver $BATCH is missing"

# ---- the libpcre2 oracle, or a LOUD skip --------------------------------
if ! python3 -c "
import sys, os
sys.path.insert(0, os.path.join('$ROOT_DIR', 'docs', 'design',
                                'eng_brep_measurements', 'probes'))
import pcre2_ctypes" 2>"$WORKDIR/oracle.log"; then
    echo "SKIP: libpcre2 is not available, so this differential cannot run:"
    sed 's/^/  /' "$WORKDIR/oracle.log"
    echo "SKIP: tests/lookaround/run_lookaround_diff.sh SKIPPED (no oracle)"
    echo
    echo "checks passed: 0"
    echo "checks failed: 0"
    exit 0
fi

# ---- the shared subject set ---------------------------------------------
# Chosen from the corpus's own alphabet, plus the two families §2 and §3 need.
SUBJDIR="$WORKDIR/subjects"
mkdir -p "$SUBJDIR"
i=0
# [M6.6.2 wave D] SEVEN SUBJECTS ADDED FOR THE LOOKBEHIND, and they are added
# rather than assumed: §1's population tripled at this wave and the sweep is
# only as sharp as the subjects it runs over. A differing-width lookbehind
# needs a subject where ONE branch fits and the other does not (`ax`, `bcx`,
# `cx`), §2.4's preference-order cells need `aac`/`ac`/`c` to tell branch 1
# from branch 2 by its captures, and §3.6's F4 fourth row is measured on
# `baca` specifically. Adding them re-derived §2's disagreement count in the
# same change, which is why that number moved too.
for s in "" "a" "b" "x" "ab" "ba" "aa" "bb" "abc" "abd" "aab" "aba" "abab" \
         "aaab" "xabc" "aabb" "bacba" "aaaab" "aaaac" \
         "c" "ac" "aac" "ax" "cx" "bcx" "baca"; do
    printf '%s' "$s" > "$SUBJDIR/$(printf 's%02d' "$i")"
    i=$((i + 1))
done
NSUBJ=$i
[ "$NSUBJ" -eq 26 ] || die "the subject set is $NSUBJ files, not the 26 this script's population guards are computed against"
ok "subject set: $NSUBJ subjects, shared by every section below"

# ---- one artifact, many cells: compile + run a pattern over the sweep ----
# $1 pattern, $2 extra pcrec args, $3 output file. Prints ncaps-1 on stdout.
run_arm() {
    local pat="$1" extra="$2" out="$3"
    local d="$WORKDIR/arm$RANDOM$RANDOM"
    mkdir -p "$d"
    printf '%s\n' "$d" > "$WORKDIR/last_arm"   # §4's site floors read the artifact (a file: callers run this in $(...))
    # shellcheck disable=SC2086
    if ! pcrec_run "$PCREC" $LOOK_FLAGS --features "$FEATS" -p rx $extra -o "$d/gen.c" --pattern "$pat" \
            2>"$d/err"; then
        echo "COMPILE-FAIL"; sed 's/^/    /' "$d/err" >&2; return 1
    fi
    local ncaps
    ncaps="$(grep -m1 '^#define RX_NCAPS' "$d/gen.h" | awk '{print $3}')"
    # shellcheck disable=SC2086
    if ! $CC $GENCFLAGS -I"$d" -o "$d/t" "$BATCH" "$d/gen.c" 2>"$d/cerr"; then
        echo "CC-FAIL"; head -5 "$d/cerr" >&2; return 1
    fi
    : > "$WORKDIR/cells"
    for f in "$SUBJDIR"/*; do
        local n
        n=$(wc -c < "$f")
        local sp=0
        while [ "$sp" -le "$n" ]; do
            printf '%s\t%d\n' "$f" "$sp" >> "$WORKDIR/cells"
            sp=$((sp + 1))
        done
    done
    # D45: a generated matcher runs under gen_run's wall/CPU/memory bound. A quantified lookaround whose empty-iteration
    # guard is lost (sabotage S127) loops with no step budget in this driver, and an unbounded run read as "still running"
    # for 3 h in cloud shard 58 (run 47534748940). A bound that fires is a FAILURE naming the pattern (return 1 -> bad).
    gen_run "lookaround run_arm '$pat'" "$d/t" < "$WORKDIR/cells" > "$out" || {
        echo "RUN-FAIL(rc=$?)"; return 1; }
    echo $((ncaps - 1))
}

# The oracle side for ONE pattern with a known group count, in the same cell
# order the driver used (sorted subject name, then startpos 0..n).
run_oracle() {
    local pat="$1" ng="$2" out="$3"
    printf 'k\t%d\t%s\n' "$ng" "$pat" > "$WORKDIR/patline"
    python3 "$ORACLE" "$WORKDIR/patline" "$SUBJDIR" "$WORKDIR/otsv" \
        2>"$WORKDIR/oerr" || return 1
    cut -f4 "$WORKDIR/otsv" > "$out"
}

# Compare one pattern's pcrec answers against libpcre2's. Echoes the cell
# count on stdout; nonzero return on any mismatch.
compare_one() {
    local pat="$1" extra="${2:-}" label="${3:-$1}"
    local ng
    ng="$(run_arm "$pat" "$extra" "$WORKDIR/mine")" || {
        bad "[$label] pcrec could not build the artifact"; return 1; }
    case "$ng" in *FAIL*) bad "[$label] $ng"; return 1;; esac
    run_oracle "$pat" "$ng" "$WORKDIR/theirs" || {
        bad "[$label] the libpcre2 oracle failed: $(head -2 "$WORKDIR/oerr")"
        return 1; }
    local a b
    a=$(wc -l < "$WORKDIR/mine"); b=$(wc -l < "$WORKDIR/theirs")
    if [ "$a" -ne "$b" ]; then
        bad "[$label] pcrec produced $a answers and the oracle $b — a positional comparison over unequal lists compares the wrong cells"
        return 1
    fi
    if ! diff -q "$WORKDIR/mine" "$WORKDIR/theirs" >/dev/null; then
        bad "[$label] $(diff "$WORKDIR/mine" "$WORKDIR/theirs" | grep -c '^<') of $a cells DIFFER from libpcre2"
        diff "$WORKDIR/mine" "$WORKDIR/theirs" | head -8 >&2
        return 1
    fi
    echo "$a"
    return 0
}

# =========================================================================
# §1 THE `# pcre2-only` SWEEP
# =========================================================================
# The population is EXTRACTED FROM THE CORPUS, not listed here: a hand list
# would go stale the first time a cell is added, and stale in the direction
# that silently drops a pattern from the only oracle it has.
python3 - "$SCRIPT_DIR" "$WORKDIR/po_pats" <<'PY'
import os, sys
d, out = sys.argv[1], sys.argv[2]
pats = []
for fn in sorted(os.listdir(d)):
    if not fn.endswith(".rxt"):
        continue
    marked = False
    block = None
    for line in open(os.path.join(d, fn)):
        line = line.rstrip("\n")
        if line.strip() == "# pcre2-only":
            marked = True
            continue
        if line.startswith("pattern "):
            block = (fn, line[8:], marked)
            marked = False
            continue
        if line.strip() == "perr" and block:
            block = None            # a refusal has no answer to sweep
            continue
        if line.startswith(("m ", "n ", "ms ", "ns ")) and block:
            if block[2]:
                pats.append(block)
            block = None
open(out, "w").write("".join("%s\t%s\n" % (f, p) for f, p, _ in pats))
sys.stderr.write("po: %d pcre2-only answer-bearing blocks\n" % len(pats))
PY
# THE NUMBER IS EXACT AND HAND-DERIVED, and it has already gone stale ONCE —
# during the wave that wrote it, when three `\K` cells were added to
# lookahead.rxt after the count was taken (python has no `\K` at all, so all
# three computed as `# pcre2-only` and the population went 11 -> 14). The guard
# FIRED, which is what it is for. **When a cell is added, re-derive this number
# from a run and change it deliberately; never relax it to a floor** — a floor
# would let the population SHRINK, and the cells this section exists for are
# exactly the ones no other check in the tree can see.
#
# [M6.6.2 wave D] 14 -> 44, and it is the biggest single move this guard will
# ever see: the wave added `lookbehind_widths.rxt` (14 blocks, EVERY one
# `# pcre2-only` because python refuses differing-width lookbehind alternatives
# outright — G1) and `nonatomic_behind.rxt` (11, python has no `(?<*` at all —
# G5), plus 2 in `lookbehind.rxt` (`\K` and `\G`, which python lacks) and 3 in
# `startpos.rxt`. Every one of those blocks has exactly ONE oracle, and this
# sweep is it.
# [M6.6.2 wave E, merged after D] 44 -> 45: `prefilter.rxt` adds ONE pcre2-only
# answer-bearing block — `((?:a(?*!q)|aq)(?:xy){0,4}q)`, the NON-ATOMIC negative
# form of §5.5's measured witness, which python cannot compile (no `(?*`). On
# wave E's own pre-D branch this guard read 15 and FIRED at the wave boundary —
# the second time it earned itself. 45 re-derived from a run of the MERGED
# tree by the manager at the merge, not summed on faith.
# [M6.6.2 WAVE F] 45 -> 69, and the +24 is `alpha_spellings.rxt` ENTIRE: every
# one of its answer-bearing blocks is `# pcre2-only`, because python `re` has
# no `(*` alpha assertion of ANY kind — measured by the generator in the same
# pass that wrote the expectations, not assumed from the spelling. That makes
# this sweep the ONLY behavioural oracle behind all twelve new spellings, and
# it is the sharpest one available: it drives each pattern through libpcre2 at
# every startpos over the shared subject set and compares the span AND every
# group span, so an alias resolved to the wrong primary disagrees here on
# subjects the corpus's own three cases never reach. 69 re-derived from a run,
# not summed on faith.
# [VLOOKBEHIND] stage 1 69 -> 85: the bounded variable-width rows that were
# `perr` now answer, and python refuses every one, so each is `# pcre2-only`:
# lookbehind_variable.rxt +10 (refused.rxt's family, moved), gated.rxt +1,
# alpha_spellings.rxt +1 (`(*plb:(a|bc))x`), lookbehind_group_alt.rxt +4;
# then 85 -> 117: lookbehind_variable_witness.rxt's 32 answer-bearing
# sabotage witnesses (W1-W16). Re-derived from the extractor over the tree.
# [VLOOKBEHIND] stage 2 117 -> 118: lookbehind_variable.rxt's
# `(a|bc)(?<=\1)x`, a `perr` until stage 2, now answers, and python refuses
# it (lane vlbbuild; the extractor's diff against base 8ff7e28c9 is exactly
# that one row).
# [FLIP-LOSSES] unit 4 118 -> 119: landctx_answers.rxt's T-LC23 `(?<=q)[aé]bc`
# under UTF-8 (python's `re` reads the pattern as code points, not bytes, so
# the generator marks it pcre2-only); unit 4 added the cell without re-deriving
# this number and its make test went red here; lane unit4fix re-derived 119
# from the extractor over the tree (its diff against main 96f8bdae3 is exactly
# that one row; unit4fix's own new blocks all have a python answer).
# K262 (lane k262late, 2026-12-26) 119 -> 242: k262_needed_proof.rxt's 123
# answer-bearing blocks, python having no answer where it runs without end;
# re-derived from the extractor, its diff against main is exactly that file.
NPO=$(grep -c . "$WORKDIR/po_pats" || true)
# K277 (lane k277, 2026-12-28) 242 -> 244: lookbehind_run_start.rxt's `\Z` block
# with a final newline and its `é` block; python answers neither as PCRE2 does.
# runrows (2026-12-28) 244 -> 253: nine more there, five `\Z` blocks or runs python
# cannot read and the four utf8 twins
if [ "$NPO" -ne 253 ]; then
    die "§1's population is $NPO pcre2-only answer-bearing blocks, not the 253 this guard is computed against — a cell was added or lost. Re-derive the number from this run and change it DELIBERATELY; do not relax it to a floor"
fi
po_cells=0; po_bad=0
while IFS=$'\t' read -r f pat; do
    if n=$(compare_one "$pat" "" "§1 $f: $pat"); then
        po_cells=$((po_cells + n))
    else
        po_bad=$((po_bad + 1))
    fi
done < "$WORKDIR/po_pats"
if [ "$po_bad" -eq 0 ] && [ "$po_cells" -gt 0 ]; then
    ok "§1 the \`# pcre2-only\` sweep: $NPO blocks / $po_cells cells against libpcre2 10.46, match span AND every group span, every startpos — 0 disagreements. These are the cells verify_rxt.py structurally cannot reach"
else
    bad "§1 the \`# pcre2-only\` sweep: $po_bad of $NPO blocks disagree with libpcre2"
fi

# =========================================================================
# §2 THE ATOMICITY DISCRIMINATOR ARM
# =========================================================================
ATOMIC_PAT='(?=(a|ab))\1$'
NONATOM_PAT='(?*(a|ab))\1$'
d2a="$WORKDIR/d2a"; d2b="$WORKDIR/d2b"
if na=$(compare_one "$ATOMIC_PAT" "" "§2 atomic $ATOMIC_PAT"); then
    cp "$WORKDIR/mine" "$d2a"
else na=0; fi
if nb=$(compare_one "$NONATOM_PAT" "" "§2 non-atomic $NONATOM_PAT"); then
    cp "$WORKDIR/mine" "$d2b"
else nb=0; fi
if [ "$na" -gt 0 ] && [ "$na" -eq "$nb" ]; then
    ndis=$(paste "$d2a" "$d2b" | awk -F'\t' '$1 != $2' | wc -l)
    # EXACT, not a floor, and MEASURED against libpcre2 rather than guessed:
    # 13 cells of the sweep disagree, and every one is the atomic form saying
    # NOMATCH where the non-atomic form matches — never the other way round,
    # which is the DIRECTION the discriminator has to have. They are the
    # (subject, startpos) pairs on which the body has a SECOND success that
    # `\1$` can use: "ab"@0, "aab"@0-1, "abab"@0-2, "aaab"@0-2, "aaaab"@0-3.
    # A compiler that cut BOTH spellings (S131) or NEITHER (S122) answers the
    # two identically and scores 0 here.
    #
    # [M6.6.2 wave D] THE SUBJECT SET GREW 19 -> 26 AND THIS NUMBER DID NOT
    # MOVE, which is worth recording rather than passing over: none of the
    # seven added subjects gives `(a|ab)` a SECOND success that `\1$` can use,
    # so the disagreeing set is unchanged while the per-pattern cell count
    # went 73 -> 97. The guard held across a population change, which is the
    # only kind of evidence an exact literal can give that it is measuring
    # what it names.
    if [ "$ndis" -eq 13 ]; then
        ok "§2 the atomicity discriminator: both forms agree with libpcre2 over $na cells each, and they DISAGREE WITH EACH OTHER on exactly $ndis — the cut is emitted for \`(?=\` and not for \`(?*\`, which is the whole difference between the two families (§2.2)"
    else
        bad "§2 the atomicity discriminator: the two forms disagree on $ndis cells, not the 13 measured at this wave. Either the cut moved, or the subject set did — a compiler that emits the cut for both spellings, or for neither, scores 0 here"
    fi
else
    bad "§2 the atomicity discriminator could not be evaluated ($na / $nb cells)"
fi

# =========================================================================
# §3 THE FOLLOW-SCOPING ARM (§3.2.1)
# =========================================================================
sc_bad=0; sc_cells=0
for pat in '(?=(a+)b)a+b' '(?!(a+)b)a+b' '(?*(a+)b)a+b' \
           '(?=(a+)bb)a+bb' '(?!(a+)bb)a+bb'; do
    if n=$(compare_one "$pat" "" "§3 $pat"); then
        sc_cells=$((sc_cells + n))
    else
        sc_bad=$((sc_bad + 1))
    fi
done
if [ "$sc_bad" -eq 0 ] && [ "$sc_cells" -gt 0 ]; then
    ok "§3 the follow-scoping arm: 5 patterns / $sc_cells cells, BOTH POLARITIES at two follow widths — 0 disagreements. The negative rows are the ones that matter: an unscoped body is pruned to FAIL there, which makes the assertion HOLD (a FALSE match, not a missed one)"
else
    bad "§3 the follow-scoping arm: $sc_bad of 5 patterns disagree with libpcre2 — §3.2.1's miscompile class"
fi

# =========================================================================
# §4 THE ENGINE ARMS AND THE ANSWER GATE
# =========================================================================
# THE POPULATION ([CHECKERS] U2e-2 gate item 3): the lookahead files the arm
# always swept, the four lookbehind/startpos files, and the REVERSE-PASS
# family (a primed reverse column needs a LOOKAHEAD, r168 B4): resolve
# hosts, a reverse chain on a resolves machine (`(?<=ab)\d{4,8}c`), primed
# reverse columns (`(?=ab)|a`, `x*(?=ab)[ab]+`), the forward by-class wide
# table (`abcd\b|ab(?=cd)d*`) and distance cells above 255. Pinned EXACTLY
# (K35), never a floor.
# THE SUBJECTS: §4's OWN set, the shared 26 plus the cells the family needs
# (the newline views, the chain widths, a^300 for the wide distances), read
# by §4 only, so the shared set's pin and §1/§2's pins do not move.
SUBJ4="$WORKDIR/subjects4"
mkdir -p "$SUBJ4"
cp "$SUBJDIR"/* "$SUBJ4"/
A300="$(printf 'a%.0s' $(seq 300))"
i=0
for s in 'ab\n' 'abc\n' 'c\n' '\n' 'ab1111c' 'ab11111111c' 'a12345c' 'a12345cc' \
         'abcda' 'xxab' 'xba' "$A300" "${A300}c" "${A300}cc"; do
    printf '%b' "$s" > "$SUBJ4/$(printf 't%02d' "$i")"
    i=$((i + 1))
done
NSUBJ4=$(ls "$SUBJ4" | wc -l)
[ "$NSUBJ4" -eq 40 ] || die "§4's subject set is $NSUBJ4 files, not 40 (the shared 26 + 14)"
REVPASS='(?<=ab)c+
(?<!ab)c+
(?<=c|zca)a*
(?<=ab)c*\z
(?<=ab)c+$
(?<=ab)c[^c]*
(?<=a\d{5})c+
(?<!b\n)c*$
(?<=ab)\d{4,8}c
(?=ab)|a
x*(?=ab)[ab]+
abcd\b|ab(?=cd)d*
(?<=a{300})c+
(?<=a{300})c*\z'
# The per-site COUNT floors (lever arm only: the VM artifact carries none of
# these tables), each `name|the artifact text|a second text it needs too
# (empty: none)`, counted over the default arm's artifacts and pinned
# EXACTLY two-sided below (re-derive DELIBERATELY when the population or the
# emitter moves). The member the gate names as carrying each: resolve-twin
# `(?<=ab)c+` (every lookbehind member), reverse-min `(?<=c|zca)a*`,
# edge-table `(?<!ab)c+`, primed-forward `(?<=ab)c+`, primed-reverse
# `(?=ab)|a` and `x*(?=ab)[ab]+`, forward-decode `(?=ab)|a`,
# reverse-chain-on-resolves `(?<=ab)\d{4,8}c`, by-class-dist
# `abcd\b|ab(?=cd)d*`.
SITES='resolve-twin|rx_reverse_twin[|
reverse-min|accept_cell - 1|
edge-table|rx_reverse_is_accepting_at_edge[|
primed-forward|forward_primed_seed_state[|
primed-reverse|reverse_primed_seed_state[|
forward-decode|forward_accept_value|
reverse-chain-on-resolves|rx_reverse_twin[|reverse_scan
by-class-dist|is_accepting_by_class|forward_accept_value'
# primed-forward 41 -> 40 (2026-12-10, u3balook): `(?<=a)(?<=ab)c` (lookbehind.rxt:257) is
# a never-match (the byte before c cannot be both a and b); K178's fix (d5bf65ea0, abi
# 113 -> 114) moved its artifact to the empty engine (RX_DFA_SCAN "empty"), so it no
# longer carries forward_primed_seed_state[. Not 3d-A: main's binary counts 40 too.
SITES_WANT='resolve-twin=11 reverse-min=11 edge-table=2 primed-forward=40 primed-reverse=3 forward-decode=3 reverse-chain-on-resolves=1 by-class-dist=1'
# the site pins count the DEFAULT artifact only: any LOOK_FLAGS moves what they count (r232 F4)
if [ -z "${LOOK_FLAGS// /}" ]; then count_sites=1; else count_sites=0; fi
: > "$WORKDIR/site_hits"
SUBJ_SHARED="$SUBJDIR"
SUBJDIR="$SUBJ4"   # run_arm / run_oracle read it: §4's own set from here to the section's end
eng_bad=0; eng_pat=0; eng_cells=0; vm_notes=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    eng_pat=$((eng_pat + 1))
    if ! n=$(compare_one "$pat" "" "§4 $pat"); then eng_bad=$((eng_bad + 1)); continue; fi
    eng_cells=$((eng_cells + n))
    if [ "$count_sites" -eq 1 ]; then
        art="$(cat "$WORKDIR/last_arm")/gen.c"
        while IFS='|' read -r sname stext stext2; do
            grep -qF "$stext" "$art" || continue
            [ -z "$stext2" ] || grep -qF "$stext2" "$art" || continue
            printf '%s\n' "$sname" >> "$WORKDIR/site_hits"
        done <<< "$SITES"
    fi
    # the SECOND OPINION: --engine=vm against libpcre2's answers (`theirs`,
    # the cells compare_one just compared), a NOTE, never the verdict
    if ! run_arm "$pat" "--engine=vm" "$WORKDIR/e_vm" >/dev/null; then
        echo "NOTE: §4 the --engine=vm second opinion could not build $pat"; vm_notes=$((vm_notes + 1))
    elif ! diff -q "$WORKDIR/e_vm" "$WORKDIR/theirs" >/dev/null; then
        echo "NOTE: §4 the --engine=vm second opinion disagrees with libpcre2 on $(diff "$WORKDIR/e_vm" "$WORKDIR/theirs" | grep -c '^<') cells of $pat"
        vm_notes=$((vm_notes + 1))
    fi
done < <({ grep -h '^pattern ' "$SCRIPT_DIR"/lookahead.rxt \
             "$SCRIPT_DIR"/captures.rxt "$SCRIPT_DIR"/quantified.rxt \
             "$SCRIPT_DIR"/nonatomic_ahead.rxt "$SCRIPT_DIR"/lookbehind.rxt \
             "$SCRIPT_DIR"/lookbehind_widths.rxt "$SCRIPT_DIR"/lookbehind_group_alt.rxt \
             "$SCRIPT_DIR"/startpos.rxt | sed 's/^pattern //'; printf '%s\n' "$REVPASS"; })
SUBJDIR="$SUBJ_SHARED"
if [ "$eng_pat" -ne 156 ]; then
    bad "§4 swept $eng_pat patterns, not the 156 this pin is computed against (72 lookahead-file + 70 lookbehind/startpos-file blocks + 14 reverse-pass; re-derive DELIBERATELY, never a floor)"
elif [ "$eng_bad" -eq 0 ]; then
    ok "§4 the answer gate: $eng_pat patterns / $eng_cells cells over §4's $NSUBJ4 subjects × every startpos, the DEFAULT selection's artifact (LOOK_FLAGS='$LOOK_FLAGS') equal to libpcre2 cell for cell, every group span; --engine=vm second opinion: $vm_notes NOTE(s)"
else
    bad "§4 the answer gate: $eng_bad of $eng_pat patterns disagree with libpcre2 (LOOK_FLAGS='$LOOK_FLAGS')"
fi
if [ "$count_sites" -eq 1 ]; then
    got_sites=""
    while IFS='|' read -r sname _ _; do
        k=$sname
        got_sites="$got_sites $k=$(grep -cx "$k" "$WORKDIR/site_hits" || true)"
    done <<< "$SITES"
    got_sites="${got_sites# }"
    if [ "$got_sites" = "$SITES_WANT" ]; then
        ok "§4 the product's site counts (artifacts per emitter site, pinned two-sided): $got_sites"
    else
        bad "§4 the product's site counts moved: '$got_sites', pinned '$SITES_WANT' (a site at 0 is a gate member the default no longer reaches; re-derive a moved count DELIBERATELY)"
    fi
fi
# THE REFUSAL ROW (gate item 3, e2): a product lookaround beside a word
# boundary over the Unicode word set REFUSES (the island's exclusion), on
# either arm; the expectation is the refusal itself.
r4d="$WORKDIR/r4"; mkdir -p "$r4d"
if pcrec_run "$PCREC" $LOOK_FLAGS --features "$FEATS" -e utf8 --ucp -p rx -o "$r4d/gen.c" \
        --pattern '(?<=ab)\bc' 2>"$r4d/err"; then
    bad "§4 the refusal row: -e utf8 --ucp '(?<=ab)\\bc' compiled; it must refuse (the Unicode word set's island exclusion)"
elif ! grep -q 'Unicode word set' "$r4d/err"; then
    bad "§4 the refusal row: -e utf8 --ucp '(?<=ab)\\bc' refused for another reason: $(head -1 "$r4d/err")"
else
    ok "§4 the refusal row: -e utf8 --ucp '(?<=ab)\\bc' refuses, naming the Unicode word set"
fi

# =========================================================================
# §5 BOUNDED VARIABLE LOOKBEHIND ([VLOOKBEHIND] stage 1, vlookbehind.md §6
# gate 1)
# =========================================================================
# The cell set is tests/lookaround/vlb_cells.py's (written from the spec's
# rule and the design's measured cells, never from the emitter), in FOUR
# NAMED MODES, each compared against libpcre2 10.46 by tests/lookaround/
# vlb_one.sh: `byte`, `utf8` (PCRE2_UTF, valid subjects), `utf8-invalid`
# (PCRE2_MATCH_INVALID_UTF, pcrec's reading of an ill-formed subject) and
# `utf8-clip` (a `-e utf8` artifact whose body reads context before its
# candidate, on ASCII subjects, against libpcre2's BYTE answer: D142 item
# 3's stated divergence, match_api.md §9.4¶8). 0 differences in every mode.
# K35: the generator's population is pinned EXACTLY per mode, and the cells
# swept and the D142 expected-divergent subset are floored, so a mode that
# stopped running, or a clip class that stopped reaching, is red.
VLB_POP_EXPECT="vlb_cells: byte=373 utf8=233 utf8-clip=48 utf8-invalid=7"
# The call-to-a-bounded-group cells need `recursion` beside the module set.
FEATS="$FEATS,recursion"
export PCREC LOOK_FLAGS CC GENCFLAGS TIMEOUT_BIN ORACLE BATCH FEATS
export VLB_SUBJ="$WORKDIR/vlbsubj" VLB_WORK="$WORKDIR/vlbwork"
mkdir -p "$VLB_WORK"
if ! python3 "$SCRIPT_DIR/vlb_cells.py" "$WORKDIR/vlb_pats" "$VLB_SUBJ" \
        2>"$WORKDIR/vlb_pop"; then
    bad "§5 the cell generator failed: $(head -2 "$WORKDIR/vlb_pop")"
elif [ "$(cat "$WORKDIR/vlb_pop")" != "$VLB_POP_EXPECT" ]; then
    bad "§5 the cell population is '$(cat "$WORKDIR/vlb_pop")', not '$VLB_POP_EXPECT' — a cell was added or lost; re-derive the pin DELIBERATELY"
else
    tr '\n' '\0' < "$WORKDIR/vlb_pats" \
        | xargs -0 -n 1 -P "${PROCS:-8}" bash "$SCRIPT_DIR/vlb_one.sh" \
        > "$WORKDIR/vlb_out"
    vlb_fail=$(grep -c '^FAIL' "$WORKDIR/vlb_out" || true)
    vlb_n=$(grep -c . "$WORKDIR/vlb_out" || true)
    if [ "$vlb_fail" -ne 0 ] || [ "$vlb_n" -ne "$(grep -c . "$WORKDIR/vlb_pats")" ]; then
        bad "§5 $vlb_fail of $vlb_n patterns disagree with libpcre2 (or did not report)"
        grep '^FAIL' "$WORKDIR/vlb_out" | head -10 >&2
    else
        # Per-mode cells and the clip class's divergent subset (K35). MEASURED
        # 2026-11-06 (lane vlbbuild's run): byte 48,863, utf8 15,145,
        # utf8-clip 2,064, utf8-invalid 252, divergent 49. Each floor is the
        # measured figure less ONE PERCENT, rounded down (review r4 F11: the
        # first floors sat ~60% of it, so ~40% of a mode's subjects could
        # vanish green). The cells are deterministic for a pinned pattern set,
        # so the margin only absorbs a deliberate small subject edit; losing
        # one subject family moves a mode by several percent and goes red.
        # A corpus change that moves the pattern pins re-measures these too.
        vlb_sum=$(awk -F'\t' '{ c[$2] += $3; d[$2] += $4 }
            END { printf "%d %d %d %d %d", c["byte"], c["utf8"], c["utf8-clip"], c["utf8-invalid"], d["utf8-clip"] }' \
            "$WORKDIR/vlb_out")
        read -r vb vu vc vi vdiv <<< "$vlb_sum"
        if [ "$vb" -lt 48374 ] || [ "$vu" -lt 14993 ] || [ "$vc" -lt 2043 ] \
           || [ "$vi" -lt 249 ] || [ "$vdiv" -lt 48 ]; then
            bad "§5 a mode swept too few cells: byte=$vb utf8=$vu utf8-clip=$vc utf8-invalid=$vi, D142-divergent=$vdiv (floors 48374/14993/2043/249/48, the 2026-11-06 measure less 1%)"
        else
            ok "§5 bounded variable lookbehind: $vlb_n patterns, byte=$vb utf8=$vu utf8-clip=$vc utf8-invalid=$vi cells, every startpos and every group span, 0 disagreements with libpcre2 10.46 (up to 5 utf8-invalid cells of \`(?<*(.{1,3}))b\` tolerated where the vanilla interpreter is the oracle: U25); $vdiv utf8-clip cells are D142's stated divergence (libpcre2 UTF clips, pcrec answers as byte mode does)"
        fi
    fi
fi

# =========================================================================
# §6 THE ACCEPT SET AND THE CLASSIFICATION CONTROL ([VLOOKBEHIND] gate 3)
# =========================================================================
# tests/lookaround/vlb_accept.py: every lookbehind pcrec compiles, libpcre2
# compiles (the stated divergences counted on their own: the zero-width
# unbounded repeat and a reference to a group holding one, a `{0}` body over
# the ceiling, a `{0}` section's width of 0 (`zc`, the owner's ruling
# 2026-12-02 "zero-count-accept: width", lane vlbfix2: 17 rows that refused
# `bound`/`dup`/`reentry` under stage 2's lexical bound; two more moved
# `bound` -> `ceiling`, 80000 by width; the four `(?:a{0})*` BODIES rows moved
# s1 -> divergent), the k = 2001 doubling chain libpcre2 finds too complicated),
# pcrec's per-branch 'width LO..HI' judgment holds exactly where libpcre2 at
# max_varlookbehind = 0 refuses, and ([VLOOKBEHIND] stage 2) rx_VALID_LB
# equals libpcre2's PCRE2_INFO_MAXLOOKBEHIND on every shared accept. Its
# population and every bucket are pinned EXACTLY (K35): a bucket that moved
# is a decision. `pcre2only` is the four LATENT rows (modules `branch-reset`
# and `verbs`), `pcre2bug` the two DEFINE-in-a-lookbehind cells (§0 G1).
VLB_ACC_EXPECT="vlb_accept: total=472 both=255 divergent=35 pcre2only=4 bad=0"
VLB_ACC_EXPECT2="vlb_accept2: lb=255 ceil0=3 zc=17 budget=1 pcre2bug=2 refuse=bound:45,callout:2,cap:6,ceiling:11,dup:8,reentry:31,resolve:6,s1:46"
"$TIMEOUT_BIN" 1800 python3 "$SCRIPT_DIR/vlb_accept.py" "$PCREC" > "$WORKDIR/vlb_acc" 2>&1
vlb_acc_last="$(tail -2 "$WORKDIR/vlb_acc" | head -1)"
vlb_acc_last2="$(tail -1 "$WORKDIR/vlb_acc")"
if [ "$vlb_acc_last" = "$VLB_ACC_EXPECT" ] && [ "$vlb_acc_last2" = "$VLB_ACC_EXPECT2" ]; then
    ok "§6 the accept set: 472 cells, pcrec's accepts inside libpcre2's (35 zero-width-repeat cells, 3 \`{0}\`-ceiling cells, 17 \`{0}\`-width cells and the k = 2001 chain the stated divergences; 4 latent rows libpcre2 alone accepts until modules branch-reset/verbs; 2 DEFINE-in-a-lookbehind cells pcrec refuses, §0 G1), on all 255 shared accepts pcrec's 'width LO..HI' judgment equals libpcre2's refusal at max_varlookbehind = 0 and rx_VALID_LB equals PCRE2_INFO_MAXLOOKBEHIND"
else
    bad "§6 the accept set: '$vlb_acc_last' / '$vlb_acc_last2', not '$VLB_ACC_EXPECT' / '$VLB_ACC_EXPECT2'"
    head -10 "$WORKDIR/vlb_acc" >&2
fi

# =========================================================================
# §7 THE BUDGET CELL ([VLOOKBEHIND] gate 4; vlookbehind.md §5.5)
# =========================================================================
# The variable twin of workbudget.rxt's long-subject leading lookbehind. Two
# shapes over all-`a` subjects (no match anywhere, so every start is tried):
#   common path  `(?<=a{1,255})b` — one far try per evaluation (§5.5): it
#                answers as libpcre2 does at the largest size the batch
#                driver carries (60,000 bytes);
#   worst case   `(?<=a{1,254}b)` — no literal to skip on, and the body
#                backtracks through every candidate: O(hi²) per position,
#                which libpcre2 also pays in time. MEASURED 2026-11-06 at the
#                default budgets: it answers through 7,889 bytes and gives
#                up from 7,890 with PCREC_ERR_STEPS (-2, the body's backtrack
#                resumptions; §5.5 named the work budget). The cell asserts
#                the answer at 4,000 and a STEPS-or-WORK give-up at 20,000 —
#                margins either side, so the cell pins the CLASS of outcome,
#                not one byte — and NEVER PCREC_ERR_FRAMES (-3): the trail
#                term must make every evaluation fit.
g4_bad=0
for spec in "(?<=a{1,255})b 60000 answer" "(?<=a{1,254}b) 4000 answer" \
            "(?<=a{1,254}b) 20000 giveup"; do
    read -r g4pat g4n g4want <<< "$spec"
    head -c "$g4n" /dev/zero | tr '\0' a > "$WORKDIR/g4subj"
    g4d="$WORKDIR/g4$RANDOM"; mkdir -p "$g4d"
    if ! pcrec_run "$PCREC" $LOOK_FLAGS --features "$FEATS" -p rx -o "$g4d/gen.c" --pattern "$g4pat" 2>/dev/null \
       || ! $CC $GENCFLAGS -I"$g4d" -o "$g4d/t" "$BATCH" "$g4d/gen.c" 2>/dev/null; then
        bad "§7 could not build $g4pat"; g4_bad=$((g4_bad + 1)); continue
    fi
    g4mine="$(printf '%s\t0\n' "$WORKDIR/g4subj" | "$TIMEOUT_BIN" 60 "$g4d/t")"
    # [CHECKERS] U2e-2 r175 COORD-1: the give-up class is the VM's (its work
    # budget); a DFA artifact (the default since U3 step 4) has no budget
    # and answers libpcre2's nomatch, so the expectation is the ENGINE's
    if [ "$g4want" = giveup ] && cat "$g4d/gen.c" "$g4d/gen.h" 2>/dev/null |
            grep -q '^#define RX_ENGINE "dfa"'; then
        g4want=answer
    fi
    case "$g4want:$g4mine" in
        answer:nomatch) ;;
        giveup:"giveup -2"|giveup:"giveup -4") ;;
        *) bad "§7 $g4pat on $g4n bytes of 'a': '$g4mine', wanted the $g4want class (libpcre2: nomatch; never 'giveup -3', PCREC_ERR_FRAMES)"
           g4_bad=$((g4_bad + 1)) ;;
    esac
done
if [ "$g4_bad" -eq 0 ]; then
    ok "§7 the budget cell: the common path answers nomatch (= libpcre2) at 60,000 bytes; the worst case answers at 4,000 and, on a VM artifact, gives up with PCREC_ERR_STEPS/WORK at 20,000 (measured boundary 7,890), never PCREC_ERR_FRAMES (a DFA artifact answers libpcre2's nomatch there)"
fi

# =========================================================================
# §8 [VLOOKBEHIND] STAGE 2: BACKREFERENCES INSIDE A LOOKBEHIND
#    (vlookbehind.md §6.2.6 gates 1, 8 and 10(a))
# =========================================================================
# (a) GATE 1, the oracle differential. tests/lookaround/vlb2_cells.py crosses
# the reference's position, the referenced group's class, the ten spellings,
# (?i) and the three polarities (pairwise, its docstring), drops the cells
# libpcre2 refuses (counted), and each pattern runs through §5's vlb_one.sh
# over its own subject set: span and every group, every startpos. K35: the
# population is pinned EXACTLY, the swept cells floored. MEASURED 2026-12-01
# (lane vlbbuild): byte 129,408, utf8 4,770, utf8-invalid 261 cells; each
# floor is that less one percent.
VLB2_POP_EXPECT="vlb2_cells: byte=96 utf8=90 utf8-invalid=9 dropped=1"
export VLB_SUBJ="$WORKDIR/vlb2subj"
if ! python3 "$SCRIPT_DIR/vlb2_cells.py" "$WORKDIR/vlb2_pats" "$VLB_SUBJ" \
        2>"$WORKDIR/vlb2_pop"; then
    bad "§8 the stage-2 cell generator failed: $(head -2 "$WORKDIR/vlb2_pop")"
elif [ "$(tail -1 "$WORKDIR/vlb2_pop")" != "$VLB2_POP_EXPECT" ]; then
    bad "§8 the stage-2 population is '$(tail -1 "$WORKDIR/vlb2_pop")', not '$VLB2_POP_EXPECT' — re-derive the pin DELIBERATELY"
else
    tr '\n' '\0' < "$WORKDIR/vlb2_pats" \
        | xargs -0 -n 1 -P "${PROCS:-8}" bash "$SCRIPT_DIR/vlb_one.sh" \
        > "$WORKDIR/vlb2_out"
    v2_fail=$(grep -c '^FAIL' "$WORKDIR/vlb2_out" || true)
    v2_n=$(grep -c . "$WORKDIR/vlb2_out" || true)
    if [ "$v2_fail" -ne 0 ] || [ "$v2_n" -ne "$(grep -c . "$WORKDIR/vlb2_pats")" ]; then
        bad "§8 $v2_fail of $v2_n stage-2 patterns disagree with libpcre2 (or did not report)"
        grep '^FAIL' "$WORKDIR/vlb2_out" | head -10 >&2
    else
        read -r v2b v2u v2i <<< "$(awk -F'\t' '{ c[$2] += $3 }
            END { printf "%d %d %d", c["byte"], c["utf8"], c["utf8-invalid"] }' "$WORKDIR/vlb2_out")"
        if [ "$v2b" -lt 128113 ] || [ "$v2u" -lt 4722 ] || [ "$v2i" -lt 258 ]; then
            bad "§8 a stage-2 mode swept too few cells: byte=$v2b utf8=$v2u utf8-invalid=$v2i (floors 128113/4722/258)"
        else
            ok "§8 backreferences in a lookbehind: $v2_n patterns, byte=$v2b utf8=$v2u utf8-invalid=$v2i cells, every startpos and every group span, 0 disagreements with libpcre2 10.46"
        fi
    fi
fi

# (b) GATE 8, the facts control (F3): the reference width is read by the
# lookbehind rule only, so no end-window fact learns it. The first cell is
# the plain control (no deferred lookbehind, no table); the second is SV4's
# witness, which a scoping leak turns into a finite window.
f8_bad=0
for f8pat in '(a|bc)\1$' '(a|bc)(?<=\1)\1$'; do
    f8="$(pcrec_run "$PCREC" $LOOK_FLAGS --features "$FEATS" --emit-facts --pattern "$f8pat" 2>&1 | awk -F'\t' '$2 == "RX_END_WINDOW" { print $3 }')"
    if [ "$f8" != '"none"' ]; then
        bad "§8 facts: $f8pat has RX_END_WINDOW '$f8', not \"none\" (the reference width leaked out of the lookbehind rule)"
        f8_bad=$((f8_bad + 1))
    fi
done
[ "$f8_bad" -eq 0 ] && ok "§8 facts: (a|bc)\\1\$ and (a|bc)(?<=\\1)\\1\$ keep RX_END_WINDOW \"none\""

# (c) GATE 10(a), the EXPONENTIAL growth witness: ONE COMPILE of the
# zero-width doubling chain at k = 2000 (21,787 bytes, generated here). A
# walk without the CLEAN mark enters about 2^2000 bodies and never ends; the
# marked walk is linear (MEASURED 2026-12-01: 0.09 s for the whole compile).
# The firing bound (time or memory) is the red, and any bound discriminates
# exponential from linear. Under lb-budget side A it COMPILES with length 0
# (`rx_VALID_LB 0`). The emitted-size caps are raised: the artifact is
# 3.7 MB, a resource answer this cell does not ask. The artifact is NOT
# built or run: gcc takes ~60 s on it, and at the default VM budgets it
# answers PCREC_ERR_FRAMES on `x` from k ~ 1500, exactly as the
# lookbehind-free twin `()(\1\1)...x` does (pattern_language.md §9's
# give-up class, not this gate's question). It is also the judging walk's
# STACK witness (a path 2000 deep, on arena frames).
# THE BOUND IS MEMORY AS WELL AS TIME (lane vlbfix5, 2026-12-02): the walk
# without the CLEAN mark pushes its frames into the arena, so the
# exponential walk is a RUNAWAY ALLOCATION before it is a timeout -- MEASURED
# on mech row S3711's plant: 3.2 GB peak RSS at 5 s, 6.4 GB at 10 s (~640
# MB/s; the clean compile: 0.07 s, 50 MB). A bare 60 s timeout let it reach
# tens of GB: cloud mech shard 66 (run 46986844589) lost its runner to it.
# So the compile goes through `pcrec_run --hostile` (tests/lib/gen_timeout.sh,
# K37's runaway-allocation path: scripts/watchdog's wall + tree-RSS + CPU,
# PCRECRUNMEM default 512m), which kills it at the RSS cap in under a second.
g10="$(python3 -c 'print("()" + "".join("(\\%d\\%d)" % (i, i) for i in range(1, 2000)) + "(?<=\\2000)x", end="")')"
g10d="$WORKDIR/g10"; mkdir -p "$g10d"
if [ "${#g10}" -ne 21787 ]; then
    bad "§8 gate 10(a): the generated chain is ${#g10} bytes, not 21,787"
elif ! pcrec_run --hostile "$PCREC" $LOOK_FLAGS --features "$FEATS" -p rx --max-emit-bytes=100000000 \
        --max-emit-code-bytes=100000000 --warn-emit-bytes=0 -o "$g10d/gen.c" \
        --pattern "$g10" 2>"$g10d/err"; then
    bad "§8 gate 10(a): the k = 2000 doubling chain did not compile inside pcrec_run's hostile bound (wall, CPU, ${PCRECRUNMEM:-512m} RSS): $(head -1 "$g10d/err")"
elif ! cat "$g10d/gen.c" "$g10d/gen.h" 2>/dev/null | grep -qx '#define rx_VALID_LB 0'; then
    bad "§8 gate 10(a): the k = 2000 artifact's lookbehind reach is not 0"
else
    ok "§8 gate 10(a): the k = 2000 zero-width doubling chain compiles inside the timeout (lb-budget side A), lookbehind length 0"
fi

finish
