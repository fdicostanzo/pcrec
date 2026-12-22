# S4827 -- K193/K200 (lane subsetwide, 2026-12-22): step memo never hits.
#
# Drilled by hand on a scratch build: cls 1000, words 512 and fan 300 red (44 to 52 states walked per element, the bound is 3); rep 1000 stays green, no pre-set of it recurs.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4827
SAB_ID="S4827-step-memo-never-hits"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_DESC="the step memo is never asked, so every transition walks its closure again (K193): no answer moves, the closures of a wide alternation walk about 40 NFA states per element where 2 are needed"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4827."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_case |4"
SAB_COUNT=1
SAB_BEFORE='    if (len <= sm->longest) {'
SAB_AFTER='    if (0) {   /* SABOTAGE S4827: the step memo never answers */'
