# S5560 -- [caret U-A3] a one-pass run that cannot be held goes on after it lost its match-here machine.
#
# WHAT IT BREAKS. A listing's compile finishes twice, and the first one's listing is of an artifact that does not ship.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5560-unheld-run-goes-on-without-match-here"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run that cannot be held goes on after it lost its match-here machine'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5560."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cx->job->adfa.overflowed && lost_match_here_matters(cx) && !cx->may_hold)'
SAB_AFTER='    if (0 && cx->job->adfa.overflowed && lost_match_here_matters(cx) && !cx->may_hold)   /* SABOTAGE S5560 */'
