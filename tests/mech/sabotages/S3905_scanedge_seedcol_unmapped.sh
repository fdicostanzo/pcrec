# S3905 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): CHECKS-1: the scan-edge pass renumbers the states but leaves the start-index column at the old numbers, so a start past 0 lands on a wrong state
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3905
SAB_ID="S3905-scanedge-seedcol-unmapped"
SAB_FILE="src/opt/scanedge.c"
SAB_SUITES="core"
SAB_DESC='CHECKS-1: the scan-edge pass renumbers the states but leaves the start-index column at the old numbers, so a start past 0 lands on a wrong state'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3905."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=\[\^a\]\{2\}\)a|1"
SAB_COUNT=1
SAB_BEFORE='            if (d->seedcol[i] >= 0) d->seedcol[i] = remap[d->seedcol[i]];'
SAB_AFTER='            (void)0; /* SABOTAGE S3905 */'
