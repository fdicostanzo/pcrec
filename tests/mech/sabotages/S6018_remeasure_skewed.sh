# S6018 -- [K285, review r435 CHECKS-3] the re-emission check compares a
# skewed figure.
#
# S6016 stops the check being asked; this one shows that what is asked COMPARES:
# one side of the code-byte comparison is off by one. WHERE IT IS SEEN: section
# (i) of tests/codegen/run_fallback_table.sh, the ordinary ladder compile, which
# then ends in the internal error and records nothing.
SAB_ID="S6018-remeasure-skewed"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the re-emission check compares a code figure off by one byte'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6018."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    st_code[i] - st_whylen[i] != emit_code - wl ||'
SAB_AFTER='                    st_code[i] - st_whylen[i] + 1 != emit_code - wl || /* SABOTAGE S6018 */'
