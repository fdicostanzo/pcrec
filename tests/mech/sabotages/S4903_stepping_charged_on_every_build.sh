# S4903 -- K193 (lane subsetwide2, 2026-12-22; review r289): stepping charged on every build.
#
# Drilled by hand on a scratch build: the five `subset_case` rows and the four `subset_keeps` rows of Section 1h red, and 2 sub-checks of core's product_check (not named: Section 1h is the net).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4903
SAB_ID="S4903-stepping-charged-on-every-build"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_DESC="every build charges its stepping to the element budgets, not only a checker product, so patterns of many byte classes that compile in 2 to 4 s lose their DFA or are refused (review r289 F1, the charge that was built and removed)"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4903."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_keeps |4"
SAB_COUNT=1
SAB_BEFORE='    const bool step_charged = sc.pr != NULL;'
SAB_AFTER='    const bool step_charged = true;   /* SABOTAGE S4903 */'
