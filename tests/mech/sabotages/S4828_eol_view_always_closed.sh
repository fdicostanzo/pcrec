# S4828 -- K193/K200 (lane subsetwide, 2026-12-22): eol view always closed.
#
# Drilled by hand on a scratch build (lane subsetwide2): all five `subset_case` rows of Section 1g red (3.9 to 5.0 NFA states walked per element where the bound is 3; 399 for `nest`, bound 250).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4828
SAB_ID="S4828-eol-view-always-closed"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_DESC="the \$ view is closed on a machine with no \$ (N_EOL), so every closure is walked twice (K193): no answer moves, the \`a{1,2}\` witness walks 5.0 NFA states per element where 2.5 are needed"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4828."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_case |5"
SAB_COUNT=1
SAB_BEFORE='            if ((v == V_END && !m->has_end) || (v == V_EOL && !m->has_eol)) {'
SAB_AFTER='            if (v == V_END && !m->has_end) {   /* SABOTAGE S4828: the $ view is always closed */'
