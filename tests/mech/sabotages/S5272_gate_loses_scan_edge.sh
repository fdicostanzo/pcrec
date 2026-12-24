#!/usr/bin/env bash
# S5272 (lane k50fix, 2026-12-23) -- utf8 drops the scan edge of a pattern that can match empty and is longer than 9 bytes.
#
# Detector: the start gate's stamps: the pair must carry the same ones
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5272-gate-loses-scan-edge"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='utf8 drops the scan edge of a pattern that can match empty and is longer than 9 bytes'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5272. First run: docs/dev/lanes/k50fix_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return s->st >= 0 && s->st < s->d->n && s->d->st[s->st].scan_span != 0;'
SAB_AFTER='    if (pcrec_enc_by_id(s->cx->opt->encoding)->start_cls && pcrec_startgate_needed(s->cx) &&
        strlen(s->cx->pat) > 9) return false;   /* SABOTAGE S5272 */
    return s->st >= 0 && s->st < s->d->n && s->d->st[s->st].scan_span != 0;'
