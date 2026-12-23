#!/usr/bin/env bash
# S5222 (lane k50harvest, 2026-12-23) -- the end-window clamp is emitted under `byte` while RX_END_WINDOW says none.
#
# Detector: the clamp-iff-stamp rule (endwin_faults)
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5222-clamp-stale-stamp"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='the end-window clamp is emitted under `byte` while RX_END_WINDOW says none'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5222. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                           : wr->u.window.clamp ? pcrec_fact_stamp(cx, PF_END_WINDOW)'
SAB_AFTER='                           : wr->u.window.clamp ? "none"   /* SABOTAGE S5222 */'
