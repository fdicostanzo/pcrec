#!/usr/bin/env bash
# S5271 (lane k50fix, 2026-12-23) -- byte alone gets an extra test in a pattern that can match empty.
#
# Detector: the start gate's vocabulary, byte side: no utf8 artifact emits the line
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5271-gate-byte-only-line"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='byte alone gets an extra test in a pattern that can match empty'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5271. First run: docs/dev/lanes/k50fix_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!cand_window_clamps(cx)) return;
    long long w = pcrec_fact_end_window(cx);'
SAB_AFTER='    if (cx->opt->encoding == PCREC_ENC_BYTE && pcrec_startgate_needed(cx))   /* SABOTAGE S5271 */
        pcrec_sb_printf(c, "%sif (%s == (size_t)-2) return 0;\n", indent, posvar);
    if (!cand_window_clamps(cx)) return;
    long long w = pcrec_fact_end_window(cx);'
