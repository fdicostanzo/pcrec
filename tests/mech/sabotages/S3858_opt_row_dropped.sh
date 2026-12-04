# S3858 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): the `opt` row unwinds nothing: a jump out of its window leaves the value raised, and the landing that RESUMES (a decline, FIT_FORCE_NEXT) reads it (r160 F-10).
#
# Witness: tests/core/scope_check.c's frame drill (4) (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3858
SAB_ID="S3858-opt-row-dropped"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the opt row'\''s unwind restores nothing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3858."
SAB_REACH_POP="tests/core/scope_check.c|restores Ctx.opt, the build site and the facts' quiet depth|1"
SAB_COUNT=1
SAB_BEFORE='    cx->opt = (const pcrec_options *)m.a;
'
SAB_AFTER='    (void)cx; (void)m; /* SABOTAGE S3858 */
'
