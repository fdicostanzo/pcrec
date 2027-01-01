#!/usr/bin/env bash
# tests/codegen/run_cpset_structure.sh — [M5.0] STAGE 1's STRUCTURAL CHECKS,
# i.e. THE HALF OF THE ACCEPTANCE A NO-OP FAILS.
#
# Design: docs/design/utf8_design.md §8.1.1 (r54 BLOCKING C1), which is the
# panel finding this file exists to answer, and it is worth stating in full
# because a structural check always looks like ceremony beside a gate:
#
#   > Stage 1 is a pure refactor whose acceptance was *one* instrument —
#   > byte-identity — and **byte-identity is exactly the bar a NO-OP passes.**
#   > A stage-1 branch that changed nothing at all, or that built the interval
#   > pipeline and then never used it, scores 100%.
#
# `run_encoding_identity.sh` is the gate. This is the control on the gate. They
# ship together and neither is stage 1's acceptance alone.
#
# EVERY CHECK HERE READS THE TREE, NOT AN ARTIFACT, and that is the division of
# labour rather than a shortcut: what stage 1 changed is a REPRESENTATION, and
# a representation that has been correctly refactored is by construction
# invisible in the emitted text. There is nothing for an artifact-reading check
# to see, which is precisely why the gate alone cannot tell a refactor from a
# no-op.
#
# Usage: bash tests/codegen/run_cpset_structure.sh
# Env: PCREC (default <root>/build/pcrec), CC, KEEP=1,
#      CPSET_STRUCTURE_REF=<sha> to move the RED demonstration's base.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "${ROOT_DIR}/tests/lib/gen_timeout.sh"  # [K37] pcrec_run
. "$ROOT_DIR/tests/lib/lib_srcs.sh"   # [MEMFN] R4a: the library's source list (src/ + memfn/src/)
. "$ROOT_DIR/tests/lib/cc_resolve.sh"     # [MACPORT] a real GNU gcc, for 2d
. "$ROOT_DIR/tests/lib/unit_cc.sh"        # [REVW.U L5-R0] unit_build (CHECK 4)
KEEP="${KEEP:-0}"
REFCOMMIT="${CPSET_STRUCTURE_REF:-cb546b3a}"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "cpset-structure: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

SRC="$ROOT_DIR/src"

# ===========================================================================
# CHECK 1 — THE INTERVAL PIPELINE EXISTS AND EVERY PRODUCER GOES THROUGH IT
# ===========================================================================
#
# §8.1.1: *"A structural check that `struct Ast`'s `A_CLASS` payload is the
# interval form (no `bits[32]` member survives), and that the byte-tier
# producers (`\d`, `\w`, `\s`, POSIX classes, ranges, literals, `.`, the two
# negation sites) reach it."*
#
# ITS FAILING DIRECTION IS THE WHOLE POINT, and §9.2 makes it an obligation
# rather than a nicety: *"Check 1 must be demonstrated RED against
# `git archive HEAD` in the same wave, or it is a check nobody has seen fail."*
# That demonstration is section 1R below and it is not optional — a check whose
# red has never been observed is a check whose needles may match nothing.

echo "== CHECK 1: the interval payload exists and every producer reaches it =="

# 1a. THE PAYLOAD ITSELF. The positive needle names the declaration; the
# NEGATIVE needle is the one that matters, because a branch that ADDED an
# interval list beside the bitmap — two representations, which §2.2's second
# bullet forbids by name — would satisfy the positive half alone.
if grep -q 'const PcrecCpRange \*iv; int n; \(int branches; \)\{0,1\}} cls;' "$SRC/core/internal.h"; then
    ok "[1a] Ast's A_CLASS payload is the interval form"
else
    bad "[1a] src/core/internal.h does not declare the interval A_CLASS payload"
fi
# THE NEEDLE READS CODE, NOT PROSE, and `decomment` is why. This tree's
# comments legitimately QUOTE the old spelling — `src/opt/revdet.c` and
# `src/core/internal.h` both have to name `u.cls.bits` to explain what the D70
# clobber survey was about, and `src/gen/emit_vm.c:1511` names it to say what
# it stopped doing. A needle that could not tell a quotation from a read would
# force those comments to be deleted or misspelled, which trades a real
# explanation for a check's convenience. The filter drops whole-line `//`
# comments and block-comment continuation lines (` * ...`), which is this
# codebase's only comment style below a declaration.
decomment() { grep -v '^[[:space:]]*\(\*\|/\*\|//\)' "$@"; }
# `--include` scopes the sweep to SOURCE, and the exclusion is not laziness:
# `src/core/NOTES.md` NARRATES the D70 clobber survey, whose whole subject is
# the 32-byte layout, and §2.2.3 requires that narration to be kept and
# re-derived rather than deleted. A needle that could not tell documentation
# from code would make the obligation and the check contradict each other.
BITS_READS="$(cd "$ROOT_DIR" && grep -rn --include='*.c' --include='*.h' 'u\.cls\.bits' src | grep -v '^[^:]*:[0-9]*:[[:space:]]*\(\*\|/\*\|//\)' || true)"
if [ -n "$BITS_READS" ]; then
    bad "[1a] a CODE reference to u.cls.bits survives in src/ — the 32-byte bitmap payload was supposed to be GONE, not renamed, and r54 E1's read is only inexpressible while it does not type-check:"
    printf '%s\n' "$BITS_READS" | head -10 >&2
else
    ok "[1a] no CODE reference to u.cls.bits survives anywhere in src/ — E1's read does not type-check (comments quoting the old spelling are permitted and expected)"
fi
if grep -n 'uint8_t bits\[32\]; } cls;' "$SRC/core/internal.h" >/dev/null 2>&1; then
    bad "[1a] the 32-byte bitmap member survives in the A_CLASS payload"
else
    ok "[1a] no bits[32] member survives in the A_CLASS payload"
fi

# 1b. THE BUILDER AND ITS FILE. `src/core/cpset.c` is the representation's one
# home; a branch that spread the merge logic across the producers would pass
# every other needle here.
for fn in pcrec_cpset_add pcrec_cpset_complement pcrec_cpset_publish \
          pcrec_cpset_add_bits pcrec_cls_bits pcrec_cls_bits_widen; do
    if grep -q "^[a-z].*$fn(" "$SRC/core/cpset.c"; then
        ok "[1b] src/core/cpset.c defines $fn"
    else
        bad "[1b] src/core/cpset.c does not define $fn"
    fi
done

# 1c. EVERY PRODUCER REACHES THE BUILDER. §8.1.1 names eight producers; they
# live at four constructors in `src/parse/parse.c`, and the check is that each
# constructor publishes an interval set rather than that each SPELLING appears
# — `\d`, `\w`, `\s` and the POSIX classes are all registry rows funnelling
# through `pcrec_ast_class_from_bits`, and needling their spellings would be
# needling `src/parse/registry.c`'s table rather than the pipeline.
#
#   char_node                  literals and character escapes
#   pcrec_ast_class_from_bits  \d \w \s, POSIX classes, every module port
#   p_class                    ranges, members, and its own negation
#   the `.` arm                every code point but \n
#
# The four are asserted by their publish sites, which is the ONE operation a
# producer cannot skip: a constructor that built a set and never published it
# emits the arena's zero, the EMPTY class.
NPUB="$(grep -c 'pcrec_cpset_publish(' "$SRC/parse/parse.c" || true)"
if [ "${NPUB:-0}" -ge 4 ]; then
    ok "[1c] all four class constructors in src/parse/parse.c publish an interval set ($NPUB publish sites, floor 4)"
else
    bad "[1c] only ${NPUB:-0} publish site(s) in src/parse/parse.c, want at least 4 (char_node, pcrec_ast_class_from_bits, p_class, the '.' arm) — a constructor that does not publish emits the arena's zero, i.e. the EMPTY class"
fi
# THE TWO NEGATION SITES, named separately because §2.7.1 is the BLOCKING
# finding they come from: both must complement within the ENCODING's universe,
# never within a constant.
NNEG="$(grep -c 'pcrec_cpset_complement(&\?[a-z]*, cls_universe(cx))' "$SRC/parse/parse.c" || true)"
if [ "${NNEG:-0}" -ge 2 ]; then
    ok "[1c] both negation sites complement within cls_universe(cx), the ENCODING's universe ($NNEG sites)"
else
    bad "[1c] found ${NNEG:-0} negation site(s) complementing within cls_universe(cx), want 2 — a complement taken within a hard-coded universe is r54 E2, and under a wider encoding it silently narrows every negated class"
fi
# The needle is `->max_cp`, not a specific LOCAL VARIABLE NAME: [M5.0]
# stage 4 (bat4triage, 2026-09-08) collapsed `cls_universe`'s two-line body
# (`PcrecEnc *e = cls_enc(cx); return e->max_cp;`) into a one-liner
# (`return cls_enc(cx)->max_cp;`), which is the same claim with no local
# named `e` to grep for — a legitimate refactor a variable-name needle
# cannot survive.
if grep -q '\->max_cp' "$SRC/parse/parse.c" && grep -q 'unsigned    max_cp;' "$SRC/enc/enc.h"; then
    ok "[1c] the universe is read from PcrecEnc.max_cp, the backend's own scalar"
else
    bad "[1c] the complement universe does not come from PcrecEnc.max_cp"
fi

# 1d. THE LOWERING EXISTS AND IS CALLED AT THE DERIVED POSITION. A branch that
# built the payload and never introduced the pass would pass 1a-1c.
if grep -q 'Ast \*pcrec_lower_enc(Ctx \*cx, Ast \*root)' "$SRC/opt/lower_enc.c"; then
    ok "[1d] src/opt/lower_enc.c defines the encoding lowering"
else
    bad "[1d] src/opt/lower_enc.c does not define pcrec_lower_enc"
fi
# THE POSITION IS CHECKED AS AN ORDER, not as a line number, because a line
# number is a fact about today's file and the ORDER is the design (§2.1.2,
# §13 obligation 4). Three assertions, one per constraint.
CC_LINE="$(grep -n 'pcrec_callgraph_build(&cx, root);'  "$SRC/core/compile.c" | head -1 | cut -d: -f1)"
PR_LINE="$(grep -n 'pcrec_postresolve(&cx, root);'      "$SRC/core/compile.c" | head -1 | cut -d: -f1)"
LO_LINE="$(grep -n 'root = pcrec_lower_enc(&cx, root);' "$SRC/core/compile.c" | head -1 | cut -d: -f1)"
NFA_LINE="$(grep -n 'pcrec_build_nfa(&cx, root,'        "$SRC/core/compile.c" | head -1 | cut -d: -f1)"
VM_LINE="$(grep -n 'pcrec_emit_vm(&cx, root);'          "$SRC/core/compile.c" | head -1 | cut -d: -f1)"
if [ -z "$LO_LINE" ]; then
    bad "[1d] src/core/compile.c never calls pcrec_lower_enc — the pipeline exists and nothing runs it, which is the 'built it and never used it' branch §8.1.1 names"
elif [ -z "$CC_LINE" ] || [ -z "$PR_LINE" ] || [ -z "$NFA_LINE" ] || [ -z "$VM_LINE" ]; then
    bad "[1d] could not locate one of the four pass-chain anchors in src/core/compile.c (callgraph=$CC_LINE postresolve=$PR_LINE nfa=$NFA_LINE emit_vm=$VM_LINE) — this check has stopped being able to express what it checks"
