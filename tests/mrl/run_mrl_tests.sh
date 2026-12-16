#!/usr/bin/env bash
# tests/mrl/run_mrl_tests.sh — [M4.6d] MINIMUM-REMAINING-LENGTH pruning's
# STRUCTURAL checks and ACCEPTANCE CELLS: the things the .rxt corpus and the
# differential structurally cannot see.
#
# The three checks in this directory see three different things and none
# replaces another:
#
#   *.rxt                 what each pattern MATCHES, oracle-verified against
#                         python `re`. Ordinary implementation tests; the D27
#                         corpus of record for K23 is elsewhere
#                         (../base/d27_k23_ambiguous_decomposition.rxt) and
#                         this directory deliberately does not duplicate it.
#                         See CLAUDE.md.
#   run_mrldiff.sh        that the pruned build and the `--harness=no-length-prune`
#                         (ground-truth) build AGREE on span, every capture
#                         slot and the failure surface, on BOTH ceilings.
#   this file             that the bound is EMITTED where the stamp says and
#                         NOWHERE when denied; that the ceiling FORM is
#                         disclosed (D51 ruling 2 (c)); that the retry
#                         RECOMPUTE exists (ruling 2 (b)); that the
#                         no-prefilter entries default to the subject end
#                         (ruling 2 (a)); and that K23 actually COLLAPSED,
#                         which is the whole point and which no differential
#                         can assert because both its arms answer.
#
# THE ACCEPTANCE CELLS ARE CHECKS HERE RATHER THAN NUMBERS IN A NOTE, which is
# R24 M-F4's rule: a number that cannot be re-run is not a measurement.
#
# Usage: bash tests/mrl/run_mrl_tests.sh
# Env: PCREC (default <root>/build/pcrec), KEEP=1

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C          # R24 M-F1

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"   # [MACPORT] resolves a real GNU gcc when bare gcc is Apple clang
. "$ROOT_DIR/tests/lib/unit_cc.sh"      # [REVW.U L5-R0] unit_build (cwmax_check.c)
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"

. "$ROOT_DIR/tests/lib/gen_timeout.sh"
# [DD-8] `--emit-ir` is a docs/spec/table_contract.md producer; this
# file reads it by SECTION and COLUMN name through the contract's one
# implementation rather than by a remembered line shape.
. "$ROOT_DIR/tests/lib/table.sh"
export WATCHDOG_SECTION="mrl"

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/mrl.XXXXXX")"
cleanup() { [ -n "${KEEP:-}" ] || rm -rf "$WORKDIR"; }
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

gen() {   # gen <out> <pattern> [args...]   -- the DEFAULT routing (ships)
    local out="$1" pat="$2"; shift 2
    pcrec_run "$PCREC" -p rx "$@" -o "$WORKDIR/$out.c" --pattern "$pat" \
        >/dev/null 2>"$WORKDIR/$out.err"
}
gen_vm() {   # gen_vm <out> <pattern> [args...]  -- --engine=vm (no prefilter)
    local out="$1" pat="$2"; shift 2
    pcrec_run "$PCREC" -p rx --engine=vm "$@" -o "$WORKDIR/$out.c" --pattern "$pat" \
        >/dev/null 2>"$WORKDIR/$out.err"
}

# The artifact's own PRUNE stamp, as a yes/no on the CLAMPED bit. Read from
# the ARTIFACT, never from the flags it was built with — D47.3's do-or-die.
# [ABI-NS] (D60): PCREC_VM_PRUNE_CLAMPED is universal/unprefixed now, emitted
# in the shared PCREC_RX_ABI_H block; RX_VM_PRUNES (the OR'd mask) stays
# per-prefix. Every caller here compiles with `-o <name>.c` (SPLIT output),
# so the shared block lands in the paired `.h`, not the `.c` — reading only
# <file> silently found nothing and made every artifact read as "no clamp"
# (found live, 2026-08-18, same defect as the possessify/rungselect/counterk
# suites').
has_clamp() {   # has_clamp <file.c>
    local m b hdr
    hdr="${1%.c}.h"
    # RX_VM_PRUNES (per-artifact mask) legitimately absent on a DFA
    # artifact -- that IS "no clamp", not an extraction failure.
    m="$(sed -n 's/^#define RX_VM_PRUNES 0x\([0-9a-f]*\)u$/\1/p' "$1")"
    [ -n "$m" ] || return 1
    # PCREC_VM_PRUNE_CLAMPED is [ABI-NS]/D60 universal: emitted
    # UNCONDITIONALLY, so an empty read means the extraction is broken,
    # never a legitimate "no". HARD-FAIL rather than silently
    # arithmetic-ing `0x$m & 0x` to 0 (found live, 2026-08-18, the
    # possessify suite's identical defect).
    b="$(sed -n 's/^#define PCREC_VM_PRUNE_CLAMPED  *0x\([0-9a-f]*\)u$/\1/p' "$hdr")"
    if [ -z "$b" ]; then
        echo "has_clamp: PCREC_VM_PRUNE_CLAMPED not found in $hdr" >&2
        exit 1
    fi
    [ $(( 0x$m & 0x$b )) -ne 0 ]
}
ceiling_of() {  # ceiling_of <file>
    sed -n 's/^#define RX_VM_PRUNE_CEILING "\(.*\)"$/\1/p' "$1"
}
bounds_in() {   # bounds_in <file> -- how many MRL bound sites the artifact has
    grep -c 'RX_PRUNE_TOO_SHORT(' "$1" 2>/dev/null || true
}

