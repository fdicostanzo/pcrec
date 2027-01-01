#!/usr/bin/env bash
# tests/codegen/run_wordctx_identity.sh — [M6.2] WAVE B's BYTE-IDENTITY GATE.
#
# THE CLAIM. `\b`/`\B` add a WORD CONTEXT to src/ir/dfa.c's subset
# construction — the byte class map is refined by the word set (§3.4), every
# state gains a second closure for "the byte about to be consumed is a word
# character" (§3.5), the accept becomes class-indexed where it varies (§3.6),
# and mechanism 4 gives the machine a third start state (§3.8). That is the
# largest change any wave of [M6.2] makes to the engine, and the claim is that
# a pattern WITHOUT `\b`/`\B` pays for none of it: the same alphabet, the same
# states, the same tables, the same emitted bytes, BY CONSTRUCTION.
#
# The construction is three guards, each with the same proof shape:
#
#     eqclasses  refines by the word set only when has_word
#     make_state computes the word closures only when has_word
#     the emitter emits fseed/facc2/racc2/acc2 only where they DIFFER
#
# With no N_WORDB/N_NWORDB in the machine, `up_word` gates nothing, so the
# word closure of any pre-set IS its ordinary closure, element for element —
# so `wlist` shares `list`'s storage, `waccept == accept` at every state,
# `dfa_has_wacc` is false, `s1w == s1`, and every emitter site takes the
# pre-wave branch.
#
# WHY THE CHECK EXISTS EVEN THOUGH THE PROSE SAYS IT CANNOT FAIL. Wave A's
# answer, and it is this project's recorded lesson rather than a habit: the
# design's first draft of the ANALOGOUS claim one wave earlier was WRONG (R30
# E3), argued from prose, and would have shipped. "X is impossible by
# construction" is precisely the claim a construction check is for, and a
# construction check with no measured failing direction is not a check. The
# sabotage row is S71.
#
# HOW IT COMPARES, and why not against a pinned historical commit: the same
# argument run_trie_identity.sh and run_endvar_identity.sh both state. The
# permanent form builds a REFERENCE COMPILER from THIS tree's own sources with
# `-DPCREC_NO_WORDCTX`, which pins `has_word` false and nothing else, and
# requires byte-identical output over the whole corpus.
#
# THE POSITIVE CONTROL is not decoration. If `-DPCREC_NO_WORDCTX` disabled
# nothing, every comparison below would trivially agree and this script would
# report a clean bill of health for a dead knob. The `\b`/`\B` patterns are
# the control and the two builds MUST differ on them. Note what the reference
# build DOES to a `\b` pattern: with `has_word` pinned false the closure reads
# `cons_word == up_word` with both bits stuck at false, so `\b` never passes
# and `\B` always does — a WRONG matcher, which is exactly why the knob is
# never defined in a shipped build and why the control cannot be silent.
#
# Usage: bash tests/codegen/run_wordctx_identity.sh
# Env: PCREC (default <root>/build/pcrec), CC, KEEP=1, SANFLAGS

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "${ROOT_DIR}/tests/lib/gen_timeout.sh"  # [K37] pcrec_run
. "$ROOT_DIR/tests/lib/lib_srcs.sh"   # [MEMFN] R4a: the library's source list (src/ + memfn/src/)
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"   # [MACPORT] resolves a real GNU gcc when bare gcc is Apple clang
SANFLAGS="${SANFLAGS:-}"
KEEP="${KEEP:-0}"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "wordctx-identity: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

# ---- the reference compiler ---------------------------------------------
# The source list is FOUND, not globbed at a fixed depth — a hand-maintained
# `src/*/*.c` silently dropped the encoding backends once already, when they
# were two levels down at src/gen/enc/ (they are src/enc/ since [REVW.3]
# wave 3; the tree has now changed shape twice under such a glob). A
# reference compiler quietly built from a different source set than the
# subject is the differential going vacuous.
REF="$WORKDIR/pcrec_nowordctx"
REF_SRCS="$(pcrec_lib_srcs "$ROOT_DIR")"
if [ -z "$REF_SRCS" ]; then
    echo "FAIL: found no compiler sources under $ROOT_DIR/src for the reference build" >&2
    exit 1
