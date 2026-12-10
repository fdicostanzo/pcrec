# S3844 -- [CHECKERS] U2c-3 (lane u2c3, 2026-12-03): minimization does not remap the start-index column: rows >= 1 name pre-minimization state ids
#
# Witness: tests/core/product_check.c (vs libpcre2).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3844
SAB_ID="S3844-minimize-seedcol-unmapped"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="core"
SAB_DESC='minimization does not remap the start-index column: rows >= 1 name pre-minimization state ids'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3844."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!ab\)b\+|1"
SAB_COUNT=1
SAB_BEFORE='            if (d->seedcol[i] >= 0) d->seedcol[i] = seq[part[d->seedcol[i]]];'
SAB_AFTER='            (void)0; /* SABOTAGE S3844 */'
