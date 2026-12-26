# S5548 -- [caret U-A3] a compound's part does not hear that the one-pass search is denied.
#
# WHAT IT BREAKS. Part F's or Q's own search moves in the second run: `^[ab]{14}a[ab]*c\z|(?m)(?:^|x)[bc]\z`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5548-denied-one-pass-does-not-reach-a-part"
SAB_FILE="src/core/compound.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a compound'\''s part does not hear that the one-pass search is denied'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5548."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.one_pass_denied = one_pass_denied, .says'
SAB_AFTER='/* SABOTAGE S5548 */ /* .one_pass_denied = one_pass_denied, */ .says'
