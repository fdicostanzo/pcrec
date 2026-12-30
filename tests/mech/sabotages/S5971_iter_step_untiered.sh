#!/usr/bin/env bash
# S5971 (lane tieredred; docs/dev/lanes/tieredred_report.md) -- the find-all iterator step runs single-tier on a tiered artifact
# Detector: tests/codegen/run_tiered_entry.sh; a cost only, no answer moves.
SAB_ID='S5971-iter-step-untiered'
SAB_FILE='src/gen/emit_iter.c'
SAB_SUITES='tieredentry'
SAB_DESC='the find-all iterator step runs single-tier on a tiered artifact'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5971.'
SAB_REACH='"$PCREC" -p rx --engine=vm --features recursion -o "$REACH_TMP/o.c" --pattern '\''^(a(?1)?b)$'\'' && grep -q "rx__step_own_deep" "$REACH_TMP/o.c" && echo REACH-STEP'
SAB_REACH_EXPECT='REACH-STEP'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='t->own == PCREC_FWD_OWN_TIERED,'
SAB_AFTER='t->own == PCREC_FWD_OWN_TIERED && 0,   /* SABOTAGE S5971 */'
