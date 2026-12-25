# S3869 -- [CHECKERS] U2d (lane u2d, 2026-12-03): no ADMIT state gets a twin (every switch is STOP): the reverse scan ends at search_from and lookbehind obligations pending there never resolve
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3869
SAB_ID="S3869-no-twin"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='no ADMIT state gets a twin (every switch is STOP): the reverse scan ends at search_from and lookbehind obligations pending there never resolve'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3869."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!foo\)bar|1"
SAB_COUNT=1
SAB_BEFORE='            const int tw = twin_of(cx, nfa, d, &rm, si, &sc);'
SAB_AFTER='            const int tw = ((void)twin_of, -1); /* SABOTAGE S3869 */'
