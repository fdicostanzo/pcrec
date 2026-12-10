# S3871 -- [CHECKERS] U2d (lane u2d, 2026-12-03): the phase is not in the initial partition: minimization merges an ADMIT state with a RESOLVE state; caught by the phase-closure facts clause (r162 CHECKS-5: a byte transition crosses the phase) and the exact minimized count
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3871
SAB_ID="S3871-phase-out-of-partition"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="core"
SAB_DESC='the phase is not in the initial partition: minimization merges an ADMIT state with a RESOLVE state; caught by the phase-closure facts clause and the exact minimized count'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3871."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\{3\}\)b\*|1"
SAB_COUNT=1
SAB_BEFORE='    if (k) pcrec_partition_refine_by(&p, members, k);'
SAB_AFTER='    (void)k; /* SABOTAGE S3871 */'
