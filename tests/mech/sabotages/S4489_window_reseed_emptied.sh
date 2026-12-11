#!/usr/bin/env bash
# S4489 -- [CHECKERS] U3 3d-B (lane u3bbfix, 2026-12-10; review r208 CHECK-3):
# the `window-reseed` decline row's fact set emptied (src/ir/dfa.c
# `decline_rows[]`), so the window family's RESEED alternative is offered on
# primed `s0-fresh` machines and the kit's reply moves them from `handoff` to
# the offset-set rows (30 of the 153 byte lever movers, u3bbfix's V2 run).
# The row is a PRICE (`cost`: a primed reseed costs a `before`-byte walk the
# kit cannot see), so no answer moves; since K186's fix it also refuses
# nothing (the RE-SEED alternatives read the keyed rows' own declines).
# It replaces the retired S4254/S4416 (red by the refusal K186 removed).
# Detector: tests/lookaround/run_product_emit.sh's STAMPS section: the NEXT
# stamp of `(?<!item )done` and `(?<=foo)bar` reads `offset-set`, not `handoff`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4489
SAB_ID='S4489-window-reseed-emptied'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the window-reseed cost row declines nothing: primed s0-fresh lever movers take offset-set instead of handoff (r208 CHECK-3)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4489.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<!item )done'\'' && grep -q '\''RX_DFA_PREFILTER "handoff"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-WRESEED'
SAB_REACH_EXPECT='REACH-WRESEED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    [PCREC_DSITE_WINDOW_RESEED] = { "window-reseed", DFACT_PRIMED,'
SAB_AFTER='    [PCREC_DSITE_WINDOW_RESEED] = { "window-reseed", 0,   /* SABOTAGE S4489 */'
