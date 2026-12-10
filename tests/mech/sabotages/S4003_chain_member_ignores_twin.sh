# S4003 -- [CHECKERS] U2e-2 R8 (lane u2e2b1, 2026-12-04): the scan-edge member test ignores the RESOLVE twin (r167 U1's fault)
#
# Witness: tests/core/ (product_check.c's reverse@from line of
# `(?<=a\d{5})c+`: a chain spans the counted run, a stop at the floor reads
# the head's twin).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4003
SAB_ID="S4003-chain-member-ignores-twin"
SAB_FILE="src/opt/scanedge.c"
SAB_SUITES="core"
SAB_DESC='same_shape drops the twin conjunct (checkers.md (b), r167 U1)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4003."
SAB_REACH_POP='tests/core/product_check.c|"[(][?]<=a[\\][\\]d[{]5[}][)]c[+]"|1'
SAB_COUNT=1
SAB_BEFORE='        && d->st[t].twin == d->st[s].twin;'
SAB_AFTER='        && true;   /* SABOTAGE S4003 */'
