#!/usr/bin/env bash
# S4483 -- [CHECKERS] U3 3d-B S-NEW-6 (lane u3bb, 2026-12-10): the primed reseed
# writes the ONE-BYTE seed (the column's row 0, `s1u[]`), not the cell at the
# walked priming row: the moved landing forgets the window (`item `).
# ADMIT row killed: `move, FRESH, accept read` (the fresh start must be the
# primed start). Witness: tests/lookaround/product_reseed.rxt's
# `(?<!item )done` block (`item done x item done`: libpcre2 NOMATCH), under
# the levers in run_product_emit.sh (`handoff`, K 0).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4483
SAB_ID='S4483-primed-reseed-one-byte-row'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the primed reseed reads the start-index column at row 0 (the one-byte seed), never the walked priming row (3d-B S-NEW-6)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4483.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<!item )done'\'' && grep -q '\''RX_DFA_PREFILTER "handoff"'\'' "$REACH_TMP/o.c" && grep -q '\''_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)'\'' "$REACH_TMP/o.c" && echo REACH-SNEW6'
SAB_REACH_EXPECT='REACH-SNEW6'
SAB_REACH_POP='tests/lookaround/product_reseed.rxt|^pattern \(\?<!item \)done|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                              dfa_fragf(f->cx, "%s * %d + ", seed_prime_call(f, pos, &pt),'
SAB_AFTER='                              dfa_fragf(f->cx, "%s0 * %d + ", ((void)seed_prime_call(f, pos, &pt), ""),   /* SABOTAGE S4483 */'
