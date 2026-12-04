# S3859 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): the `build-site` row unwinds nothing: a jump out of its window leaves the value raised (r160 F-10). Witness: the frame.c unit only; no resuming landing reaches this window today (a DECLINE frame is armed inside it, no forced ask enters it; r163 R-5).
#
# Witness: tests/core/scope_check.c's frame drill (4) (core).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3859
SAB_ID="S3859-build-site-row-dropped"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the build-site row'\''s unwind restores nothing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3859."
SAB_REACH_POP="tests/core/scope_check.c|restores Ctx.opt, the build site and the facts' quiet depth|1"
SAB_COUNT=1
SAB_BEFORE='    cx->build_site = (const char *)m.a;
'
SAB_AFTER='    (void)cx; (void)m; /* SABOTAGE S3859 */
'
