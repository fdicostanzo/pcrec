#!/usr/bin/env bash
# S4414 -- [CHECKERS] U3 step 1 NESTED-LOOP-GROWTH R1 (lane u3s1, 2026-12-08): `nfa_chk`'s node-keyed lookup
# skipped, so a counted repeat's copies of one lookaround each get their own checker-list entry again (one checker
# build per COPY, the pre-R1 shape). Answer-free by construction (a copy's checker is the first copy's machine), so
# the only witness is the count: tests/lookaround/run_product_emit.sh's CHKBUILDS leg (checker builds per NFA ==
# hosted nodes), red on all 11 rows (lane u3s1, the base binary: 2 per corpus row, 26/65/130, 5001, 200, 3); and
# (ruling R-5) tests/core/product_check.c's R1 EFFECT count row `xy(?:(?<=xy)){1000}z` (2,073 pinned; the base binary
# 1,015,059).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4414
SAB_ID='S4414-chk-node-lookup-skipped'
SAB_FILE='src/ir/nfa.c'
SAB_SUITES='prodemit core'
SAB_DESC='nfa_chk no longer reuses a hosted node'"'"'s checker entry: one checker build per repeat copy (NESTED-LOOP-GROWTH R1 undone)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4414.'
SAB_REACH='PCREC_DFA_BUILD_TRACE=1 "$TREE/build/pcrec-harness" --harness=product -p rx --features all -o r.c --pattern "(?:(?<=foo)bar)+" 2>&1 | grep -c "site=checker-forward" | grep -qx 1 && echo REACH-ONE-CHECKER'
SAB_REACH_EXPECT='REACH-ONE-CHECKER'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int k = 0; k < nfa->nchk; k++)
        if (nfa->chks[k].look == a) {'
SAB_AFTER='    for (int k = 0; 0 && k < nfa->nchk; k++)   /* SABOTAGE S4414 */
        if (nfa->chks[k].look == a) {'
