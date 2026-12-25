# S3904 -- [CHECKERS] r161 COMPLEXITY-2 (lane u2c3fix, 2026-12-04): a closure's checker read scans the slots below its own before the expanded tuple's index (a linear read per N_CHK, the pre-fix sparse scan's cost), answers unchanged
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness (s3904fix, 2026-12-10): the READ ratio row on 16 vs 32 DISTINCT lookbehind nodes
# (clean x4.06, planted x7.96, bound 5.0); the K-copies row `(?:ab(?<=ab)){1024}` -> 2048
# shares one slot since U3 s1 R1 and no longer sees the plant (x4.00 planted). Old text:
# the READ ratio row (`(?:ab(?<=ab)){1024}` -> 2048;
# an operation count since lane u2dfix: the planted scan examines each slot through
# `slot_live`, the one place a slot is examined, so `Ctx.chk_reads` counts it).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3904
SAB_ID="S3904-gchk-read-linear"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='a closure checker read scans the slots below its own before the expanded tuple index (a linear read per N_CHK, the pre-fix sparse cost), answers unchanged'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3904."
SAB_REACH_POP='tests/core/product_check.c|apz\(\?<=apz\)\)\*q", "\(\?:aaz|1'
SAB_COUNT=1
SAB_BEFORE='    return slot_live(pr, sl) ? pr->cq[sl] : pr->start_q[sl];'
SAB_AFTER='    { for (int i = 0; i < sl; i++) if (slot_live(pr, i) && pr->cq[i] < -1) return -1; } /* SABOTAGE S3904 */ return slot_live(pr, sl) ? pr->cq[sl] : pr->start_q[sl];'
