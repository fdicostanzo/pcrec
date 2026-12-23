#!/usr/bin/env bash
# S5059 (lane stackfix, review r302 F2a) -- a join that passes the gate limit leaves its marks trusted, so the next join from the same list drops a gate and a loop is possessive that must not be; tests/resource Section 1i reads the stamp
SAB_ID='S5059-poss_stale_marks_after_wide_exit'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^posslimit_is .two joins before|1'
SAB_DESC='a join that passes the gate limit leaves its marks trusted, so the next join from the same list drops a gate and a loop is possessive that must not be; tests/resource Section 1i reads the stamp'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5059.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            d->g = P->marked = NULL;'
SAB_AFTER='            d->g = NULL;   /* SABOTAGE S5059 */'
