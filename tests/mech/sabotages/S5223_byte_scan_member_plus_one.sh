#!/usr/bin/env bash
# S5223 (lane k50harvest, 2026-12-23) -- under `byte` the prefilter scans for each set member plus one.
#
# Detector: the strict bar at equal rates: the utf8 side scans the member
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5223-byte-scan-member-plus-one"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='under `byte` the prefilter scans for each set member plus one'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5223. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    bool hat = pf->u.pf.scan_set != NULL;
    PcrecFindTable tbl'
SAB_AFTER='    bool hat = pf->u.pf.scan_set != NULL;
    if (cx->opt->encoding == PCREC_ENC_BYTE) {   /* SABOTAGE S5223 */
        uint8_t *up = pcrec_arena_alloc(&cx->arena, 32);
        memset(up, 0, 32);
        for (int b = 0; b < 255; b++)
            if (set[b >> 3] >> (b & 7) & 1) up[(b + 1) >> 3] |= (uint8_t)(1u << ((b + 1) & 7));
        set = up;
    }
    PcrecFindTable tbl'
