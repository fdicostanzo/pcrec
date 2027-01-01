# S4827 -- K193/K200 (lane subsetwide, 2026-12-22): step memo never hits.
#
# Drilled by hand on a scratch build (lane subsetwide2): the `cls`, `words`, `fan` and `nest` rows of Section 1h red (52 to 66 NFA states walked per element where the bound is 3, and 5,185 where it is 250); `rep` stays green, no pre-set of it recurs.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4827
SAB_ID="S4827-step-memo-never-hits"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:subset"
SAB_DESC="the step memo is never asked, so every transition walks its closure again (K193): no answer moves, the closures of a wide alternation walk about 40 NFA states per element where 2 are needed"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4827."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_case |5"
SAB_COUNT=1
SAB_BEFORE='    const int *hit = len <= sm->longest ? idmap_get(&sm->kept, key, len) : NULL;'
SAB_AFTER='    const int *hit = NULL;   /* SABOTAGE S4827: the step memo never answers */'
