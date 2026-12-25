#!/usr/bin/env bash
# S5224 (lane k50harvest, 2026-12-23) -- the pre-check's `dominated` verdict is forced under utf8, which changes no answer.
#
# Detector: the strict bar at equal rates: byte keeps its pre-check
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5224-utf8-dominance-forced"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='the pre-check'\''s `dominated` verdict is forced under utf8, which changes no answer'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5224. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-12-24 (lane needbyte, K249): the LOCATE read moved into `req_proving_scan`. Intent unchanged.
SAB_BEFORE='    CandScan cs;
    if (req_proving_scan(s->cx, &cs) == CLP_SELF && scan_proves_needed(s->cx)) return true;'
SAB_AFTER='    CandScan cs;
    if (pcrec_enc_by_id(s->cx->opt->encoding)->start_cls) return true;   /* SABOTAGE S5224 */
    if (req_proving_scan(s->cx, &cs) == CLP_SELF && scan_proves_needed(s->cx)) return true;'

# RE-AIMED 2026-12-25 (lane k262, K262), intent re-verified: the anchor carries the new conjunct; the plant is unchanged.
