#!/usr/bin/env bash
# S5276 (lane k50fix, 2026-12-23) -- utf8 drops the pre-check of a pattern with a dot.
#
# Detector: the pre-check rule for a wider alphabet: `dominated` only by another scan
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh; review r319).
SAB_ID="S5276-wide-drops-precheck"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='utf8 drops the pre-check of a pattern with a dot'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5276. First run: docs/dev/lanes/k50fix_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-12-24 (lane needbyte, K249): the LOCATE read moved into `req_proving_scan`. Intent unchanged.
SAB_BEFORE='    CandScan cs;
    if (req_proving_scan(s->cx, &cs) == CLP_SELF && scan_proves_needed(s->cx)) return true;'
SAB_AFTER='    CandScan cs;
    if (pcrec_enc_by_id(s->cx->opt->encoding)->start_cls && strchr(s->cx->pat, '\''.'\'') &&
        !strchr(s->cx->pat, '\''\\'\'') && !strchr(s->cx->pat, '\''['\'')) return true;   /* SABOTAGE S5276 */
    if (req_proving_scan(s->cx, &cs) == CLP_SELF && scan_proves_needed(s->cx)) return true;'

# RE-AIMED 2026-12-25 (lane k262, K262), intent re-verified: the anchor carries the new conjunct; the plant is unchanged.
