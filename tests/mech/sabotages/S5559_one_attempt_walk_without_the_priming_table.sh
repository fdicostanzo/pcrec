# S5559 -- [caret U-A3] the walk that asks "does every match begin at offset 0?" is not given the priming table.
#
# WHAT IT BREAKS. It counts start states no text selects: `^abc|(?<=ab)(?<!b)x`, one attempt today, becomes a search of the whole text.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5559-one-attempt-walk-without-the-priming-table"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the walk that asks "does every match begin at offset 0?" is not given the priming table'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5559."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_dfa_starts_only_at_0(&cx, &cx.job->dfa, cx.job->nfa.prime)'
SAB_AFTER='pcrec_dfa_starts_only_at_0(&cx, &cx.job->dfa, NULL /* SABOTAGE S5559 */)'
