# S4902 -- K193 (lane subsetwide2, 2026-12-22; review r289): step memo no free size.
#
# Drilled by hand on a scratch build: the `nest` row of Section 1g red (5,185 NFA states walked per element, bound 250); nothing else.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4902
SAB_ID="S4902-step-memo-no-free-size"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_DESC="the step memo may only be as large as a share of the machine's own lists, so a machine of few small states closes its long pre-sets again: 50 loops inside 100 nested ones cost 53.7 G instructions instead of 4.4 G"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4902."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_case |5"
SAB_COUNT=1
SAB_BEFORE='    return cap <= STEP_MEMO_FREE || cap <= d->stored / STEP_MEMO_SHARE;'
SAB_AFTER='    return cap <= d->stored / STEP_MEMO_SHARE;   /* SABOTAGE S4902: no size is free */'
