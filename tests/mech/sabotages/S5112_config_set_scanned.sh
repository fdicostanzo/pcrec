#!/usr/bin/env bash
# S5112 (K220) -- the set of configs a target has taken is scanned from its start for each config it lists.
SAB_ID='S5112-config_set_scanned'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='the set of configs a target has taken is scanned from its start for each config it lists: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5112.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case cfgset|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_names_get(&s->at, r->name, len, &s->probes) != SIZE_MAX) return 0;
'
SAB_AFTER='    for (size_t i = 0; i < s->at.cap; i++) {   /* SABOTAGE S5112 */
        s->probes++;
        if (s->at.slot[i].key == r->name) return 0;
    }
'
