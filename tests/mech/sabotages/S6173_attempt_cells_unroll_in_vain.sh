# After a refusal for the cells of a hybrid's DFA the unroll ladder runs, which changes the VM's text only: compiles for nothing.
# Seen by seq-cellunr in tests/codegen/run_fallback_table.sh.
SAB_ID="S6173-attempt-cells-unroll-in-vain"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC=$'the unroll ladder is asked after a refusal for the cells of the DFA'
SAB_DOC_FIGURE="docs/dev/lanes/walkfin_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6173"
SAB_REACH=$'"$PCREC" -p rx --features all --size-cap=refuse -o - --pattern \'^(?:.{1,3100}\\n)(?>aa){8,}?c\' 2>&1 >/dev/null | grep -q "112284 cells" && echo REACH-CELLS-VM'
SAB_REACH_EXPECT="REACH-CELLS-VM"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'cx->size_ref.kind != SIZE_REF_NONE && size_same_dfa_can_help(cx) &&'
SAB_AFTER=$'cx->size_ref.kind != SIZE_REF_NONE &&   /* SABOTAGE S6173 */'
