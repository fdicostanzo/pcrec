# S3904 -- [CHECKERS] r161 COMPLEXITY-2 (lane u2c3fix, 2026-12-04): a closure's checker read scans the slots below its own before the expanded tuple's index (a linear read per N_CHK, the pre-fix sparse scan's cost), answers unchanged
#
# Witness: tests/core/product_check.c's CPU ratio row (`(?:ab(?<=ab)){1024}` -> 2048).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3904
SAB_ID="S3904-gchk-read-linear"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='a closure checker read scans the slots below its own before the expanded tuple index (a linear read per N_CHK, the pre-fix sparse cost), answers unchanged'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3904."
SAB_REACH_POP="tests/core/product_check.c|cpu: x|1"
SAB_COUNT=1
SAB_BEFORE='    return pr->cqstamp[sl] == pr->cqgen ? pr->cq[sl] : pr->start_q[sl];'
SAB_AFTER='    for (int i = 0; i < sl; i++) if (pr->cqstamp[i] == pr->cqgen && pr->cq[i] < -1) return -1; /* SABOTAGE S3904 */ return pr->cqstamp[sl] == pr->cqgen ? pr->cq[sl] : pr->start_q[sl];'
