#!/usr/bin/env bash
# S4090 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): the attempt engine records a class-view accept at the scan position, ignoring its distance (a record keyed on the state alone)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `^(?:abcd\b|ab(?=cd))` on "abcde" answers (0,4) where PCRE2 answers (0,2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4090
SAB_ID='S4090-attempt-wide-read-undecoded'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the attempt engine records a class-view accept at the scan position, ignoring its distance (a record keyed on the state alone)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4090.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "^(?:abcd\\b|ab(?=cd))" && grep -q "last_accept_position = scan_position - (accept_cell - 1);" r.c && echo REACH-ATTEMPT'
SAB_REACH_EXPECT='REACH-ATTEMPT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { "dist",   avk_dist,   avk_cell_dist,   avk_type_cells, avk_rec_dist,
      avk_scan_open_dist, avk_scan_close_dist, NULL, NULL,
      avk_att_record_dist, avk_att_wide_dist,'
SAB_AFTER='    { "dist",   avk_dist,   avk_cell_dist,   avk_type_cells, avk_rec_dist,
      avk_scan_open_dist, avk_scan_close_dist, NULL, NULL,
      avk_att_record_dist, avk_att_wide_bit,   /* SABOTAGE S4090 */'
