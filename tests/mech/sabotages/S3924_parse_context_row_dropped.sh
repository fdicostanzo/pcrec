# S3924 -- [CHECKERS] r163 R-2 (lane u2c2fix2, 2026-12-04): the `parse-context` row unwinds nothing: a forced `end_mark` ask that fails inside `pcrec_eol_tail`'s sub-parse leaves the parse context (pattern, cursor, depth, modifiers, group lists, feature set) at the sub-parse's values after the per-ask landing.
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness: tests/core/scope_check.c's frame drill (7) (core). The real path
# (W5's eol row) reads no stranded field today, so the drill is the witness.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3924
SAB_ID="S3924-parse-context-row-dropped"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the parse-context row'\''s unwind restores no sub-parse record'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3924."
SAB_REACH_POP='tests/core/scope_check.c|^ +pcrec_parse_sub_enter\(&fx, "\(\?=|1'
SAB_COUNT=1
SAB_BEFORE='        pcrec_parse_ctx_restore(cx, cx->psave);
'
SAB_AFTER='        /* SABOTAGE S3924: nothing restored */
'
