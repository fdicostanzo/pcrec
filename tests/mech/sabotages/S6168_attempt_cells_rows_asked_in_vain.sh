# After a refusal for its cells the DFA is asked again without its premultiplied table, which changes neither states nor classes: a compile for nothing, and a note of a part dropped that did not help; and the unroll ladder runs.
# Seen by seq-cellout and seq-cellunr in tests/codegen/run_fallback_table.sh.
SAB_ID="S6168-attempt-cells-rows-asked-in-vain"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC=$'rows that leave the DFA as it is are asked after a refusal for its cells'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6168"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'(*UCP)^\\p{L}{2,5}$\' 2>/dev/null | grep -q "cells (limit 111000)" && echo REACH-CELLS'
SAB_REACH_EXPECT="REACH-CELLS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'return cx->size_ref.kind != SIZE_REF_CELLS;'
SAB_AFTER=$'return cx->size_ref.kind != SIZE_REF_NONE || cx->size_ref.kind == SIZE_REF_NONE;   /* SABOTAGE S6168 */'