# Build a runnable matcher from an artifact already in $WORKDIR/<name>.c and
# run it on one subject. Prints the driver's line; returns the driver's code.
DRV="$WORKDIR/drv.c"
cat > "$DRV" <<'DRV_EOF'
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "gen.h"
int main(int argc, char **argv)
{
    /* argv[1]: a byte, argv[2]: how many of it, argv[3]: an optional suffix */
    size_t n = (size_t)atol(argv[2]);
    size_t sl = argc > 3 ? strlen(argv[3]) : 0;
    unsigned char *s = malloc(n + sl + 1);
    ptrdiff_t caps[RX_NCAPS][2];
    int r, k;
    memset(s, argv[1][0], n);
    if (sl) memcpy(s + n, argv[3], sl);
    r = rx_search(s, n + sl, 0, caps);
    if (r != 1) { printf("r=%d\n", r); free(s); return r == 0 ? 1 : 3; }
    for (k = 0; k < RX_NCAPS; k++)
        printf("%s%td,%td", k ? " " : "", caps[k][0], caps[k][1]);
    printf("\n");
    free(s);
    return 0;
}
DRV_EOF

build_run() {   # build_run <name> <byte> <count> [suffix]
    local name="$1"; shift
    local d="$WORKDIR/$name.d"
    mkdir -p "$d"
    cp "$WORKDIR/$name.c" "$d/gen.c"
    [ -f "$WORKDIR/$name.h" ] && cp "$WORKDIR/$name.h" "$d/gen.h"
    # -i.bak (attached suffix) rather than bare -i: BSD sed reads a bare
    # `-i EXPR FILE` as extension=EXPR script=FILE, so on this Mac the include
    # was never rewritten and every cell in this file read "cc-fail" — found
    # at [M5.0] stage 2, pre-existing since the Mac move.
    sed -i.bak "s/#include \"$name\.h\"/#include \"gen.h\"/" "$d/gen.c" && rm -f "$d/gen.c.bak"
    # shellcheck disable=SC2086
    gen_cc "mrl $name" "$CC" ${GENCFLAGS:-} -O1 -w -I "$d" \
           -o "$d/t" "$DRV" "$d/gen.c" >/dev/null 2>&1 || { echo "cc-fail"; return 9; }
    gen_run "mrl $name" "$d/t" "$@"
}

echo "== [M4.6d] MRL pruning: structural checks and acceptance cells =="

# ---------------------------------------------------------------------------
# 1. K23 ITSELF — the acceptance cell the whole lane exists for.
#
# The step budget is pinned TINY so the check measures the COLLAPSE and not
# the default: the exemplar must answer inside a handful of backtrack
# resumptions, and the denied build must not answer at all at that budget.
# Asserting only the first half would pass on a box fast enough to grind
# through 10^7 steps, which is not the claim.
# ---------------------------------------------------------------------------
K23='(a{10,20}){10,50}'
if gen k23on "$K23" --step-budget=8 && gen k23off "$K23" --step-budget=8 --harness=no-length-prune; then
    a="$(build_run k23on a 100)"
    b="$(build_run k23off a 100)"
    if [ "$a" = "0,100 90,100" ]; then
        ok "K23: '(a{10,20}){10,50}' on 100 'a's answers (0,100)/(90,100) within EIGHT steps"
    else
        bad "K23: the exemplar gave '$a' at a step budget of 8; expected '0,100 90,100'"
    fi
    if [ "$b" != "$a" ]; then
        ok "K23 control: the --harness=no-length-prune build does NOT answer at that budget ('$b') -- the collapse is the pruning, not the box"
    else
        bad "K23 control: the denied build also answered at a budget of 8 ('$b'); this check is measuring nothing"
    fi
else
    bad "K23: the exemplar did not compile both ways"
fi

