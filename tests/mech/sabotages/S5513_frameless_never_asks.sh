#!/usr/bin/env bash
# S5513 ([K262], lane k262late; docs/dev/lanes/k262late_report.md) -- frameless never asks
# Detector: tests/codegen/run_prechecks.sh [5.13], its row `[a-z]+@@@` under --engine=vm, which writes no slot either.
SAB_ID='S5513-frameless-never-asks'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='prechecks'
SAB_DESC='a program that never backtracks and writes no slot is taken to be unable to give up, so where it spends the work budget on a text without the needed run it gives up'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5513.'
SAB_REACH='"$PCREC" -p rx --features all --engine=vm -o "$REACH_TMP/o.c" --pattern '\''[a-z]+@@@'\'' && grep -q "return rx__gave_up(subject" "$REACH_TMP/o.c" && echo REACH-ASKS'
SAB_REACH_EXPECT='REACH-ASKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='v->nwork == 0 &&'
SAB_AFTER='true &&'
