# S4901 -- K193 (lane subsetwide2, 2026-12-22; review r289): step memo uncapped.
#
# Drilled by hand on a scratch build: `rep 5500` of Section 1h red: it passes 512 MB before the element budget refuses it (r289 measured a 944 MB peak); every other line stays green.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4901
SAB_ID="S4901-step-memo-uncapped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:subset"
SAB_DESC="the step memo keeps every pre-set, so a counted repeat, whose pre-sets are as long as its states and never recur, takes about twice the memory"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4901."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|rep 5500 --engine=dfa|1"
SAB_COUNT=1
SAB_BEFORE='    if (idmap_room(&sm->kept, len, machine_held(d, sc->pr))) {'
SAB_AFTER='    {   /* SABOTAGE S4901: the step memo has no size of its own */'