# ---------------------------------------------------------------------------
# 1b. THE COUNTER RUNG'S RUNTIME BOUND — the second acceptance cell, and the
#     one guarding the mechanism this lane got wrong first.
#
# On the counter rung ONE emitted body copy serves every trip, so the
# compile-time view of "mandatory iterations still owed" tops out at
# `K + residue`: 9 on the shape below, where the truth is 65. With only the
# compile-time bound, K23 survives here — the exemplar in cell 1 above takes a
# different path and answers either way, so cell 1 cannot see this.
#
# The REGION's own oracle-verified expectations are NOT here and are not this
# lane's to write: they are the D27 corpus of record (authored blinded),
# tests/base/d27_k23_ambiguous_decomposition.rxt, authored in a separate cell.
# This cell asserts only the MECHANISM — that the bound collapses the search —
# which is an implementation fact and therefore exactly what an implementation
# lane may assert. The two are complementary and neither substitutes: a corpus
# says what the pattern matches, this says how few steps it took to say so.
# ---------------------------------------------------------------------------
CTR='(a{1,3}){65}'
if gen ctron "$CTR" --step-budget=8 && gen ctroff "$CTR" --step-budget=8 --harness=no-length-prune; then
    a="$(build_run ctron a 65)"
    b="$(build_run ctroff a 65)"
    if [ "$a" = "0,65 64,65" ]; then
        ok "counter rung: '(a{1,3}){65}' on 65 'a's answers (0,65)/(64,65) within EIGHT steps -- the follow-min read from the trailed counter slot, not from the trip"
    else
        bad "counter rung: '(a{1,3}){65}' gave '$a' at a step budget of 8; expected '0,65 64,65'. If this reads RX_ERR_STEPS the runtime follow-min term (Vm.fdyn) is gone and the compile-time view (K + residue = 9 bytes of follow, against a real 65) is back"
    fi
    if [ "$b" != "$a" ]; then
        ok "counter rung control: the --harness=no-length-prune build does NOT answer at that budget ('$b')"
    else
        bad "counter rung control: the denied build also answered at a budget of 8 ('$b'); this check is measuring nothing"
    fi
    if [ "$(grep -c 'slot_values\[[0-9]*\])))' "$WORKDIR/ctron.c")" -gt 0 ]; then
        ok "counter rung: the emitted bound READS THE COUNTER (a runtime term), which is what the compile-time form could not express"
    else
        bad "counter rung: no counter-derived bound in the artifact -- the bound is compile-time only, which is the defect this cell exists for"
    fi
else
    bad "counter rung: '(a{1,3}){65}' did not compile both ways"
fi

# ---------------------------------------------------------------------------
# 2. THE LATTICE (R26 E1's regression guard). A stride-2 body at subject
#    lengths ON and OFF the lattice. The unrounded clamp answered `nomatch`
#    on 5 of 8 subjects here; the rounded one answers.
# ---------------------------------------------------------------------------
if gen lat '((?:ab){10,20}){10,50}' --step-budget=64; then
    got="$(build_run lat a 0 "$(printf 'ab%.0s' $(seq 1 100))")"
    if [ "$got" = "0,200 180,200" ]; then
        ok "lattice: a stride-2 body answers (0,200)/(180,200) -- the clamp lands ON an iteration boundary (R26 E1)"
    else
        bad "lattice: '((?:ab){10,20}){10,50}' on 200 bytes gave '$got', expected '0,200 180,200'"
    fi
    # THE GREP IS ON THE DIVISION, NOT ON THE STRIDE ARGUMENT, and the
    # difference is this project's own control-shares-its-source failure
    # family closing (panel F1).
    #
    # The first version of this row grepped `RX_PRUNE_CLAMP_SPAN(pos, <mr>, 2)` — the
    # stride ARGUMENT at a call site. That argument is present whether or not
    # the macro does anything with it, so the check passed on an artifact
    # whose rounding had been deleted: it asserted that the emitter knows the
    # stride, not that the cap is rounded by it. What makes the rounding real
    # is the integer DIVISION in the macro body, so that is what is asserted.
    #
    # The rounding is DELIBERATELY DEAD in the delivered form — the fold into
    # the loop bound is self-rounding, so R26 E1's off-lattice cursor is
    # inexpressible (see the emitter's own comment at the fold site, and
    # sabotage S60). It is kept as defence-in-depth for a future site that
    # consumes the cap by ASSIGNING it, and that is exactly why it needs a
    # check: dead code with no assertion behind it is deleted by the next
    # refactor that reads "dead" as "deletable".
    capdef="$(grep -A1 '^#define RX_PRUNE_CLAMP_SPAN' "$WORKDIR/lat.c" | tail -1)"
    case "$capdef" in
        *'/ (size_t)(w_)'*)
            ok "lattice: RX_PRUNE_CLAMP_SPAN's body carries the integer DIVISION by the stride -- the rounding is present, not merely the stride argument at the call site" ;;
        *)  bad "lattice: RX_PRUNE_CLAMP_SPAN's body is '$capdef' -- the division by the stride is gone, so the cap is no longer rounded onto the iteration lattice. It is deliberately dead TODAY (the folded loop bound is self-rounding) and it is kept as defence-in-depth for a future assigning site; removing it silently is what this check exists to stop" ;;
    esac
    if grep -q 'RX_PRUNE_CLAMP_SPAN(scan_position, [^,]*, 2)' "$WORKDIR/lat.c"; then
        ok "lattice: the cap is applied at a stride-2 site, so the division above is reached with a stride the identity does not cover"
    else
        bad "lattice: no stride-2 RX_PRUNE_CLAMP_SPAN call site in the artifact -- the division is only ever exercised at W=1, where it is the identity"
    fi
