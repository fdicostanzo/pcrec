# S3873 -- [CHECKERS] U2d (lane u2d, 2026-12-03): a consumed-side-only product build's notempty root admits accepts (ADMIT instead of NO_NEW): the retry reports the empty match it must reject
#
# Witness: tests/core/product_check.c (vs libpcre2; count rows read the build trace).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3873
SAB_ID="S3873-consumed-notempty-admits"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='a consumed-side-only product build'"'"'s notempty root admits accepts (ADMIT instead of NO_NEW): the retry reports the empty match it must reject'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3873."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\?\)b\*|1"
SAB_COUNT=1
SAB_BEFORE='      ACC_NO_NEW,     false, true  },   /* fallback: consumed sides and spans only */'
SAB_AFTER='      ACC_ADMIT,      false, true  },   /* SABOTAGE S3873 */'
