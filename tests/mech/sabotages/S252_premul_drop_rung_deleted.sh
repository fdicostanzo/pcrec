# S252 — [K59-PREMUL] THE PREMULTIPLIED-TABLE DROP RUNG NEVER FIRES.
#
# `compile_driver`'s retry loop drops the premultiplied DFA transition table
# and re-emits when an emitted-size cap has refused a DFA-engine artifact
# that still carries one — the drop ladder's SECOND rung
# (`docs/spec/limits.md` §8, "The optional-contributor drop";
# `docs/dev/known_issues.md` K59, FIXED). Make its eligibility test
# constantly false and the rung stops existing: `--tune=min-size` alone
# (or the test-only `--harness=no-premul-table` lever of pcrec-harness) is once again the ONLY
# way to reach K59's own witness, and every other dial position — and every
# other DFA-engine artifact this rung alone could rescue — goes back to
# REFUSING.
#
# THE FAILURE IS A REFUSAL, WHICH SOUNDS LOUD AND IS NOT (S237's own
# reasoning, one rung over). The population is entirely outside the default
# axes most checks sweep at (K59's witness needs `-e utf8 --features
# unicode-props`), and it is small enough that a refusal at those specific
# axes reads as ordinary rather than alarming. Nothing that compares
# ANSWERS can see it: a pattern that does not compile has no answers to
# disagree about.
#
# WHAT SEES IT: `tests/codegen/run_tune_dial.sh` §6, which drives K59's own
# filed witness through all five `--tune` positions and requires every one
# to COMPILE — with the ladder's own drop-rung STAMPS (`RX_ENGINE_SEL
# "size-cap-retry"`, `RX_DFA_TABLE` off `"premultiplied"`) asserted at the
# four positions whose rescue depends on this rung.
SAB_ID="S252-premul-drop-rung-deleted"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC="compile_driver's premultiplied-table drop rung (K59's own fix) is never eligible, so an emitted-size cap refuses a DFA-engine artifact that fits once the premultiplied transition table is dropped -- the K59 defect restored at every --tune position but an explicit -2 and the test-only --harness=no-premul-table lever"
SAB_DOC_FIGURE="docs/spec/limits.md 8's 'The optional-contributor drop'; docs/dev/known_issues.md K59; tests/codegen/run_tune_dial.sh section 6 RE-POINTED 2026-10-13 (lane mechwit, UNREACHED on main since [START-LANDING] put '[^\\p{C}\\p{M}\\p{P}]' on 'landing'): the K59 witness is now '[^\\p{C}\\p{M}\\p{P}]xy', which keeps the reverse pass at the default with no deny flag (1,441,473 B, 1,046,700 B after rung 1, 458,919 B after rung 2); run_tune_dial.sh section 6 drops its --harness=no-start-landing deny. Solo run DETECTED, reach:ok(3/3), tunedial:4fail/112pass."
SAB_COUNT=1
# REACH: does the K59 witness still compile at a position where ONLY this
# rung rescues it (balanced -- the artifact that is refused at balanced
# before either rung, and rescued by BOTH rungs together after)? Read as
# the RX_ENGINE_SEL stamp the rung is a co-writer of.
SAB_REACH='"$PCREC" --features unicode-props -e utf8 -p rx -o - --pattern "[^\p{C}\p{M}\p{P}]\p{Lo}xy" 2>&1 | grep -E "^#define RX_(ENGINE_SEL \"size-cap-retry\"|DFA_TABLE \"indexed\")$|dropped the premultiplied DFA transition table"'
SAB_REACH_EXPECT='#define RX_ENGINE_SEL "size-cap-retry"
#define RX_DFA_TABLE "indexed"
dropped the premultiplied DFA transition table'
SAB_BEFORE='    return s->size_drop_rung < SDR_NO_PREMUL && !s->dfa_disabled &&
           s->cx->job && s->cx->job->fit.chosen == ENGM_DFA &&
           !pcrec_xset_has(s->xdeny, PCREC_XKEY(PREMUL_TABLE));'
SAB_AFTER='    (void)s; return false;   /* SABOTAGE S252: the rung is never offered. */'
# RE-ANCHORED 2026-09-30 (lane pfdrop, D135): the rung's eligibility moved
# into its `fit_rungs[]` row's predicate `fit_premul_applies`
# (src/core/compile.c), conjunct for conjunct less the shared
# `cx.size_cap_refused`. Intent unchanged and re-verified: the premul drop
# is never taken, and the walk falls through to the next row, which for a
# DFA artifact is the refusal.
# RE-ANCHORED 2026-12-30 (lane k278b, K281): one more conjunct, `!s->dfa_disabled`; the witness's DFA does not overflow.
