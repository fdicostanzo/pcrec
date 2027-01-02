# The cells count the states alone: no machine under the limit on states comes near 104,000 cells for them.
# Seen by seq-cellout and its neighbours in tests/codegen/run_fallback_table.sh.
SAB_ID="S6167-attempt-cells-without-the-classes"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC=$'the cells of an attempt machine leave its byte classes out'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6167"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'(*UCP)^\\p{L}{2,5}$\' 2>/dev/null | grep -q "cells (limit 104000)" && echo REACH-CELLS'
SAB_REACH_EXPECT="REACH-CELLS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'(unsigned)(d->ncls + ATTEMPT_STATE_CELLS)'
SAB_AFTER=$'(unsigned)ATTEMPT_STATE_CELLS /* SABOTAGE S6167 */'