fi
# shellcheck disable=SC2086
if ! $CC -O0 -std=gnu11 -Wall -Wextra -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
        -DPCREC_NO_WORDCTX -DPCREC_HARNESS $SANFLAGS \
        -o "$REF" "$ROOT_DIR"/cli/main.c $REF_SRCS \
        2>"$WORKDIR/refbuild.log"; then
    echo "FAIL: could not build the -DPCREC_NO_WORDCTX reference compiler:" >&2
    cat "$WORKDIR/refbuild.log" >&2
    exit 1
fi
if [ -s "$WORKDIR/refbuild.log" ]; then
    echo "FAIL: the -DPCREC_NO_WORDCTX reference build produced warnings:" >&2
    cat "$WORKDIR/refbuild.log" >&2
    fail=$((fail + 1))
fi

# Both builds emit SELF-CONTAINED C to stdout: writing to two different paths
# would put a different `#include "<name>.h"` line in each and every
# comparison would "differ" for a reason unrelated to the word context.
#
# `--features all` because this is a pcrec-vs-pcrec BYTE comparison, not an
# oracle differential — what `all` buys is that the corpus's module-gated
# patterns reach the emitter instead of being refused before it.
# [UCP] U2: BOTH builds deny T3's `ctx-node` row. A one-character lookaround
# is now a CONTEXT NODE on the very class axis this knob removes, so a
# `\b`-free pattern like `(?=a)b` would read as "paying for the word context"
# here when what it pays for is its own lookaround's set. The gate is about
# `\b`'s axis; under `--harness=no-ctx-node` every such lookaround is its pre-U2 VM
# sub-match in both builds, and `\b` still builds the node, so the positive
# control below is unchanged. The ctx-node denial is a test-only lever
# ([FLAG-DEMOTE]), so the reference is a harness build (-DPCREC_HARNESS)
# and gen_a's pcrec_run runs the subject's pcrec-harness. T3's own identity is tests/ucp/
# run_ctxnode_tests.sh's (the corpus both ways, and the route manifest).
gen_a() { pcrec_run "$PCREC" --features all --harness=no-ctx-node -p rx ${2:+"$2"} -o - --pattern "$1" 2>/dev/null; }
gen_b() { "$REF"   --features all --harness=no-ctx-node -p rx ${2:+"$2"} -o - --pattern "$1" 2>/dev/null; }

# ---- the corpus ----------------------------------------------------------
# Every `pattern` line from every .rxt under tests/, known_fail included: a
# deferred bug is still a pattern whose emitted bytes must not move.
#
# LC_ALL=C on the sort, and it is not a formatting preference: a UTF-8
# collation treats strings differing only in punctuation as EQUAL, and for a
# corpus of regexes punctuation IS the content. R24 M-F1 found, named and
# fixed that undercount; assertions_design.md §3.4 reproduced it verbatim
# after reading the entry that named it. It travels as committed tooling here
# for the same reason.
PATFILE="$WORKDIR/patterns"
find "$ROOT_DIR/tests" -name '*.rxt' -print0 \
    | xargs -0 grep -h '^pattern ' \
    | sed 's/^pattern //' \
    | LC_ALL=C sort -u > "$PATFILE"

