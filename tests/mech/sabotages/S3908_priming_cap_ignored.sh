# S3908 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): CHECKS-4: the priming walk ignores its build-site row cap (only the cells column bounds its rows)
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3908
SAB_ID="S3908-priming-cap-ignored"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='CHECKS-4: the priming walk ignores its build-site row cap (only the cells column bounds its rows)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3908."
SAB_REACH_POP="tests/core/product_check.c|>32000 states|1"
SAB_COUNT=1
SAB_BEFORE='    int lim = maxrows;'
SAB_AFTER='    int lim = 1 << 30; /* SABOTAGE S3908 */'
