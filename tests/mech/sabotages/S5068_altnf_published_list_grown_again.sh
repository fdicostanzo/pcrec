#!/usr/bin/env bash
# S5068 (lane stackfix, review r303 FOLD-2) -- a class whose list was published by one merge grows in place in the next and its node never gets the result; altnf_rules.rxt `yaa`
SAB_ID='S5068-altnf_published_list_grown_again'
SAB_FILE='src/opt/altnf.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='a class whose list was published by one merge grows in place in the next and its node never gets the result; altnf_rules.rxt `yaa`'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5068.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        g->node = NULL;
    }
'
SAB_AFTER='        /* SABOTAGE S5068 */
    }
'
