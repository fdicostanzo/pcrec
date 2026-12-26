# S5557 -- [caret U-A3] the held artifact ships with what the compile that was thrown away said.
#
# WHAT IT BREAKS. `(?:^|\s)\p{L}+\d` in utf8 ships 943 thousand bytes and warns of three other sizes (r385 F2).
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, MESSAGES.
SAB_ID="S5557-held-artifact-ships-with-the-others-messages"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the held artifact ships with what the compile that was thrown away said'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5557."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                run.says = held_says;
                held_says = dropped;'
SAB_AFTER='                run.says = dropped;   /* SABOTAGE S5557 */'
