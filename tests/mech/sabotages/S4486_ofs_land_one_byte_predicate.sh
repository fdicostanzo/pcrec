#!/usr/bin/env bash
# S4486 -- [CHECKERS] U3 3d-B S-NEW-13 (lane u3bb, 2026-12-10; r207 ruling
# `pinned-reach`): `pf_emit_ofs_land` keeps the one-byte predicate
# (`pcrec_dfa_needs_seed`), so a run-pinned candidate landing on a PRIMED
# one-atom machine is the bare assignment, no reseed: the moved landing keeps
# `s0`, which has the subject start's context. ADMIT row killed: `move,
# STALE` (W = 0 only). Witness CONSTRUCTED at the build (no corpus artifact
# reaches the branch): tests/lookaround/product_reseed.rxt's
# `(?<=xy)x(?!ab)ac` (`run-pinned`, primed, `s0-fresh` HOLDS; `xyxac`:
# libpcre2 2,5) and its bounded twin `(?<=xy)x(?!ab)a[bc]`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4486
SAB_ID='S4486-ofs-land-one-byte-predicate'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the run-pinned/offset-set landing reads pcrec_dfa_needs_seed, not the reseed predicate: no reseed at a primed moved landing (3d-B S-NEW-13)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4486.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=xy)x(?!ab)ac'\'' && grep -q '\''RX_DFA_PREFILTER "run-pinned"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-SNEW13'
SAB_REACH_EXPECT='REACH-SNEW13'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<=xy\)x\(\?!ab\)a|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!pcrec_dfa_reseed_writes(f->d)) {
        pcrec_sb_printf(c, "%sscan_position = cand;\n", ind);'
SAB_AFTER='    if (!pcrec_dfa_needs_seed(f->d)) {   /* SABOTAGE S4486 */
        pcrec_sb_printf(c, "%sscan_position = cand;\n", ind);'