# THE SPLIT, and the one place it is subtler than wave A's.
#
# `\z` means one thing everywhere, so run_endvar_identity.sh could split on
# `grep -F '\z'`. `\b` DOES NOT: inside a character class it is not an
# assertion at all, it is BASE syntax for backspace (0x08) — `[\b]` is in this
# corpus today and creates no word context whatever. A text split that ignored
# that would put `[\b]` in the CONTROL population, where it would correctly
# fail to differ and report a false alarm about a working knob.
#
# So the split is on `\b`/`\B` occurring OUTSIDE a bracket expression, decided
# by a scan of the pattern TEXT — deliberately not by anything pcrec computes,
# because a split derived from `Dfa.wordctx` would be the check reading its
# own subject's verdict. The scanner prints both counts every run so the
# exclusion is visible rather than latent (§3.4's committed-tooling lesson).
#
# [DD-11.5] THE POPULATION IS "NO CONTEXT-NODE SPELLING AT AN ATOM POSITION"
# (ctx_span.md §4.5.4, A2/B4): the knob cuts EVERY A_CTX set off the class
# axis, and since part 2 `(?m)^`/`(?m)$` are A_CTX rows over the newline set,
# so a `(?m)`-anchor pattern in the identity population would DIFFER and go
# red. They join the MUST-DIFFER control, classified by `tests/lib/mlscan.py`'s
# `multiline_anchor` (the one implementation of "where is `(?m)` in force").
python3 - "$ROOT_DIR" "$PATFILE" "$WORKDIR/bpat" "$WORKDIR/nobpat" <<'PY'
import os, sys
root, src, bout, nout = sys.argv[1:5]
sys.path.insert(0, os.path.join(root, "tests", "lib"))
from mlscan import multiline_anchor

def has_word_assertion(p):
    """True iff `\\b` or `\\B` occurs at an ATOM position, i.e. outside a
    bracket expression AND outside a `\\Q...\\E` quoted span. Mirrors the
    base grammar's class scanning: `[` opens, a leading `^` and a leading
    `]` are literal members, `\\` escapes the next byte, `]` closes.
    [M4-QUOTING] 2026-08-31: quote-awareness added the day the corpus grew
    `\\Qa\\b\\E`-shaped patterns — inside a quote `\\b` is two literal
    BYTES, no word context, and the spelling-based mention count had put two
    such patterns in the must-differ population (the positive control's
    AGREE-UNEXPLAINED red, battery 7). Inside a quote the ONLY recognized
    sequence is `\\E`; classification treats quoting as enabled (a pattern
    whose \\Q rejects lands in rejected-by-both either way)."""
    i, n, incls, inq = 0, len(p), False, False
    while i < n:
        c = p[i]
        if inq:
            if c == '\\' and i + 1 < n and p[i + 1] == 'E':
                inq = False
                i += 2
            else:
                i += 1
            continue
        if c == '\\' and i + 1 < n:
            nxt = p[i + 1]
            if nxt == 'Q':
                inq = True
                i += 2
                continue
            if not incls and nxt in ('b', 'B'):
                return True
            i += 2
            continue
        if not incls and c == '[':
            incls = True
            i += 1
            if i < n and p[i] == '^': i += 1
            if i < n and p[i] == ']': i += 1
            continue
        if incls and c == ']':
            incls = False
        i += 1
    return False

# [VAR] `errors="surrogateescape"` ON BOTH READ AND WRITE: same fix as
# run_endvar_identity.sh's own -- module `vars`' corpus carries a raw
# non-UTF-8 byte in a pattern line (`^${v:-\xff}$`), which plain `open(src)`
# cannot read at all. The classifier only asks about pattern TEXT shape,
# never decodes it as a string, so round-tripping the byte costs nothing.
raw = [l.rstrip("\n") for l in open(src, encoding="utf-8", errors="surrogateescape") if l.strip()]
mentions = [p for p in raw if '\\b' in p or '\\B' in p]
def has_ctx_spelling(p):
    return has_word_assertion(p) or multiline_anchor(p)
real = [p for p in raw if has_ctx_spelling(p)]
rest = [p for p in raw if not has_ctx_spelling(p)]
mline = [p for p in raw if multiline_anchor(p) and not has_word_assertion(p)]
open(bout, "w", encoding="utf-8", errors="surrogateescape").write("".join(p + "\n" for p in real))
open(nout, "w", encoding="utf-8", errors="surrogateescape").write("".join(p + "\n" for p in rest))
print("wordctx-identity: corpus %d patterns; MENTION \\b or \\B: %d; "
      "carry one as an ASSERTION (outside a class): %d; "
      "class-position-only (backspace, no word context): %d; "
      "a (?m) anchor and no word assertion (joins the control): %d"
      % (len(raw), len(mentions), len(real) - len(mline),
         len(mentions) - (len(real) - len(mline)), len(mline)))
