# S154 ([DD-14] wave B+C, design SS9.3 S-SR7) -- `vm_cost` CHARGES `2*|W|`
# TRAIL ENTRIES PER CALL, NOT `|W|`.
#
# THE COST IS TWO PER SLOT AND THE TWO ARE DIFFERENT WRITES. At the call site
# each slot in `W` gets a TRAILED SELF-WRITE, which parks the caller's value on
# the trail; at the region's exit each gets a TRAILED RESTORE, which puts it
# back. Both go through `RX_SET`, so both consume a trail entry, and the total
# is a compile-time constant the capacity analysis has to see.
#
# THE FAILURE MODE IS A WRONG ANSWER ON A PATTERN THAT MATCHES, which is why
# this row exists at all: an artifact whose `trail_frames` is sized from a
# halved charge returns `PCREC_ERR_FRAMES` on a subject the pattern can match.
# That is S87's and S95's exact shape one construct over -- an uncharged
# trailed write sizing the array short -- and it is the direction D22 rules
# out, because a give-up is only honest when the bound is the real one.
#
# NO ANSWER CHANGES UNTIL THE TRAIL IS EXHAUSTED, and that is what makes the
# detector unusual. A corpus cell has to pick a subject LENGTH in advance, so
# it can only see the halved charge if the length it picked happens to cross
# the new, lower ceiling. `run_recursion_diff.sh` SS2 does the honest thing
# instead: it BISECTS for the artifact's own ceiling on `^(a(?1)?b)$` over
# a^n b^n and asserts that one step past it the answer is a typed GIVE-UP
# rather than a `nomatch` -- a property that holds at whatever the ceiling is
# and fails the moment the declared capacity and the real one disagree.
#
# THE DESIGN CALLS THIS A TWO-SITE ROW, and under this implementation it is
# ONE. SS9.3's reason for two was that "the cost arm and the emission must move
# together or the artifact declares a capacity it does not use" -- and here the
# EMISSION is driven from `u.call.nsave`, the same field the cost arm reads,
# so there is exactly one number and no second site to keep in step. That is a
# property of the implementation rather than of the design, and it is recorded
# here because the design's own count is otherwise the thing a reader would
# check against.
SAB_ID="S154-call-trail-undercharged"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness recursion"
SAB_HARNESS_TARGET="tests/recursion"
SAB_DESC="vm_cost charges |W| trail entries per call instead of 2*|W|, so the artifact declares a trail capacity it does not have and answers PCREC_ERR_FRAMES on a pattern it can MATCH -- S87/S95's exact failure mode"
SAB_DOC_FIGURE="MEASURED 2026-12-23: corpus 709fail/1560pass, recdiff 93fail/8pass, DETECTED; the codegen arm never saw it (0fail) and is off the row. PREDICTED (design 9.3 S-SR7): NO ANSWER CHANGES until the trail is exhausted, then PCREC_ERR_FRAMES on a matching subject. The detector is therefore a DEEP-CALL cell rather than a corpus answer, which is what run_recursion_diff.sh's 2 bisection provides: it finds the artifact's own ceiling and asserts that ONE STEP BEYOND IT the answer is a typed give-up rather than a wrong nomatch. The corpus arm is assigned too because a halved charge shrinks the ceiling far enough that leftrec.rxt's 200-deep cell can cross it. LIVE WITNESS (verified 2026-09-21, lane adm0921, ADMIN-0921 item 3, closing tour2_report.md's owed item): pattern '(a)(?1)' over subject 'aa' -- a single NON-RECURSIVE, non-cyclic subroutine call (cost.unbounded stays false at this call site, so trail_frames is COMPUTED from the real charge rather than defaulted to the fixed 3072 bring-up ceiling every attempt at tour2's own '^(a(?1)?b)$' over a^n b^n hit first, because that pattern's call target reaches itself). Two scratch git-archive-HEAD builds (tests/mech/lib/replace.py applying this row's own BEFORE/AFTER), clean vs sabotaged: the CLEAN compiler stamps RX_TRAIL_FRAMES 13 and the emitted matcher answers 'match 0 2' on 'aa' (agrees with libpcre2 10.48-Homebrew: '0: aa' / '1: a'); the SABOTAGED compiler, same pattern, stamps RX_TRAIL_FRAMES 10 and the emitted matcher answers PCREC_ERR_FRAMES ('frames') on the IDENTICAL subject the clean build matches -- the row's documented failure mode reproduced exactly, with a witness two atoms long. run_recursion_diff.sh SS2's bisection witness is UNCHANGED and remains the automated detector; this pattern/subject pair is recorded here so the next re-verification does not have to rediscover a discriminating witness by search."
SAB_COUNT=1
# [TOUR-2] step 2 (2026-09-20) extracted the A_CALL arm into its own
# static vm_cost_call(Vm *v, const Ast *a) -- re-aimed onto the new
# function body verbatim (the indentation dropped one level, from inside a
# switch case to a function's top level); the intent (charge |W| instead
# of 2*|W| trail entries per call) is unchanged.
SAB_BEFORE='                2LL * a->u.call.nsave + 2LL * pcrec_call_deliver(a).n);'
SAB_AFTER='                2LL * a->u.call.nsave + 2LL * pcrec_call_deliver(a).n);
    c->trail -= a->u.call.nsave;   /* SABOTAGE S154 */'
