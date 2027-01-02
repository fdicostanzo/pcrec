# The limit on the cells of the DFA that tries one start at a time is off: patterns that went to the VM for their size are DFAs again, 500 words and `(*UCP)^\p{L}{2,5}$` under utf8 among them.
# Seen by seq-cellout and its neighbours in tests/codegen/run_fallback_table.sh.
SAB_ID="S6166-attempt-cells-limit-off"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC=$'no DFA that tries one start at a time is refused for its cells'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6166"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'(*UCP)^\\p{L}{2,5}$\' 2>/dev/null | grep -q "cells (limit 107000)" && echo REACH-CELLS'
SAB_REACH_EXPECT="REACH-CELLS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'if (cells > most) pcrec_size_stop_cells('
SAB_AFTER=$'if (false && cells > most) pcrec_size_stop_cells(   /* SABOTAGE S6166 */'
