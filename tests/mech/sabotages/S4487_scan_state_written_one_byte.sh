#!/usr/bin/env bash
# S4487 -- [CHECKERS] U3 3d-B S-NEW-12 (lane u3bb, 2026-12-10):
# `pcrec_dfa_scan_state_written` (scanedge.c's precondition (8) mirror) keeps
# the one-byte predicate, so on a primed machine whose prefilter reseeds the
# scan-edge pass may make a column cell a chain head (a MID-BODY write onto a
# head). ADMIT row killed: `move, STALE` (the reseed's target must be a state
# the loop can enter). Detector: `dfa_form_derive`'s agreement check (C-B2)
# fails the compile of tests/lookaround/product_reseed.rxt's `(?<!cc)c{8}d`
# (its column row 1 cell heads the `c{8}` chain when (8) is off).
# RE-AIMED 2026-12-10 (lane u3bbfix, review r208 CONTRACT-2): (8) binds a
# BOUNDED chain's head only (an unbounded head keeps its self-loop cell), so
# the earlier witness `(?<=abc)(?<!xabc)y*` (an unbounded `y*` head) no longer
# reaches the check; no corpus lever artifact has a bounded column head (153
# movers compiled under the plant: 0 refusals), so the witness is constructed
# (a 108-pattern search, 2 hits). REACH: the forward machine's own edge.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4487
SAB_ID='S4487-scan-state-written-one-byte'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='pcrec_dfa_scan_state_written reads pcrec_dfa_needs_seed: precondition (8) is off on a primed reseeding machine (3d-B S-NEW-12)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4487.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<!cc)c{8}d'\'' && grep -q '\''RX_DFA_PREFILTER "handoff"'\'' "$REACH_TMP/o.c" && grep -q '\''^ *rx_forward_scan_edge:;'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-SNEW12'
SAB_REACH_EXPECT='REACH-SNEW12'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<!cc\)c\{8\}d|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cand_route_of(cx) != CAND_ROUTE_DFA) return false;
    if (!pcrec_dfa_reseed_writes(d)) return false;'
SAB_AFTER='    if (cand_route_of(cx) != CAND_ROUTE_DFA) return false;
    if (!pcrec_dfa_needs_seed(d)) return false;   /* SABOTAGE S4487 */'
