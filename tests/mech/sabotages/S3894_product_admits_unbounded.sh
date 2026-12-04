# S3894 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the `product` row's admission admits an unbounded repeat
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3894
SAB_ID="S3894-product-admits-unbounded"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="core"
SAB_DESC='the `product` row'"'"'s admission admits an unbounded repeat'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3894."
SAB_REACH_POP='tests/core/run_core_tests.sh|^x\(\?=a\+\) vm$|1'
SAB_COUNT=1
SAB_BEFORE='            if (a->u.rep.rmax < 0) return false;'
SAB_AFTER='            if (a->u.rep.rmax < -1) return false;   /* SABOTAGE S3894 */'