else
    if [ "$LO_LINE" -lt "$NFA_LINE" ] && [ "$LO_LINE" -lt "$VM_LINE" ]; then
        ok "[1d] constraint 1: the lowering ($LO_LINE) runs before pcrec_build_nfa ($NFA_LINE) and pcrec_emit_vm ($VM_LINE), the two byte-only consumers"
    else
        bad "[1d] constraint 1 VIOLATED: the lowering ($LO_LINE) does not precede both byte-only consumers (nfa=$NFA_LINE, emit_vm=$VM_LINE) — that is r54 E1, a silent miscompile rather than a refusal"
    fi
    if [ "$LO_LINE" -gt "$PR_LINE" ]; then
        ok "[1d] constraint 3: the lowering ($LO_LINE) runs after pcrec_postresolve ($PR_LINE), which asks lookbehind widths in CHARACTERS"
    else
        bad "[1d] constraint 3 VIOLATED: the lowering ($LO_LINE) runs before pcrec_postresolve ($PR_LINE), which would make a character-width walk count BYTES"
    fi
    # CONSTRAINT 2 IS NOT AN ORDERING CHECK, AND THAT IS A RULING RATHER THAN
    # AN OMISSION (manager R2, docs/dev/lanes/utf8s1_rulings.md). The design
    # stated it as a POSITION — "the lowering cannot run before :961" — and
    # this wave MEASURED that the underlying rule points the other way and
    # collides with constraint 3, leaving no legal slot (report §4: a scratch
    # REBUILDING lowering moves 45 of tests/recursion's 179 artifacts at
    # :1000 and none above :961).
    #
    # The ruled cure is the pass's SHAPE: `pcrec_lower_enc` SPLICES IN PLACE,
    # so no node that is or contains a group root is ever reallocated and
    # `pcrec_callgraph_build`'s captures stay valid wherever the pass sits.
    # That turns constraint 2 from an ordering fact into a NODE-IDENTITY
    # PROPERTY.
    #
    # WHAT IS ASSERTED HERE IS THE SHAPE, not the property. The property's own
    # check — no group root's ADDRESS changes across the pass — belongs to
    # STAGE 2 and is deliberately not written now, because stage 1 splices
    # nothing and it would assert over an EMPTY POPULATION: the [MECH-REACH]
    # shape this house has twice had to retire. What can be checked today is
    # that the mechanism capable of violating it does not exist in the file.
    if grep -q 'static void lower_walk(LowerCtx \*lc, Ast \*\*slot)' "$SRC/opt/lower_enc.c"; then
        ok "[1d] constraint 2 (R2): the lowering walks by SLOT (Ast **), so its only write is one pointer in a parent it never rebuilt"
    else
        bad "[1d] constraint 2 (R2) VIOLATED IN SHAPE: src/opt/lower_enc.c no longer walks by slot. The in-place-splice discipline is what lets this pass sit below pcrec_callgraph_build at all — a walk that returns rebuilt subtrees reallocates group roots and strands u.call.body (report §4: 45 of 179 recursion artifacts)"
    fi
    # THE NEGATIVE HALF, and it is the one that catches a stage-2 author
    # reaching for the obvious shape: a rebuilding lowering is spelled by
    # allocating a NODE inside this pass raw. RE-READ 2026-09-05 (the first
    # full battery after stage 2 landed): the file's ONE direct pcrec_arena_alloc
    # is u8_push_branch's growable `Ast **` BRANCH ARRAY — scratch pointer
    # storage, arena-backed for cpset.c's own pcrec_ctx_fail-unwind reason, never
    # an Ast — and every node this pass creates goes through pcrec_ast_node
    # (u8_byte_class, u8_seq's cats, the alt/seal makes), the
    # parent-preserving path. Constraint 2's slot-walk check above stands
    # beside this one. So the needle is narrowed, deliberately, from
    # "pcrec_arena_alloc appears" to "an pcrec_arena_alloc that is NOT the `Ast **`
    # scratch-array shape appears": a node allocated raw still fails here.
    # RE-READ 2026-12-25 (K260; review r369 found it sound): a second shape is
    # admitted, made_add's `WideMade *m`, the LIST RECORD of which class made
    # which byte tree. It is never an Ast, so it can rebuild no parent. The
    # admission is that exact statement and nothing wider.
    if grep 'pcrec_arena_alloc' "$SRC/opt/lower_enc.c" \
        | grep -v 'Ast \*\*[A-Za-z_]* = pcrec_arena_alloc' \
        | grep -vq 'WideMade \*m = pcrec_arena_alloc(&lc->cx->arena, sizeof \*m);'; then
        bad "[1d] src/opt/lower_enc.c calls pcrec_arena_alloc directly for something other than the reviewed Ast** scratch branch array and made_add's WideMade list record. If that is a rebuilt PARENT it reintroduces the staleness R2 ruled out; if it is a new leaf it should go through pcrec_ast_node. Re-read it against the in-place-splice invariant before widening this needle (last re-read 2026-12-25)"
    else
        ok "[1d] src/opt/lower_enc.c's only direct pcrec_arena_alloc calls are the Ast** scratch branch array and the WideMade list record (re-read 2026-12-25) — every node goes through pcrec_ast_node, so nothing in it can rebuild a parent"
    fi
fi

# ---------------------------------------------------------------------------
# 1R. THE RED DEMONSTRATION (§9.2's requirement, in the same wave)
# ---------------------------------------------------------------------------
# Every needle in CHECK 1 is re-run against `git archive <pin>` — the tree
# stage 1 started from — and EVERY ONE OF THEM MUST FAIL THERE. A check that
# has only ever been observed green is a check that may be matching nothing;
# this is the cheapest possible way to have seen it red, and it costs a
# `git archive` rather than a build because every needle reads source text.
echo
echo "== CHECK 1R: the same needles, RED against the pre-stage tree $REFCOMMIT =="
REFSRC="$WORKDIR/ref"
mkdir -p "$REFSRC"
# [r181 POP-5 / gitfree3] a tree with NO git history (a release tarball's
# `make test`, a mech plant tree) cannot git-archive the pin: this ONE section
# SKIPS loudly (the other checks read source text and still run), never the
# generic [1R] FAIL that cannot tell "no history here" from "the pin is wrong".
. "$ROOT_DIR/tests/lib/skip_without_git.sh"
if ! have_git_history "$ROOT_DIR"; then
    echo "SKIP: [1R] $ROOT_DIR is not inside a git working tree -- the red demonstration needs git history to git-archive $REFCOMMIT; this section did not run (checks 1/2/... did)." >&2
elif ! git -C "$ROOT_DIR" rev-parse --verify --quiet "$REFCOMMIT^{commit}" >/dev/null; then
    bad "[1R] the pin $REFCOMMIT does not resolve — the failing-direction demonstration cannot run, and it is an acceptance requirement rather than a nicety"
elif ! git -C "$ROOT_DIR" archive "$REFCOMMIT" src | tar -x -C "$REFSRC" 2>/dev/null; then
    bad "[1R] could not git-archive $REFCOMMIT"
else
    R="$REFSRC/src"
    red=0; green=0
    red_or_note() { # red_or_note <label> <0-if-check-would-pass>
        if [ "$2" -eq 0 ]; then
            green=$((green + 1)); echo "  UNEXPECTED GREEN on the pre-stage tree: $1" >&2
        else
            red=$((red + 1)); echo "  red (as required): $1"
        fi
    }
    grep -q 'const PcrecCpRange \*iv; int n; \(int branches; \)\{0,1\}} cls;' "$R/core/internal.h" 2>/dev/null
    red_or_note "1a payload is the interval form" $?
    ! grep -rq --include='*.c' --include='*.h' 'u\.cls\.bits' "$R" 2>/dev/null
    red_or_note "1a no u.cls.bits survives" $?
    ! grep -q 'uint8_t bits\[32\]; } cls;' "$R/core/internal.h" 2>/dev/null
    red_or_note "1a no bits[32] member survives" $?
    [ -f "$R/core/cpset.c" ]
    red_or_note "1b the builder's file exists" $?
    [ "$( { grep -c 'pcrec_cpset_publish(' "$R/parse/parse.c" 2>/dev/null || echo 0; } | head -1)" -ge 4 ]
    red_or_note "1c four constructors publish an interval set" $?
    [ "$( { grep -c 'pcrec_cpset_complement(&\?[a-z]*, cls_universe(cx))' "$R/parse/parse.c" 2>/dev/null || echo 0; } | head -1)" -ge 2 ]
    red_or_note "1c both negation sites complement within the encoding's universe" $?
    # [REVW.3] wave 3 moved the encoding backends from `src/gen/enc/` to
    # `src/enc/`, so this header is at ONE path in the live tree and at the
    # OTHER in the pre-stage reference tree. A red produced by a MISSING FILE
    # is not the red this demonstration claims — it must show the NEEDLE
    # absent from a file that EXISTS. So the reference side FINDS the header
    # by name rather than spelling a path that is only true on one side of a
    # relocation (the "FOUND, not globbed at a fixed depth" rule the identity
    # scripts already keep for their own source lists, at the one site in
    # this file that reads a historical tree).
    ref_enc_h="$(find "$R" -name 'enc.h' -print 2>/dev/null | LC_ALL=C sort | head -1)"
    if [ -z "$ref_enc_h" ]; then
        bad "[1R] the pre-stage tree $REFCOMMIT carries no enc.h anywhere under src/ — the max_cp needle's red could not be attributed to the FIELD's absence, which is the only thing this row claims"
    else
        grep -q 'unsigned    max_cp;' "$ref_enc_h" 2>/dev/null
        red_or_note "1c PcrecEnc carries max_cp" $?
    fi
    [ -f "$R/opt/lower_enc.c" ]
    red_or_note "1d the lowering exists" $?
    grep -q 'root = pcrec_lower_enc(&cx, root);' "$R/core/compile.c" 2>/dev/null
    red_or_note "1d compile.c calls the lowering" $?

    if [ "$green" -eq 0 ] && [ "$red" -ge 9 ]; then
        ok "[1R] all $red CHECK 1 needles go RED against the pre-stage tree $REFCOMMIT — the check has been seen to fail, which is what makes its green mean something"
    else
        bad "[1R] $green of $((red + green)) CHECK 1 needles are already GREEN on the pre-stage tree — those needles do not distinguish stage 1 from the tree it started at, so their green here says nothing"
    fi
fi

# ===========================================================================
# CHECK 2 — THE RENDER HELPER IS THE ONLY READER, AND IT ASSERTS
# ===========================================================================
#
# §8.1.1: *"a grep with a floor and a negative needle: every site in §2.5.1's
# AFTER rows calls it (count >= 6), and no site outside it reads `u.cls.bits`
# directly — the negative half is the one that catches E1's recurrence, since
# a new emitter site added later would otherwise reintroduce exactly the read
# the panel found."*
#
# **THE NEGATIVE NEEDLE HAD TO CHANGE ITS SPELLING, AND SAYING SO IS PART OF
# THE CHECK.** `u.cls.bits` no longer exists, so a grep for it can never match
# and would be a needle that passes vacuously forever — the failure R15's own
# discipline is about. CHECK 1a keeps the zero-occurrence assertion (it is
# still worth stating that the member is GONE rather than renamed), and the
# live negative needle here is the one that can actually fire: **no file
# outside a named allowlist may touch `u.cls` at all.** A new emitter site
# reaching for the payload trips it whatever it then does with what it finds.
echo
echo "== CHECK 2: pcrec_cls_bits is the sole path from a class node to a bitmap =="

