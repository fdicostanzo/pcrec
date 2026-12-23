# S4833 -- K193/K200 (lane subsetwide, 2026-12-22): step key drops phase.
#
# Drilled by hand on a scratch build (lane subsetwide2): 35 sub-checks of core's product_check, its "phase crosses on a byte" fact lines.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4833
SAB_ID="S4833-step-key-drops-phase"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC="the step memo's key leaves out the phase, so a RESOLVE transition of a reverse checker product answers with an ADMIT state"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4833."
SAB_REACH_POP="tests/core/product_check.c|phase crosses on a byte|1"
SAB_COUNT=1
SAB_BEFORE='    key[K_PHASE] = m->phase;'
SAB_AFTER='    key[K_PHASE] = 0;   /* SABOTAGE S4833 */'