PY

nb=$(wc -l < "$WORKDIR/bpat")
nn=$(wc -l < "$WORKDIR/nobpat")

if [ "$nn" -lt 100 ]; then
    bad "corpus extraction found only $nn \\b-free patterns — the gate has no population"
    echo "checks passed: $pass"; echo "checks failed: $fail"; exit 1
fi
if [ "$nb" -lt 5 ]; then
    bad "corpus extraction found only $nb word-assertion patterns — the POSITIVE CONTROL has no population, so an identical result below would prove nothing"
    echo "checks passed: $pass"; echo "checks failed: $fail"; exit 1
fi

# ---- the positive control ------------------------------------------------
# SCOPED TO THE DFA, exactly as wave A's is and for the identical reason: the
# word context is a property of the SUBSET CONSTRUCTION. The VM emitter spells
# `\b` as one guarded expression over the class pool and never consults a
# state's word view, so a `\b` pattern that routes to the VM — any
# capture-bearing one, e.g. `(\bfoo)` — legitimately emits IDENTICAL bytes
# from both builds. The artifact says which engine it is in its own
# `RX_ENGINE` stamp (VM artifacts only), and reading THAT to explain a
# non-difference is a different fact from the one being measured.
#
# THERE IS A SECOND LEGITIMATE NON-DIFFERENCE, and it was found by running
# this check rather than by anticipating it: a pattern that can NEVER MATCH.
# `\b\B` and `\B\b` are in the corpus and are contradictions — a position is
# a word boundary or it is not, so no position satisfies both — and the
# emitter's own "matches nothing" early-out produces an artifact with no
# automaton in it at all. There is nothing left for a word context to change,
# so the two builds agree for a reason that has nothing to do with whether the
# knob works.
#
# It is classified rather than excluded, and read off the ARTIFACT (a body
# whose whole content is the `(void)subject; ... return 0;` early-out) rather than
# off a list of pattern texts someone would have to maintain. Same rule the VM
# arm follows: reading a different fact to explain a non-difference is
# legitimate; reading `Dfa.wordctx` would not be.
# THIRD LEGITIMATE NON-DIFFERENCE (asstri, 2026-10-07; found by the first run on
# the Linux dev box, once tests/possessify/composition_d27.rxt joined the
# corpus -- NOT box-dependent: an A/B build of the commit before that file
# agrees on the same five): a word assertion that is VACUOUS because an EMPTY
# alternative sits beside it -- `(?:\B|)`, `(?:|\b)`, `(?:\b)?`, `(?:\b)??`.
# Whether the assertion holds changes no language, so the real build's closures
# and the knob build's (`\b` never, `\B` always) coincide; and when the pattern
# already names `\w`/`\W` its own classes split the alphabet exactly where the
# word set would, so the refinement adds nothing either. The two builds emit the
# same bytes for a reason that has nothing to do with whether the knob works.
#
# CLASSIFIED BY TEXT SHAPE AND PROVED BY A MUTANT, never by a pattern list and
# never by reading `Dfa.wordctx`: (1) every `\b`/`\B` in the pattern sits in
# one of the vacuous wrappers above; (2) the MUTANT with each wrapper made
# LIVE (`(?:\b)`) MUST differ between the builds. A pattern whose mutant also
# agrees stays UNEXPLAINED, so the bucket cannot absorb a dead knob.
vacuous_only() {
    ! printf '%s' "$1" | sed -E 's/\(\?:\\[bB]\|\)//g; s/\(\?:\|\\[bB]\)//g; s/\(\?:\\[bB]\)\?\??//g' | grep -qE '\\[bB]'
}
vacuous_mutant() {
    printf '%s' "$1" | sed -E 's/\(\?:(\\[bB])\|\)/(?:\1)/g; s/\(\?:\|(\\[bB])\)/(?:\1)/g; s/\(\?:(\\[bB])\)\?\??/(?:\1)/g'
}
# FIFTH (lane walkerc, 2026-12-31): a `\B` that always holds where it stands, between
# two word characters written out (`^f\Bo`, `^x\Bfoo`), on the `^` walker. Its text
# holds only the states an attempt can reach and no table of the byte classes, so an
# assertion that decides nothing leaves no trace in it. CLASSIFIED BY SHAPE AND
# PROVED BY A MUTANT: with any byte allowed behind the `\B` the builds MUST differ.
held_only() {
    ! printf '%s' "$1" | sed -E ':a; s/(^|[^\\])([A-Za-z0-9_])\\B([A-Za-z0-9_])/\1\2\3/; ta' | grep -qE '\\[bB]'
}
held_mutant() {
    printf '%s' "$1" | sed -E 's/(^|[^\\])([A-Za-z0-9_])\\B[A-Za-z0-9_]/\1\2\\B[\\s\\S]/g'
}
# FOURTH LEGITIMATE NON-DIFFERENCE (D172 S3, job 600): a `cover` artifact
# (`RX_DFA_SCAN "cover"`). Its search runs no machine: the window test is
# decided from the pattern's own facts (match_api.md §6.3.4¶2), so the only
# automaton left is the anchored `_match` machine, and on a pattern whose
# assertion cannot change that machine's language the two builds agree. The
# corpus's two (`-*?(?:\b|\B)\W`, `\W+?(?:\b){0,2}`) carry assertions the
# vacuous wrappers above do not spell. PROVED, never assumed: the same pattern
# under the cover row's deny (`--memfn=no-window-search`, the unanchored scan the
# artifact had before S3) MUST differ between the builds; one whose deny arm
# also agrees stays UNEXPLAINED, so the bucket cannot absorb a dead knob.
ctl_diff=0; ctl_same_vm=0; ctl_same_empty=0; ctl_same_dfa=0; ctl_rej=0; ctl_same_vac=0; ctl_same_cover=0; ctl_same_held=0
while IFS= read -r pat; do
    [ -z "$pat" ] && continue
    a="$(gen_a "$pat")"; b="$(gen_b "$pat")"
    if [ -z "$a" ] && [ -z "$b" ]; then ctl_rej=$((ctl_rej + 1)); continue; fi
    if [ "$a" != "$b" ]; then
        ctl_diff=$((ctl_diff + 1))
    elif printf '%s' "$a" | grep -q '^#define RX_ENGINE "vm"$'; then
        ctl_same_vm=$((ctl_same_vm + 1))
    elif printf '%s' "$a" | grep -q '^    (void)subject; (void)subject_length; (void)search_from; (void)capture_spans;$'; then
        ctl_same_empty=$((ctl_same_empty + 1))
        echo "  never-matching control (no automaton to change): $pat" >&2
    elif vacuous_only "$pat" && mut="$(vacuous_mutant "$pat")" \
            && [ "$mut" != "$pat" ] && [ "$(gen_a "$mut")" != "$(gen_b "$mut")" ]; then
        ctl_same_vac=$((ctl_same_vac + 1))
        echo "  vacuous-assertion control (mutant $mut differs): $pat" >&2
    elif printf '%s' "$a" | grep -q '^#define RX_DFA_SCAN "cover"$' \
            && [ "$(gen_a "$pat" --memfn=no-window-search)" != "$(gen_b "$pat" --memfn=no-window-search)" ]; then
        ctl_same_cover=$((ctl_same_cover + 1))
        echo "  cover control (its --memfn=no-window-search arm differs): $pat" >&2
    elif printf '%s' "$a" | grep -q '^#define RX_DFA_SCAN "attempt"$' && held_only "$pat" \
            && mut="$(held_mutant "$pat")" && [ "$mut" != "$pat" ] \
            && [ "$(gen_a "$mut")" != "$(gen_b "$mut")" ]; then
        ctl_same_held=$((ctl_same_held + 1))
        echo "  always-holds control (mutant $mut differs): $pat" >&2
    else
        ctl_same_dfa=$((ctl_same_dfa + 1))
        echo "  DFA-compiled control did NOT differ: $pat" >&2
    fi
