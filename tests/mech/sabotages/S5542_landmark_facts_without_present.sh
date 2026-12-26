# S5542 -- [caret U-A3] the machine the landmark walk's admission reads is built without `present`.
#
# WHAT IT BREAKS. The admission reads a prefix whose `^` never holds, or refuses it.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5542-landmark-facts-without-present"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the machine the landmark walk'\''s admission reads is built without `present`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5542."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        lo.present = st->cx->job->nfa.lower.present;
'
SAB_AFTER='            /* SABOTAGE S5542 */
'
