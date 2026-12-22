# S4829 -- K193/K200 (lane subsetwide, 2026-12-22): work uncharged.
#
# Drilled by hand on a scratch build: fan 300 (258 units of work per element, the bound is 32) and fan 4000 (the state cap refuses it, not the element budget) red.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4829
SAB_ID="S4829-work-uncharged"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_DESC="the subset construction's work beyond what it stores is not charged (K200): fan 300 does 60 units of work per element charged, and fan 4000 runs for over a minute on the unfixed walk and meets the state cap, not the element budget"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4829."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_case |4"
SAB_COUNT=1
SAB_BEFORE='    if (owed > 0) subset_charge(cx, d, owed);'
SAB_AFTER='    (void)owed;   /* SABOTAGE S4829: the work is not charged */'
