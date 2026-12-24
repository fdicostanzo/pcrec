#!/usr/bin/env bash
# S5114 (K220) -- every site of embedded code walks the whole graph for its own file.
SAB_ID='S5114-trust_walk_per_site'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='resource'
SAB_DESC='every site of embedded code walks the whole graph for its own file: same answers, quadratic; tests/resource Section 1f counts the steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5114.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^work_case reachwalk sites|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const size_t i = pcrec_names_get(&g->unpinned, real, strlen(real), NULL);
    return i == SIZE_MAX ? NULL : &g->e[i];
'
SAB_AFTER='    Arena ar = { 0 };   /* SABOTAGE S5114 */
    PcrecNames now = { 0 };
    reach_search(&ar, g, &now, NULL);
    const size_t i = pcrec_names_get(&now, real, strlen(real), NULL);
    pcrec_arena_free(&ar);
    return i == SIZE_MAX ? NULL : &g->e[i];
'
