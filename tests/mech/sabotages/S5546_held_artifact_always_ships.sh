# S5546 -- [caret U-A3] a held one-pass artifact ships whatever the second run built.
#
# WHAT IT BREAKS. `(?:^|x)[ab]*a[ab]{12}c` ships the artifact that answers a match-here by a search.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5546-held-artifact-always-ships"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a held one-pass artifact ships whatever the second run built'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5546."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const bool ships = rc == 0 && run.match_here_searches;'
SAB_AFTER='/* SABOTAGE S5546 */             const bool ships = true;'
