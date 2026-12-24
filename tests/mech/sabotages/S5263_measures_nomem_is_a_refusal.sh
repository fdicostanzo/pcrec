# S5263 -- lane oom2fix, 2026-12-23. review r318 F5b, K226 class: a measurement set file that could not be read for want of memory refuses the attempt, so the unroll ladder drops that factor and ships another.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5263
SAB_ID="S5263-measures-nomem-is-a-refusal"
SAB_FILE="src/core/measures.c"
SAB_SUITES="resource"
SAB_DESC='a measurement set file that could not be read for want of memory is a refusal of the attempt, not of the compile'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5263."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_compile, a measurement set file in the unroll ladder"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    KsAlloc al = { meas_alloc, a, meas_unread };'
SAB_AFTER='    (void)meas_unread;   /* SABOTAGE S5263 */
    KsAlloc al = { meas_alloc, a, NULL };'
