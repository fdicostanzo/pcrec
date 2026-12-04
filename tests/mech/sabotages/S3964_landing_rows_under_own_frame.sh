# S3964 -- [CHECKERS] r165 R-3 (lane u2stackfix, 2026-12-04): a landing runs its unwind rows with its OWN frame still innermost, so a row's raise (an internal error) comes back into the landing that raised it (a per-ask landing would resume over a half-unwound registry; with a skipped frame above, the raise reads a dead stack).
#
# Witness: tests/core/scope_check.c's frame drill (8b) (core): the per-ask landing whose row raises must go OUTWARD to the attempt's frame.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3964
SAB_ID="S3964-landing-rows-under-own-frame"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='a landing runs its rows with its own frame innermost: a raising row re-enters the landing that raised it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3964."
SAB_REACH_POP="tests/core/scope_check.c|land_raise_ask \\}|1"
SAB_COUNT=1
SAB_BEFORE='        cx->frame = f->outer;
        for (int r = PCREC_UNWIND_N - 1; r >= 0; r--)'
SAB_AFTER='        /* SABOTAGE S3964 */
        for (int r = PCREC_UNWIND_N - 1; r >= 0; r--)'
