#!/usr/bin/env bash
# S5842 (K265, review r403 F3, lane refloop) -- a cut in a loop body exempts the loop as a reference does
SAB_ID='S5842-poss_refloop_cut_exempts'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness refempty'
SAB_HARNESS_TARGET='tests/possessify/refempty.rxt'
SAB_DESC='a cut in a loop body exempts the loop as a reference does'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5842. Witness: (?:b(c?)(?>k))+\1 on bkbck'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (F->nref != before)'
SAB_AFTER='                if (F->nref != before || in)   /* SABOTAGE S5842 */'
