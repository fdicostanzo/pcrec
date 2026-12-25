# S3968 -- [CHECKERS] r165 R-7 (lane u2stackfix, 2026-12-04): S3904's linear checker read, with each slot examined INLINE (`cqstamp[i] == cqgen`) rather than through `slot_live`: the READ ratio row's counter (`Ctx.chk_reads`, bumped in `slot_live`) never sees it, so the ratio stays x4.00 while the work doubles (the review's variant: instructions x1.95).
#
# Witness: tests/core/start_readers_check.py fact (3) (core, run_core_tests.sh's start-readers lines): `cqstamp` is read in `slot_live` alone.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3968
SAB_ID="S3968-slot-read-bypasses-counter"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='a closure checker read scans the slots below its own inline (cqstamp read outside slot_live): the READ ratio counter misses it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3968."
SAB_REACH_POP="tests/core/start_readers_check.py|STAMP_ROLES = \\{\"slot_live\": \"read\"|1"
SAB_COUNT=1
SAB_BEFORE='    return slot_live(pr, sl) ? pr->cq[sl] : pr->start_q[sl];'
SAB_AFTER='    { for (int i = 0; i < sl; i++) if (pr->cqstamp[i] == pr->cqgen && pr->cq[i] < -1) return -1; } /* SABOTAGE S3968 */ return slot_live(pr, sl) ? pr->cq[sl] : pr->start_q[sl];'
