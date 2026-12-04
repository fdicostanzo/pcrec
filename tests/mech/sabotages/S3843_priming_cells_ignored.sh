# S3843 -- [CHECKERS] U2c-3 (lane u2c3, 2026-12-03): the priming walk ignores its build-site row cells column (rows x classes): a many-class priming table runs past PCREC_MAX_TABLE_ENTRIES and the refusal comes later, from the search build
#
# Witness: tests/core/product_check.c (vs libpcre2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3843
SAB_ID="S3843-priming-cells-ignored"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the priming walk ignores its build-site row cells column (rows x classes): a many-class priming table runs past PCREC_MAX_TABLE_ENTRIES and the refusal comes later, from the search build'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3843."
SAB_REACH_POP="tests/core/product_check.c|>27397 states|1"
SAB_COUNT=1
SAB_BEFORE='    if (lim > maxcells / ncls) lim = maxcells / ncls;'
SAB_AFTER='    (void)maxcells; /* SABOTAGE S3843 */'
