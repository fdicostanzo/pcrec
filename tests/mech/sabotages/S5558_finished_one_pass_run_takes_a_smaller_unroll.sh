# S5558 -- [caret U-A3] a one-pass run whose first program was finished, and over a size limit, ships at a smaller unroll factor.
#
# WHAT IT BREAKS. The VM of a pattern with a start anchor gets slower than today's for the sake of the search in front.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5558-finished-one-pass-run-takes-a-smaller-unroll"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run whose first program was finished, and over a size limit, ships at a smaller unroll factor'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5558."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (run_is_one_pass(&cx) && rescue &&'
SAB_AFTER='                if (0 && run_is_one_pass(&cx) && rescue &&   /* SABOTAGE S5558 */'
