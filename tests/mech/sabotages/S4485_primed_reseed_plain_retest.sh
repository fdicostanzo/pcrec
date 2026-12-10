#!/usr/bin/env bash
# S4485 -- [CHECKERS] U3 3d-B S-NEW-11b (lane u3bb, 2026-12-10): the accept
# re-test after a moved landing is emitted on EVERY loop form, reading the
# PLAIN table (REVISION 12.1's text): on a `by-class` loop the plain
# `is_accepting` cell is the END-OF-SUBJECT bit, a spurious match. ADMIT row
# killed: `accept read` (the loop's own table at L). Witness:
# tests/lookaround/product_reseed.rxt's `(?<=abc)\b` block (`abcbabca`:
# libpcre2 NOMATCH), `handoff`, K -3, by-class.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4485
SAB_ID='S4485-primed-reseed-plain-retest'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the moved landing re-tests the plain accept table on every loop form, not the loop-top statement where the form has one (3d-B S-NEW-11b)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4485.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=abc)\b'\'' && grep -q '\''RX_REQ_HANDOFF "-3"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-SNEW11B'
SAB_REACH_EXPECT='REACH-SNEW11B'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<=abc\)\\b$|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (reseed_cell_accepts(f)) acc_emit_top_at(c, f, ind);'
SAB_AFTER='    if (reseed_cell_accepts(f)) acc_emit_probe_at(c, f, ind);   /* SABOTAGE S4485 */'