fi

# ---------------------------------------------------------------------------
# 2b. THE CLAMP'S UNDERFLOW GUARD, asserted STRUCTURALLY — and the reason it is
#     structural rather than behavioural is worth knowing before "improving" it.
#
# `<PREFIX>_MRL_CAP` subtracts: `ceil - minrest - pos`. What establishes that
# the subtraction does not wrap is `<PREFIX>_MRL_SHORT` in front of it (§4.1
# writes the pair as one form). Vacuous, `lim_` becomes an enormous size_t and
# the folded scan bound stops bounding the subject at all — MEASURED as an
# AddressSanitizer heap-buffer-overflow on `(a{2,4}){3,9}bcdefghij` under
# `--engine=vm` over an all-'a' subject.
#
# THAT IS UNDEFINED BEHAVIOUR, NOT A WRONG ANSWER, which is exactly why a
# subject sweep cannot be trusted to catch it: sabotage S60 removed this guard
# and the 202,458-cell differential and every other cell in this file stayed
# GREEN, because reading a few bytes past a malloc'd block usually returns
# something that fails the byte test anyway. The signal only exists on the
# sanitizer axis, and the mech matrix has no sanitizer arm. So the property is
# asserted on the emitted TEXT, where it is deterministic:
#   - the guard macro must carry BOTH of its clauses (not be vacuous), and
#   - no artifact may contain more CAP sites than guard sites.
# ---------------------------------------------------------------------------
if gen guard '(a{2,4}){3,9}bcdefghij'; then
    gm="$(grep -A1 '^#define RX_PRUNE_TOO_SHORT' "$WORKDIR/guard.c" | tail -1)"
    ncap="$(grep -c 'RX_PRUNE_CLAMP_SPAN(' "$WORKDIR/guard.c")"
    nshort="$(grep -c 'RX_PRUNE_TOO_SHORT(' "$WORKDIR/guard.c")"
    case "$gm" in
        *'< (size_t)(mr_)'*'- (size_t)(mr_) < (p_)'*)
            ok "underflow guard: RX_PRUNE_TOO_SHORT carries BOTH clauses -- the ceiling-below-minrest test AND the minrest-below-pos test, which is what makes RX_PRUNE_CLAMP_SPAN's subtraction well-defined" ;;
        *)  bad "underflow guard: RX_PRUNE_TOO_SHORT is '$gm' -- it no longer carries both clauses, so RX_PRUNE_CLAMP_SPAN's subtraction can wrap and the folded scan bound stops bounding the subject (ASAN heap-buffer-overflow, sabotage S60)" ;;
    esac
    # `nshort` counts the macro definition line too, so a strict > is the
    # comparison: every CAP site needs a guard, and the definition is spare.
    if [ "$ncap" -gt 0 ] && [ "$nshort" -gt "$ncap" ]; then
        ok "underflow guard: $nshort guard sites against $ncap cap sites -- every clamp is preceded by one"
    else
        bad "underflow guard: $ncap cap sites against only $nshort guard sites -- a clamp whose subtraction nothing established is well-defined"
    fi
fi

# ---------------------------------------------------------------------------
# 3. THE CEILING FORM IS DISCLOSED (D51 ruling 2 (c)). Three artifacts, three
#    stamps, and `--engine=vm` says so rather than leaving it to be measured.
# ---------------------------------------------------------------------------
gen      ceil_def '(a{2,4}){3,9}b' && c_def="$(ceiling_of "$WORKDIR/ceil_def.c")"
gen_vm   ceil_vm  '(a{2,4}){3,9}b' && c_vm="$(ceiling_of "$WORKDIR/ceil_vm.c")"
gen      ceil_off '(a{2,4}){3,9}b' --harness=no-length-prune && c_off="$(ceiling_of "$WORKDIR/ceil_off.c")"
if [ "${c_def:-}" = "prefilter-window" ]; then
    ok "ceiling: the DEFAULT artifact stamps 'prefilter-window' (D51 ruling 2)"
