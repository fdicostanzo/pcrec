# S5540 -- [caret U-A3] the marked reverse machine of the end-first search is built without `present`.
#
# WHAT IT BREAKS. The reverse builder refuses it as an internal error.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, ANSWERS.
SAB_ID="S5540-revend-nfa-without-present"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the marked reverse machine of the end-first search is built without `present`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5540."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='NFA_LOOK_ERASE, false,
                    job->nfa.lower.present, NULL };'
SAB_AFTER='/* SABOTAGE S5540 */ NFA_LOOK_ERASE, false, false, NULL };'
