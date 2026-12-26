# S5541 -- [caret U-A3] the landmark walk's reverse machine is built without `present`.
#
# WHAT IT BREAKS. The reverse builder refuses it as an internal error.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5541-landmark-nfa-without-present"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the landmark walk'\''s reverse machine is built without `present`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5541."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    lo.present = job->nfa.lower.present;
    pcrec_build_nfa(cx, pcrec_lmwalk(cx)->pl'
SAB_AFTER='/* SABOTAGE S5541 */     pcrec_build_nfa(cx, pcrec_lmwalk(cx)->pl'
