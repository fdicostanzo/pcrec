#!/usr/bin/env bash
# S5273 (lane k50fix, 2026-12-23) -- utf8 drops the VM retry's start-set skip.
#
# Detector: the strict bar: only the encoding's own advance statements leave the retry block
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5273-retry-skip-dropped"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="encoding"
SAB_DESC='utf8 drops the VM retry'\''s start-set skip'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5273. First run: docs/dev/lanes/k50fix_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_emit_vm_start_seek(v->cx, c, v->p, "        ", false);'
SAB_AFTER='    if (!pcrec_enc_by_id(v->cx->opt->encoding)->start_cls)   /* SABOTAGE S5273 */
        pcrec_emit_vm_start_seek(v->cx, c, v->p, "        ", false);'
