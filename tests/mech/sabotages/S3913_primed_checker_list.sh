# S3913 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): SIMULATE-2: primed reads the checker list (a column exists) instead of the column, so a machine whose column is constant reads primed
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3913
SAB_ID="S3913-primed-checker-list"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='SIMULATE-2: primed reads the checker list (a column exists) instead of the column, so a machine whose column is constant reads primed'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3913."
SAB_REACH_POP="tests/core/product_check.c|x\(\?!ab\)\.\.|1"
SAB_COUNT=1
SAB_BEFORE='    if (d->overflowed) return false;'
SAB_AFTER='    if (d->overflowed || d->seedcol) return d->seedcol != NULL; /* SABOTAGE S3913 */'
