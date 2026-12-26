# S5547 -- [caret U-A3] a held one-pass artifact never ships.
#
# WHAT IT BREAKS. `(?:^|\s)\p{L}+\d` in utf8 loses its one-pass search though today's match-here is a search too.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5547-held-artifact-never-ships"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a held one-pass artifact never ships'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5547."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const bool ships = rc == 0 && run.match_here_searches;'
SAB_AFTER='/* SABOTAGE S5547 */             const bool ships = false;'
