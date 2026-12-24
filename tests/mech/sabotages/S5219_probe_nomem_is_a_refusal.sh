# S5219 -- lane oom2, 2026-12-23. K226 (the class: want of memory read as an answer about a file): inside a ladder trial the refusal reads "this factor does not fit", and the text shipped is the right one: only a check that takes "answered whole" for a failure sees it (review r318 F2).
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5219
SAB_ID="S5219-probe-nomem-is-a-refusal"
SAB_FILE="src/parse/ks_analysis.c"
SAB_SUITES="resource"
SAB_DESC='an analysis file that could not be read for want of memory is a refusal of the attempt, so the unroll ladder drops that factor and ships another'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5219."
SAB_REACH_POP='tests/core/alloc_check.c|an analysis file in the unroll ladder|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (why) pcrec_ks_lost(a, why, perr.msg, err);'
SAB_AFTER='    if (why) snprintf(err->msg, sizeof err->msg, "%s", perr.msg);   /* SABOTAGE S5219 */'
