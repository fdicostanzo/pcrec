#!/usr/bin/env bash
# S4884 ([CPSET-ADD-QUAD], lane cpset) -- membership takes an interval that only touches the code point.
SAB_ID='S4884-cpset_has_accepts_touching'
SAB_FILE='src/core/cpset.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/base/caseless.rxt'
SAB_DESC='pcrec_cpset_has keeps the interval ending just below c, so c reads as a member; the (?i) fold then adds the partner of a letter the class lacks, so caseless.rxt goes red; the bitset model check (run_cpset_structure.sh CHECK 4) sees it too'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4884.'
SAB_REACH_POP='tests/base/caseless.rxt|^pattern|5'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (i < s->n && s->iv[i].hi < c) i++;       /* it only touches `c` */'
SAB_AFTER='    /* SABOTAGE S4884 */'