done < "$WORKDIR/bpat"

if [ "$ctl_diff" -ge 5 ] && [ "$ctl_same_dfa" -eq 0 ]; then
    ok "positive control: $ctl_diff DFA-compiled word-assertion patterns differ between the two builds and 0 agree unexplained ($ctl_same_vm agreed and are VM artifacts, where the word context plays no part; $ctl_same_empty are never-matching patterns whose artifact carries no automaton; $ctl_same_vac carry only vacuous assertions, each proved by a live-assertion mutant that DOES differ; $ctl_same_cover are cover artifacts whose --memfn=no-window-search arm DOES differ; $ctl_same_held carry only a \\B that always holds, on the \`^\` walker, each proved by a mutant that DOES differ) — -DPCREC_NO_WORDCTX really disables it, so the identity comparisons below are not vacuous"
else
    bad "positive control: $ctl_diff word-assertion patterns differ, $ctl_same_dfa DFA-compiled ones AGREE UNEXPLAINED, $ctl_same_vm VM ones agree (expected), $ctl_same_empty never-matching ones agree (expected), $ctl_same_vac vacuous-assertion ones agree (expected, mutant-proved), $ctl_same_cover cover ones agree (expected, deny-proved), $ctl_same_held always-holding ones agree (expected, mutant-proved), $ctl_rej rejected by both. Every DFA-compiled \\b/\\B pattern with a live automaton must differ; if none does, the reference knob is dead and this whole check is vacuous."
