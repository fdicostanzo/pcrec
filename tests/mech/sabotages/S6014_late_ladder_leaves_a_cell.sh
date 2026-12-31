# S6014 -- [K285, review r432] one cell a row writes is not taken back by the late ladder.
#
# The leak itself: a cell that stands outside the rows' state. WHERE IT IS SEEN: tests/codegen/run_fallback_table.sh
# section (i), late ladder witnesses a and b (internal error) and c (no prefilter under the stamp "selected").
SAB_ID="S6014-late-ladder-leaves-a-cell"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the late ladder takes the rows state back but for dfa_disabled'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6014."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    *rs = late.rows;'
SAB_AFTER='                    { const bool dd = rs->dfa_disabled; *rs = late.rows; rs->dfa_disabled = dd; } /* SABOTAGE S6014 */'
