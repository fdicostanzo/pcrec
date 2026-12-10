# S3858 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): the `opt` row unwinds nothing: a jump out of its window leaves `Ctx.opt` raised (r160 F-10). Witness: the frame.c unit only; no resuming landing reaches the window it was written for (emit_dfa.c's world fill) today (r163 R-5). The real path r163 R-2 found (a forced `end_mark` ask failing in `pcrec_eol_tail`'s sub-parse, whose stack `defopt` this row kept from a use-after-return) is now the `parse-context` row's (S3924), with the sub-parse's options in the arena.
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
