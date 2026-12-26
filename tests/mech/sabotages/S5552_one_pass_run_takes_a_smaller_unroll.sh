# S5552 -- [caret U-A3] a one-pass run stopped for its size enters the ladder of smaller unroll factors.
#
# WHAT IT BREAKS. The VM pays for a search that is not worth it: the check's MANY, two hundred counted captures.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5552-one-pass-run-takes-a-smaller-unroll"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a one-pass run stopped for its size enters the ladder of smaller unroll factors'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5552."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (!one_pass && cx.size_stopped &&'
SAB_AFTER='/* SABOTAGE S5552 */             if (cx.size_stopped &&'
