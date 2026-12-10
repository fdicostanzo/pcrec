# S3936 -- [CHECKERS] r162 COMPLEXITY-1 (lane u2dfix, 2026-12-04): a checker product's per-class stepping work goes uncharged again (each state's entries charged once at intern, stepped once per byte class): the k-alternated same-reach lookbehind family builds past the budget's intent (k = 16, reach 201: 20,504 states, 4.9 s) instead of refusing at the reverse build
#
# Witness: tests/core/product_check.c's k-alternated count row (refuses on the element
# budget AT the reverse build) and the re-pinned charge windows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3936
SAB_ID="S3936-step-work-uncharged"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='a checker product per-class stepping work is uncharged: the k-alternated same-reach lookbehind family builds instead of refusing at the reverse build on the element budget'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3936."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=qb\{200\}\)b\*|1"
SAB_COUNT=1
SAB_BEFORE='    const bool step_charged = sc.pr != NULL;'
SAB_AFTER='    const bool step_charged = false; /* SABOTAGE S3936 */'
