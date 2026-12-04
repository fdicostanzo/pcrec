# S3864 -- [CHECKERS] U2d (lane u2d, 2026-12-03): minimization drops the RESOLVE switch from the partition (no SW label): two ADMIT states equal on accept but with different RESOLVE futures merge, and the reverse scan from a nonzero end loses a start
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace); r162
# CHECKS-1: `(?<=ba)d|ba[cd]|(?<=xy)e|xy[ef]` is red under BOTH this row and its
# representative twin (S3864/S3865), whichever member a block keeps.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3864
SAB_ID="S3864-twin-dropped-from-partition"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="core"
SAB_DESC='minimization drops the RESOLVE switch from the partition (no SW label): two ADMIT states equal on accept but with different RESOLVE futures merge, and the reverse scan from a nonzero end loses a start'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3864."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ba\)d\|ba\[cd\]\|\(\?<=xy\)e|1"
SAB_COUNT=1
SAB_BEFORE='        if (s->twin > 0) { tail[nt] = i;'
SAB_AFTER='        if (0 && s->twin > 0) { tail[nt] = i; /* SABOTAGE S3864 */'