# 2a. THE FLOOR, AND IT COUNTS THE ACCESSOR FAMILY RATHER THAN ONE FUNCTION.
#
# §8.1.1 words the floor as "every site in §2.5.1's AFTER rows calls it (count
# >= 6)", counting `pcrec_cls_bits` alone. **FIVE of the six sites wanted a
# bitmap and the sixth did not**, which the census could not have known: row
# 9's island literal asked "is this class exactly one literal byte" through
# `pcrec_cls_single`. (Since review r5 altcode EMIT-1 the island reads every
# class as its member bytes, so it renders through `pcrec_cls_bits` too.)
# Rendering a bitmap only so the grep would find the word would be writing
# code for the check.
#
# So the floor counts the FAMILY — the four functions `src/core/cpset.c`
# exports for reading a published payload — and a second, tighter assertion
# keeps `pcrec_cls_bits` itself honest at the five sites that genuinely
# produce 32 bytes. Both are needed: the family floor is the "every AFTER site
# goes through an accessor" claim, and the bitmap floor is the one that would
# notice a render site quietly reaching past the helper.
FAM='pcrec_cls_bits(\|pcrec_cls_bits_widen(\|pcrec_cls_single('
NFA_FAM="$(grep -c "$FAM" "$SRC/ir/nfa.c" || true)"
VM_FAM="$(grep -c "$FAM" "$SRC/gen/emit_vm.c" || true)"
TOT=$(( ${NFA_FAM:-0} + ${VM_FAM:-0} ))
if [ "$TOT" -ge 6 ]; then
    ok "[2a] all six AFTER-row sites go through the cpset.c accessor family (nfa.c $NFA_FAM + emit_vm.c $VM_FAM = $TOT, floor 6)"
else
    bad "[2a] only $TOT accessor call(s) in nfa.c + emit_vm.c, want at least 6 (§2.5.1 rows 7, 8 and the four sites of row 9)"
fi
NFA_BITS="$(grep -c 'pcrec_cls_bits(' "$SRC/ir/nfa.c" || true)"
VM_BITS="$(grep -c 'pcrec_cls_bits(' "$SRC/gen/emit_vm.c" || true)"
TOTB=$(( ${NFA_BITS:-0} + ${VM_BITS:-0} ))
if [ "$TOTB" -ge 5 ]; then
    ok "[2a] the five sites that genuinely need 32 bytes render through pcrec_cls_bits itself (nfa.c $NFA_BITS + emit_vm.c $VM_BITS = $TOTB, floor 5)"
else
    bad "[2a] only $TOTB call(s) to pcrec_cls_bits proper, want at least 5 (nfa.c's trie leaf and A_CLASS arm; emit_vm.c's vm_det_seq and the forward and backward walks)"
fi

# 2b. THE NEGATIVE NEEDLE, and the allowlist is the reviewed artifact.
#
#   core/internal.h  declares the payload and the accessors
#   core/cpset.c     IS the representation
#   parse/parse.c    the producers, which read a produced node's list to OR it
#                    into the class under construction (§2.5.1's own note that
#                    a module port hands back an A_CLASS)
#   opt/altcls.c     §2.5.1's three WIDEN rows — a genuine interval union
#                    ABOVE the lowering, which never makes a bitmap
#   opt/lower_enc.c  the lowering itself, which must read what it lowers
#   parse/ctxnode.c  [UCP] U2's T3, `lang_charset` — accumulates a lookaround
#                    body's LANGUAGE into a code-point-level `PcrecCpSet`
#                    (`pcrec_cpset_add_set`), never a byte bitmap; the result
#                    is checked for byte-expressibility by `pcrec_enc_set_bytes`
#                    BEFORE any engine reads it (the row's own byte-expressibility
#                    conjunct), so it never reaches a byte-tier consumer the way
#                    `pcrec_cls_bits`'s assertion polices. Added 2026-09-29 by
#                    lane triu2 (U2's own population: one-character lookarounds
#                    reaching this check's corpus sweep for the first time)
#
#   opt/possessify.c [ART-POSS-ARMS] A1's `cls_polarity` — a sorted interval
#                    SWEEP of a class's code-point list against the gate's
#                    code-point set C, ABOVE the lowering (the pass runs
#                    before `pcrec_lower_enc`; its A_WCLASS arms are loud), to
#                    learn whether some member is inside C and some outside.
#                    A genuine interval-vs-interval question, never a bitmap:
#                    rendering the class to 32 bytes would answer it wrongly
#                    for a class reaching past the byte range, which is the
#                    reason this reads the list. Added 2026-10-07 by lane
#                    posstri (the arms' own population: the first possessify
#                    code to read `u.cls` directly, which the check reached on
#                    its first run over the tree)
#
#   opt/derive.c     [COMPOUND] B2's `is_never_leaf` — is this node the empty
#                    class `never_node` built (an interval count of zero)? A
#                    cardinality question about the list, asked ABOVE the
#                    lowering where a bitmap render would be wrong for a class
#                    past the byte range. FUNCTION-scoped (ALLOW_FN below), so
#                    the rest of derive.c stays policed. Added by lane cpb02
#                    triage (the pass's own population: the first derive.c
#                    code to read `u.cls`, which the check reached on its
#                    first run over the lane's tree)
#
#   parse/definitions.c  D164 B3's `eol_tail_plain` — is every interval of a
#                    class inside ASCII (hi <= 0x7F), so a `\\Z` tail is its own
#                    encoding lowering? A code-point-level question asked ABOVE
#                    the lowering, where a byte-bitmap render would be wrong
#                    for a class past the byte range. FUNCTION-scoped
#                    (ALLOW_FN below), so the rest of definitions.c stays
#                    policed. Added by lane b3tri (the function's own
#                    population: the first definitions.c code to read
#                    `u.cls`, which the check reached on its first run over
#                    the B3 tree)
#
#   opt/span.c      [CHECKERS] U7b's anchor resolver: `edge_class` asks whether
#                    a class holds the newline and whether it holds anything
#                    else, over code points and ABOVE the lowering, where a
#                    byte bitmap is wrong for a class past the byte range. No
#                    set is rendered. FUNCTION-scoped (ALLOW_FN below).
#
#   opt/callout.c   [INLINE-C] stage 1b's once-advice witness: `co_line_push`
#                    and `co_line` read a class's interval list onto the line
#                    of single characters around a culprit callout, to pick
#                    a subject character from each class (and fit it against
#                    the competing ways) ABOVE the lowering, where a
#                    byte-bitmap render would be wrong for a class past the
#                    byte range.
#                    FUNCTION-scoped (ALLOW_FN below), so the rest of
#                    callout.c stays policed. Added by lane ic1btriage (the
#                    pass's own population: the first callout.c code to read
#                    `u.cls`, which the check reached on its first run over
#                    the ic1b tree)
#
#   opt/altnf.c      [RUN-POS-SET] stage 1's alternation owner: `anf_cls_hash`,
#                    `anf_cls_eq`, `anf_cls_disjoint` and `anf_cls_union` ask
#                    interval-list questions of a branch POSITION (equal?
#                    disjoint? the union?) for rule M's merge, at both
#                    callers: altcls ABOVE the lowering, where a byte bitmap
#                    is wrong for a class past the byte range, and the UTF-8
#                    lowering's byte boxes, whose positions are A_CLASS nodes
#                    the lowering itself just built. `anf_seq_of` hands a
#                    node's interval list to the record of its set (K203,
#                    K211), and `anf_head_join` counts intervals. FUNCTION-scoped (ALLOW_FN
#                    below), so the rest of altnf.c stays policed. Added by
#                    lane altbuild (the owner's own population: its first
#                    run over the tree reached the check)
#                    `anf_passes`, `anf_node_same` and `anf_prefix` read
#                    `u.cls.n` (the interval COUNT) only, to charge the
#                    owner's work budget; no set is rendered. Added by lane
#                    alttri 2026-11-07 (the 171 triage: the budget charge
#                    arrived in stage 2b and the allowlist was never widened)
#   src/facts/groups.c:go_class_width — [ENG-TDFA] U3's `group_offsets`
#                    byte width: reads each interval's two END code points
#                    to ask whether every member encodes to one length (the
#                    E1 walk runs ABOVE the lowering, where a byte bitmap is
#                    wrong); no set is rendered. FUNCTION-scoped. Added by
#                    lane tdfau3 2026-12-15
#
# Everything else — every emitter, the NFA builder, the two DECLINE analyses —
# reaches a class ONLY through `pcrec_cls_bits`, `pcrec_cls_bits_widen` or
# `pcrec_cls_single` (`pcrec_cls_has`, which had no caller, was deleted at
# [CLS-TREE] S3; an `A_WCLASS`'s set is `u.wcls`, read only through
# `pcrec_wcls_set`).
ALLOW='src/core/internal.h|src/core/cpset.c|src/parse/parse.c|src/opt/altcls.c|src/opt/lower_enc.c|src/parse/ctxnode.c'
# FUNCTION-SCOPED allowances, `FILE:FUNCTION` entries separated by spaces
# ([admin1008b]; the whole-file list above polices nothing in a file once the
# file is on it). An entry exempts `u.cls.` reads between that function's
# definition line (column 0, `NAME(`) and its closing `}` at column 0 and
# nothing else in the file; the rest of the file stays policed. Each entry is
# held to its own two controls below: the function must exist, and must hold at
# least one read (an allowance nothing uses is a stale exemption that would
# silently cover the next read to land in a same-named function). The first
# entry is [ART-POSS-ARMS]'s (lane posstri): possessify.c's one reader is the
# function `cls_polarity`, so that file is NOT on ALLOW.
ALLOW_FN='src/opt/possessify.c:cls_polarity src/opt/derive.c:is_never_leaf src/parse/definitions.c:eol_tail_plain src/opt/callout.c:co_line_push src/opt/callout.c:co_line src/opt/altnf.c:anf_cls_eq src/opt/altnf.c:anf_seq_of src/opt/altnf.c:anf_head_join src/opt/altnf.c:anf_cls_union src/opt/altnf.c:anf_passes src/opt/altnf.c:anf_node_same src/opt/altnf.c:anf_prefix src/facts/groups.c:go_class_width src/opt/span.c:edge_class'

# fn_span FILE FUNCTION -> "START END" (1-based, inclusive) or nothing.
fn_span() {
    awk -v fn="$2" '
        !started && /^[A-Za-z_]/ && index($0, fn "(") && $0 !~ /;[[:space:]]*$/ {
            pre = substr($0, 1, index($0, fn "(") - 1)
            if (pre ~ /(^|[^A-Za-z0-9_])$/) { start = NR; started = 1; next }
        }
        started && /^}/ { print start, NR; exit }
    ' "$1"
}

