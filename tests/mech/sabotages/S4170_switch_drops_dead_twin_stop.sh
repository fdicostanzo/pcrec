#!/usr/bin/env bash
# S4170 -- [CHECKERS] U2e-2 (b) RESOLVE nets (lane u2e2b4fix, 2026-12-05, r173 CHECKS-2): the RESOLVE switch drops its dead-twin stop, so the walk steps from the dead sentinel (an out-of-bounds table read)
# Detector: tests/lookaround/run_product_emit.sh's RESOLVE cells under ASan+UBSan: the sanitizer reports the read, whatever the layout puts there (the .rxt answers are green on the plain artifact).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4170
SAB_ID='S4170-switch_drops_dead_twin_stop'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the RESOLVE switch drops its dead-twin stop, so the walk steps from the dead sentinel (an out-of-bounds table read)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4170.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa  -p rx --features all -o r.c --pattern "(?<=ab)c+" && grep -A1 -F "reverse_floor = reverse_resolve_floor;" r.c | grep -qF "is_dead(reverse_state)) break;" && echo REACH-DEADSTOP'
SAB_REACH_EXPECT='REACH-DEADSTOP'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sif (%s_%s_is_dead(%s)) break;\n", ind, f->p, m, f->dir->statev);'
SAB_AFTER='    (void)m;   /* SABOTAGE S4170: dead-twin stop dropped */'