else
    bad "ceiling: the default artifact stamps '${c_def:-<none>}', expected 'prefilter-window'"
fi
if [ "${c_vm:-}" = "subject-end" ]; then
    ok "ceiling: '--engine=vm' stamps 'subject-end' -- the weaker form is DISCLOSED, not discovered (ruling 2 (c))"
else
    bad "ceiling: --engine=vm stamps '${c_vm:-<none>}', expected 'subject-end'"
fi
# The DENIED build stamps 'none' -- the same word a pattern that carries no
# bound stamps with the pass ON. The identity is deliberate: a denial that left
# a trace would destroy the byte-identity property check 7 rests on, which is
# the same rule emit_dfa.c's strategy-denial mask states for rx_info.flags. The
# denial is checked by ABSENCE of bounds (check 7), never by a stamp saying so.
if [ "${c_off:-}" = "none" ]; then
    ok "ceiling: '--harness=no-length-prune' stamps 'none', exactly as a bound-free pattern does -- the denial leaves no trace, which is what makes the denied build a ground truth"
else
    bad "ceiling: --harness=no-length-prune stamps '${c_off:-<none>}', expected 'none'"
fi

# ---------------------------------------------------------------------------
# 4. THE THREE RULING-2 OBLIGATIONS, asserted against the emitted C.
# ---------------------------------------------------------------------------
if [ "$(bounds_in "$WORKDIR/ceil_def.c")" -gt 0 ]; then
    # (b) the retry recompute: the prefilter is called TWICE, once at entry and
    #     once per start++ retry, so a window can never be carried across an
    #     attempt it was not computed for.
    nprefilter="$(grep -c 'rx_prefilter(subject, subject_length,' "$WORKDIR/ceil_def.c")"
    if [ "$nprefilter" -ge 2 ] && grep -q 'rx_prefilter(subject, subject_length, attempt_position, window)' "$WORKDIR/ceil_def.c"; then
        ok "ruling 2 (b): the start++ retry RECOMPUTES the window ($nprefilter prefilter call sites, one of them at 'start')"
    else
        bad "ruling 2 (b): the retry does not recompute the window ($nprefilter prefilter call sites) -- a stale window is too SMALL, the unsound direction"
    fi
    # (a) the no-prefilter entries default to the subject end.
    #
    # [DD-14.FB, 2026-08-25] THE CALL MOVED ONE LEVEL DOWN AND THE CHECK
    # FOLLOWS THE MECHANISM, gaining reach rather than losing it. The caller-
    # buffer wave made the two anchored ENTRIES wrappers that bind storage and
    # call a shared static -- `<prefix>_match_run` and
    # `<prefix>_match_caps_run` -- so the ceiling argument is passed THERE, and
    # the spelling is `run` rather than `&run` because the static receives the
    # pointer. The PROPERTY ruling 2 (a) is about is untouched: an entry that
    # runs no prefilter defaults its ceiling to the subject end.
    #
    # WHAT IS NEW, AND WHY THE COUNT STILL READS 2. There are now FOUR public
    # anchored entries -- `<prefix>_match`, `<prefix>_match_caps` and their two
    # `_in` siblings -- served by exactly TWO ceiling sites. That is stronger
    # than the shape this check was written against, where two entries had two
    # sites: an `_in` entry CANNOT drift from the sibling it mirrors, because
    # there is no second place for it to pass a different ceiling. So the count
    # assertion is kept at 2 and two assertions are ADDED to say what the 2 now
    # means:
    #   * all four public anchored entries route through the two statics, so
    #     none of them reaches the implementation on its own;
    #   * no anchored entry passes any OTHER ceiling -- the only
    #     `rx_match_anchored` call sites in the file with a ceiling argument
    #     are the two that pass `ctx->len` plus the search loop's own
    #     `window_end`, and nothing else.
    # Checking only the count would have let an `_in` entry acquire its own
    # call site with a wrong ceiling and still read as 2.
    mrl_ceil_sites="$(grep -c 'rx_match_anchored(ctx, run, ctx->len)' "$WORKDIR/ceil_def.c")"
    mrl_run_calls="$(grep -cE '^ *return rx_(match|match_caps)_run\(ctx' "$WORKDIR/ceil_def.c")"
    mrl_stray="$(grep -c 'rx_match_anchored(ctx, &run' "$WORKDIR/ceil_def.c")"
    if [ "$mrl_ceil_sites" -ne 2 ]; then
        bad "ruling 2 (a): $mrl_ceil_sites match-here ceiling sites pass ctx->len, expected exactly 2 (<prefix>_match_run and <prefix>_match_caps_run). An entry that runs no prefilter must default its ceiling to the subject end"
    elif [ "$mrl_run_calls" -ne 4 ]; then
        bad "ruling 2 (a): $mrl_run_calls of the four public anchored entries route through the two ceiling-passing statics, expected 4. An entry with its own call site could pass a different ceiling and this check's count would still read 2"
    elif [ "$mrl_stray" -ne 0 ]; then
        bad "ruling 2 (a): $mrl_stray anchored call site(s) still take the run state by address, i.e. an entry is calling the implementation directly instead of through its shared static"
    else
        ok "ruling 2 (a): exactly 2 ceiling sites pass ctx->len and all 4 public anchored entries (<prefix>_match, _match_caps and their _in siblings) route through them -- an entry that runs no prefilter defaults to the subject end, and an _in entry cannot drift from the sibling it mirrors because there is no second site for it to differ at"
    fi
