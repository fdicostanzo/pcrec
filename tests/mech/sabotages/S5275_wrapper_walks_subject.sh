#!/usr/bin/env bash
# S5275 (lane k50fix, 2026-12-23) -- the utf8 search wrapper walks the whole subject before it calls the body.
#
# Detector: the strict bar: the wrapper goes only if it holds nothing but the bounds test, the guard and the call
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5275-wrapper-walks-subject"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='the utf8 search wrapper walks the whole subject before it calls the body'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5275. First run: docs/dev/lanes/k50fix_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_scaffold_open(c);
    pcrec_sb_printf(c, "    return %s__find(subject, subject_length, search_from, capture_spans%s);\n"'
SAB_AFTER='    pcrec_sb_scaffold_open(c);
    if (pcrec_enc_by_id(cx->opt->encoding)->start_cls)   /* SABOTAGE S5275 */
        pcrec_sb_puts(c, "    for (size_t i = search_from; i < subject_length; i++) __asm__ volatile(\"\" :: \"r\"(subject[i]));\n");
    pcrec_sb_printf(c, "    return %s__find(subject, subject_length, search_from, capture_spans%s);\n"'
