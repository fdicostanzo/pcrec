# S4832 -- K193/K200 (lane subsetwide, 2026-12-22): step key drops payload.
#
# Drilled by hand on a scratch build (lane subsetwide2): 2 cases of step_memo.rxt: lines 122 and 129 (the lookahead block); and 227 sub-checks of core's product_check.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4832
SAB_ID="S4832-step-key-drops-payload"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness core"
SAB_HARNESS_TARGET="tests/assertions/step_memo.rxt"
SAB_DESC="the step memo's key leaves out the threads' payloads, so two pre-sets with the same NFA states and different pending lookahead obligations share one state"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4832."
SAB_REACH_POP="tests/assertions/step_memo.rxt|^pattern |8"
SAB_COUNT=1
SAB_BEFORE='        memcpy(key + K_HDR + npre, prepay, (size_t)npre * sizeof(int));'
SAB_AFTER='        memset(key + K_HDR + npre, 0, (size_t)npre * sizeof(int));   /* SABOTAGE S4832 */'
