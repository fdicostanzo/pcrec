# S3908 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): CHECKS-4: the priming walk ignores its build-site row cap (only the cells column bounds its rows)
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3908
SAB_ID="S3908-priming-cap-ignored"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='CHECKS-4: the priming walk ignores its build-site row cap (only the cells column bounds its rows)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3908."
SAB_REACH_POP='tests/core/product_check.c|^    \{ "\(\?<=\[\^a\]\{32\}\)a[|].*d", ">32000 states"|1
tests/core/product_check.c|^    \{ "\(\?<=\[\^a\]\{32\}\)a[|].*d", +"abcd", CK_PRIMEDECLINE \},|1'
SAB_COUNT=1
SAB_BEFORE='    int lim = maxrows;'
SAB_AFTER='    int lim = ((void)maxrows, 1 << 30); /* SABOTAGE S3908: the parameter stays used, or a unit check that includes dfa.c under -Werror does not build */'