# cls_scan DIR RELPATH ALLOWRE ALLOWFN -> offenders on stdout; stale function
# allowances as `STALE: ...` lines. Runs from DIR over the relative path, so
# grep's prefixes are the relative names the allowlists are written in.
cls_scan() {
    local dir="$1" rel="$2" allow="$3" afn="$4" out ent f fn span a b n
    out="$(cd "$dir" && grep -rn --include='*.c' --include='*.h' 'u\.cls\.' "$rel" \
           | grep -vE "^($allow):" \
           | grep -v '^[^:]*:[0-9]*:[[:space:]]*\(\*\|/\*\|//\)' || true)"
    for ent in $afn; do
        f="${ent%%:*}"; fn="${ent#*:}"
        span="$(fn_span "$dir/$f" "$fn")"
        if [ -z "$span" ]; then
            echo "STALE: $ent — no such function definition in $f"
            continue
        fi
        a="${span% *}"; b="${span#* }"
        n="$(printf '%s\n' "$out" | awk -F: -v f="$f" -v a="$a" -v b="$b" \
             '$1==f && $2+0>=a && $2+0<=b {c++} END{print c+0}')"
        if [ "$n" -eq 0 ]; then
            echo "STALE: $ent — the function holds no u.cls read; delete the allowance"
            continue
        fi
        out="$(printf '%s\n' "$out" | awk -F: -v f="$f" -v a="$a" -v b="$b" \
               '!($1==f && $2+0>=a && $2+0<=b)')"
    done
    printf '%s\n' "$out" | grep -v '^$' || true
}

OFFENDERS="$(cls_scan "$ROOT_DIR" src "$ALLOW" "$ALLOW_FN")"
if [ -n "$OFFENDERS" ]; then
    bad "[2b] a file outside the allowlist reads the A_CLASS payload directly. Rendering a class node is pcrec_cls_bits's job and its assertion is the only thing standing between this tree and r54 E1's recurrence:"
    printf '%s\n' "$OFFENDERS" | head -10 >&2
else
    ok "[2b] no file outside the allowlist touches u.cls — every other consumer goes through the three accessors"
fi

# 2b'. THE FUNCTION-SCOPED ALLOWANCE IS CHECKED, not assumed ([K35]: a scope
# mechanism nothing on this tree exercises is a comment). A fixture with two
# functions each reading `u.cls.`: an allowance on the first must leave exactly
# the second's read; one naming a function that is not there, or one holding no
# read, must say STALE; and no allowance leaves both.
FX="$WORKDIR/fx2b"
mkdir -p "$FX/src/opt"
cat > "$FX/src/opt/fx.c" <<'FXEOF'
static unsigned allowed_fn(const Ast *x)
{
    return x->u.cls.n;
}

static unsigned policed_fn(const Ast *x)
{
    return x->u.cls.n;
}

static unsigned quiet_fn(const Ast *x)
{
    return x->k;
}
FXEOF
fx_none="$(cls_scan "$FX" src nomatch '' | wc -l | tr -d ' ')"
fx_scoped="$(cls_scan "$FX" src nomatch 'src/opt/fx.c:allowed_fn')"
fx_missing="$(cls_scan "$FX" src nomatch 'src/opt/fx.c:no_such_fn' | grep -c '^STALE:' || true)"
fx_quiet="$(cls_scan "$FX" src nomatch 'src/opt/fx.c:quiet_fn' | grep -c '^STALE:' || true)"
if [ "$fx_none" = "2" ] \
   && [ "$(printf '%s\n' "$fx_scoped" | wc -l | tr -d ' ')" = "1" ] \
   && printf '%s\n' "$fx_scoped" | grep -q 'fx\.c:8:' \
   && [ "$fx_missing" = "1" ] && [ "$fx_quiet" = "1" ]; then
    ok "[2b'] the function-scoped allowance exempts exactly its function (2 reads -> 1, the other function's), and a missing or read-less function is STALE"
else
    bad "[2b'] the function-scoped allowance mechanism misbehaves on its fixture: unscoped=$fx_none reads (want 2), scoped='$fx_scoped' (want only fx.c:8), stale-missing=$fx_missing, stale-quiet=$fx_quiet (want 1, 1)"
fi

# 2c. THE ASSERTION SHIPS ENABLED (§13 obligation 5: *"an assertion compiled
# out in the build everyone runs is a comment"*). It must be a `pcrec_ctx_fail`, not
# an `assert`, and it must be in the render helper rather than in a caller.
# (-A8, was -A6: [CLS-TREE] S3 put the A_WCLASS kind guard first in the body.)
if grep -A8 'void pcrec_cls_bits(Ctx \*cx, const Ast \*a, uint8_t out\[32\])' "$SRC/core/cpset.c" \
     | grep -q 'pcrec_ctx_fail'; then
    ok "[2c] pcrec_cls_bits's out-of-range check is a pcrec_ctx_fail — it ships enabled in every build"
else
    bad "[2c] pcrec_cls_bits does not pcrec_ctx_fail on an out-of-range code point; an assert() would be compiled out under -DNDEBUG and, in a library, would kill the caller (K7)"
fi
if grep -q 'assert(' "$SRC/core/cpset.c"; then
    bad "[2c] src/core/cpset.c uses assert() — §13 obligation 5 requires the read-site check to ship enabled"
else
    ok "[2c] src/core/cpset.c uses no assert(): nothing here is compiled out by NDEBUG"
fi

# 2d. THE ASSERTION FIRES. A check on an assertion's PRESENCE is a check on a
# string; this one runs it. There is no pattern that can reach the helper
# out-of-range under `byte` (that is stage 1's whole point), so the witness is
# built the only honest way: a scratch compiler whose byte backend claims a
# wider universe, which makes `[^a]` produce intervals reaching 0x10FFFF and
# drives one straight into a render site.
echo
echo "== CHECK 2d: the render helper's assertion, RUN rather than grepped =="
SCRATCH="$WORKDIR/scratch"
mkdir -p "$SCRATCH"
cp -R "$ROOT_DIR/src" "$ROOT_DIR/lib" "$ROOT_DIR/cli" "$ROOT_DIR/memfn" "$ROOT_DIR/shared" "$SCRATCH/" 2>/dev/null || true
if [ ! -f "$SCRATCH/src/enc/enc_byte.c" ]; then
    bad "[2d] could not stage a scratch tree for the assertion witness"
else
    # THE ONE EDIT: the byte backend claims Unicode's universe. Nothing else
    # moves, so what the witness demonstrates is the render site's own refusal
    # and not some second thing the edit broke.
    #
    # The needle is `"byte", 0xFFu,` alone, not the whole
    # `..., 0xFFu, entries_byte` span: [M5.0] stage 4 (bat4triage,
    # 2026-09-08) inserted PcrecEnc.fold (`&pcrec_fold_ascii,`) between
    # `max_cp` and `entries_byte` in this struct literal (the second D58
    # seam event, per docs/dev/lanes/utf8s4_report.md), which the old
    # contiguous span could no longer match — a legitimate field addition a
    # multi-field needle cannot survive. Matching only the field this
    # witness actually widens is what stays robust to the next one.
    sed -i.bak 's/"byte", 0xFFu,/"byte", 0x10FFFFu,/' \
        "$SCRATCH/src/enc/enc_byte.c"
    if ! grep -q '"byte", 0x10FFFFu,' "$SCRATCH/src/enc/enc_byte.c"; then
        bad "[2d] could not widen the scratch byte backend's max_cp — this witness has stopped being able to build itself"
    else
        # The LOWERING would refuse first, and correctly: its universe is the
        # same widened scalar, so it now accepts what it used to refuse and the
        # class reaches the render site. That is exactly the situation the
        # helper's assertion exists for — the lowering ran and did not confine.
        SCR_SRCS="$(pcrec_lib_srcs "$SCRATCH")"
        # shellcheck disable=SC2086
        if ! $CC -O0 -std=gnu11 -w -I"$SCRATCH/lib" -I"$SCRATCH/src" \
                -o "$WORKDIR/pcrec_wide" "$SCRATCH"/cli/main.c $SCR_SRCS 2>"$WORKDIR/wide.log"; then
            bad "[2d] could not build the scratch witness compiler:"
            head -10 "$WORKDIR/wide.log" >&2
        else
            OUT="$("$WORKDIR/pcrec_wide" -p rx -o - --pattern '[^a]' 2>&1 >/dev/null)"
            RC=$?
            if printf '%s' "$OUT" | grep -q 'reached a byte-tier consumer'; then
                ok "[2d] the render helper's assertion FIRES on a class carrying a code point above 0xFF: \"$(printf '%s' "$OUT" | head -1)\""
            elif [ "$RC" -eq 0 ]; then
                bad "[2d] the scratch compiler COMPILED '[^a]' with a 0x10FFFF universe — a code-point interval list reached a byte-tier consumer and nothing said so. That is r54 E1 exactly: the artifact exists, it matches something, and no answer check can see it"
            else
                bad "[2d] the scratch compiler refused '[^a]' with an unexpected diagnostic (rc=$RC): $(printf '%s' "$OUT" | head -2)"
            fi
        fi
    fi
fi

# ===========================================================================
# CHECK 3 — THE STAMP CENSUS, as a MANIFEST
# ===========================================================================
#
# §8.1.1 places check 3 at STAGE 2 — *"Over the corpus compiled under BOTH
# encodings"* — and stage 2 is where its interesting half lives, because that
# half compares each `utf8` artifact against its `byte` twin and there is no
# twin to compare against yet. WHAT STAGE 1 CAN AND DOES DO IS ESTABLISH THE
# MANIFEST: the census over the one encoding that compiles, recorded so stage 2
# diffs against a file rather than against a memory, plus the [MECH-REACH]
# half — a demonstration that the instrument REACHES every stamp it claims to
# census. An instrument first exercised in the wave that depends on it is an
# instrument nobody has seen work.
#
# **IT IS A MANIFEST AND NOT A THRESHOLD**, r49's ruling: a check pinned to a
# count expires the moment the count is legitimately re-measured. Nothing below
# asserts a stamp's VALUE. What is asserted is that each named stamp was found
# on at least one artifact, i.e. that the census's needles are live.
echo
echo "== CHECK 3: the stamp census manifest (stage 1's half of §8.1.1 check 3) =="

CENSUS="$WORKDIR/stamps.tsv"
: > "$CENSUS"
# A SAMPLE, not the corpus. The manifest's stage-1 job is reach, and reach is
# demonstrated by the shapes that carry each stamp — the whole-corpus census is
# stage 2's, where it is a diff between two encodings and the population is the
# claim. These thirteen span both engines, the hybrid (`((a)|b)b`, whose search
# the VM finishes; `a(b|c)+d` and `(a)(b)(c)`, whose search the DFA does), a prefilter, an island, a
# lookbehind and a call.
SAMPLE='a
abc
a(b|c)+d
(a)(b)(c)
((a)|b)b
[a-z]+@[a-z]+
^foo$
\bword\b
(?i)HeLLo
cat|dog|cow|calf|camel
(\w+)\s+\1
(?<=foo)bar
(a(?1)?b)'
NART=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    art="$(pcrec_run "$PCREC" --features all -p rx -o - --pattern "$pat" 2>/dev/null)"
    [ -n "$art" ] || continue
    NART=$((NART + 1))
    for m in RX_ENGINE RX_ENGINE_SEL RX_DFA_TABLE RX_VM_RUNGS RX_VM_STRATS \
             RX_VM_ALT_ISLANDS RX_VM_FRAMELESS RX_DFA_PREFILTER; do
        v="$(printf '%s\n' "$art" | sed -n "s/^#define $m \(.*\)$/\1/p" | head -1)"
        [ -n "$v" ] && printf '%s\t%s\t%s\n' "$pat" "$m" "$v" >> "$CENSUS"
    done
    sz="$(printf '%s' "$art" | wc -c | tr -d ' ')"
    printf '%s\t%s\t%s\n' "$pat" "EMITTED_BYTES" "$sz" >> "$CENSUS"
