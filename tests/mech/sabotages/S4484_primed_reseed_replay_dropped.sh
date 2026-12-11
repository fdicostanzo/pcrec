#!/usr/bin/env bash
# S4484 -- [CHECKERS] U3 3d-B S-NEW-11 (lane u3bb, 2026-12-10): the replayed
# loop-top accept after a moved landing's reseed is DROPPED. On a
# `scalar-plain` loop the accept is recorded at the loop top, before the
# NEXT block, so an accepting reseeded cell (K < 0: the match after the run
# can be empty) is never read. ADMIT row killed: `accept read` (Lemmas O1/O2).
# Witness: tests/lookaround/product_reseed.rxt's `(?<=abc)(?<!xabc)y*` block
# (`xabccabc`: libpcre2 8,8), `handoff`, K -3.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4484
SAB_ID='S4484-primed-reseed-replay-dropped'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the moved landing does not replay the loop-top accept statement after the primed reseed (3d-B S-NEW-11)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4484.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=abc)(?<!xabc)y*'\'' && grep -q '\''RX_REQ_HANDOFF "-3"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-SNEW11'
SAB_REACH_EXPECT='REACH-SNEW11'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<=abc\)\(\?<!xabc\)y\*|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (reseed_cell_accepts(f)) acc_emit_top_at(c, f, ind);'
SAB_AFTER='    (void)reseed_cell_accepts;   /* SABOTAGE S4484 */'
