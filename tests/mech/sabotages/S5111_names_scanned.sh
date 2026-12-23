#!/usr/bin/env bash
# S5111 (K220) -- a reference finds its name by a scan of the names declared.
SAB_ID='S5111-names_scanned'
SAB_FILE='src/parse/mod_backrefs.c'
SAB_SUITES='resource'
SAB_DESC='a reference finds its name by a scan of the names declared: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5111.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case names|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const size_t k = pcrec_names_get(&cx->group_names.at, name, strlen(name),
                                     &cx->group_names.probes);
'
SAB_AFTER='    size_t k = SIZE_MAX;   /* SABOTAGE S5111 */
    for (size_t i = 0; i < cx->group_names.at.cap && k == SIZE_MAX; i++) {
        const PcrecNameSlot *s = &cx->group_names.at.slot[i];
        cx->group_names.probes++;
        if (s->key && s->len == strlen(name) && !memcmp(s->key, name, s->len)) k = s->val;
    }
'