done <<EOF
$SAMPLE
EOF

if [ "$NART" -lt 10 ]; then
    bad "[3] the census compiled only $NART of the 13 sample patterns — the manifest's population has collapsed"
else
    ok "[3] the census compiled $NART sample artifacts and recorded $(wc -l < "$CENSUS" | tr -d ' ') stamp readings"
fi

# THE REACH ASSERTION, and it is the [MECH-REACH] half. A stamp name that
# appears on NO artifact in the sample is a needle that would census nothing at
# stage 2 while looking like coverage — the exact shape lane `macport`'s note
# and `learnings.md` §3 both record.
missing=""
for m in RX_ENGINE RX_ENGINE_SEL RX_DFA_TABLE RX_VM_RUNGS RX_VM_STRATS \
         RX_VM_ALT_ISLANDS RX_VM_FRAMELESS RX_DFA_PREFILTER EMITTED_BYTES; do
    grep -q "	$m	" "$CENSUS" || missing="$missing $m"
done
if [ -n "$missing" ]; then
    bad "[3] the census reached NO artifact carrying:$missing — those needles would report an empty census at stage 2 while looking like coverage ([MECH-REACH])"
else
    ok "[3] every stamp the census names was reached on at least one sample artifact — the instrument is live, not vacuous"
fi

