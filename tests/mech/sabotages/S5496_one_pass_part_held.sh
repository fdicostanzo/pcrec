# S5496 -- [caret U-A2] a compound's part goes on without its match-here machine.
#
# WHAT IT BREAKS. A part cannot be held, so its run must end where the machine is lost.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (f), 2-part.
SAB_ID="S5496-one-pass-part-held"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a compound'\''s part goes on without its match-here machine'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5496."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='cx.needs_match_here = one_pass && !this_run->may_hold;'
SAB_AFTER='cx.needs_match_here = false;   /* SABOTAGE S5496 */'
