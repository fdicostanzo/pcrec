# S5286 -- lane notknownfix, 2026-12-23. review r324 F1: a key for a file already read is asked like "is it there?", so a readable file below a directory that may not be searched is refused.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5286
SAB_ID="S5286-reach-key-refuses"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="resource"
SAB_DESC='a failed realpath that only wanted a key for a file already read refuses the build'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5286."
SAB_REACH_POP='tests/core/file_call_fallbacks.tsv|src/parse/rxt_source.c	reach_real|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (there.why == ENOMEM) rxt_unread(a, NULL, path, there.why);'
SAB_AFTER='    if (there.is == KS_NOT_KNOWN) rxt_unread(a, NULL, path, there.why);   /* SABOTAGE S5286 */'