# THE MANIFEST IS WRITTEN OUT, which is the deliverable stage 2 diffs against.
# RE-RECORDED 2026-09-22 at `[OPTLOOP.2]` batch 2 (abi 29 -> 30), the whole
# manifest's SIXTH such event and the third from this reader class: all twelve
# `EMITTED_BYTES` rows moved and NONE of them cites an abi digit, so the bump's
# own grep sweep could not reach them (`battriage_report.md`'s SECOND READER
# CLASS). The diff was read row by row rather than bumped: every delta is one of
# two numbers and both are accounted for line by line — +26 on the eight rows
# that gain only the `#define <PREFIX>_REQ_RUN "none"` stamp line, and
# +421/+423/+426/+458 on the four whose search entry's three-line `memchr`
# pre-check becomes the run scan loop, the spread being the run's own length in
# the emitted comment, the string literal and the guard.
#
# RE-RECORDED AGAIN 2026-09-23 at `[OPT-PRECHECK-ADMIT]` (abi 30 -> 31), the
# SEVENTH such event and the FOURTH from this same reader class — no row here
# cites an abi digit and all twelve moved. Read row by row, and the twelve
# deltas are four numbers, each accounted for:
#   +29 on seven rows (`abc`, `a(b|c)+d`, `(a)(b)(c)`, `[a-z]+@[a-z]+`,
#       `\bword\b`, `(?<=foo)bar`, `(a(?1)?b)`): the one new stamp line at its
#       longest value, `#define <PREFIX>_REQ_WHY "emitted"`.
#   +26 on three rows (`(?i)HeLLo`, `cat|dog|cow|calf|camel`, `(\w+)\s+\1`):
#       the same line at `"none"` — no necessary byte to admit or decline.
#   -102 on `a`: +29 for the stamp and -131 for the three-line `memchr`
#       pre-check plus its comment, DECLINED by G1 DOMINANCE (`a` is the byte
#       its own candidate-start prefilter already scans). `<string.h>` STAYS:
#       that prefilter is the memchr caller.
#   -514 on `^foo$`: +29 for the stamp and -543 for the whole run scan loop,
#       its comment AND the `#include <string.h>` with it, DECLINED by G2
#       ADMISSION (a `^`-anchored route runs one attempt, and nothing else in
#       the artifact calls memchr).
# Both declining rows were VERIFIED BY DIFFING the two artifacts written to the
# same `-o` basename rather than inferred from their sizes: in each the only
# changed lines are the two abi digits, the inserted stamp, and the pre-check
# text itself.
#
# RE-RECORDED AGAIN 2026-09-23 at `[VAR]` (abi 31 -> 32), the EIGHTH such event
# and the FIFTH from this same reader class — no row here cites an abi digit
# and all twelve moved. Read row by row, and this time the twelve deltas are
# ONE number, +1001 on every row without exception, which is itself the
# finding: `[VAR]`'s whole emitted footprint on a var-free artifact is the
# shared `PCREC_RX_ABI_H` block plus two `rx_info` initializer lines, and that
# block is K-INVARIANT — identical on every artifact of both engines. VERIFIED
# BY DIFFING two artifacts written to the SAME `-o` basename (the house's
# recorded basename trap), which prints these and nothing else:
#   +5      `,vars` inside `PCREC_FEATURE_MODULES` — a `--features all` fact,
#           not a per-artifact one; this census compiles with `--features all`
#   +~300   the `rx_var` type and its three member doc-comments
#   +~150   `rx_ctx`'s two appended members and their comments
#   +~120   `#define PCREC_ERR_UNSET_VAR (-8)` and its trailing comment
#   +~390   `rx_info`'s two appended members and their comments
#   +34     the two `rx_info` INITIALIZER lines (`.vars = NULL,`/`.nvars = 0,`)
#   = 1001, with the two abi digits same-length substitutions
#
# THE SAME CHANGE IS +34 ON A DEFAULT-FLAG ARTIFACT, measured on four
# witnesses from 13 KB to 762 KB, because every byte above except the
# initializer pair is COMMENT and comments are off by default since
# [EMIT-VERB]. Both numbers are the same event seen through two settings, and
# `tests/resource`'s own pin (762367 -> 762401) is the +34 one.
#
# RE-RECORDED A NINTH TIME, same day, ONE ROW ONLY: `(\w+)\s+\1` alone moved
# a further +11 on top of the +1001 above (26076 -> 26087), because it is the
# manifest's only backreference-bearing pattern and the M6 mid-flight ruling
# (docs/dev/lanes/varmvp_report.md §0.0) RENAMED the seam pair
# `bref_match`->`span_match` AFTER this manifest's own +1001 re-pin, widening
# the reference side from two `size_t` offsets to a pointer+length
# (`const unsigned char *ref, size_t reflen`) so a backreference now passes
# `subject + start, end - start` at the call site instead of the two bare
# offsets. VERIFIED BY DIFFING the two artifacts written to the SAME `-o`
# basename (a scratch build of the M6 ruling's parent commit vs this tree):
# the only changed lines are the `rx_bref_match`/`rx_span_match` declaration,
# definition and one call site, `RX_VM_PROGRAM_BYTES` (+42, program bytes,
# unrelated to this manifest's own byte count), and the loop body's operand
# (`s[ref_start + i]` -> `ref[i]`) -- no other row in the manifest carries a
# backreference, so none of the other eleven moved.
#
# RE-RECORDED A TENTH TIME, 2026-09-25 at lane k66fix's landing (K65 fix (a),
# abi 33 -> 34, then K66's own extension, abi 34 -> 35), ONE ROW ONLY:
# `(a(?1)?b)` moved +244 (29283 -> 29527). Diffed at the SAME `-o` basename
# against a scratch build of each stage: K65's fix (a) is the WHOLE delta --
# the pattern is a subroutine-call VM route stamping `RX_VM_PREFILTER "none"`
# (no DFA scan in front), exactly K65's route, and its necessary set is the
# single byte `a`, so it gains `emit_req_set_rest`'s 6-line `rq_set[]`/memchr
# block verbatim (the same block K65's own re-pin already measured on 452 of
# 6,642 census artifact-configs). K66's own whole-run extension moved NOTHING
# on this witness -- the post-K65 and post-K66 artifacts are BYTE-IDENTICAL
# past the two same-length abi-digit substitutions (34 -> 35), because this
# pattern's necessary run never exceeds K66's 8-byte window. No other sample
# pattern in this census reaches either route (none of the other eleven stamp
# `RX_VM_PREFILTER "none"`), so none of them moved. The two abi digits are
# same-length substitutions and net zero bytes on their own.
#
# RE-RECORDED AN ELEVENTH TIME, 2026-09-25, lane s1build ([OPT-LITSCAN] S1,
# abi 35 -> 36), THREE ROWS: `abc`, `(a)(b)(c)` and `(?<=foo)bar` take the
# new run-pinned prefilter row (their necessary run is pinned at offset 0 of
# every match and the scan already ran on its member there), so each moves
# `RX_DFA_PREFILTER` to "run-pinned" and loses the run pre-check G1 now
# elides: -543, -543 and -188 EMITTED_BYTES (the pre-check scan loop out,
# the offset-skip block with its run term in). All three
# are in litscan_s1.md §6's census population by id
# (docs/dev/optloop/s1/s1build_movers.txt); no other sample row moved.
#
# RE-RECORDED A TWELFTH TIME, 2026-09-26, lane s1step6 ([OPT-LITSCAN] S1
# step 6, abi 36 -> 37), ONE ROW: `\bword\b` (REQ_WHY "emitted", run "word"
# at 0) is the one sample row that emits a run pre-check, and its scan loop
# became a file-scope `rx_reqrun` block plus one call line: 27302 -> 27284,
# -18 EMITTED_BYTES, measured by a same-basename base/new diff whose only
# other lines are the two same-length abi digits. It is in step 6's mover
# population by construction (docs/dev/optloop/s1/s1step6_movers.py: every
# run-pre-check artifact moves and no other); no other sample row moved.
#
# RE-RECORDED A THIRTEENTH TIME, 2026-09-27, lane findb1 ([FINDINGS] B1, abi
# 39 -> 40), EVERY ROW, EMITTED_BYTES only, each exactly +385: the
# `<PREFIX>_FINDINGS` line (+55) and the rx_info `.findings` initializer
# (+56) in the `.c`, and the struct's appended `findings` member with its
# three-line trailing comment (+274) in the ABI block. Diffed at the same
# `-o` basename against main bd8d1075 (lane report §4.2); no other stamp in
# this census moved.
#
# RE-RECORDED A FOURTEENTH TIME, 2026-09-27, lane s2a ([OPT-LITSCAN] S2a,
# abi 40 -> 41), FIVE ROWS, EMITTED_BYTES only — the five VM artifacts in
# the sample. Four move exactly +25, the new `#define RX_VM_LIT_RUNS 0` line.
# `(?<=foo)bar` moves -569: +25 for its stamp (`RX_VM_LIT_RUNS 2`), and its
# two literal runs (`foo` in the lookbehind body, `bar`) each collapse from
# three per-byte label blocks to one P4 compare. Diffed at the same `-o`
# basename against main b0b9f0fa; no other stamp in this census moved.
#
# RE-RECORDED A FIFTEENTH TIME, 2026-09-28, lane ucpu1 ([UCP] U0+U1, no abi
# event — Q-A's ruled default), EVERY ROW, EMITTED_BYTES only, each exactly
# +4: `,ucp` inside `PCREC_FEATURE_MODULES` — a `--features all` fact, not a
# per-artifact one (this census compiles with `--features all`), the SAME
# mechanism `,vars`'s own +5 re-record above already names for module `vars`.
# VERIFIED BY DIFFING the `abc` artifact against a scratch build of main
# `7a756066` at the same `-o` basename: the only changed line is
# `PCREC_FEATURE_MODULES`'s value gaining `,ucp` (4 bytes); no other stamp
# in this census moved, and no UCP-free artifact moves at any other flag
# combination (ucpu1_report.md §3's identity-gate numbers).
#
# RE-RECORDED, 2026-09-30, lane clspack ([OPT-CLSPACK], abi 47 -> 48), FIVE
# ROWS, EMITTED_BYTES only — the five VM artifacts in the sample, each
# exactly +26: the new `#define RX_VM_CLS_ATOMS 0` line (none of the sample
# reads 11 class tables, so no program moves). VERIFIED BY DIFFING
# `a(b|c)+d` against the lane's branch point (lane/s4build 1c887998) at the
# same `-o` basename: the stamp line and the two same-length abi digits, no
# other line; the DFA rows unchanged.
#
# RE-RECORDED, 2026-09-30, lane land5 ([OPT-HYB-RESEED] landed on land4, abi
# 48 -> 49), THREE ROWS, EMITTED_BYTES only — the VM HYBRIDS in the sample:
# `a(b|c)+d` and `(a)(b)(c)` each +29 (the `#define RX_VM_RESEED "exact"`
# line: an exact-language hybrid keeps today's retry), `(?<=foo)bar` +564
# (the `adaptive` row: the stamp line plus the adaptive retry's text; its
# prefilter over-approximates and no MRL clamp exists). The two non-hybrid VM
# rows and the DFA rows do not move. VERIFIED BY DIFFING each pattern's
# artifact against a scratch build of lane/land4 (25964e26) at the same `-o`
# basename (`-o -`): the stamp line and the two same-length abi digits for the
# first two, and for the third the stamp line, the two abi digits and the
# adaptive retry's lines only.
#
# RE-RECORDED 2026-09-30 at [UTF-VALID] (abi 49 -> 50, lane uvbuild): all
# twelve `EMITTED_BYTES` rows +377, ONE number, because the event's footprint
# on a `byte` artifact is K-invariant and engine-invariant. VERIFIED BY
# DIFFING `a`'s artifact against a scratch build of d8d40397 at the same
# `-o -` basename: the two same-length abi digits, and five inserted pieces
# and nothing else — `#define RX_UTF_CHECK "inert"` (+29), `#define
# PCREC_ERR_UTF (-9)` with its essential trailing comment in the ABI block
# (+127), the `rx_valid_upto` declaration (+73), the `.c`-only `#define
# rx_VALID_LB 0` (+21) and the byte backend's five-line `rx_valid_upto`
# definition (+127).
#
# RE-RECORDED 2026-09-30 at K79+K80 (abi 53 -> 54, lane k7980): all twelve
# `EMITTED_BYTES` rows +201, one number. VERIFIED BY DIFFING `a`'s artifact
# against a scratch build of lane/s2tri 9cf5034b at the same `-o -`
# basename (whole-file delta 201): the two same-length abi digits, the
# shared block's three prelude lines (`#if defined(PCREC_RX_ABI_H) && …`,
# the `#error`, `#endif`) and the guard's ` 54` value, nothing else. The
# prefix render moves no byte at `-p rx`.
#
# RE-RECORDED 2026-10-03 at [OPT-LITSCAN] S4 C1 (abi 57 -> 58, lane s4build):
# all twelve `EMITTED_BYTES` rows move, nine by exactly +23 (the
# unconditional `#define RX_RUN_WORDS 0` line, every artifact of both
# engines) and three by more: `abc` and `(a)(b)(c)` +159 (the run pre-check's
# `abc`, L = 3, takes the run compare's `overlap` row: the `rx_w2` helper
# line plus a blank, the two word compares in place of the `memcmp`, and
# `RX_RUN_WORDS 1`) and `(?<=foo)bar` +271 (three overlap compares: the
# prefilter's `bar` and the VM's `foo` and `bar` runs, `RX_RUN_WORDS 3`, and
# `RX_VM_PROGRAM_BYTES` 1700 -> 1812). VERIFIED BY DIFFING `abc` and
# `(?<=foo)bar` against the lane's C0 compiler (byte-identical to main) at
# `-o -`: the abi digits, the helper, the compares and the stamps, nothing
# else.
#
# RE-RECORDED 2026-10-03 at [OPT-LITSCAN] S4 C3 (abi 58 -> 59, lane
# c3build): ONE row moves, `(?i)HeLLo` +1115, and eleven do not (the abi
# digit is the same length). `(?i)HeLLo` is a census class-A1 mover: its
# caseless letters are a masked necessary run `48454c4c4f@3/dfdfdfdfdf` where
# abi 58 had none, so it gains a run pre-check. VERIFIED BY DIFFING it
# against lane/r1land's compiler at `-o -`: the abi digits, `RX_REQ_RUN` and
# `RX_REQ_WHY` ("none" -> "emitted"), the `rx_w4` helper, the `rx_reqrun`
# pair-arm block (two memchr streams for L/l, the masked `words` compare),
# its call at the search entry, and `RX_RUN_WORDS` 0 -> 1, nothing else.
#
# RE-RECORDED 2026-10-05 at [K82] (B), THE HANDOFF (abi 60 -> 61, lane
# k82hbuild): all twelve `EMITTED_BYTES` rows move. Ten by exactly +30, the
# unconditional `#define RX_REQ_HANDOFF "none"` line (Frank's Q3 ruling: the
# stamp is on every artifact, "none" where the handoff does not apply), and
# the two the design's §2.3a predicted as program movers by more: `\bword\b`
# +90 and `(?i)HeLLo` +80 — the stamp reads "0" (27 bytes), the gate keeps
# its candidate (`size_t handoff_position = rx_reqrun(...);` plus its own
# `>= subject_length` test in place of the one-line discard), and the
# forward scan's position (and, for the seeded `\bword\b`, its seed) reads
# `handoff_position`. VERIFIED BY DIFFING both against the abi-60 compiler at
# `-o -`: the abi digits, the stamp, the gate, the start site, nothing else.
#
# RE-RECORDED 2026-10-05 at [START-SET] stage 2, THE VM HAT (abi 61 -> 62,
# lane ssbuild2): all twelve `EMITTED_BYTES` rows move. Ten by exactly +32,
# the unconditional `#define RX_VM_START_SCAN "none"` line (D148 Q-R6: the
# stamp is on every artifact, "none" where the hat does not apply), and the
# two VM-hat movers, `(\w+)\s+\1` and `(a(?1)?b)`, by +1,843: the stamp reads
# "first-class" (+7), the 256-entry `rx_start_set` table, and the entry and
# retry seeks. VERIFIED BY DIFFING `(\w+)\s+\1` against the abi-61 compiler at
# the same `-o` basename: the abi digits, the stamp, the table, the two seeks,
# nothing else.
#
# RE-RECORDED 2026-10-06 at [MEMFN] R4a′ ON THE MERGED TREE (lane memfnbump;
# lane/memfn-r4a2 after its merge of main 57db5152, i.e. ON TOP OF stage 2's
# `RX_VM_START_SCAN` line above; the abi digit follows at the same width):
# all twelve `EMITTED_BYTES` rows move, each by the kit's two every-artifact
# lines after `RX_RUN_WORDS`: `#define RX_MEMFN_FORMS "none"` (+30) and
# `#define RX_MEMFN_LIBC "<v>"`, +29 at "none" (`^foo$`,
# `cat|dog|cow|calf|camel`, `(\w+)\s+\1`: +59), +31 at "memchr" (eight
# rows: +61) and +38 at "memchr,memcmp" (`\bword\b`: +68). MEASURED from
# this tree's build (this check's own sample loop), never added by hand;
# VERIFIED BY the R4a′ mover census (tests/memfn/stamp_mover_census.py
# --ref 57db5152): every corpus artifact differs from main by exactly those
# two lines (memfnbump_report.md §2).
#
# RE-RECORDED 2026-10-07 at [ART-POSS-ARMS] (abi 65 -> 66, lane possbuild;
# re-pinned by lane posstri): six rows move. Four by exactly +29, the
# VM-only `#define RX_VM_POSS_ARMS 0x0u` stamp line (`a(b|c)+d`,
# `(a)(b)(c)`, `(?<=foo)bar`, `(a(?1)?b)`; the abi digit is the same width and
# the DFA rows carry no VM stamp block, so they do not move). The fifth,
# `(\w+)\s+\1`, is the one MOVER: arm B (`--harness=no-poss-bref-first`) folds the
# referenced group's first set into the `\1` read, so `\w+` (followed by `\s+`,
# a disjoint class) possessifies, the frames shed one resume and one trail
# slot, the program turns FRAMELESS and takes the `inline` entry shape:
# `RX_VM_STRATS` 0x3u -> 0x1u, `RX_VM_FRAMELESS` 0 -> 1, EMITTED_BYTES -446
# (29085 -> 28640 at `-o -`, 28639 here), stamp `RX_VM_POSS_ARMS 0x4u`.
# VERIFIED BY DIFFING all five against a scratch build of main 8cada7b9 at
# `-o -`: the abi digits and the stamp are the whole delta on four of them;
# on `(\w+)\s+\1` the delta is the frame counts, the entry shape, the
# possessive span loop and the dropped resume dispatcher, nothing else. The
# answers are not moved: `run_possdiff.sh` on that pattern alone (it is in
# arms_core.txt, `# features: all`) reads 1 agreed / 0 diverged over 311
# pattern-subject-startpos cells with a possessified quantifier.
# RE-RECORDED 2026-10-08 at [MEMFN] R4h's layout normalization (abi 66 -> 67,
# lane advnorm; the digit is one width): four EMITTED_BYTES rows move, and
# only by the five in-loop ADVANCE sites' new text (parenthesized more/member,
# a braced multi-line body, a ULL cap): `a(b|c)+d` +22, `[a-z]+@[a-z]+` +116,
# `(?i)HeLLo` +68, `(\w+)\s+\1` +44. Verified against a ref build of main
# 77b6b37e with only the abi constant bumped (emit_sweep --ref): the delta is
# those loops and RX_VM_PROGRAM_BYTES where the VM span scan sits, nothing else.
# RE-RECORDED 2026-10-09 at [MEMFN] R4e'.0b, THE ROUTING (abi 69 -> 70, lane
# r4e0b; the digit is one width): five EMITTED_BYTES rows move, each by its
# offset-skip/pre-check functions' routing alone (the loop under
# `<fn>__body`, `<fn>` one call to it): `abc`, `(a)(b)(c)` and `(?<=foo)bar`
# +141 (one `rx_ofsskip`), `(?i)HeLLo` +139 (one `rx_reqrun`), `\bword\b`
# +280 (one of each). VERIFIED BY the routing census
# (docs/design/memfn/probes/r4e0b/routing_census.py --ref 131c173a): every
# FUNC-bearing artifact un-routes to the parent byte for byte.
# RE-RECORDED 2026-10-09 at [MEMFN] RQ-3 (lane rq3, landed on R4e'.0b by lane
# rq3land, abi 70 -> 71): all twelve `EMITTED_BYTES` rows +52, one number:
# the unconditional `#define RX_SIMD_GUARDED_BYTES 0x0000000000000000ULL` line
# (fixed width, so K-, engine- and value-invariant). VERIFIED BY DIFFING
# `abc`, `\bword\b`, `(?i)HeLLo` and `(a(?1)?b)` against main 82ff9432's
# compiler at the same `-o` basename: the abi digits and that one line,
# nothing else.
# RE-RECORDED 2026-10-10 at [OPT-REVEND] L2 (lane revbuild, abi 72 -> 73):
# all twelve `EMITTED_BYTES` rows +94, one number: the ABI block's ESSENTIAL
# `rx_info.search_form` comment names the `"attempt-start"` value (L2.1's
# RECOVER absence). `^foo$` moves +96: its `DFA_START` and `.search_form`
# read `"attempt-start"` (13 bytes) where they read `"reverse-pass"` (12).
# VERIFIED BY DIFFING `a` against main a15fb77b's compiler at the same `-o`:
# the abi digits and that comment, nothing else.
# RE-RECORDED 2026-10-10 at [START-LANDING] SL2 (lane slbuild, abi 73 -> 74):
# every row +137, one number: the ABI block's ESSENTIAL `search_form` comment
# names `"end-minus-width"` and `"landing"`. Six rows also lose their reverse
# machine (`a`, `abc`, `(a)(b)(c)`, `\bword\b`, `(?i)HeLLo`, `(?<=foo)bar`:
# every match has one byte width, so RECOVER is `end-minus-width`): net
# -2,546 to -5,160 with the comment. VERIFIED BY DIFFING `a(b|c)+d` against the SL1 compiler (83b4c232,
# 0 emitted movers against main 06d19c67) at the same `-o`: the abi digits
# and that comment, nothing else.
# RE-RECORDED 2026-10-11 at [REQ-HANDOFF-L1] (lane rlhbuild, abi 74 -> 75):
# the abi digits keep their width, so only `(?i)HeLLo` moves, and it is a
# ruling: its caseless run's handoff (K = 0) is RE-ENTERED by the forward
# scan (`RX_DFA_PREFILTER "handoff"`, NEXT's row above the start-byte rows,
# admitted against `byte-class`), which drops the `can_begin_match` table:
# 26,586 -> 25,324.
#
# RE-RECORDED 2026-10-11 at [LOSS-REVIEW] candidate 1 (lane seambuild, abi
# 75 -> 76): the two rows whose artifacts carry an encoding-seam entry move,
# and both are the ruling. `(\w+)\s+\1` 28,966 -> 28,897 (-69): the exported
# `rx_span_match` declaration (2 lines) and its epilogue definition go, the
# definition reappears `static inline` ahead of the VM body with its
# parameters re-wrapped. `(?<=foo)bar` 30,325 -> 30,296 (-29): the same for
# `rx_back_step`, with `rx_BACK_STEP_NONE` moving from the declarations to
# just above the definition. Diffed at the same `-o` against a build of main;
# nothing else in either artifact moves but the same-width abi digits.
#
# RE-RECORDED 2026-10-12 at [COMPOUND] B4 (lane cpb4, abi 76 -> 77): all twelve
# EMITTED_BYTES rows +27, exactly the one new line every artifact carries,
# `#define RX_COMPOUND "none"` (26 bytes and its newline); no sample pattern is
# a compound, and nothing else moved (the diff read row by row).
#
# RE-RECORDED 2026-10-21 at [MEASURE-SET] M0 (lane m0build, abi 81 -> 82): all
# twelve EMITTED_BYTES rows +193, exactly the scaffolding every artifact gains:
# `#define RX_MEASURES ""`, `.measures = "",` and the `measures` member with its
# two-line comment in the shared ABI block (diffed at the same `-o` against a
# build of the branch point; nothing else moves but the same-width abi digits).
#
# RE-RECORDED 2026-10-21 at [FINDALL-NEXT] I1 (lane i1build, abi 82 -> 83):
# every EMITTED_BYTES row moves by the iterator's scaffold, nothing else (the
# other stamps read identically): +6,429 on a DFA artifact with no empty
# report, +6,417 on `^foo$` (its attempt-route `__find` is `noinline`, 12
# bytes shorter than `always_inline`), +7,137
# on a VM artifact (its `__step_own` binding and the buffers branch), +7,549
# on `(a(?1)?b)` (its tiered `__step_deep`). The text is rx_iter and its
# setters in the shared block, rx_nextfn, rx_info.next, the ITER_RETRY stamp,
# <prefix>__find, the residual twins' forwarders and <prefix>_next. Measured
# against the I0 commit's compiler at the same `-o -`.
#
# RE-RECORDED 2026-10-21 at lane i1tri2 (I1's own abi 83 event, no bump): all
# twelve EMITTED_BYTES rows -145, exactly `<prefix>_iter_buffers`' two-line doc
# comment, which lane i1tri made NON-ESSENTIAL (D112 item 2) after the I1
# re-record above; nothing else moved.
#
# RE-RECORDED 2026-10-21 at [FINDALL-NEXT] I4 (lane i2build, abi 83 -> 84): all
# twelve EMITTED_BYTES rows +3,645, the same on DFA, VM and tiered artifacts:
# rx_nextnfn, the RX_FOREACH block (its comment, RX_FOREACH_PAIRS, rx_foreach,
# rx_foreach_begin, rx_foreach_pull, the macro) and the rx_info.next_n member in
# the shared block, `.next_n =` in rx_info, <prefix>__one with <prefix>_next
# and <prefix>_next_n over it, <prefix>_next_n's header declaration, and the
# STEP's past-the-end line; nothing else moved.
#
# RE-RECORDED 2026-10-22 at lane itertri (lane iteropt2's iterator text, no
# abi bump): the twelve EMITTED_BYTES rows +703 (DFA), +751 (a(b|c)+d and the
# VM artifacts) .. +826 (`(a(?1)?b)`); the other stamps read identically.
# Only the iterator entry moved (rx_iter_begin's initializer, rx__enter,
# rx__step, rx__one, rx__one_call, rx__one_local, rx_next, rx_next_n). Measured
# at the same `-o -` and diffed against the i2build compiler (bed4bef84).
# RE-RECORDED 2026-10-23 at lane nomacro (RX_FOREACH dropped, D175; abi stays
# 84): all twelve EMITTED_BYTES rows -2,686, the same on every artifact: the
# RX_FOREACH block (its comment, RX_FOREACH_PAIRS, rx_foreach, rx_foreach_begin,
# rx_foreach_pull, the macro) is gone from the shared block; nothing else moved.
# RE-RECORDED 2026-10-23 at lane iterfix2 (the r2 review's fixes; abi stays
# 84): the twelve EMITTED_BYTES rows -796 (DFA) .. -878 (VM), -799 on
# `(a(?1)?b)`; the other stamps read identically. The iterator's text only:
# no emitted comments, `__one_local` calls `_next`, `_next_n` its own entry;
# none of the twelve splits its search any more (byte artifacts, no prologue).
# Versus BASE 02f357b39 (before the iterator): +7,150 (DFA) .. +8,389.
# RE-RECORDED 2026-10-23 at D172 S3 (lane s3fix600, job 600, abi 83 -> 84,
# same-width digits): the four sample patterns that are fixed-width windows
# (`a`, `abc`, `\bword\b`, `(?i)HeLLo`) are `cover` artifacts by default, and
# both of their moved readings are that ruling: RX_DFA_PREFILTER reads "none"
# (no scan, so no candidate-start filter; was memchr / run-pinned /
# offset-set-bounded / handoff) and EMITTED_BYTES falls by the forward and
# reverse machines the cover artifact does not carry (21,348 -> 18,944;
# 22,179 -> 19,267; 25,144 -> 20,690; 25,544 -> 21,700). RX_DFA_TABLE stays
# "premultiplied": it names the anchored `_match` machine those artifacts
# still carry. The other eight rows did not move.
# RE-RECORDED 2026-10-24 (lane s3 trailing checks, job 606's red; abi 84
# PROVISIONAL, no digit moves): `(?i)HeLLo` 21,700 -> 22,441 (+741), the S3
# window text alone. The S3 commit was rebuilt with the code reviews' C1/r2
# fixes folded in (G2's caseless two-byte stream, R2-6's one two-stream
# renderer), so its cover window find for the caseless run is no longer the
# in-place class-scan loop over `L`/`l` but a call to an `rx_mf1_ofsskip`
# helper (`__body`: the two `memchr` streams for 76/108, the nearer hit, the
# `-= 3` back-off, the same two masked `rx_w4` compares), and RX_MEMFN_LIBC
# reads "memchr" (was "none"). VERIFIED BY DIFFING against the superseded S3
# commit d3886a656 at `-o -`: those 30 added helper lines, the one
# scan_position line and that stamp, nothing else (s3_report.md Part 9). The
# other eleven rows did not move.
# RE-RECORDED 2026-10-24 at lane s3pair's merge of main 0d3765c87 (S3 over
# the iterators, abi 84 -> 85, same-width digits): the same four `cover` rows,
# RX_DFA_PREFILTER "none" as above, and each EMITTED_BYTES falls from main's
# value by EXACTLY its pre-merge S3 delta (28,498 -> 26,094, -2,404;
# 29,329 -> 26,417, -2,912; 32,294 -> 27,840, -4,454; 32,694 -> 29,591,
# -3,103): the iterator's scaffold and S3's cover text add independently.
# The other eight rows read main's values unchanged.
# RE-RECORDED 2026-10-24, lane s3fix (the S3 final review's EMIT-1, inside abi
# 85), ONE ROW: `(?i)HeLLo` 29,591 -> 29,960 (+369), its B-fn helper's
# two-stream body now searching each stream in bounded look-aheads (kit.h
# ofs_pair); the other eleven rows unchanged. A ruled move, not a regression.
# RE-RECORDED 2026-10-26 at [INLINE-C] stage 0 (lane ic0fix, abi 87 -> 88):
# all twelve EMITTED_BYTES rows +2, the same on every artifact: the shared
# block's one comment line "traps on" -> "propagates" (+2 bytes); the abi digits
# keep their width; the other stamps read identically. The first run of the
# stage-0 validation (job 530-ic0-test) was RED here only.
# RE-RECORDED 2026-10-29 at lane s3m's merge of main b05ccfc0b (D172 S3 over
# main at abi 91, renumbered 91 -> 92, same-width digits): the same four
# `cover` rows, RX_DFA_PREFILTER "none" as above, and each EMITTED_BYTES falls
# from main's value by EXACTLY its pre-merge S3 delta (28,500 -> 26,096,
# -2,404; 29,331 -> 26,419, -2,912; 32,296 -> 27,842, -4,454; 32,696 -> 29,962,
# -2,734): main's +2 comment bytes and S3's cover text add independently. The
# other eight rows read main's values unchanged.
# RE-RECORDED 2026-10-29 at [K134] (lane trailgc3, abi 93): ONE row moved, `(a(?1)?b)`
# 41,450 -> 43,357 (+1,907): the only sample artifact whose VM program carries a trail
# checkpoint, so it gains the `RX_TRAIL_CHECK` macro, its call sites and the
# compaction routine (the other eleven rows read identically). Diff read, not bumped.
# RE-RECORDED 2026-10-30 at [LANDWALK] stage 1 (lane p1tri over lane p1build, abi 95
# provisional): ONE row moved, `[a-z]+@[a-z]+` 35,231 -> 43,368 (+8,137): the sample's
# only pattern the `landmark-walk` LOCATE row takes (landmark `@`), so it gains the
# landmark machine, the inline verify's tables and the walk loop; under
# `-fno-landmark-walk` it reads 35,231 again (measured), and its stamps here read
# identically (RX_DFA_PREFILTER is the relocate's). The other eleven rows unchanged.
# RE-RECORDED 2026-11-09 at the joint U2+U3 landing (lane u3mt, abi 97 -> 98): every
# EMITTED_BYTES row (all 12) moved by exactly +34 and no other stamp moved. The 34
# bytes are the one new artifact line `#define RX_TARGETS "none:generic"` (7+1+10+1+14
# +newline), verified by diffing an abi 97 build (550e23364) against this tree's
# output on `a` and `a(b|c)+d`: that line, the abi number (same width) and the
# header name are the whole diff.
# RE-RECORDED 2026-11-11 at lane pffix (abi 99 -> 100, re-pinned by lane pffix2): every
# EMITTED_BYTES row (all 12) moved by exactly +5 and no other stamp moved. The 5 bytes are the
# abi number gaining a digit at its five places in a `--features all` artifact (the header
# comment, the two guard lines, `#define PCREC_RX_ABI_H`, and `.abi =`; counted by grep of
# the artifact for 100). None of the twelve sample patterns is
# an accept-free machine, so the empty-engine change reaches none of them. Diff read, not bumped.
# RE-RECORDED 2026-11-12 at lane k382m ([MEMFN] R-38 K38-2, abi 100 -> 101 over main e889ba64c): ONE
# row moved, `^foo$` EMITTED_BYTES 26497 -> 26495, and no stamp. The 2 bytes are RX_REQ_RUN's `@0`
# ("666f6f@0" -> "666f6f"): the run is uncut and no search reads a run position (match_api.md §6.3.7¶7's
# @ table, row 3); the abi number keeps its width. Read by diffing BASE e889ba64c's artifact. Diff read, not bumped.
# RE-RECORDED 2026-11-12 at lane minw ([FIND-MINW], abi 100 -> 103): SIX EMITTED_BYTES rows
# moved, no stamp moved. The five VM rows of width >= 2 (`a(b|c)+d`, `(a)(b)(c)`, `(\w+)\s+\1`,
# `(?<=foo)bar`, `(a(?1)?b)`) +106 each: the minimum-width entry check and the attempt loop's
# `attempt_max` line; `cat|dog|cow|calf|camel` (DFA, width 3) +120: the entry check and the skip
# landing's check. The other six have width < 2 or a route the stop does not reach. Diff read,
# not bumped.
# RE-RECORDED 2026-11-13 at the [RUN-POS-SET] S2 joint landing (s2tri h3, abi 105 -> 106,
# PCREC_MAX_REQ_RUN_POS_SET 2 -> 128): ONE row moved, `cat|dog|cow|calf|camel` EMITTED_BYTES
# 36161 -> 36187 (+26), no stamp. The alternation's union is now a run (tuning.md §2.28¶4):
# RX_REQ_RUN "none" -> "[6364][616f][676c6d7477]" (+20) and RX_REQ_WHY "none" -> "untestable"
# (+6); the abi number keeps its width. Read by diffing the artifact built from 27bf6f146^
# (the tree before the flip). Diff read, not bumped.
# span_arms L3 (lanes l3tri..l3r66, abi 109 -> 110): NO row moves against the abi 109 base. The
# l3tri re-record (`(?<=foo)bar` 38505 -> 39608, its run inside the lookbehind) was undone by
# review r65 A's pick rule (35d352129): the default route keeps BASE's `626172@0`, so the manifest
# is back at 38505; the K -3 figures hold only under `--engine=vm`, which this census does not run
# (review r66 TRADE-1, restated by lane l3r66).
# RE-RECORDED 2026-12-10, lane u3bctri (U3 3d-C, abi 114 -> 115): all twelve EMITTED_BYTES rows,
# +869..+872 (the private body's name and the public forwarders); no other stamp moved.
# RE-RECORDED 2026-12-14, lane u3red (the lookaround checker-product default flip, U3 step 4): ONE
# pattern's rows moved, `(?<=foo)bar`: RX_ENGINE "vm" -> "dfa" (the DFA hosts the lookbehind by
# default), RX_DFA_TABLE "premultiplied" -> "mixed", RX_DFA_PREFILTER "run-pinned" -> "handoff",
# the four VM-only stamps (RUNGS, STRATS, ALT_ISLANDS, FRAMELESS) gone with the VM route, and
# EMITTED_BYTES 39374 -> 34269. Under `-fno-long-lookaround-dfa` the old row is restored
# (RX_ENGINE "vm"). The other eleven rows are unmoved. Diff read, not bumped.
# RE-RECORDED 2026-12-20, lane unit4fix ([FLIP-LOSSES] unit 4, abi 116 -> 117): ONE row,
# `(?<=foo)bar` EMITTED_BYTES 34269 -> 34368: +99 bytes, exactly the pre-check's stated context
# check (kit PC1); under `--memfn=no-pres-ctx` the artifact is 99 bytes shorter, as before. The
# other rows are unmoved (unit 4's make test went red here). Diff read, not bumped.
# RE-RECORDED 2026-12-23, lane stampabi (K36/K209/K233, abi 117 -> 118): all twelve EMITTED_BYTES
# rows, -10 (rx_info's comment on subject_ceiling, "unset/not applicable" -> "no ceiling"), and
# -14 on `(a(?1)?b)`, whose region-exit test also moved out one indent level. Diff read, not bumped.
# RE-RECORDED 2026-12-26, K262 (lane k262late): three EMITTED_BYTES rows, the
# sample's VM artifacts that ask at a give-up whether the text lacks a needed
# byte (+217, +590, +360); main's binary still gives the other nine and the old
# three to the byte.
# RE-RECORDED 2026-12-26, [ENG-TDFA] U4d-iii (abi 120 -> 121): four
# EMITTED_BYTES rows, the sample's VM artifacts, each +26: the new stamp line
# `#define RX_VM_SEARCH "vm"`.
# RE-RECORDED 2026-12-27, lane caprepb: 10 EMITTED_BYTES rows, +60 to +264, the span store (a match's end
# stored as unsigned, and read so by the find-all step); no other stamp moved.
# RE-RECORDED 2026-12-29, [ENG-TDFA] U4d-iv (lane capu4d4): `a(b|c)+d` EMITTED_BYTES 41994 -> 47898; `(a)(b)(c)` RX_DFA_TABLE "premultiplied" -> "none"; `(a)(b)(c)` RX_DFA_PREFILTER "run-pinned" -> "none"; `(a)(b)(c)` EMITTED_BYTES 39348 -> 35143:
# the sample's 2 pattern(s) whose search the DFA now finishes; `-fno-vm-free-search` gives the old bytes. Diff read, not bumped.
# ADDED 2026-12-30, lane capu4d5 (r423 F10): `((a)|b)b`, a hybrid whose search the VM finishes; U4d-iv had left the sample none.
# K290 re-record (2027-01-01, one row): `^foo$` 27501 -> 27549, +48, the range test the attempt body gained at its front
# (`    if (search_from > subject_length) return 0;` and its newline). Nothing else moved.
# RE-RECORDED 2027-01-01, one writer unit C (lane walkermerge, abi 125; one row): `^foo$` 27549 -> 24934, -2615: the one
# search of the sample that tries one start at a time is written as plain code (no tables of label addresses, no accept
# tables). K290's range test (+48) is still in it. Nothing else moved.
MANIFEST="$ROOT_DIR/tests/codegen/manifests/m5_stage1_stamps.tsv"
if [ -d "$(dirname "$MANIFEST")" ]; then
    if [ -f "$MANIFEST" ]; then
        if diff -q "$MANIFEST" "$CENSUS" >/dev/null 2>&1; then
            ok "[3] the recorded manifest ($MANIFEST) matches this run exactly"
        else
            bad "[3] the recorded manifest has drifted from this run. Under r49 that is a DIFF TO REVIEW, not a number to bump: read it, decide whether each moved stamp is a ruling or a regression, and re-record deliberately."
            # THE WINDOW MUST HOLD THE WHOLE MANIFEST, NOT A PREFIX OF IT
            # (lane evtriage3, 2026-09-19). At `head -20` this message showed
            # 5 of the 12 EMITTED_BYTES rows the [EMIT-VERB] rider moved, and
            # both readers of the battery log counted the drift from the
            # message and got 5 -- a check that says "this is a DIFF TO
            # REVIEW" has to print the diff it wants reviewed. The manifest is
            # ~80 rows, so a whole-manifest rewrite is ~160 diff lines.
            diff "$MANIFEST" "$CENSUS" | head -200 >&2
        fi
    else
        cp "$CENSUS" "$MANIFEST"
        ok "[3] manifest recorded for the first time at $MANIFEST — stage 2 diffs its two-encoding census against this"
    fi
