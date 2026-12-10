#!/usr/bin/env bash
# S4488 -- [CHECKERS] U3 3d-B C-B2 (lane u3bb, 2026-12-10; r207 U3BD-4): the
# scan-edge pass's root set drops the start-index column's rows past 0 as
# SEED TARGETS (`in_degrees`, src/opt/scanedge.c: `seedtgt` unmarked), so
# precondition (8) lets a cell a PRIMED reseed writes become a chain head.
# Detector: `dfa_form_derive`'s WIDENED agreement check (it walks
# `pcrec_dfa_seed_of` for every column row; the `s1u`/`s1g`-only loop it
# replaced does not see a row-past-0 target) fails the compile of
# tests/lookaround/product_reseed.rxt's `(?<!cc)c{8}d` (primed, `handoff`,
# K 0; "state 4 ... column row 1"). REACH: the witness's primed reseed and
# its FORWARD machine's scan edge (`rx_forward_scan_edge:`).
# RE-AIMED 2026-12-10 (lane u3bbfix, review r208 CONTRACT-2/-5 (c)): (8)
# binds a BOUNDED chain's head only, so the earlier witness
# `(?<=abc)(?<!xabc)y*` (an unbounded `y*` head) no longer reaches the check,
# and its REACH's `"range"` was the anchored/retry machines' edge anyway.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4488
SAB_ID='S4488-seedcol-not-seed-target'
SAB_FILE='src/opt/scanedge.c'
SAB_SUITES='prodemit'
SAB_DESC='the scan-edge root set forgets the start-index column rows past 0 as seed targets; the widened agreement check must catch the primed reseed onto a head (3d-B C-B2)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4488.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<!cc)c{8}d'\'' && grep -q '\''RX_DFA_PREFILTER "handoff"'\'' "$REACH_TMP/o.c" && grep -q '\''^ *rx_forward_scan_edge:;'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-CB2'
SAB_REACH_EXPECT='REACH-CB2'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<!cc\)c\{8\}d|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (t >= 0 && t < d->n) { indeg[t]++; if (t != d->s0) seedtgt[t] = true; }'
SAB_AFTER='        if (t >= 0 && t < d->n) { indeg[t]++; }   /* SABOTAGE S4488 */'
