# S262 — [TOUR-4/K61] THE LOOP ARRIVAL'S DFA_INVARIANT CONDITION IS INVERTED,
# SO THE LOOP-NESTING CHECK FIRES ON EVERY LOOP ARRIVED AT INSIDE AN OPEN ONE
# (src/ir/dfa.c) — the regression guard for K61 (docs/dev/known_issues.md),
# which turned `DFA_INVARIANT` from an unconditional `abort()` into a
# `pcrec_ctx_fail` refusal so a "cannot happen" DFA closure premise no longer
# kills the caller's process (docs/spec/match_api.md §8.1's caller-survives
# promise; r61 finding F1).
#
# [K204] the check is now `clo_walk`'s, at the arrival at a loop, and reads the
# stack top only: `top < s` (true in the ordinary, expected case) becomes
# `top >= s` (true only in the "cannot happen" case), the inversion shape of
# every other DFA_INVARIANT sabotage in this family: the CONDITION the
# macro tests is flipped, not the macro's own response to it. Since
# the top of the stack is always a smaller state index than a loop arrived at,
# the invariant fires on the FIRST loop a DFA build reaches with another one
# open: any nested loop an epsilon path can re-enter (`(a*)*`), an ordinary
# population of the corpus (the last paragraph says how it narrowed).
#
# WHAT THIS PROVES ABOUT THE FIX, NOT JUST ABOUT THE INVARIANT: before K61,
# this same plant made `abort()` fire on the first such pattern the harness
# compiled, killing the whole test process with no diagnostic and no further
# rows scored -- the exact caller-killing failure mode `docs/spec/
# match_api.md`'s promise exists to rule out. After K61, the identical
# plant makes every reached pattern refuse cleanly (`pcrec_compile` returns
# -1 with "internal error: DFA closure tried to open an already-open loop
# ..."), so the harness runs to completion and reports an ordinary,
# non-crashing sea of compile failures -- detected the same way any other
# refusal is, never a crash.
# [OPT-CLOSURE-CTX] (lane k67, 2026-09-29) NARROWED THE REACHED POPULATION,
# not the plant: a loop whose entry lies on no epsilon cycle (`a+`, `\d*` --
# the body always consumes) no longer opens a context at all, so `clo_open`
# (folded into `clo_walk` since) was reached only by a loop an epsilon path can re-enter (a nullable body:
# `(a*)*`, `(?:a|)+`, `(a?)*`, tests/base/k18_*.rxt). Those are still an
# ordinary corpus population, so the harness still reads a sea of refusals;
# the examples above name the pre-k67 reach.
SAB_ID="S262-dfa-invariant-loop-open-inverted"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_DESC="clo_walk's loop-nesting DFA_INVARIANT condition is inverted (top < s becomes >= s), so it fires on the first loop any DFA build arrives at inside an open one instead of only on a genuine open-loop-context conflict -- K61's regression guard: post-fix this refuses cleanly (pcrec_ctx_fail, an ordinary -1-with-diagnostic) on every reached pattern rather than abort()ing the caller's process the way the pre-K61 macro would have"
SAB_DOC_FIGURE="tests/harness/run.sh over the full .rxt corpus is the detector: every pattern whose DFA build reaches a re-enterable loop inside an open one refuses to compile under this plant, so 'cases failed' moves from 0 to a large count and the run completes cleanly (no crash, no early termination) -- the harness's own survival through the whole corpus is itself part of what this row certifies, not only the failure count. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S262."
SAB_COUNT=1
SAB_BEFORE='                DFA_INVARIANT(cl->cx, top < s,'
SAB_AFTER='                DFA_INVARIANT(cl->cx, top >= s,   /* SABOTAGE S262: fires on every nested arrival instead of only a real conflict */'
