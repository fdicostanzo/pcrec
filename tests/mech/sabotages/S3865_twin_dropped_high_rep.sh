# S3865 -- [CHECKERS] U2d (lane u2d, 2026-12-03): the S3864 plant with the merged block represented by its HIGHEST member: the other (2,3) witness goes red (which witness shows the drop depends on the representative)
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace); r162
# CHECKS-1: `(?<=ba)d|ba[cd]|(?<=xy)e|xy[ef]` is red under BOTH this row and its
# representative twin (S3864/S3865), whichever member a block keeps.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3865
SAB_ID="S3865-twin-dropped-high-rep"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="core"
SAB_DESC='the S3864 plant with the merged block represented by its HIGHEST member: the other (2,3) witness goes red (which witness shows the drop depends on the representative)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3865."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ba\)d\|ba\[cd\]\|\(\?<=xy\)e|1"
SAB_COUNT=1
SAB_BEFORE='        if (s->twin > 0) { tail[nt] = i;'
SAB_AFTER='        if (0 && s->twin > 0) { tail[nt] = i; /* SABOTAGE S3865 */'
SAB_FILE2="src/opt/minimize.c"
SAB_COUNT2=1
SAB_BEFORE2='        for (int i = 0; i < n; i++) {
            int c = seq[part[i]];'
SAB_AFTER2='        for (int i = n - 1; i >= 0; i--) { /* SABOTAGE S3865 */
            int c = seq[part[i]];'