else
    bad "the ceiling pattern emitted no bound at all; checks 4a/4b measured nothing"
fi

# ---------------------------------------------------------------------------
# 5. THE SUFFIX RESIDUAL (k23_design.md §9.1), which is what ruling 2 BUYS.
#    With the subject-end ceiling K23 returns at a 16-byte trailing suffix;
#    with the prefilter window it does not. Both halves are asserted, because
#    the second is only interesting against the first.
# ---------------------------------------------------------------------------
# [OPT-4] 2026-08-29 — THIS SECTION CAUGHT THE REGRESSION THAT REVERSED A
# RULING, and it is worth knowing why it is back to its original shape.
#
# Under the knee K23's prefilter collapsed (1,592 exact NFA states), the
# artifact lost `RX_VM_PRUNE_CEILING "prefilter-window"`, and at a 64-step
# budget the DEFAULT build returned `r=-2` (PCREC_ERR_STEPS) on the very
# subject this section was written for. Answer identity was not violated —
# D46 and `make test-axes` are about an UNBOUNDED budget — but the step budget
# is a documented caller-visible bound (DD-2/D22) and the collapse changed
# which patterns fit inside it: the caller did not get a slower answer, they
# got no answer. That measurement is what Frank ruled B on
# (docs/design/prefilter_count_independence.md §7.2b, §10).
#
# So the DEFAULT carries the window ceiling again and the rows below are the
# originals. The `-fno-prefilter-collapse` build the fix briefly needed is
# gone; a flag whose reason has gone is a flag the next reader has to
# re-derive.
SUF="$(printf 'b%.0s' $(seq 1 16))"
if gen suf_def "$K23" --step-budget=64 && gen_vm suf_vm "$K23" --step-budget=64; then
    s_def="$(build_run suf_def a 100 "$SUF")"
    s_vm="$(build_run suf_vm  a 100 "$SUF")"
    if [ "$s_def" = "0,100 90,100" ]; then
        ok "suffix residual: with the prefilter-window ceiling, a 16-byte trailing suffix still answers within 64 steps (§9.1 closed)"
    else
        bad "suffix residual: the default build gave '$s_def' on 100 'a's + 16 'b's at a 64-step budget"
    fi
    if [ "$s_vm" != "$s_def" ]; then
        ok "suffix residual control: the SUBJECT-END ceiling (--engine=vm) does not close it ('$s_vm') -- which is why the window form is the one that ships, and why the stamp says which is active"
    else
        bad "suffix residual control: --engine=vm answered too, so this pair is not measuring the ceiling form"
    fi
    # THE RULING, PINNED WHERE IT WAS BROKEN. `-fprefilter-collapse` is now the
    # only route to the behaviour that caused the regression, so it is also the
    # only place the cost can be asserted. If this ever ANSWERS, the collapse
    # has started carrying a ceiling it is not entitled to (match_api.md §6.3
    # H3); if the DEFAULT ever stops answering, ruling B has been undone.
    if gen suf_force "$K23" --step-budget=64 -fprefilter-collapse; then
        s_force="$(build_run suf_force a 100 "$SUF")"
        if [ "$s_force" = "$s_vm" ]; then
            ok "[OPT-4] the cost the knee would have bought, pinned under the FORCE flag: -fprefilter-collapse exhausts the 64-step budget exactly as --engine=vm does ('$s_force') -- a collapsed prefilter carries no prefilter-window ceiling (design note §7.2b, the measurement Frank ruled B on)"
        else
            bad "[OPT-4] -fprefilter-collapse gave '$s_force' where the subject-end arm gives '$s_vm' -- re-derive §7.2b's cost before moving this pin"
        fi
    else
        bad "[OPT-4] '$K23' does not compile under -fprefilter-collapse"
    fi
