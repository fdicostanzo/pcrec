#!/usr/bin/env bash
# S5221 (lane k50harvest, 2026-12-23) -- a utf8-only test in the search body, which no answer shows.
#
# Detector: the strict bar: every pattern whose alphabet does not widen
# (tests/codegen/enc_hot_loop.py, DD12a(i) of run_encoding_checks.sh).
SAB_ID="S5221-hot-loop-enc-conditional"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="encoding"
SAB_DESC='a utf8-only test in the search body, which no answer shows'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5221. First run: docs/dev/lanes/k50harvest_report.md.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -o "$REACH_TMP/o.c" --pattern '\''ab(c)d'\'' && grep -q '\''subject_length'\'' "$REACH_TMP/o.c" && echo REACH-BODY'
SAB_REACH_EXPECT='REACH-BODY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!cand_window_clamps(cx)) return;
    long long w = pcrec_fact_end_window(cx);'
SAB_AFTER='    if (pcrec_enc_by_id(cx->opt->encoding)->start_cls)   /* SABOTAGE S5221 */
        pcrec_sb_printf(c, "%sif (%s == (size_t)-2) return 0;\n", indent, posvar);
    if (!cand_window_clamps(cx)) return;
    long long w = pcrec_fact_end_window(cx);'
