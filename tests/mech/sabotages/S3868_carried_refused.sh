# S3868 -- [CHECKERS] U2d (lane u2d, 2026-12-03): a CARRIED tentative (dist > 0) reads the walk's admission: under NO_NEW the RESOLVE phase refuses the tentatives it exists to resolve
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3868
SAB_ID="S3868-carried-refused"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='a CARRIED tentative (dist > 0) reads the walk'"'"'s admission: under NO_NEW the RESOLVE phase refuses the tentatives it exists to resolve'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3868."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\)c\+|1"
SAB_COUNT=1
SAB_BEFORE='    const AccAdmit adm = pay_dist(cp->pr, pid) > 0 ? ACC_ADMIT : cp->adm;'
SAB_AFTER='    const AccAdmit adm = cp->adm; /* SABOTAGE S3868 */'