fi

# ---------------------------------------------------------------------------
# 6. THE STAMP IS A BITMASK, for the reason the rung and strategy stamps are:
#    the bound is per-QUANTIFIER, so a mixed artifact must report both.
# ---------------------------------------------------------------------------
if gen mixed '(a{2,4}){2,6}b(c{2,4}){2,6}'; then
    m="$(sed -n 's/^#define RX_VM_PRUNES 0x\([0-9a-f]*\)u$/\1/p' "$WORKDIR/mixed.c")"
    if [ "$m" = "3" ]; then
        ok "the prune stamp is a BITMASK: a mixed artifact reports both clamped and unclamped (0x3)"
    else
        bad "a pattern with one bounded and one unbounded quantifier stamped RX_VM_PRUNES 0x${m:-?}, expected 0x3"
    fi
    # [DD-8] the section is `#section pruning` and the claim it is worth
    # asserting is that it carries ROWS, not merely that a heading exists: a
    # present-but-empty section is what the old `grep -q '^PRUNING'` could
    # not tell from a working one. This pattern has two clamping quantifiers.
    mrl_ir="$WORKDIR/pruning.ir"
    if pcrec_run "$PCREC" --engine=vm --emit-ir --pattern '(a{2,4}){2,6}b(c{2,4}){2,6}' \
        > "$mrl_ir" 2>/dev/null \
       && nprune="$(table_field "$mrl_ir" pruning kind)" \
       && [ "$(printf '%s\n' "$nprune" | grep -cx clamped | tr -d ' ')" -ge 1 ]; then
        ok "--emit-ir's pruning section carries per-quantifier rows (D46's observability half)"
    else
        bad "--emit-ir's pruning section is absent or carries no 'clamped' row"
    fi
fi

# ---------------------------------------------------------------------------
# 7. DO-OR-DIE (D47.3) OVER THE WHOLE CORPUS: under --harness=no-length-prune, a bound
#    or a CLAMPED stamp appearing ANYWHERE is a hard failure — and every
#    pattern that emits no bound with the pass ON must be BYTE-IDENTICAL with
#    it off, which is what makes the denial the differential's ground truth.
#
# Asserted against every `pattern` line in every .rxt file in the tree, so the
# population grows with the corpus rather than with this script.
# ---------------------------------------------------------------------------
grep -rhs '^pattern ' "$ROOT_DIR/tests" --include='*.rxt' | sed 's/^pattern //' \
    | sort -u > "$WORKDIR/all.txt"
np=0; nref=0; nclamp=0; nident=0; nviol=0; nbytediff=0
while IFS= read -r cp; do
    [ -n "$cp" ] || continue
    np=$((np + 1))
    # SAME output BASENAME in two directories: the artifact's own
    # `#include "<name>.h"` line carries it, so comparing `on.c` against
    # `off.c` would report a difference the pass did not make.
    mkdir -p "$WORKDIR/bi/on" "$WORKDIR/bi/off"
    if ! pcrec_run "$PCREC" -p rx --engine=vm -o "$WORKDIR/bi/on/g.c" --pattern "$cp" >/dev/null 2>&1; then
        nref=$((nref + 1)); continue
    fi
    pcrec_run "$PCREC" -p rx --engine=vm --harness=no-length-prune -o "$WORKDIR/bi/off/g.c" --pattern "$cp" \
        >/dev/null 2>&1 || { nref=$((nref + 1)); continue; }
    if has_clamp "$WORKDIR/bi/off/g.c" || grep -q 'RX_PRUNE_' "$WORKDIR/bi/off/g.c"; then
        nviol=$((nviol + 1))
        [ "$nviol" -le 3 ] && bad "D47.3 do-or-die: '$cp' carries a bound under --harness=no-length-prune"
    fi
    if has_clamp "$WORKDIR/bi/on/g.c"; then
        nclamp=$((nclamp + 1))
    elif cmp -s "$WORKDIR/bi/on/g.c" "$WORKDIR/bi/off/g.c"; then
        nident=$((nident + 1))
    else
        nbytediff=$((nbytediff + 1))
        [ "$nbytediff" -le 3 ] && bad "byte-identity: '$cp' emits no bound and still differs with the pass on and off"
    fi
