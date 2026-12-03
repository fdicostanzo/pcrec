# S3791 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): wdrain treats an N_CHK as a dead edge instead of passing it as an assertion: the frontier walk over a product NFA no longer equals the ERASE NFA's.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3791
SAB_ID="S3791-kset-chk-dead"
SAB_FILE="src/facts/kset.c"
SAB_SUITES="core"
SAB_DESC='wdrain treats an N_CHK as a dead edge instead of passing it as an assertion: the frontier walk over a product NFA no longer equals the ERASE NFA'\''s'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3791."
SAB_REACH_POP="tests/core/product_check.c|pcrec_width_walk\(cx, &mn, &pmin, &pmax\)|1"
SAB_COUNT=1
SAB_BEFORE='        case N_CHK:
            w->asrt = true;'
SAB_AFTER='        case N_CHK:
            if (st->k == N_CHK) break; /* SABOTAGE S3791 */
            w->asrt = true;'
