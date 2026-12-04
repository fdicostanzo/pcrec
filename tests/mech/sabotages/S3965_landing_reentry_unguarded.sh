# S3965 -- [CHECKERS] r165 R-3 (lane u2stackfix, 2026-12-04): a landing re-entered by its own row's raise re-runs its rows (the attempt's frame shares Ctx.jb with the no-frame fallback), so a registry defect found by the landing loops forever instead of refusing once.
#
# Witness: tests/core/scope_check.c's frame drill (8) (core): the attempt's landing whose row raises must refuse once (its child, under alarm, exits 2 on the sixth arrival).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3965
SAB_ID="S3965-landing-reentry-unguarded"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='a landing re-entered by its own row raise re-runs its rows: the attempt frame loops on a registry defect'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3965."
SAB_REACH_POP="tests/core/scope_check.c|land_raise_attempt \\}|1"
SAB_COUNT=1
SAB_BEFORE='    if (!f->landing) {'
SAB_AFTER='    if (1 /* SABOTAGE S3965 */) {'
