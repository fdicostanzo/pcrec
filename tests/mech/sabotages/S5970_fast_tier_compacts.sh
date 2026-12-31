#!/usr/bin/env bash
# S5970 (lane tieredred; docs/dev/lanes/tieredred_report.md) -- the fast tier compacts its trail like the deep one
# Detector: tests/codegen/run_tiered_entry.sh; a cost only, no answer moves.
SAB_ID='S5970-fast-tier-compacts'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='tieredentry'
SAB_DESC='the fast tier compacts its trail like the deep one'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5970.'
SAB_REACH='"$PCREC" -p rx --engine=vm --features recursion -o "$REACH_TMP/o.c" --pattern '\''^(a(?1)?b)$'\'' && grep -q "a FRAMES here escalates" "$REACH_TMP/o.c" && echo REACH-NOCOMPACT'
SAB_REACH_EXPECT='REACH-NOCOMPACT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        .fast_no_compact = v->ncheck > 0,'
SAB_AFTER='        .fast_no_compact = v->ncheck > 0 && 0,   /* SABOTAGE S5970 */'
