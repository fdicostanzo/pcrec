# S3872 -- [CHECKERS] U2d (lane u2d, 2026-12-03): minimization copies the switch without remapping it: a twin names a pre-minimization state id
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3872
SAB_ID="S3872-switch-unremapped"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="core"
SAB_DESC='minimization copies the switch without remapping it: a twin names a pre-minimization state id'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3872."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!ba\)\(\?=ab\)a\(\?<=ba\)|1"
SAB_COUNT=1
SAB_BEFORE='            ns[c].twin = o->twin > 0 ? seq[part[o->twin - 1]] + 1 : 0;'
SAB_AFTER='            ns[c].twin = o->twin; /* SABOTAGE S3872 */'