else
    bad "[3] tests/codegen/manifests/ does not exist; the manifest has nowhere to live"
fi

# ===========================================================================
# CHECK 4 — THE INTERVAL ALGEBRA, AGAINST AN ORACLE THAT SHARES NOTHING WITH IT
# ===========================================================================
#
# Checks 1-3 and the identity gate are all statements about a POPULATION: the
# payload exists, the accessors are the only readers, and the corpus's
# artifacts did not move. None of them exercises `src/core/cpset.c`'s SET
# ALGEBRA outside the narrow slice the corpus happens to reach —
# `pcrec_cpset_complement` is only ever called at `max_cp == 0xFF`,
# `pcrec_cpset_remove` has one caller, and no corpus pattern builds a list long
# enough to reach the absorb-many path in `add`.
#
# Stage 2's 0x10FFFF universe and stage 3's ~770-interval property classes
# will. `cpset_model_check.c` carries the full argument; what runs here is the
# check itself, so the algebra is defended by `make test` from the wave that
# introduced it rather than from the wave that first breaks it.
echo
echo "== CHECK 4: the interval algebra, model-checked against a bitset oracle =="
# [REVW.U L5-R0.1] built through unit_build (tests/lib/unit_cc.sh), the ONE
# way an internal-property check is compiled: threads $SANFLAGS (this file's
# build site named no $SANFLAGS at all before this — the tree's best unit
# check had never been built under a sanitizer) and links $LIBPCREC.
if ! unit_build "$WORKDIR/cpsetmodel" "$SCRIPT_DIR/cpset_model_check.c" \
        2>"$WORKDIR/cpsetmodel.log"; then
    bad "[4] cpset_model_check.c does not build:"
    head -10 "$WORKDIR/cpsetmodel.log" >&2
elif ! MODEL_OUT="$("$WORKDIR/cpsetmodel" 2>&1)"; then
    bad "[4] the interval algebra DISAGREES with the bitset oracle:"
    printf '%s\n' "$MODEL_OUT" | head -10 >&2
else
    ok "[4] $(printf '%s' "$MODEL_OUT" | head -1)"
fi

echo
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
