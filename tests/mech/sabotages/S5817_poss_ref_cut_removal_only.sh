#!/usr/bin/env bash
# S5817 (K265, lane k265b) -- the rule holds only while possessify is not denied: the marking walk is right, the harmless-cut removal alone reads wrongly
SAB_ID='S5817-poss_ref_cut_removal_only'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='refempty'
SAB_DESC='the rule holds only while possessify is not denied: the marking walk is right, the harmless-cut removal alone reads wrongly'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5817. Witness: b++(k*+)\1 on bbk under --harness=no-possessify (the sweep'\''s second pass; a default compile is unchanged, so no corpus)'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (f->acc.nullable && f->varies) goto widen;'
SAB_AFTER='    if (f->acc.nullable && f->varies &&   /* SABOTAGE S5817 */
        !pcrec_cx_xhas(q->cx, PCREC_XKEY(POSSESSIFY))) goto widen;'