fi

# ---- the identity sweep --------------------------------------------------
same=0; diff=0; rej=0
: > "$WORKDIR/diffs.txt"
while IFS= read -r pat; do
    [ -z "$pat" ] && continue
    a="$(gen_a "$pat")"; b="$(gen_b "$pat")"
    if [ -z "$a" ] && [ -z "$b" ]; then rej=$((rej + 1)); continue; fi
    if [ "$a" = "$b" ]; then
        same=$((same + 1))
    else
        diff=$((diff + 1))
        printf '%s\n' "$pat" >> "$WORKDIR/diffs.txt"
    fi
done < "$WORKDIR/nobpat"

if [ "$((same + diff))" -lt 100 ]; then
    bad "only $((same + diff)) \\b-free patterns compiled in both builds — too few to call this a corpus-wide gate"
else
    ok "coverage: $((same + diff)) of $nn \\b-free corpus patterns compiled in both builds and were compared ($rej rejected by both)"
fi

if [ "$diff" -eq 0 ]; then
    ok "wordctx identity: $same \\b-free patterns emit BYTE-IDENTICAL C with and without the word context"
else
    bad "wordctx identity: $diff of $((same + diff)) \\b-free patterns changed emitted bytes. Some site is paying for the word context unconditionally — the alphabet refinement, the second closure, the class-indexed accept and the seed table are ALL supposed to be gated on the machine actually carrying an N_WORDB. First offenders:"
    head -20 "$WORKDIR/diffs.txt" >&2
fi

echo
echo "== Summary =="
echo "  identity population   compared $((same + diff))  identical $same  differing $diff  rejected-by-both $rej"
echo "  positive control      differ $ctl_diff  agree-on-DFA(unexplained) $ctl_same_dfa  agree-on-VM $ctl_same_vm  agree-never-matching $ctl_same_empty  agree-vacuous $ctl_same_vac  agree-cover $ctl_same_cover  agree-always-holds $ctl_same_held  rejected-by-both $ctl_rej"
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
