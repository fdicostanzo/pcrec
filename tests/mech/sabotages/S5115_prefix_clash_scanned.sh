#!/usr/bin/env bash
# S5115 (K220) -- each target is compared with every target before it for a prefix clash.
SAB_ID='S5115-prefix_clash_scanned'
SAB_FILE='cli/main.c'
SAB_SUITES='resource'
SAB_DESC='each target is compared with every target before it for a prefix clash: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5115.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case clash|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const size_t i = pcrec_names_get(&at, px, strlen(px), &probes);
'
SAB_AFTER='            size_t i = 0;   /* SABOTAGE S5115 */
            while (i < j && strcmp(all[i].t->prefix, px)) { i++; probes++; }
            if (i == j) i = SIZE_MAX;
'
