# S5160 -- K180 (lane oldcrash, 2026-12-23): `--emit-ir` refuses a DFA attempt before
# its size is known, so a pattern whose DFA is over the emitted-size cap, which
# ships a VM artifact, is told it compiles to the DFA engine. Witness:
# tests/core/run_core_tests.sh's K180 row `dfa over the emitted-size cap`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5160
SAB_ID="S5160-emit-ir-refuses-before-the-decline"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC='--emit-ir refuses ahead of the size-cap decline: a pattern that ships the VM is told it compiles to the DFA engine (K180 re-opened)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5160."
SAB_REACH='"$TREE/build/pcrec" -p rx -o - --pattern "[ab]*a[ab]{13}c?d?e?f?" 2>/dev/null | grep -c "RX_ENGINE_WHY .dfa over the emitted-size cap"'
SAB_REACH_EXPECT='1'
SAB_COUNT=1
SAB_BEFORE='        if (cx.job->fit.chosen == ENGM_VM) pcrec_emit_vm(&cx, root);
'
SAB_AFTER='        if (cx.want_ir && cx.job->fit.chosen != ENGM_VM) ir_refuse(&cx);   /* SABOTAGE S5160 */
        if (cx.job->fit.chosen == ENGM_VM) pcrec_emit_vm(&cx, root);
'
