# S5495 -- [caret U-A2] a match-here machine lost by its own state limit does not hold the run.
#
# WHAT IT BREAKS. The one-pass artifact ships though it answers a match-here by a search where today's does not.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-heldstate.
SAB_ID="S5495-one-pass-state-limit-not-held"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a match-here machine lost by its own state limit does not hold the run'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5495."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='lost_match_here_matters(&cx) && (cx.anchored_dropped || cx.job->adfa.overflowed);'
SAB_AFTER='lost_match_here_matters(&cx) && cx.anchored_dropped;   /* SABOTAGE S5495 */'
