# S3896 -- [CHECKERS] U2e (lane u2e, 2026-12-04): the `product-unemitted` decline row answers both engines: a lever compile selects the DFA, whose emitter for a product machine is not built
#
# Witness: tests/core/ (product_check.c's machine-fact block, vs the checker list; the lever-row section of run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3896
SAB_ID="S3896-product-dfa-route-open"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='the `product-unemitted` decline row answers both engines: a lever compile selects the DFA, whose emitter for a product machine is not built'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3896."
SAB_REACH_POP='tests/core/run_core_tests.sh|^\(\?<=ab\)c product$|1'
SAB_COUNT=1
SAB_BEFORE='    return ENGM_VM;   /* the DFA route, declined until U2e-2 */'
SAB_AFTER='    return ENGM_DFA | ENGM_VM;   /* SABOTAGE S3896 */'