done < "$WORKDIR/all.txt"
echo "corpus: $np patterns, $nref refused by pcrec, $nclamp carrying a bound, $nident bound-free and byte-identical"
[ "$nviol" -eq 0 ] && ok "D47.3 do-or-die: no artifact carries a bound under --harness=no-length-prune ($((np - nref)) patterns)"
[ "$nbytediff" -eq 0 ] && ok "byte-identity: all $nident bound-free patterns emit identical C with the pass on and off"
if [ "$nclamp" -gt 0 ]; then
    ok "non-vacuity: $nclamp corpus patterns carry at least one MRL bound"
else
    bad "not one corpus pattern carries a bound -- the corpus cannot see this pass at all"
fi

# ---------------------------------------------------------------------------
# 8. [M6.6.2 wave A / M5.0 stage 2] THE CHARACTER WIDTH ANALYSES OVER THE
#    WHOLE .rxt CORPUS (cwmax_check.c): since review r146 the lower end is the
#    lookbehind entry `pcrec_lbw_lo` and the upper end both `pcrec_lbw_hi`
#    and the global `pcrec_cwmax` (`pcrec_cwmin` deleted).
#
# The only check in this directory that reads a number the compiler never
# emits directly. The lookaround width rule consumes the pair; nothing above —
# not the corpus, not the differential, not sections 1-7 — sweeps it per node.
# cwmax_check.c
# links libpcrec.a, parses every `pattern` line in tests/ to an AST and calls
# the two analyses directly: `cwmax >= cwmin` at every NODE, and every
# ORACLE-VERIFIED span in the corpus within the root's cwmax (parsed under
# `byte`, where a byte span IS a character count). See its header
# for why one inequality alone is worthless.
#
# THREE SABOTAGES, each of which must make it FAIL. `zero` and `unbounded` are
# the two degenerate implementations that pass one inequality each; `swap`
# returns minw, which passes CHECK 1 by construction. An unsabotaged green
# check is worth nothing (branch_count_check.c's rule).
# ---------------------------------------------------------------------------
LIB="${LIBPCREC:-$ROOT_DIR/build/libpcrec.a}"
MAXWBIN="$WORKDIR/cwmax_check"
# [REVW.U L5-R0.1] unit_build (tests/lib/unit_cc.sh) — the ONE build for an
# internal-property check.
if [ ! -f "$LIB" ]; then
    bad "cwmax: $LIB not built — run 'make' first"
elif ! unit_build "$MAXWBIN" "$SCRIPT_DIR/cwmax_check.c" 2>"$WORKDIR/cwmax.build"; then
    bad "cwmax: FAILED TO BUILD cwmax_check.c"
    sed -n '1,20p' "$WORKDIR/cwmax.build" >&2
else
    # every .rxt in the tree, so the population grows with the corpus rather
    # than with this script (section 7's rule).
    find "$ROOT_DIR/tests" -name '*.rxt' -print0 | sort -z > "$WORKDIR/rxt.list"
    # `xargs -0 < file` rather than GNU-only `-a` — BSD xargs (this Mac) has
    # no -a, and the section had been dying on the option error here, with the
    # three sabotage arms below "catching" on that same error, vacuously.
    if xargs -0 "$MAXWBIN" < "$WORKDIR/rxt.list" > "$WORKDIR/cwmax.out" 2>&1; then
        # ONE INVOCATION, ASSERTED. `xargs` SPLITS when the argument list
        # outgrows ARG_MAX, and a split run would print two summaries and
        # apply the non-vacuity floors to two partial populations — each of
        # which could pass while neither saw the whole corpus. Today the list
        # is ~5 KB against a 2 MB limit; this line is what makes the day it
        # is not a loud failure instead of a quietly weaker check.
        nrun="$(grep -c '^=== \[M6' "$WORKDIR/cwmax.out")"
        if [ "$nrun" = "1" ]; then
            ok "cwmax: cwmax >= cwmin at every node, and every oracle span within cwmax"
            sed -n 's/^  /    cwmax: /p' "$WORKDIR/cwmax.out"
        else
            bad "cwmax: xargs SPLIT the corpus into $nrun invocations — the floors saw partial populations"
        fi
    else
        bad "cwmax: the sweep FAILED"
        sed -n '1,25p' "$WORKDIR/cwmax.out" >&2
    fi
    for sab in zero unbounded swap; do
        if PCREC_CWMAX_SABOTAGE="$sab" xargs -0 "$MAXWBIN" < "$WORKDIR/rxt.list" \
                >/dev/null 2>&1; then
            bad "cwmax sabotage '$sab' PASSED — the sweep is not reading cwmax"
        else
            ok "cwmax sabotage '$sab' correctly caught"
        fi
    done
fi

echo
echo "== Summary =="
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
